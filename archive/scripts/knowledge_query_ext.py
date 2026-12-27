#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/knowledge_query_ext.py

Module mở rộng cho scripts/knowledge.py:
Cung cấp chức năng bổ sung số dòng và con trỏ chuẩn 'đường-dẫn:dòng-đầu-dòng-cuối' cho từng mục (heading)
khi thực hiện lệnh `knowledge.py query`.
"""

from __future__ import annotations

import os
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from knowledge_pointer import outline_with_pointers, format_pointer


def enhance_query_node_entry(
    node: Any,
    root_dir: str,
    score: float,
    max_headings: int = 8,
) -> Dict[str, Any]:
    """Tạo entry kết quả truy vấn đầy đủ thông tin con trỏ dòng cho một node tri thức."""
    content_ref = getattr(node, "content_ref", None) or ""
    node_id = getattr(node, "id", "")
    title = getattr(node, "title", "")
    raw_data = getattr(node, "raw_data", {}) or {}

    entry: Dict[str, Any] = {
        "id": node_id,
        "title": title,
        "score": score,
        "file": content_ref,
        "summary": raw_data.get("summary", ""),
        "headings": [],
        "heading_pointers": [],
        "default_pointer": content_ref,
        "tokens": 0,
    }

    if not content_ref:
        return entry

    target_path = Path(root_dir) / content_ref if not Path(content_ref).is_absolute() else Path(content_ref)
    if not target_path.is_file():
        return entry

    try:
        text = target_path.read_text(encoding="utf-8", errors="replace")
        summary, heading_dicts, formatted_strings = outline_with_pointers(
            text=text,
            rel_path=content_ref,
            max_headings=max_headings,
        )
        if not entry["summary"]:
            entry["summary"] = summary
        entry["headings"] = formatted_strings
        entry["heading_details"] = heading_dicts
        entry["heading_pointers"] = [h["pointer"] for h in heading_dicts]

        total_lines = len(text.splitlines())
        if heading_dicts:
            # Con trỏ mục đầu tiên làm default
            entry["default_pointer"] = heading_dicts[0]["pointer"]
        else:
            entry["default_pointer"] = format_pointer(content_ref, 1, max(1, total_lines))

    except Exception:
        pass

    return entry


def format_query_terminal_output(
    entries: List[Dict[str, Any]],
    query: str,
    budget: int = 1200,
) -> str:
    """Định dạng kết quả hiển thị cho terminal với con trỏ dòng rõ ràng."""
    lines = [
        f"🎯 KẾT QUẢ TRA CỨU TRI THỨC JIT (Từ khóa: '{query}', Ngân sách: {budget} tokens)",
        f"  Tìm thấy {len(entries)} node tri thức phù hợp. Danh mục con trỏ:",
    ]

    for idx, e in enumerate(entries, 1):
        lines.append(f"\n  [{idx}] {e['id']} — {e['title']} (Điểm khớp: {e['score']})")
        lines.append(f"      Tệp nguồn: {e['file']}")
        if e.get("summary"):
            lines.append(f"      Tóm tắt: {e['summary']}")
        if e.get("headings"):
            lines.append("      Các mục & Con trỏ dòng:")
            for h in e["headings"]:
                lines.append(f"        • {h}")
        lines.append(f"      👉 Đọc nhanh mục: python3 scripts/lay-doan.py {e['default_pointer']}")

    lines.append("\n💡 LƯU Ý BẢO VỆ CONTEXT: Không đọc cả file lớn. Dùng `python3 scripts/lay-doan.py <con-trỏ>` để chỉ nạp dải dòng cần thiết.")
    return "\n".join(lines)
