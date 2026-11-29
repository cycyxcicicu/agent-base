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


def check_read_operation(
    file_path: str,
    offset: Optional[int] = None,
    limit: Optional[int] = None,
    tool_name: str = "Read",
) -> Dict[str, Any]:
    """Kiểm tra thao tác đọc file và sinh cảnh báo nếu đọc toàn bộ file tri thức lớn."""
    if tool_name != "Read":
        return {"should_warn": False, "reason": "Không phải công cụ Read"}

    if not file_path:
        return {"should_warn": False, "reason": "Không có đường dẫn file"}

    normalized_path = file_path.replace("\\", "/")

    # Chỉ áp dụng cho file Markdown nằm trong thư mục tri thức
    if not normalized_path.lower().endswith(".md"):
        return {"should_warn": False, "reason": "Không phải file Markdown"}

    if "agents/knowledge/" not in normalized_path and "/knowledge/" not in normalized_path:
        return {"should_warn": False, "reason": "Không thuộc thư mục tri thức"}

    target = Path(file_path)
    if not target.is_file():
        # Thử tìm tương đối từ CWD
        target = Path.cwd() / file_path
    if not target.is_file():
        return {"should_warn": False, "reason": "File không tồn tại trên đĩa"}

    # Đếm số dòng
    try:
        content = target.read_text(encoding="utf-8", errors="replace")
        total_lines = len(content.splitlines())
    except Exception as e:
        return {"should_warn": False, "reason": f"Lỗi đọc file: {str(e)}"}

    if total_lines <= LINE_THRESHOLD:
        return {"should_warn": False, "total_lines": total_lines, "reason": f"File ngắn ({total_lines} <= {LINE_THRESHOLD} dòng)"}

    # Kiểm tra xem có offset hoặc limit không
    has_offset = offset is not None and int(offset) > 0
    has_limit = limit is not None and int(limit) > 0

    if has_offset or has_limit:
        return {
            "should_warn": False,
            "total_lines": total_lines,
            "reason": f"Thao tác đọc có giới hạn (offset={offset}, limit={limit})",
        }

    # KÍCH HOẠT CẢNH BÁO
    # Trích xuất đường dẫn tương đối gọn gàng
    clean_ref = normalized_path
    if "agents/knowledge/" in clean_ref:
        clean_ref = clean_ref[clean_ref.find("agents/knowledge/") :]

    warning_msg = (
        f"⚠️ CẢNH BÁO NGÂN SÁCH CONTEXT: Bạn đang đọc TOÀN BỘ file tri thức lớn '{target.name}' "
        f"({total_lines} dòng > ngưỡng {LINE_THRESHOLD} dòng) mà không sử dụng offset/limit. "
        f"Việc nạp toàn bộ file lớn có thể làm phình to context window và lãng phí token.\n"
        f"💡 KHUYẾN NGHỊ THAY THẾ:\n"
        f"  1. Đọc đúng 1 mục cần thiết: `python3 scripts/knowledge.py section -f {clean_ref} -s \"<tiêu đề>\"`\n"
        f"  2. Đọc trích đoạn theo dải dòng: `python3 scripts/lay-doan.py {clean_ref}:1-80`\n"
        f"  3. Chỉ đọc khi thực sự cần thiết toàn bộ ngữ cảnh."
    )

    return {
        "should_warn": True,
        "total_lines": total_lines,
        "clean_ref": clean_ref,
        "warning_message": warning_msg,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hook PreToolUse cảnh báo đọc cả file Markdown tri thức lớn (> 300 dòng)."
    )
    # Cờ hỗ trợ test CLI
    parser.add_argument("--file", type=str, default=None, help="Đường dẫn file (test CLI).")
    parser.add_argument("--offset", type=int, default=None, help="Offset dòng bắt đầu (test CLI).")
    parser.add_argument("--limit", type=int, default=None, help="Số dòng giới hạn (test CLI).")
    parser.add_argument("--tool", type=str, default=None, help="Tên tool (test CLI).")

    args = parser.parse_args()

    hook_input: Dict[str, Any] = {}
    if not sys.stdin.isatty():
        try:
            raw_in = sys.stdin.read()
            if raw_in.strip():
                hook_input = json.loads(raw_in)
        except Exception:
            pass

    tool_name = args.tool or hook_input.get("tool_name", "")
    tool_input = hook_input.get("tool_input", {})
    file_path = args.file or tool_input.get("file_path", "")
    offset = args.offset if args.offset is not None else tool_input.get("offset")
    limit = args.limit if args.limit is not None else tool_input.get("limit")

    # Mặc định cho qua an toàn nếu không phải Read
    if tool_name and tool_name != "Read":
        return 0

    res = check_read_operation(
        file_path=file_path,
        offset=offset,
        limit=limit,
        tool_name=tool_name or "Read",
    )

    if res["should_warn"]:
        # In cảnh báo ra stderr để hiển thị cho người vận hành/observability
        sys.stderr.write(res["warning_message"] + "\n")

        # Trả JSON allow kèm additionalContext
        output_payload = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "allow",
                "permissionDecisionReason": "Cho phép đọc kèm cảnh báo ngân sách context.",
                "additionalContext": res["warning_message"],
            }
        }
        print(json.dumps(output_payload, indent=2, ensure_ascii=False))
        return 0
    else:
        # Không cần cảnh báo
        output_payload = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "allow",
            }
        }
        print(json.dumps(output_payload, indent=2, ensure_ascii=False))
        return 0


if __name__ == "__main__":
    sys.exit(main())
