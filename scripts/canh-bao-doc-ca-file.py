#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/canh-bao-doc-ca-file.py

Hook PreToolUse trên công cụ 'Read' cảnh báo khi Agent đọc toàn bộ file Markdown tri thức lớn (> 300 dòng).
Tuân thủ đặc tả G20:
- Bắt sự kiện PreToolUse cho công cụ Read.
- Kiểm tra nếu đọc file .md dưới agents/knowledge/ có độ dài > 300 dòng mà không chỉ định offset hay limit.
- KHÔNG chặn cứng (không deny), luôn cho phép đọc (allow) nhưng chèn additionalContext cảnh báo kèm con trỏ
  hướng dẫn sử dụng `knowledge.py section` hoặc `lay-doan.py`.
- Giúp bảo vệ ngân sách context (Context Budget Protocol) không bị ô nhiễm bởi các file tri thức hàng nghìn dòng.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Any, Dict, Optional

try:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

LINE_THRESHOLD = 300


def _build_read_budget_warning(target_name: str, total_lines: int, normalized_path: str) -> tuple[str, str]:
    """Tạo (clean_ref, warning_msg) cho cảnh báo đọc toàn bộ file tri thức lớn."""
    clean_ref = normalized_path
    if "agents/knowledge/" in clean_ref:
        clean_ref = clean_ref[clean_ref.find("agents/knowledge/") :]
    warning_msg = (
        f"⚠️ CẢNH BÁO NGÂN SÁCH CONTEXT: Bạn đang đọc TOÀN BỘ file tri thức lớn '{target_name}' "
        f"({total_lines} dòng > ngưỡng {LINE_THRESHOLD} dòng) mà không sử dụng offset/limit. "
        f"Việc nạp toàn bộ file lớn có thể làm phình to context window và lãng phí token.\n"
        f"💡 KHUYẾN NGHỊ THAY THẾ:\n"
        f"  1. Đọc đúng 1 mục cần thiết: `python3 scripts/knowledge.py section -f {clean_ref} -s \"<tiêu đề>\"`\n"
        f"  2. Đọc trích đoạn theo dải dòng: `python3 scripts/lay-doan.py {clean_ref}:1-80`\n"
        f"  3. Chỉ đọc khi thực sự cần thiết toàn bộ ngữ cảnh."
    )
    return clean_ref, warning_msg


def check_read_operation(
    file_path: str,
    offset: Optional[int] = None,
    limit: Optional[int] = None,
    tool_name: str = "Read",
) -> Dict[str, Any]:
    """Kiểm tra thao tác đọc file và sinh cảnh báo nếu đọc toàn bộ file tri thức lớn."""
    if tool_name != "Read" or not file_path:
        return {"should_warn": False, "reason": "Không phải Read hoặc thiếu đường dẫn"}
    normalized_path = file_path.replace("\\", "/")
    if not normalized_path.lower().endswith(".md"):
        return {"should_warn": False, "reason": "Không phải file Markdown"}
    if "agents/knowledge/" not in normalized_path and "/knowledge/" not in normalized_path:
        return {"should_warn": False, "reason": "Không thuộc thư mục tri thức"}

    target = Path(file_path)
    if not target.is_file():
        target = Path.cwd() / file_path
    if not target.is_file():
        return {"should_warn": False, "reason": "File không tồn tại trên đĩa"}

    try:
        total_lines = len(target.read_text(encoding="utf-8", errors="replace").splitlines())
    except Exception as e:
        return {"should_warn": False, "reason": f"Lỗi đọc file: {str(e)}"}

    if total_lines <= LINE_THRESHOLD:
        return {"should_warn": False, "total_lines": total_lines, "reason": f"File ngắn ({total_lines} <= {LINE_THRESHOLD} dòng)"}
    if (offset is not None and int(offset) > 0) or (limit is not None and int(limit) > 0):
        return {"should_warn": False, "total_lines": total_lines, "reason": f"Thao tác đọc có giới hạn (offset={offset}, limit={limit})"}

    clean_ref, warning_msg = _build_read_budget_warning(target.name, total_lines, normalized_path)
    return {"should_warn": True, "total_lines": total_lines, "clean_ref": clean_ref, "warning_message": warning_msg}


def _read_hook_stdin() -> Dict[str, Any]:
    """Đọc JSON stdin cho hook nếu không phải tty."""
    if sys.stdin.isatty():
        return {}
    try:
        raw_in = sys.stdin.read()
        data = json.loads(raw_in) if raw_in.strip() else {}
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _extract_hook_read(
    hook_input: Dict[str, Any],
    engine: str,
) -> tuple[str, str, str, Optional[int], Optional[int]]:
    """Chuẩn hóa payload đọc file từ Claude hoặc Antigravity."""
    if engine == "antigravity" or "toolCall" in hook_input:
        tc = hook_input.get("toolCall") if isinstance(hook_input.get("toolCall"), dict) else {}
        raw_name = str(tc.get("name") or "")
        tool_name = "Read" if raw_name in ("read_file", "view_file", "Read") else raw_name
        args = tc.get("args") if isinstance(tc.get("args"), dict) else {}
        fpath = str(args.get("Path") or args.get("TargetFile") or args.get("file_path") or "")
        return "antigravity", tool_name, fpath, args.get("StartLine"), args.get("EndLine")

    ti = hook_input.get("tool_input") if isinstance(hook_input.get("tool_input"), dict) else {}
    return "claude", str(hook_input.get("tool_name") or ""), str(ti.get("file_path") or ""), ti.get("offset"), ti.get("limit")


def _emit_hook_output(detected_engine: str, res: Dict[str, Any]) -> int:
    """In JSON đầu ra đúng chuẩn Antigravity hoặc Claude Code."""
    if res["should_warn"]:
        sys.stderr.write(res["warning_message"] + "\n")
    if detected_engine == "antigravity":
        out: Dict[str, Any] = {"decision": "allow"}
        if res["should_warn"]:
            out["reason"] = res["warning_message"]
        print(json.dumps(out, ensure_ascii=False))
        return 0
    hook_out: Dict[str, Any] = {"hookEventName": "PreToolUse", "permissionDecision": "allow"}
    if res["should_warn"]:
        hook_out["permissionDecisionReason"] = "Cho phép đọc kèm cảnh báo ngân sách context."
        hook_out["additionalContext"] = res["warning_message"]
    print(json.dumps({"hookSpecificOutput": hook_out}, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hook PreToolUse cảnh báo đọc cả file Markdown tri thức lớn (> 300 dòng)."
    )
    parser.add_argument("--file", type=str, default=None, help="Đường dẫn file (test CLI).")
    parser.add_argument("--offset", type=int, default=None, help="Offset dòng bắt đầu (test CLI).")
    parser.add_argument("--limit", type=int, default=None, help="Số dòng giới hạn (test CLI).")
    parser.add_argument("--tool", type=str, default=None, help="Tên tool (test CLI).")
    parser.add_argument("--engine", choices=["auto", "claude", "antigravity"], default="auto")
    args = parser.parse_args()

    hook_input = _read_hook_stdin()
    detected_engine, in_tool, in_file, in_offset, in_limit = _extract_hook_read(hook_input, args.engine)
    tool_name = args.tool or in_tool
    if tool_name and tool_name != "Read":
        if detected_engine == "antigravity":
            print(json.dumps({"decision": "allow"}))
        return 0

    res = check_read_operation(
        file_path=args.file or in_file,
        offset=args.offset if args.offset is not None else in_offset,
        limit=args.limit if args.limit is not None else in_limit,
        tool_name=tool_name or "Read",
    )
    return _emit_hook_output(detected_engine, res)


if __name__ == "__main__":
    sys.exit(main())
