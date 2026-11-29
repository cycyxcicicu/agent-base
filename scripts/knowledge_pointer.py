#!/usr/bin/env python3
"""scripts/knowledge_pointer.py

Module dùng chung xử lý và chuẩn hóa con trỏ tri thức định dạng 'đường-dẫn:dòng-đầu-dòng-cuối'.
Cung cấp các hàm phân tích Markdown, xác định dải dòng cho từng tiêu đề (heading),
tạo con trỏ chuẩn phục vụ cho knowledge.py query, knowledge-hook.py, lay-doan.py và chan-khi-chua-doc-goi.py.
Nâng cấp G30:
- Bổ sung hàm resolve_state_dir và find_knowledge_log_paths dùng chung giữa knowledge-hook và chan-khi-chua-doc-goi.
- Đảm bảo tương thích hoàn toàn với AGENT_BASE_STATE_DIR.
"""

from __future__ import annotations

import os
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Tuple


def parse_pointer(pointer_str: str) -> Tuple[str, Optional[int], Optional[int]]:
    """
    Phân tích chuỗi con trỏ tri thức thành (path, start_line, end_line).
    Hỗ trợ các định dạng:
      - 'path/to/file.md:10-50' -> ('path/to/file.md', 10, 50)
      - 'path/to/file.md:25'    -> ('path/to/file.md', 25, 25)
      - 'path/to/file.md#L10-L50' -> ('path/to/file.md', 10, 50)
      - 'path/to/file.md#L25'   -> ('path/to/file.md', 25, 25)
      - 'path/to/file.md'       -> ('path/to/file.md', None, None)
    """
    raw = pointer_str.strip()
    if not raw:
        raise ValueError("Chuỗi con trỏ rỗng.")

    # Tách theo #L hoặc :
    m = re.match(r"^(?P<path>[^:#]+)(?:[:#]L?(?P<start>\d+)(?:-(?:L)?(?P<end>\d+))?)?$", raw)
    if not m:
        raise ValueError(f"Định dạng con trỏ không hợp lệ: '{pointer_str}'. Định dạng chuẩn: 'duong-dan:dong_dau-dong_cuoi'.")

    path = m.group("path").strip()
    start_str = m.group("start")
    end_str = m.group("end")

    start_line = int(start_str) if start_str is not None else None
    if end_str is not None:
        end_line = int(end_str)
    elif start_line is not None:
        end_line = start_line
    else:
        end_line = None

    return path, start_line, end_line


def format_pointer(rel_path: str, start_line: int, end_line: int) -> str:
    """Tạo chuỗi con trỏ chuẩn 'duong-dan:dong_dau-dong_cuoi'."""
    clean_path = rel_path.replace("\\", "/")
    return f"{clean_path}:{start_line}-{end_line}"


def extract_heading_pointers(
    content: str,
    rel_path: str = "",
    min_level: int = 1,
    max_level: int = 4,
) -> List[Dict[str, Any]]:
    """
    Quét nội dung Markdown và trích xuất danh sách các heading kèm số dòng và con trỏ tương ứng.
    Mỗi mục bắt đầu từ dòng heading và kết thúc ở dòng ngay trước heading tiếp theo,
    hoặc dòng cuối cùng của tệp.
    """
    lines = content.splitlines()
    total_lines = len(lines)
    if total_lines == 0:
        return []

    headings_raw: List[Dict[str, Any]] = []

    for idx, line in enumerate(lines, 1):
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            if min_level <= level <= max_level:
                title = m.group(2).strip()
                headings_raw.append({
                    "title": title,
                    "level": level,
                    "start_line": idx,
                })

    if not headings_raw:
        # Nếu không có heading nào, coi toàn bộ file là 1 khối
        return [{
            "title": Path(rel_path).name or "Nội dung",
            "level": 1,
            "start_line": 1,
            "end_line": total_lines,
            "pointer": format_pointer(rel_path, 1, total_lines) if rel_path else f"1-{total_lines}",
        }]

    results: List[Dict[str, Any]] = []
    count = len(headings_raw)

    for i in range(count):
        h = headings_raw[i]
        start = h["start_line"]
        current_level = h["level"]

        # Tìm dòng kết thúc: dòng trước heading kế tiếp
        if i + 1 < count:
            end = headings_raw[i + 1]["start_line"] - 1
        else:
            end = total_lines

        # Loại bỏ các dòng trống ở cuối khối để dải dòng gọn gàng
        while end > start and end <= total_lines and not lines[end - 1].strip():
            end -= 1

        if end < start:
            end = start

        ptr = format_pointer(rel_path, start, end) if rel_path else f"{start}-{end}"
        results.append({
            "title": h["title"],
            "level": current_level,
            "start_line": start,
            "end_line": end,
            "pointer": ptr,
        })

    return results


def outline_with_pointers(
    text: str,
    rel_path: str = "",
    max_headings: int = 8,
) -> Tuple[str, List[Dict[str, Any]], List[str]]:
    """
    Tóm tắt 1 dòng và danh sách mục (##) kèm con trỏ dòng cho một file Markdown.
    Trả về: (summary, heading_dicts, formatted_headings_strings)
    """
    summary = ""
    for line in text.splitlines():
        t = line.strip()
        if not t or t.startswith(("#", ">", "|", "---", "```", "<!--", "- [", "!")):
            continue
        summary = re.sub(r"[`*_]", "", t)[:220]
        break

    heading_items = extract_heading_pointers(text, rel_path=rel_path, min_level=2, max_level=3)
    scoped_items = heading_items[:max_headings]

    formatted_strings = [
        f"{item['title']} ({item['pointer']})"
        for item in scoped_items
    ]

    return summary, scoped_items, formatted_strings


def resolve_state_dir(root_path: Optional[Path] = None) -> Path:
    """
    Xác định thư mục lưu trạng thái phiên và nhật ký tra cứu/đẩy tri thức.
    Ưu tiên biến môi trường AGENT_BASE_STATE_DIR, mặc định <root_path>/.local hoặc ./.local.
    """
    env_val = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    if env_val:
        return Path(env_val).expanduser().resolve()
    base = root_path or Path.cwd()
    return (base / ".local").resolve()


def find_knowledge_log_paths(root_dir: Optional[Path] = None) -> List[Path]:
    """
    Tìm kiếm toàn bộ các tệp nhật ký tri thức (knowledge-usage.jsonl, knowledge-push.jsonl,
    knowledge-hook.jsonl) trong thư mục trạng thái và thư mục .local dự án.
    Trả về danh sách các tệp thực tế tồn tại trên đĩa.
    """
    base = root_dir or Path.cwd()
    state_dir = resolve_state_dir(base)
    candidates: List[Path] = []

    # 1. Thư mục trạng thái từ AGENT_BASE_STATE_DIR
    candidates.extend([
        state_dir / "knowledge-usage.jsonl",
        state_dir / "knowledge-push.jsonl",
        state_dir / "knowledge-hook.jsonl",
    ])

    # 2. Thư mục .local của project nếu khác state_dir
    local_dir = (base / ".local").resolve()
    if local_dir != state_dir:
        candidates.extend([
            local_dir / "knowledge-usage.jsonl",
            local_dir / "knowledge-push.jsonl",
            local_dir / "knowledge-hook.jsonl",
        ])

    # Không đọc `.local` của thư mục làm việc hiện tại: khi chạy test từ agent-base, bước đó nuốt nhật ký thật
    # của máy (783 nút) và làm cổng báo "đã đọc đủ" sai. Gốc dự án do người gọi truyền vào `root_dir`.

    existing = [p for p in candidates if p.is_file()]
    seen = set()
    result = []
    for p in existing:
        resolved = p.resolve()
        if resolved not in seen:
            seen.add(resolved)
            result.append(p)
    return result
