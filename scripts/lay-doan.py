#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/lay-doan.py

Công cụ đọc đúng dải dòng (line-range) của một tệp tin trên đĩa theo con trỏ chuẩn 'đường-dẫn:dòng-đầu-dòng-cuối'.
Tuân thủ đặc tả G20:
- Đọc trực tiếp từ tệp tin trên đĩa (không phụ thuộc chỉ mục XERJ hay Elasticsearch).
- Tiết kiệm context window tối đa, ngăn ngừa việc agent đọc toàn bộ tệp tri thức lớn.
- Không dùng đường dẫn tuyệt đối trong mã nguồn.

Sử dụng:
  python3 lay-doan.py agents/knowledge/quy-trinh/quy-trinh-13-buoc-tdd.md:45-80
  python3 lay-doan.py agents/knowledge/quy-trinh/quy-trinh-13-buoc-tdd.md#L45-L80 --number
  python3 lay-doan.py path/to/file.py:20 --json
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Optional

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# Đưa thư mục chứa script vào sys.path để import knowledge_pointer
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from knowledge_pointer import parse_pointer


def resolve_base_dir(cli_root: Optional[str] = None) -> Path:
    """Xác định thư mục gốc để phân giải các đường dẫn tương đối."""
    if cli_root:
        p = Path(cli_root).expanduser().resolve()
        if p.is_dir():
            return p

    env_root = os.environ.get("AGENT_BASE_DIR") or os.environ.get("AGENT_BASE_ROOT")
    if env_root:
        p = Path(env_root).expanduser().resolve()
        if p.is_dir():
            return p

    # Thử tìm gốc agent-base
    candidate = Path.home() / "Documents" / "agent-base"
    if candidate.is_dir():
        return candidate.resolve()

    # Mặc định là CWD
    return Path.cwd().resolve()


def read_line_range(
    file_path: Path,
    start_line: Optional[int] = None,
    end_line: Optional[int] = None,
) -> dict:
    """Đọc tệp tin và trích xuất đúng dải dòng theo 1-based indexing."""
    if not file_path.is_file():
        raise FileNotFoundError(f"Tệp tin không tồn tại: {file_path}")

    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        raise IOError(f"Không thể đọc tệp {file_path}: {str(e)}")

    lines = content.splitlines()
    total_lines = len(lines)

    if total_lines == 0:
        return {
            "path": str(file_path),
            "start_line": 0,
            "end_line": 0,
            "total_lines": 0,
            "extracted_lines": [],
            "content": "",
        }

    # Chuẩn hóa start_line
    s = 1 if start_line is None or start_line < 1 else start_line
    # Chuẩn hóa end_line
    e = total_lines if end_line is None or end_line > total_lines else end_line

    if s > total_lines:
        raise ValueError(f"Dòng bắt đầu ({s}) vượt quá tổng số dòng của tệp ({total_lines}).")

    if s > e:
        raise ValueError(f"Dòng bắt đầu ({s}) lớn hơn dòng kết thúc ({e}).")

    extracted = lines[s - 1 : e]
    extracted_text = "\n".join(extracted)

    return {
        "path": str(file_path),
        "start_line": s,
        "end_line": e,
        "total_lines": total_lines,
        "extracted_lines": extracted,
        "content": extracted_text,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Đọc trích đoạn tệp tin theo dải dòng chuẩn 'đường-dẫn:dòng-đầu-dòng-cuối' (1-based index)."
    )
    parser.add_argument("pointer", type=str, help="Con trỏ định dạng 'duong-dan:dong_dau-dong_cuoi' hoặc 'duong-dan#Lxx-Lyy'.")
    parser.add_argument("--root", type=str, default=None, help="Thư mục gốc giải quyết đường dẫn tương đối.")
    parser.add_argument("-n", "--number", action="store_true", help="Hiển thị kèm số dòng phía trước.")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dưới dạng JSON.")

    args = parser.parse_args()

    try:
        raw_path, start_line, end_line = parse_pointer(args.pointer)
    except ValueError as e:
        sys.stderr.write(f"Lỗi cú pháp con trỏ: {str(e)}\n")
        return 2

    base_dir = resolve_base_dir(args.root)
    target_path = Path(raw_path)

    # Nếu không phải tuyệt đối, thử tìm theo base_dir hoặc CWD
    if not target_path.is_absolute():
        p1 = (base_dir / target_path).resolve()
        p2 = (Path.cwd() / target_path).resolve()
        if p1.is_file():
            target_path = p1
        elif p2.is_file():
            target_path = p2
        else:
            target_path = p1  # Giữ p1 để báo lỗi

    try:
        res = read_line_range(target_path, start_line, end_line)
    except FileNotFoundError as e:
        sys.stderr.write(f"Lỗi: {str(e)}\n")
        return 2
    except ValueError as e:
        sys.stderr.write(f"Lỗi dải dòng: {str(e)}\n")
        return 1
    except Exception as e:
        sys.stderr.write(f"Lỗi đọc file: {str(e)}\n")
        return 1

    if args.json:
        # Chuẩn hóa path tương đối nếu có thể
        try:
            rel = str(target_path.relative_to(base_dir))
        except ValueError:
            rel = str(target_path)
        res["relative_path"] = rel
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    # In ra stdout
    if args.number:
        width = len(str(res["end_line"]))
        for idx, line in enumerate(res["extracted_lines"], res["start_line"]):
            print(f"{idx:>{width}} | {line}")
    else:
        if res["content"]:
            print(res["content"])

    return 0


if __name__ == "__main__":
    sys.exit(main())
