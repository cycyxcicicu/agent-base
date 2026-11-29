#!/usr/bin/env python3
"""Quản lý thư mục kỹ năng toàn cục (~/.agents/skills) an toàn, có sao lưu và khôi phục."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List

DEFAULT_COLD_HUB = Path("/Users/ducnvh/Documents/skill")
ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_GLOBAL_DIR = Path.home() / ".agents" / "skills"
DEFAULT_STATE_FILE = ROOT_DIR / ".local" / "global-skill-state.json"


def _list_skill_dirs(skills_root: Path) -> List[Path]:
    """Liệt kê thư mục skill hợp lệ (chứa SKILL.md) sắp xếp theo tên."""
    if not skills_root.exists():
        return []
    items: List[Path] = []
    for entry in sorted(skills_root.iterdir(), key=lambda p: p.name):
        if entry.name.startswith(".") or not entry.is_dir():
            continue
        if (entry / "SKILL.md").is_file():
            items.append(entry)
    return items


def inspect_global_status(global_dir: Path) -> Dict[str, Any]:
    """Đọc trạng thái hiện tại của thư mục skill toàn cục."""
    if not global_dir.exists() and not global_dir.is_symlink():
        return {
            "path": str(global_dir),
            "exists": False,
            "kind": "missing",
            "target": None,
            "skill_count": 0,
            "skills": [],
        }
    is_link = global_dir.is_symlink()
    target = str(global_dir.resolve()) if is_link else str(global_dir)
    skills = [p.name for p in _list_skill_dirs(global_dir)]
    return {
        "path": str(global_dir),
        "exists": True,
        "kind": "symlink" if is_link else "directory",
        "target": target,
        "skill_count": len(skills),
        "skills": skills,
    }


def _load_state(state_file: Path) -> Dict[str, Any]:
    """Đọc file JSON trạng thái sao lưu nếu tồn tại."""
    if not state_file.is_file():
        return {}
    try:
        return json.loads(state_file.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_state(state_file: Path, payload: Dict[str, Any]) -> None:
    """Ghi trạng thái sao lưu vào state JSON."""
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _prepare_backup_state(global_dir: Path, state_file: Path) -> Dict[str, Any]:
    """Tạo bản ghi trạng thái gốc trước khi thu gọn, giữ nguyên gốc nếu đã thu gọn."""
    existing = _load_state(state_file)
    if existing.get("compacted") and existing.get("original_kind"):
        return existing
    status = inspect_global_status(global_dir)
    if not status["exists"]:
        return {
            "compacted": False,
            "original_kind": "missing",
            "original_target": str(DEFAULT_COLD_HUB) if DEFAULT_COLD_HUB.exists() else "",
            "backup_dir": "",
        }
    if status["kind"] == "symlink":
        raw_link = os.readlink(global_dir)
        return {
            "compacted": False,
            "original_kind": "symlink",
            "original_target": raw_link,
            "backup_dir": "",
        }
    backup_dir = state_file.parent / "global-skills-backup"
    return {
        "compacted": False,
        "original_kind": "directory",
        "original_target": str(global_dir),
        "backup_dir": str(backup_dir),
    }


def _create_compact_symlinks(global_dir: Path, hot_skills: List[Path]) -> None:
    """Tạo thư mục gọn chỉ chứa symlink trỏ tới danh sách skill Hot Core."""
    global_dir.mkdir(parents=True, exist_ok=True)
    for item in list(global_dir.iterdir()):
        if item.is_symlink() or item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)
    for src in hot_skills:
        (global_dir / src.name).symlink_to(src.resolve())


def run_compact(
    global_dir: Path,
    hub_dir: Path,
    state_file: Path,
    apply: bool,
) -> Dict[str, Any]:
    """Thu gọn thư mục global-dir chỉ giữ symlink tới bộ Hot Core trong hub-dir."""
    hot_root = hub_dir / ".agents" / "skills"
    hot_skills = _list_skill_dirs(hot_root)
    if not hot_skills:
        raise FileNotFoundError(f"Không tìm thấy skill Hot Core nào trong {hot_root}")
    state = _prepare_backup_state(global_dir, state_file)
    plan = {
        "action": "compact",
        "applied": apply,
        "global_dir": str(global_dir),
        "hub_skills_dir": str(hot_root),
        "hot_core_count": len(hot_skills),
        "hot_core_skills": [s.name for s in hot_skills],
        "backup_state": state,
    }
    if not apply:
        return plan
    _apply_compact_fs(global_dir, hot_skills, state, state_file)
    plan["status_after"] = inspect_global_status(global_dir)
    return plan


def _apply_compact_fs(
    global_dir: Path,
    hot_skills: List[Path],
    state: Dict[str, Any],
    state_file: Path,
) -> None:
    """Thực thi thay thế thư mục global-dir và lưu trạng thái sao lưu."""
    global_dir.parent.mkdir(parents=True, exist_ok=True)
    if global_dir.is_symlink():
        global_dir.unlink()
    elif global_dir.is_dir() and not state.get("compacted"):
        backup_dir = Path(state["backup_dir"])
        if backup_dir.exists():
            shutil.rmtree(backup_dir)
        shutil.move(str(global_dir), str(backup_dir))
    _create_compact_symlinks(global_dir, hot_skills)
    state["compacted"] = True
    state["hot_core_count"] = len(hot_skills)
    _save_state(state_file, state)


def run_restore(global_dir: Path, state_file: Path) -> Dict[str, Any]:
    """Khôi phục symlink hoặc thư mục gốc từ file trạng thái đã sao lưu."""
    state = _load_state(state_file)
    orig_kind = state.get("original_kind") or "symlink"
    orig_target = state.get("original_target") or str(DEFAULT_COLD_HUB)
    backup_dir = Path(state["backup_dir"]) if state.get("backup_dir") else None
    _clear_target_path(global_dir)
    if orig_kind == "directory" and backup_dir and backup_dir.exists():
        shutil.move(str(backup_dir), str(global_dir))
        restored_to = str(global_dir)
    elif orig_kind == "missing" and not state.get("original_target"):
        restored_to = "removed"
    else:
        target_path = Path(orig_target)
        if not target_path.exists():
            raise FileNotFoundError(f"Đường dẫn gốc để khôi phục không tồn tại: {target_path}")
        global_dir.parent.mkdir(parents=True, exist_ok=True)
        global_dir.symlink_to(target_path)
        restored_to = str(target_path)
    if state_file.exists():
        state["compacted"] = False
        _save_state(state_file, state)
    return {
        "action": "restore",
        "global_dir": str(global_dir),
        "restored_kind": orig_kind,
        "restored_target": restored_to,
        "status_after": inspect_global_status(global_dir),
    }


def _clear_target_path(target: Path) -> None:
    """Xóa symlink hoặc thư mục hiện tại tại đích trước khi khôi phục."""
    if target.is_symlink() or target.is_file():
        target.unlink()
    elif target.is_dir():
        shutil.rmtree(target)


def _print_result(payload: Dict[str, Any], as_json: bool) -> None:
    """In kết quả dạng JSON hoặc văn bản tóm tắt tiếng Việt."""
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    action = payload.get("action", "status")
    if action == "status":
        print(
            f"[STATUS] {payload['path']} | kind={payload['kind']} | "
            f"target={payload['target']} | skills={payload['skill_count']}"
        )
        return
    if action == "compact":
        mode = "APPLY" if payload["applied"] else "DRY-RUN"
        print(
            f"[COMPACT:{mode}] {payload['global_dir']} -> "
            f"{payload['hot_core_count']} Hot Core skills from {payload['hub_skills_dir']}"
        )
        return
    print(
        f"[RESTORE] {payload['global_dir']} -> {payload['restored_target']} "
        f"(kind={payload['restored_kind']}, skills={payload['status_after']['skill_count']})"
    )


def _build_parser() -> argparse.ArgumentParser:
    """Khởi tạo parser tham số dòng lệnh."""
    parser = argparse.ArgumentParser(
        description="Quản lý gọn nhẹ thư mục ~/.agents/skills (Hot Core vs Cold Library)."
    )
    parser.add_argument("--global-dir", default=str(DEFAULT_GLOBAL_DIR), help="Thư mục skill toàn cục")
    parser.add_argument("--hub-dir", default=str(ROOT_DIR), help="Thư mục gốc agent-base chứa .agents/skills")
    parser.add_argument("--state-file", default=str(DEFAULT_STATE_FILE), help="File JSON lưu trạng thái sao lưu")
    parser.add_argument("--status", action="store_true", help="Hiển thị trạng thái hiện tại")
    parser.add_argument("--compact", action="store_true", help="Thu gọn chỉ giữ symlink Hot Core")
    parser.add_argument("--dry-run", action="store_true", help="Xem trước khi --compact, không ghi đĩa")
    parser.add_argument("--apply", action="store_true", help="Thực thi ghi đĩa khi --compact")
    parser.add_argument("--restore", action="store_true", help="Khôi phục symlink/thư mục gốc")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")
    return parser


def main(argv: List[str] | None = None) -> int:
    """Điểm vào chính CLI quản lý skill toàn cục."""
    args = _build_parser().parse_args(argv)
    global_dir = Path(args.global_dir)
    hub_dir = Path(args.hub_dir)
    state_file = Path(args.state_file)
    try:
        if args.compact:
            if args.apply and args.dry_run:
                raise ValueError("Không truyền đồng thời --dry-run và --apply.")
            res = run_compact(global_dir, hub_dir, state_file, apply=bool(args.apply))
        elif args.restore:
            res = run_restore(global_dir, state_file)
        else:
            res = {"action": "status", **inspect_global_status(global_dir)}
        _print_result(res, args.json)
        return 0
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
