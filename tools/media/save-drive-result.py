#!/usr/bin/env python3
"""Lưu kết quả công cụ Google Drive (file JSON quá lớn được lưu tạm) thành file thật.

Hai loại kết quả:
- doc (`read_file_content`): JSON {fileContent, title, viewUrl} -> ghi `<đích>.md` (văn bản).
- tai (`download_file_content`): JSON chứa chuỗi base64 -> giải mã ghi `<đích>` đúng định dạng.

Cách dùng:
  python3 scripts/save-drive-result.py doc <file-json-ket-qua> <duong-dan-dich.md>
  python3 scripts/save-drive-result.py tai <file-json-ket-qua> <duong-dan-dich.xlsx>
"""

import argparse
import base64
import binascii
import json
import re
import sys
from pathlib import Path


def find_base64(value):
    """Tìm chuỗi dài nhất trong cấu trúc JSON (tên trường có thể khác nhau tùy công cụ)."""
    best = ""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            if len(item) > len(best):
                best = item
        elif isinstance(item, dict):
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return best


def decode_base64_payload(raw):
    """Giải mã chuỗi base64 nghiêm ngặt; báo ValueError nếu rỗng hoặc sai định dạng."""
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Không tìm thấy chuỗi base64 trong JSON")
    cleaned = re.sub(r"\s+", "", raw)
    padded = cleaned + "=" * (-len(cleaned) % 4)
    try:
        return base64.b64decode(padded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"Chuỗi base64 không hợp lệ: {exc}") from exc


def format_doc_markdown(data):
    """Kiểm tra và định dạng JSON `read_file_content` thành nội dung Markdown."""
    if not isinstance(data, dict):
        raise ValueError("JSON chế độ 'doc' phải là một đối tượng (object)")
    if "fileContent" not in data or not isinstance(data["fileContent"], str):
        raise ValueError("JSON chế độ 'doc' thiếu trường chuỗi 'fileContent'")
    title = data.get("title") or ""
    link = data.get("viewUrl") or ""
    if not isinstance(title, str) or not isinstance(link, str):
        raise ValueError("Trường 'title' và 'viewUrl' phải là chuỗi nếu có")
    return f"# {title}\n\n> Nguồn: {link}\n\n{data['fileContent']}\n"


def save_drive_result(mode, src, dest):
    """Đọc JSON từ `src`, kiểm tra định dạng theo `mode` và ghi ra `dest`."""
    if not src.exists():
        raise FileNotFoundError(f"Không tìm thấy file nguồn: {src}")
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"File nguồn không phải JSON hợp lệ ({src}): {exc}") from exc

    dest.parent.mkdir(parents=True, exist_ok=True)
    if mode == "doc":
        text = format_doc_markdown(data)
        dest.write_text(text, encoding="utf-8")
        return f"đã ghi {dest} ({len(text)} ký tự)"

    if mode == "tai":
        raw = find_base64(data)
        payload = decode_base64_payload(raw)
        dest.write_bytes(payload)
        return f"đã ghi {dest} ({len(payload)} byte)"

    raise ValueError(f"Chế độ không hợp lệ: {mode}")


def parse_args(argv=None):
    """Phân tích tham số dòng lệnh."""
    parser = argparse.ArgumentParser(
        description="Lưu kết quả JSON từ công cụ Google Drive thành file thật."
    )
    parser.add_argument("mode", choices=("doc", "tai"), help="Loại kết quả: doc hoặc tai")
    parser.add_argument("src", help="Đường dẫn file JSON kết quả")
    parser.add_argument("dest", help="Đường dẫn file đích")
    return parser.parse_args(argv)


def main(argv=None):
    """Điểm vào CLI."""
    args = parse_args(argv)
    try:
        summary = save_drive_result(args.mode, Path(args.src), Path(args.dest))
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 1
    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
