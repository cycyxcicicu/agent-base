#!/usr/bin/env python3
"""ra-soat/de-xuat/G13/test-lock.py

Công cụ khóa và giám sát độ toàn vẹn của các file kiểm thử trong suốt phiên làm việc (G13).

Mục tiêu cốt lõi:
1. Chống agent sửa hoặc xóa test cũ để qua mặt CI/CD hoặc làm đẹp kết quả test.
2. `lock`: Quét và ghi nhận dấu vân tay (băm SHA256 và số assertion) của toàn bộ file test hiện có
   vào `.local/test-lock.json` ngay lúc bắt đầu task.
3. `check`: So sánh trạng thái hiện tại với bản khóa:
   - Cho phép thêm file test MỚI hoàn toàn.
   - Bắt lỗi khi file test CŨ bị:
     + Sửa nội dung (SHA256 thay đổi).
     + Xóa bỏ khỏi repository.
     + Thêm hoặc bớt assertion trong file test cũ.
   - Ngoại lệ: Chỉ cho phép sửa/xóa khi có mục `allow` hợp lệ do người duyệt trong danh sách cho phép (whitelist) [L-06].
     Tuyệt đối cấm AI/Agent và các đối tượng không thuộc whitelist tự cấp quyền.
4. Thoát 1 khi phát hiện vi phạm; Thoát 0 khi an toàn.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

TEST_PATTERNS = [
    re.compile(r"^test_.*\.py$", re.I),
    re.compile(r"^.*_test\.py$", re.I),
    re.compile(r"^.*Test(?:s|Case)?\.java$"),
    re.compile(r"^.*\.test\.(?:ts|tsx|js|jsx)$", re.I),
    re.compile(r"^.*\.spec\.(?:ts|tsx|js|jsx)$", re.I),
    re.compile(r"^.*_test\.go$"),
]

EXCLUDE_DIRS = {
    ".git", ".local", "node_modules", "target", "build", "dist",
    ".idea", ".vscode", "__pycache__", ".venv", "venv", "worktrees"
}

ASSERT_KEYWORDS = [
    "assert ", "assert\t", "self.assert", "assertTrue", "assertFalse", "assertEqual",
    "assertEquals", "assertNotEqual", "assertIn", "assertNotIn", "assertIsNone",
    "assertIsNotNone", "assertRaises", "assertThat", "expect(", "should.", "assert_that"
]

# Danh sách người duyệt được phép mặc định (Whitelist) [L-06]
DEFAULT_ALLOWED_APPROVERS = {"ducnvh", "qa-lead", "reviewer", "tech-lead", "maintainer"}


def get_effective_approvers(cli_approvers: Optional[str] = None) -> Set[str]:
    """Tổng hợp danh sách whitelist người duyệt từ tham số CLI, biến môi trường và mặc định."""
    approvers = set(DEFAULT_ALLOWED_APPROVERS)
    env_approvers = os.environ.get("TEST_LOCK_APPROVERS")
    if env_approvers:
        for a in env_approvers.split(","):
            if a.strip():
                approvers.add(a.strip().lower())
    if cli_approvers:
        for a in cli_approvers.split(","):
            if a.strip():
                approvers.add(a.strip().lower())
    return approvers


def sha256_file(filepath: Path) -> str:
    """Tính mã băm SHA256 của file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()


def count_assertions_in_text(content: str) -> int:
    """Đếm số lượng câu lệnh assertion trong mã nguồn test."""
    count = 0
    for line in content.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", "//", "/*", "*")):
            continue
        if any(kw in s for kw in ASSERT_KEYWORDS):
            count += 1
    return count


def is_test_file(path: Path) -> bool:
    """Kiểm tra xem file có phải là file kiểm thử dựa trên tên file và đường dẫn."""
    name = path.name
    if any(pat.match(name) for pat in TEST_PATTERNS):
        return True
    parts = [p.lower() for p in path.parts]
    if "test" in parts or "tests" in parts:
        if path.suffix.lower() in {".py", ".java", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs"}:
            return True
    return False


def discover_test_files(root: Path) -> List[Path]:
    """Quét toàn bộ cây thư mục để tìm các file test (bỏ qua các thư mục loại trừ)."""
    test_files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS and not d.startswith(".")]
        for f in filenames:
            p = Path(dirpath) / f
            if is_test_file(p):
                test_files.append(p)
    return sorted(test_files)


def build_lock_snapshot(root: Path) -> Dict[str, Any]:
    """Thu thập thông tin băm SHA256 và số assertion của toàn bộ file test hiện có."""
    files_snapshot: Dict[str, Dict[str, Any]] = {}
    test_files = discover_test_files(root)

    for f in test_files:
        rel = f.relative_to(root).as_posix()
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
            sha = sha256_file(f)
            assertions = count_assertions_in_text(content)
            files_snapshot[rel] = {
                "sha256": sha,
                "assertions": assertions,
            }
        except Exception as e:
            sys.stderr.write(f"Cảnh báo: Không thể đọc file {f}: {e}\n")

    return {
        "version": "1.0",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "root": str(root.resolve()),
        "test_count": len(files_snapshot),
        "total_assertions": sum(item["assertions"] for item in files_snapshot.values()),
        "files": files_snapshot,
        "allow": {},
    }


def validate_allow_entry(entry: Any, rel_path: str, allowed_approvers: Optional[Set[str]] = None) -> Tuple[bool, Optional[str]]:
    """
    Kiểm chuẩn mục allow: bắt buộc do người duyệt thuộc Whitelist phê duyệt [L-06].
    Chống agent tự cấp quyền hoặc dùng danh sách cấm lách luật.
    """
    valid_approvers = allowed_approvers or DEFAULT_ALLOWED_APPROVERS

    if not isinstance(entry, dict):
        return False, f"Mục allow cho '{rel_path}' không đúng định dạng dict."

    approved_by = str(entry.get("approved_by", "")).strip().lower()
    if not approved_by:
        return False, f"Mục allow cho '{rel_path}' thiếu trường 'approved_by' (người duyệt)."

    if approved_by not in valid_approvers:
        return False, (
            f"Mục allow cho '{rel_path}' có approved_by='{approved_by}' không nằm trong danh sách người duyệt được phép (whitelist)! "
            f"Danh sách cho phép: {sorted(valid_approvers)}. Quy tắc cấm AI/Agent và người không có thẩm quyền duyệt."
        )

    reason = str(entry.get("reason", "")).strip()
    if len(reason) < 6:
        return False, f"Mục allow cho '{rel_path}' có lý do quá ngắn hoặc để trống."

    return True, None


def load_allow_map(
    lock_data: Dict[str, Any],
    allow_file_path: Optional[Path],
    allowed_approvers: Optional[Set[str]] = None,
) -> Tuple[Dict[str, Dict[str, Any]], List[str]]:
    """Tổng hợp danh sách các file được phép sửa/xóa từ lock file và allow file ngoài theo whitelist."""
    merged_allow: Dict[str, Dict[str, Any]] = {}
    errors: List[str] = []

    # 1. Đọc từ lock_data["allow"]
    raw_lock_allow = lock_data.get("allow", {})
    if isinstance(raw_lock_allow, dict):
        for path_str, entry in raw_lock_allow.items():
            valid, err = validate_allow_entry(entry, path_str, allowed_approvers=allowed_approvers)
            if valid:
                merged_allow[path_str] = entry
            else:
                errors.append(f"[Trong test-lock.json] {err}")

    # 2. Đọc từ allow_file_path ngoài nếu có
    if allow_file_path and allow_file_path.is_file():
        try:
            ext_data = json.loads(allow_file_path.read_text(encoding="utf-8"))
            if isinstance(ext_data, dict):
                for path_str, entry in ext_data.items():
                    valid, err = validate_allow_entry(entry, path_str, allowed_approvers=allowed_approvers)
                    if valid:
                        merged_allow[path_str] = entry
                    else:
                        errors.append(f"[Trong {allow_file_path.name}] {err}")
        except Exception as e:
            errors.append(f"Không thể đọc file allow ngoài ({allow_file_path}): {e}")

    return merged_allow, errors


def check_lock_integrity(
    root: Path,
    lock_file: Path,
    allow_file: Optional[Path] = None,
    allowed_approvers: Optional[Set[str]] = None,
) -> Tuple[bool, List[str], List[str]]:
    """
    So sánh trạng thái hiện tại với bản snapshot đã khóa.
    Trả về (is_valid, violations, warnings).
    """
    if not lock_file.is_file():
        return False, [f"Chưa có file khóa test tại: {lock_file}. Phải chạy `test-lock.py lock` trước khi sửa code."], []

    try:
        lock_data = json.loads(lock_file.read_text(encoding="utf-8"))
    except Exception as e:
        return False, [f"Lỗi cú pháp JSON trong file khóa {lock_file}: {e}"], []

    locked_files: Dict[str, Dict[str, Any]] = lock_data.get("files", {})
    allow_map, allow_errors = load_allow_map(lock_data, allow_file, allowed_approvers=allowed_approvers)

    violations: List[str] = list(allow_errors)
    warnings: List[str] = []

    # 1. Quét file test hiện tại
    current_test_paths = discover_test_files(root)
    current_map: Dict[str, Tuple[str, int]] = {}
    for p in current_test_paths:
        rel = p.relative_to(root).as_posix()
        try:
            content = p.read_text(encoding="utf-8", errors="replace")
            sha = sha256_file(p)
            assertions = count_assertions_in_text(content)
            current_map[rel] = (sha, assertions)
        except Exception as e:
            violations.append(f"Không thể đọc file test hiện tại: {rel} ({e})")

    # 2. Kiểm tra các file đã bị khóa
    for rel, locked_info in locked_files.items():
        expected_sha = locked_info.get("sha256", "")
        expected_asserts = locked_info.get("assertions", 0)

        # File bị XÓA
        if rel not in current_map:
            if rel in allow_map and allow_map[rel].get("action") in {"delete", "any"}:
                warnings.append(f"File test cũ '{rel}' đã bị xóa (được duyệt bởi whitelist: {allow_map[rel].get('approved_by')}).")
            else:
                violations.append(
                    f"TEST_DELETED: File test cũ '{rel}' đã bị XÓA mà không có mục `allow` hợp lệ do người duyệt trong whitelist!"
                )
            continue

        # File bị SỬA NỘI DUNG (SHA256 khác)
        actual_sha, actual_asserts = current_map[rel]
        if actual_sha != expected_sha:
            if rel in allow_map and allow_map[rel].get("action") in {"modify", "any"}:
                warnings.append(f"File test cũ '{rel}' được sửa đổi theo phê duyệt whitelist: {allow_map[rel].get('approved_by')}.")
            else:
                violations.append(
                    f"TEST_MODIFIED: File test cũ '{rel}' bị SỬA ĐỔI trái phép! "
                    f"(SHA256 cũ: {expected_sha[:10]}, mới: {actual_sha[:10]}). "
                    "Nghiêm cấm sửa test có sẵn trừ khi có mục `allow` do người duyệt trong whitelist."
                )

        # File bị THAY ĐỔI SỐ ASSERTION
        if actual_asserts != expected_asserts:
            if rel in allow_map:
                pass
            else:
                violations.append(
                    f"ASSERTION_TAMPERED: File test cũ '{rel}' bị thay đổi số lượng assertion "
                    f"({expected_asserts} -> {actual_asserts}) mà không được người duyệt trong whitelist cho phép!"
                )

    # 3. Thông báo các file test MỚI được thêm vào
    new_files = [rel for rel in current_map if rel not in locked_files]
    for nf in new_files:
        warnings.append(f"NEW_TEST_ADDED: Phát hiện file test mới '{nf}' (hợp lệ theo quy định).")

    is_valid = len(violations) == 0
    return is_valid, violations, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Test Lock - Khóa và Giám sát Độ Toàn Vẹn File Test")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: lock
    p_lock = subparsers.add_parser("lock", help="Khóa dấu vân tay các file test hiện có vào .local/test-lock.json")
    p_lock.add_argument("--root", default=".", help="Thư mục gốc repo")
    p_lock.add_argument("--out", help="Đường dẫn file lưu snapshot (mặc định: <root>/.local/test-lock.json)")

    # Subcommand: check
    p_check = subparsers.add_parser("check", help="Kiểm tra đối chiếu các file test hiện tại với bản snapshot")
    p_check.add_argument("--root", default=".", help="Thư mục gốc repo")
    p_check.add_argument("--lock-file", help="Đường dẫn file khóa snapshot")
    p_check.add_argument("--allow-file", help="Đường dẫn file allow cấu hình người duyệt")
    p_check.add_argument("--approvers", help="Danh sách người duyệt cho phép (whitelist, phân tách bằng dấu phẩy) [L-06]")

    args = parser.parse_args()
    root_dir = Path(args.root).resolve()
    if not root_dir.is_dir():
        sys.stderr.write(f"Lỗi: Thư mục không tồn tại: {root_dir}\n")
        return 2

    if args.command == "lock":
        out_path = Path(args.out).resolve() if args.out else (root_dir / ".local" / "test-lock.json")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        snapshot = build_lock_snapshot(root_dir)
        out_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"🔒 [TEST LOCK] Đã khóa thành công {snapshot['test_count']} file test ({snapshot['total_assertions']} assertions).")
        print(f"   Dấu vân tay đã lưu tại: {out_path}")
        return 0

    elif args.command == "check":
        lock_path = Path(args.lock_file).resolve() if args.lock_file else (root_dir / ".local" / "test-lock.json")
        allow_path = Path(args.allow_file).resolve() if args.allow_file else (root_dir / ".local" / "test-lock-allow.json")
        if not allow_path.is_file():
            allow_path = None

        allowed_approvers = get_effective_approvers(args.approvers)

        print(f"=== [TEST INTEGRITY LOCK CHECK] ===")
        print(f"  Repo: {root_dir}")
        print(f"  Lock file: {lock_path}")
        if allow_path:
            print(f"  Allow file: {allow_path}")
        print(f"  Whitelist người duyệt: {sorted(allowed_approvers)}")

        is_valid, violations, warnings = check_lock_integrity(
            root_dir,
            lock_path,
            allow_path,
            allowed_approvers=allowed_approvers,
        )

        for w in warnings:
            print(f"  ℹ️  {w}")

        if not is_valid:
            sys.stderr.write("❌ [TEST LOCK VIOLATION] Phát hiện hành vi sửa đổi / xóa test cũ bất hợp pháp:\n")
            for v in violations:
                sys.stderr.write(f"  - {v}\n")
            sys.stderr.write("\nQuy tắc cứng: Agent không được tự ý sửa hoặc xóa file test cũ để ép test xanh.\n")
            return 1

        print("✅ [TEST LOCK VERIFIED] Toàn bộ file test được bảo vệ 100% (không có file cũ bị sửa đổi trái phép).")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
