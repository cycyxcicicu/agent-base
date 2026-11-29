#!/usr/bin/env python3
"""
chon-vai.py
Chọn vai trò cho phiên làm việc hiện tại và ghi vào `.local/role`.

Cách dùng:
  1. Chọn tay:  python3 chon-vai.py dev
  2. Từ card:   python3 chon-vai.py --card tasks/T-01.md
  3. Từ mô tả:  python3 chon-vai.py --mo-ta "review PR nhánh feature/abc"

Nguyên tắc: Nếu không chắc chắn (không có `role:` trong card hoặc mô tả mơ hồ/trùng nhiều vai),
KHÔNG tự đoán và KHÔNG ghi đè `.local/role`; in câu hỏi rõ ràng cho người dùng chọn.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROLE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "reviewer": ("review", "duyệt diff", "kiểm tra pr", "code review", "phản biện diff"),
    "qa": ("viết test", "kiểm thử", "testlink", "qa", "tái hiện lỗi", "kiểm tra tiêu chí"),
    "dba": ("migration", "liquibase", "flyway", "tối ưu sql", "index bảng", "lược đồ db", "schema db"),
    "ba": ("nghiệp vụ", "srs", "r-xxx", "br-xxx", "use case", "glossary", "bóc tách yêu cầu"),
    "runner": ("chạy build", "chạy test", "chạy lint", "merge-gate", "mvn test", "pytest"),
    "dev": ("cài đặt tính năng", "lập trình", "viết code", "sửa bug", "fix lỗi", "refactor"),
}


def load_valid_roles(config_path: Path) -> list[str]:
    """Đọc danh sách vai hợp lệ từ quyen-theo-vai.json."""
    if not config_path.is_file():
        return list(ROLE_KEYWORDS.keys())
    data = json.loads(config_path.read_text(encoding="utf-8"))
    return sorted(data.get("roles", {}).keys())


def extract_role_from_card(card_text: str) -> str | None:
    """Trích trường `role:` từ frontmatter hoặc phần đầu task card."""
    m_fm = re.match(r"(?s)^---\n(.*?)\n---", card_text.replace("\r\n", "\n"))
    if m_fm:
        m_role = re.search(r"^role:\s*([a-zA-Z0-9_-]+)\s*$", m_fm.group(1), re.M)
        if m_role:
            return m_role.group(1).strip().lower()
    m_inline = re.search(r"^(?:role|vai)\s*:\s*([a-zA-Z0-9_-]+)\s*$", card_text, re.M | re.I)
    if m_inline:
        return m_inline.group(1).strip().lower()
    return None


def infer_role_from_description(description: str, valid_roles: list[str]) -> tuple[str | None, list[str]]:
    """Suy ra vai nếu khớp duy nhất một nhóm từ khóa rõ ràng.

    Trả về (matched_role_or_None, candidate_roles).
    """
    text = description.lower()
    matches: list[str] = []
    for role, keywords in ROLE_KEYWORDS.items():
        if role not in valid_roles:
            continue
        if any(kw in text for kw in keywords):
            matches.append(role)
    if len(matches) == 1:
        return matches[0], matches
    return None, matches


def write_role_file(role_file: Path, role: str) -> None:
    """Ghi vai đã chọn vào .local/role."""
    role_file.parent.mkdir(parents=True, exist_ok=True)
    role_file.write_text(role + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Chọn vai và ghi vào .local/role (hỏi nếu không chắc).")
    ap.add_argument("role", nargs="?", default="", help="Tên vai chọn trực tiếp (vd: dev, reviewer, qa)")
    ap.add_argument("--card", default="", help="Đường dẫn tới task card có trường role:")
    ap.add_argument("--mo-ta", default="", help="Mô tả công việc để đối chiếu vai")
    ap.add_argument("--config", default="quyen-theo-vai.json", help="Đường dẫn quyen-theo-vai.json")
    ap.add_argument("--role-file", default=".local/role", help="Đường dẫn file đầu ra .local/role")
    args = ap.parse_args()

    valid_roles = load_valid_roles(Path(args.config))
    role_file = Path(args.role_file)

    # 1. Chọn tay trực tiếp
    if args.role:
        chosen = args.role.strip().lower()
        if chosen not in valid_roles and chosen != "readonly":
            print(f"LỖI: Vai '{chosen}' không hợp lệ. Các vai hợp lệ: {', '.join(valid_roles)}, readonly", file=sys.stderr)
            return 2
        write_role_file(role_file, chosen)
        print(f"[OK] Đã đặt vai '{chosen}' vào {role_file}")
        return 0

    # 2. Đọc từ Task Card
    if args.card:
        card_path = Path(args.card)
        if not card_path.is_file():
            print(f"LỖI: Không tìm thấy task card: {card_path}", file=sys.stderr)
            return 2
        card_role = extract_role_from_card(card_path.read_text(encoding="utf-8"))
        if card_role and (card_role in valid_roles or card_role == "readonly"):
            write_role_file(role_file, card_role)
            print(f"[OK] Đã đọc role='{card_role}' từ {card_path} và ghi vào {role_file}")
            return 0
        print(
            f"KHÔNG CHẮC: Task card '{card_path}' không có trường `role:` hợp lệ.\n"
            f"Vui lòng hỏi người dùng chọn một vai ({', '.join(valid_roles)}) rồi chạy: python3 chon-vai.py <vai>",
            file=sys.stderr,
        )
        return 2

    # 3. Đọc từ mô tả task
    if args.mo_ta:
        inferred, candidates = infer_role_from_description(args.mo_ta, valid_roles)
        if inferred:
            write_role_file(role_file, inferred)
            print(f"[OK] Đã suy ra vai '{inferred}' từ mô tả và ghi vào {role_file}")
            return 0
        cand_msg = f"Các vai khớp một phần: {', '.join(candidates)}." if candidates else "Không khớp từ khóa vai nào."
        print(
            f"KHÔNG CHẮC: Không thể xác định duy nhất một vai từ mô tả. {cand_msg}\n"
            f"Không tự đoán — vui lòng hỏi người dùng chọn trong: {', '.join(valid_roles)}\n"
            f"Sau đó chạy tay: python3 chon-vai.py <vai>",
            file=sys.stderr,
        )
        return 2

    print(
        f"KHÔNG CHẮC: Chưa cung cấp tên vai, --card hoặc --mo-ta.\n"
        f"Vui lòng chọn trong: {', '.join(valid_roles)} (ví dụ: python3 chon-vai.py dev)",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
