#!/usr/bin/env python3
"""scripts/lesson-draft.py

Cổng 3 — Sinh Phiếu Bài Học gọn khi QA phát hiện Dev/Agent hiểu sai tài liệu hoặc góc nhìn user.
Chờ người dùng duyệt 1 câu trước khi ghi thẳng vào TRUTH.md / knowledge.py learn / Gate script.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

TARGET_COMMANDS = {
    "regression_test": "Thêm unit/integration test tái hiện lỗi (Red -> Green) trong repo liên quan.",
    "truth_md": "Bổ sung 1-2 dòng quy tắc bất biến vào `TRUTH.md` ở gốc dự án.",
    "knowledge_learn": "Chạy `python3 ~/Documents/agent-base/scripts/knowledge.py learn ...` để nạp vào kho tri thức.",
    "gate_script": "Thêm hàm kiểm tự động vào `docs/scripts/check-workspace-gates.py`.",
}


def create_lesson_draft(
    root_dir: Path,
    slug: str,
    role: str,
    summary: str,
    cause: str,
    target: str,
) -> Path:
    day = datetime.now().strftime("%Y-%m-%d")
    safe_slug = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-") or "lesson"
    out_dir = root_dir / "docs" / "notes" / "inbox" / "lessons"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{day}-{safe_slug}.md"
    action = TARGET_COMMANDS.get(target, "")
    content = (
        f"# Phiếu Bài Học: {safe_slug}\n\n"
        f"- **Ngày:** {day}\n"
        f"- **Đối tượng vướng:** `{role}`\n"
        f"- **Trạng thái:** `PENDING_USER_APPROVAL` *(chờ người dùng duyệt 1 câu trước khi áp dụng)*\n"
        f"- **Đích áp dụng đề xuất:** `{target}`\n\n"
        f"## 1. Lỗi / Độ lệch QA phát hiện\n{summary}\n\n"
        f"## 2. Nguyên nhân hiểu sai\n{cause}\n\n"
        f"## 3. Hành động khóa cứng sau khi bạn duyệt\n- {action}\n"
    )
    out_file.write_text(content, encoding="utf-8")
    print(f"[OK] Đã tạo Phiếu Bài Học (chờ duyệt): {out_file}")
    return out_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Sinh Phiếu Bài Học gọn từ lỗi QA bắt được.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--slug", required=True)
    parser.add_argument("--role", required=True, choices=("dev", "ba", "agent", "qa"))
    parser.add_argument("--summary", required=True)
    parser.add_argument("--cause", required=True)
    parser.add_argument("--target", required=True, choices=tuple(TARGET_COMMANDS.keys()))
    args = parser.parse_args()
    create_lesson_draft(Path(args.root).resolve(), args.slug, args.role, args.summary, args.cause, args.target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
