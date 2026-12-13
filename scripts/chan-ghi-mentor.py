#!/usr/bin/env python3
"""scripts/chan-ghi-mentor.py

Hook PreToolUse khóa phạm vi ghi cho vai gia sư `mentor`:
chỉ cho phép ghi/sửa trong thư mục sổ tay học tập (`MENTOR_NOTES_DIR` hoặc `~/Documents/hoc-tap`),
chặn mọi thao tác sửa file mã nguồn/tài liệu của dự án (fail-closed).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

_WRITE_TOOLS = frozenset({
    "edit_file",
    "write_file",
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
})
_DENY_REASON = "Vai 'mentor' chỉ được đọc mã nguồn dự án và chỉ được ghi sổ tay trong ~/Documents/hoc-tap/."


def _emit(decision: str, reason: str = "") -> int:
    """In JSON quyết định chuẩn Antigravity và thoát 0."""
    out = {"decision": decision}
    if reason:
        out["reason"] = reason
    print(json.dumps(out, ensure_ascii=False))
    return 0


def _allowed_notes_dir() -> Path:
    """Trả đường dẫn tuyệt đối của thư mục sổ tay học tập được phép ghi."""
    raw = os.environ.get("MENTOR_NOTES_DIR", "").strip() or "~/Documents/hoc-tap"
    return Path(raw).expanduser().resolve()


def _resolve_target(raw_path: str, cwd_str: str) -> Path | None:
    """Chuẩn hóa đường dẫn đích thành Path đã resolve; lỗi hoặc rỗng -> None."""
    cleaned = raw_path.strip()
    if not cleaned:
        return None
    p = Path(cleaned).expanduser()
    if not p.is_absolute():
        base = Path(cwd_str).expanduser() if cwd_str.strip() else Path.cwd()
        p = base / p
    try:
        return p.resolve()
    except OSError:
        return None


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return _emit("allow")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return _emit("deny", "Dữ liệu stdin hook của mentor không phải JSON hợp lệ.")
    if not isinstance(payload, dict):
        return _emit("deny", "Dữ liệu stdin hook của mentor không phải JSON object.")

    tc = payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    tool_name = str(tc.get("name") or "")
    if tool_name not in _WRITE_TOOLS:
        return _emit("allow")

    args = tc.get("args") if isinstance(tc.get("args"), dict) else {}
    raw_target = str(args.get("Path") or args.get("TargetFile") or args.get("file_path") or "")
    target = _resolve_target(raw_target, str(payload.get("cwd") or ""))
    allowed_dir = _allowed_notes_dir()
    if target is None or (target != allowed_dir and allowed_dir not in target.parents):
        return _emit("deny", _DENY_REASON)
    return _emit("allow")


if __name__ == "__main__":
    sys.exit(main())
