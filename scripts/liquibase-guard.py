#!/usr/bin/env python3
"""
scripts/liquibase-guard.py
Cổng kiểm soát Di chuyển Cơ sở Dữ liệu Liquibase (Liquibase Migration Guard).

Mục tiêu cốt lõi (Theo quy tắc cứng §0 AGENTS.md & chuan-sql-va-loi.md):
1. Author Chuẩn Hóa: Mọi changeset mới bắt buộc phải có `author: ducnvh` (hoặc `author="ducnvh"`).
2. Tính Bất Biến (Immutability): Nghiêm cấm sửa đổi changeset cũ đã có trong lịch sử Git.
3. Rollback Bắt Buộc: Mọi changeset DDL/DML bắt buộc phải có khối rollback.
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from agent_core.core.project_config import load_project_config  # noqa: E402

CHANGESET_XML_PATTERN = re.compile(r'<changeSet\s+[^>]*author=["\']([^"\']+)["\']', re.IGNORECASE)
CHANGESET_SQL_PATTERN = re.compile(r'--changeset\s+([^\s:]+):([^\s]+)', re.IGNORECASE)


def _find_project_root(project_root: Path | None = None, file_path: Path | None = None) -> Path:
    """Tìm gốc dự án chứa .agentbase/project.json từ project_root hoặc đi ngược từ file_path."""
    if project_root is not None:
        return project_root
    if file_path is not None:
        resolved = file_path.resolve()
        for parent in [resolved.parent, *resolved.parents]:
            if (parent / ".agentbase" / "project.json").is_file():
                return parent
    return Path.cwd()


def resolve_expected_author(
    cli_author: str | None = None,
    project_root: Path | None = None,
    file_path: Path | None = None,
) -> str:
    """Xác định author Liquibase bắt buộc theo CLI/env/project_config (trả '' nếu dự án trung lập)."""
    if cli_author is not None:
        return cli_author.strip()
    env_author = os.environ.get("AGENT_BASE_LIQUIBASE_AUTHOR")
    if env_author is not None:
        return env_author.strip()
    eff_root = _find_project_root(project_root, file_path)
    cfg = load_project_config(eff_root, hub_root=_REPO_ROOT)
    if cfg["has_project_config"]:
        return cfg["liquibase_author"]
    return "ducnvh"


def _check_xml_author(file_path: Path, content: str, expected_author: str) -> list[str]:
    """Kiểm tra author trong file XML."""
    if not expected_author:
        return []
    violations: list[str] = []
    for author in CHANGESET_XML_PATTERN.findall(content):
        if author.lower() != expected_author.lower():
            violations.append(
                f"{file_path} [INVALID_LIQUIBASE_AUTHOR] Changeset có author='{author}'. "
                f"Quy tắc dự án yêu cầu author changeset mới luôn là '{expected_author}'."
            )
    return violations


def _check_sql_author(file_path: Path, content: str, expected_author: str) -> list[str]:
    """Kiểm tra author trong file SQL formatted."""
    if not expected_author or "--liquibase" not in content.lower():
        return []
    violations: list[str] = []
    for author, cs_id in CHANGESET_SQL_PATTERN.findall(content):
        if author.lower() != expected_author.lower():
            violations.append(
                f"{file_path} [INVALID_LIQUIBASE_AUTHOR] Changeset id='{cs_id}' có author='{author}'. "
                f"Quy tắc dự án yêu cầu author changeset mới luôn là '{expected_author}'."
            )
    return violations


def _check_author_violations(file_path: Path, content: str, expected_author: str) -> list[str]:
    """Kiểm tra author của changeset mới theo cấu hình dự án."""
    suffix = file_path.suffix.lower()
    if suffix == ".xml":
        return _check_xml_author(file_path, content, expected_author)
    if suffix == ".sql":
        return _check_sql_author(file_path, content, expected_author)
    return []


def _check_immutability(file_path: Path, base_ref: str) -> list[str]:
    """Kiểm tra tính bất biến: Cấm sửa/xóa dòng changeset cũ so với base_ref."""
    violations: list[str] = []
    try:
        rel_path = file_path.relative_to(Path.cwd()).as_posix()
    except ValueError:
        rel_path = file_path.name

    cmd = ["git", "diff", base_ref, "--", rel_path]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not res.stdout:
        return violations

    for line in res.stdout.splitlines():
        if not line.startswith("-") or line.startswith("---"):
            continue
        if any(k in line.lower() for k in ("changeset", "<changeset")):
            violations.append(
                f"{file_path} [MUTATED_OLD_CHANGESET] Phát hiện hành vi sửa/xóa changeset cũ! "
                "Quy tắc cứng nghiêm cấm sửa changeset đã tồn tại; bắt buộc tạo changeset mới."
            )
            break
    return violations


def _check_rollback_presence(file_path: Path, content: str) -> list[str]:
    """Kiểm tra changeset mới có khai báo <rollback> (XML) hoặc --rollback (SQL) không."""
    suffix = file_path.suffix.lower()
    low = content.lower()
    if suffix == ".xml" and "<changeset" in low and "<rollback" not in low:
        return [
            f"{file_path} [MISSING_LIQUIBASE_ROLLBACK] Changeset XML thiếu khối <rollback> hoặc tham chiếu rollbackSqlFile."
        ]
    if suffix == ".sql" and "--liquibase" in low and "--changeset" in low and "--rollback" not in low:
        return [
            f"{file_path} [MISSING_LIQUIBASE_ROLLBACK] Changeset SQL thiếu dòng `--rollback`."
        ]
    return []


def check_liquibase_file(
    file_path: Path,
    base_ref: str | None = None,
    require_rollback: bool = False,
    expected_author: str | None = None,
) -> list[str]:
    """Kiểm tra toàn diện 1 file changeset liquibase."""
    if not file_path.is_file():
        return []

    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []

    eff_author = resolve_expected_author(expected_author, file_path=file_path)
    violations = _check_author_violations(file_path, content, eff_author)
    if require_rollback:
        violations.extend(_check_rollback_presence(file_path, content))
    if base_ref:
        violations.extend(_check_immutability(file_path, base_ref))
    return violations


def _resolve_target_files(args: argparse.Namespace) -> list[Path]:
    """Xác định danh sách file migration cần kiểm tra."""
    if args.changed_against:
        cmd = ["git", "diff", "--name-only", args.changed_against]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            return []
        matched = []
        for line in res.stdout.splitlines():
            p = Path(line.strip())
            if p.is_file() and any(k in str(p).lower() for k in ("liquibase", "changelog", "db/migration")):
                matched.append(p)
        return matched

    if args.paths:
        return [Path(p) for p in args.paths if Path(p).is_file()]

    results = []
    for p in Path.cwd().glob("**/db/**"):
        if p.is_file() and any(k in p.name.lower() for k in ("changelog", "migration")):
            results.append(p)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Liquibase Migration Guard")
    parser.add_argument("paths", nargs="*", help="File migration cần kiểm tra")
    parser.add_argument("--changed-against", help="So sánh với commit/nhánh gốc (vd: origin/develop)")
    parser.add_argument("--require-rollback", action="store_true", help="Bắt buộc mọi changeset có <rollback> / --rollback")
    parser.add_argument("--author", default=None, help="Author bắt buộc (mặc định đọc từ .agentbase/project.json)")
    parser.add_argument("--root", default=None, help="Thư mục gốc dự án chứa .agentbase/project.json")
    args = parser.parse_args()

    proj_root = Path(args.root).expanduser().resolve() if args.root else None
    files = _resolve_target_files(args)
    all_violations: list[str] = []
    for f in files:
        eff_author = resolve_expected_author(args.author, project_root=proj_root, file_path=f)
        all_violations.extend(check_liquibase_file(f, base_ref=args.changed_against, require_rollback=args.require_rollback, expected_author=eff_author))

    if not all_violations:
        print(f"✅ [LIQUIBASE GUARD] Đã quét {len(files)} file migration: 100% hợp chuẩn.")
        sys.exit(0)

    print("❌ [LIQUIBASE GUARD - VI PHẠM QUY CHUẨN MIGRATION]")
    for v in all_violations:
        print(f"  - {v}")
    msg_author = args.author if args.author is not None else resolve_expected_author(None, project_root=proj_root, file_path=(files[0] if files else None))
    if msg_author:
        print(f"\nQuy tắc dự án: Liquibase changeset mới author là '{msg_author}', cấm sửa changeset cũ.")
    sys.exit(1)


if __name__ == "__main__":
    main()
