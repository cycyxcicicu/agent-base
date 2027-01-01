#!/usr/bin/env python3
"""Hook PreToolUse(Read): tài liệu Word/Excel/PowerPoint/PDF phải chuyển sang Markdown rồi mới đọc."""
import json
import sys
from pathlib import Path

BLOCKED = {".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".pdf"}
CONVERTER = Path(__file__).resolve().parent / "convert-docs.py"


def main() -> None:
    try:
        tool_input = json.load(sys.stdin)["tool_input"]
        path = str(tool_input["file_path"])
    except (ValueError, KeyError, TypeError):
        return
    ext = Path(path).suffix.lower()
    # Đọc đúng vài trang PDF là để đối chiếu với bản .md đã chuyển
    if ext not in BLOCKED or (ext == ".pdf" and tool_input.get("pages")):
        return
    reason = (
        "Tài liệu tham khảo phải chuyển sang Markdown trước khi đọc và phân tích. Chạy:\n"
        f'python3 {CONVERTER} --file "{path}" --out-dir <dự án>/docs/converted\n'
        "Sau đó đọc bản .md và file .report.md. Khi phân tích BẮT BUỘC:\n"
        "1. Mỗi kết luận ghi nguồn file.md:dòng hoặc tên ảnh.\n"
        "2. Mở xem ảnh được link, cuối bài kê ảnh đã mở và chưa mở.\n"
        "3. Đối chiếu số liệu, công thức, điều kiện, bảng phức tạp với bản gốc.\n"
        "4. Chỗ không chắc thì ghi 'không chắc' và hỏi, không đoán."
    )
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}, ensure_ascii=False))


if __name__ == "__main__":
    main()
