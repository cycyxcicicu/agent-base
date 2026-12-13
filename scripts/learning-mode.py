#!/usr/bin/env python3
"""
scripts/learning-mode.py
Công tắc bật/tắt chế độ Vừa Làm Vừa Học Chuẩn Thực Chiến (4C/ID + Active Recall)
ở mức Local (gitignored) hoặc Global, và lọc thẻ ôn tập đến hạn (`due`).

- Mặc định trên Git: OFF (không ép người dùng khác khi clone repo).
- Khi bật ON (Local `.local/learning-mode.json` hoặc Global rule): trở thành RULE CỨNG bắt buộc.

Usage:
  python3 scripts/learning-mode.py status [--root .]
  python3 scripts/learning-mode.py on [--root .] [--global]
  python3 scripts/learning-mode.py off [--root .] [--global]
  python3 scripts/learning-mode.py due [--today YYYY-MM-DD]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

START_MARKER = "<!-- LEARNING_MODE_START -->"
END_MARKER = "<!-- LEARNING_MODE_END -->"
LEGACY_MARKERS = (("<!-- FACT_LEARNING_START -->", "<!-- FACT_LEARNING_END -->"),)
RULE_TITLE = "# Vừa Làm Vừa Học Chuẩn Thực Chiến (4C/ID + Active Recall)"
LEGACY_HEADINGS = (
    "# Vừa Làm Vừa Học Chuẩn F.A.C.T + 1",
    RULE_TITLE,
)

RULE_BODY = """# Vừa Làm Vừa Học Chuẩn Thực Chiến (4C/ID + Active Recall)

Áp dụng như **RULE CỨNG BẮT BUỘC** khi đang **thực hiện tác vụ kỹ thuật có tư duy nghề nghiệp** (Phân tích nghiệp vụ/Đặc tả, Thiết kế hệ thống/DB/API/Refactor, Fix bug/Điều tra root cause, Code tính năng mới có kỹ thuật đáng học, Thiết kế Test/QA, Code Review/Bảo mật/Hiệu năng).
**TẮT HẲN (0%)** với câu hỏi bình thường, tra cứu hành chính/lệnh đơn giản, thao tác vận hành lặp lại (sửa chữ, đổi tên config/suite quen tay, chạy script thường), hoặc khi người dùng nói `"bỏ qua góc học"`.

## 1. Cổng lọc chống "mô tả việc" (Bắt buộc trước khi viết)
- **Phép thử Xóa tên dự án:** Nếu xóa tên file / ID / tên dự án đi mà không còn nguyên lý hay kỹ thuật nghề nghiệp nào mang sang bài toán khác được → **TẮT**, không cố nặn hộp học.
- **Cấm mô tả trá hình:** Cấm tự bịa tên pattern tiếng Anh cho thao tác thường; cấm chép lại log kết quả làm phần giải thích bản chất.
- **1 khái niệm đắt nhất/lần:** Mỗi hộp chỉ xoáy sâu đúng 1 khái niệm cốt lõi (không nhồi 2–3 thuật ngữ trống).

## 2. Nhịp 3 điểm chạm (chống Ủy thác tư duy cho AI, không làm chậm việc)
- **Trước khi làm (Predict-Then-Prompt — 10 giây):** Chỉ bật với **bug lạ hoặc bài thiết kế/phân tích mới** — hỏi đúng 1 câu đoán nhanh A/B/C trước khi mổ xẻ/code sâu. **Tự động miễn** khi fix gấp (`Fast-Path`), tác vụ nhỏ, hoặc người dùng nói `"làm luôn"`.
- **Khi gặp lại kiến thức cũ trong sổ tay (Worked-Example Fading):** Không giải hộ ngay — nhắc tên thẻ cũ trong `~/Documents/hoc-tap/nhat-ky-hoc-tap.md` và mời người dùng tự chốt nhanh 1–2 bước hướng xử lý trước khi làm.
- **Sau khi hoàn thành (chỉ ở phản hồi cuối gửi người dùng):** Xuất đúng 1 trong 2 mức độ sâu theo **4C/ID** (không ép mọi kiến thức vào cùng 1 khung ngắn).

## 3. Hai mức độ sâu theo 4C/ID (tỷ lệ theo độ rộng ứng dụng của tri thức)
- **Mức 1 — Thẻ Phản Xạ Gọn (~10–14 dòng)** *(kỹ thuật/mẹo cụ thể, phạm vi hẹp–vừa)*:
  - **Khi thấy (Trigger):** Dấu hiệu nhận diện tình huống thực tế.
  - **Khái niệm & Định nghĩa (Why):** Tên chuẩn + **định nghĩa bình dân 1–2 câu** (kỹ thuật Feynman, cấm ném từ khóa trống); dẫn file `agents/knowledge/` hoặc `skills/` nếu liên quan.
  - **Cách làm & Chỗ áp dụng khác (How + Transfer):** (a) Ánh xạ thẳng vào code/dữ liệu/số thật vừa xử lý đúng trọng tâm loại việc (*Phân tích:* bóc góc khuất/mâu thuẫn/biên trạng thái; *Fix bug:* giả định sai vs cơ chế chạy thật & cách lần dấu; *Code/Refactor:* tách coupling/mở rộng; *Test/QA:* kỹ thuật chọn ca biên/phân vùng/bảng quyết định; *Review/Security:* dấu hiệu mùi code/rủi ro); (b) **2 bài toán thực tế khác** áp dụng cùng nguyên lý.
  - **Bẫy & Phòng ngừa (Trap):** 1 sai lầm hay mắc nhất + 1 cách test/review chặn sớm.
  - **+1 (Active Recall — Tình huống mới):** 1 câu hỏi (30 giây) đặt ở **bối cảnh khác với bài vừa làm**, **chỉ hỏi đúng khái niệm đã giải thích ở trên** (cấm hỏi thứ chưa dạy).
- **Mức 2 — Giải Thích Sâu Nền Tảng (~20–30 dòng)** *(bắt buộc cho tri thức nền áp dụng rộng — Supportive Information: Lock/Transaction DB, Concurrency/Race, Caching, Dual-Write/Distributed, Idempotency, Architecture/Design Pattern, Security, State Machine, Domain Modeling...)*:
  - Đủ 6 phần để xây *Mental Model* vững: **(1) Khi thấy (Trigger)** → **(2) Khái niệm & Cơ chế tầng dưới** (định nghĩa bình dân + cách máy/DB/mạng chạy thật, so sánh **Cách ngây thơ vs Cách chuẩn**) → **(3) Ánh xạ bài vừa làm + 2–3 vùng áp dụng thực tế khác** → **(4) Biên giới & Trade-off** (khi nào dùng / khi nào KHÔNG dùng, bẫy hay dính & cách phòng) → **(5) Playbook thực hành 2–3 bước** → **(6) +1 Tình huống mới**. Khi người dùng nói `"giải sâu thêm"`, mở rộng thêm ví dụ và phản ví dụ.

## 4. Vòng lặp kiểm chứng, Sổ tay phản xạ & Ôn ngắt quãng (`L1 → L2 → L3`)
- **Chấm phản hồi ngay (Immediate Feedback):** Khi người dùng trả lời `+1` hoặc tự giải thích lại (*Self-Explanation*), chấm thẳng trong **2–3 dòng** (điểm đúng · chỗ hổng/bẫy sót) trước khi sang bước tiếp theo.
- **Lưu dài hạn (`"lưu bài học"`):** Ghi nối tiếp vào `~/Documents/hoc-tap/nhat-ky-hoc-tap.md` theo mẫu thẻ:
  ```markdown
  ### [YYYY-MM-DD] Tên khái niệm / Pattern (Loại việc · Dự án)
  - **Cấp nhớ:** L1 | **Hạn ôn:** YYYY-MM-DD (+1 ngày)
  - **Khi thấy (Trigger):** ...
  - **Bản chất (1 câu):** ...
  - **Cách làm chuẩn:** ...
  - **Bẫy hay dính:** ...
  - **File mẫu:** `...`
  ```
- **Ôn tập ngắt quãng xen kẽ (`"ôn nhanh"`):** Chạy `python3 scripts/learning-mode.py due` (hoặc đọc `~/Documents/hoc-tap/nhat-ky-hoc-tap.md`), bốc ngẫu nhiên **2–3 thẻ đến hạn** theo chu kỳ `L1 (+1 ngày) → L2 (+3 ngày) → L3 (+7 ngày) → Master (+30 ngày)`, hỏi tình huống thực chiến để người dùng tự lôi kiến thức ra; trả lời đúng mới nâng cấp nhớ và cập nhật hạn ôn trong sổ tay."""

GEMINI_RULE_TEXT = (
    '---\n'
    'trigger: always_on\n'
    'description: "Áp dụng bắt buộc phương pháp Vừa Làm Vừa Học Chuẩn Thực Chiến (4C/ID + Active Recall, cổng lọc chống mô tả việc, nhịp 3 điểm chạm và ôn ngắt quãng L1-L3)."\n'
    '---\n\n'
    + RULE_BODY
    + '\n'
)

NOTEBOOK_TEMPLATE = """# Nhật Ký Học Tập Phản Xạ (4C/ID + Active Recall)

> Lưu lại các khái niệm cốt lõi kèm dấu hiệu nhận biết để ôn theo chu kỳ `L1 (+1d) → L2 (+3d) → L3 (+7d) → Master (+30d)`.
> Cách dùng trong chat với mọi agent (Antigravity / Claude Code / Codex):
> - Nhắn **"lưu bài học"** sau khi xong một task hay để ghi thẻ mới.
> - Nhắn **"ôn nhanh"** (hoặc chạy `python3 scripts/learning-mode.py due`) để bốc 2–3 thẻ đến hạn ôn thực chiến.

---
<!-- Mẫu thẻ:
### [YYYY-MM-DD] Tên khái niệm / Pattern (Loại việc · Dự án)
- **Cấp nhớ:** L1 | **Hạn ôn:** YYYY-MM-DD (+1 ngày)
- **Khi thấy (Trigger):** ...
- **Bản chất (1 câu):** ...
- **Cách làm chuẩn:** ...
- **Bẫy hay dính:** ...
- **File mẫu:** `...`
-->
"""

_LEGACY_NOTEBOOK_HEADINGS = (
    "# Nhật Ký Học Tập Thực Chiến (`F.A.C.T + 1`)",
    "# Nhật Ký Học Tập Thực Chiến (Feynman + Retrieval Practice + Spaced Repetition)",
)
_CARD_HEADING_RE = re.compile(r"^### \[(\d{4}-\d{2}-\d{2})\]\s*(.+)$")
_CARD_META_RE = re.compile(
    r"^\s*-\s*\*\*Cấp nhớ:\*\*\s*([^\s|]+)\s*\|\s*\*\*Hạn ôn:\*\*\s*(\d{4}-\d{2}-\d{2})"
)


def _resolve_home(home: Path | None = None) -> Path:
    return home if home is not None else Path.home()


def _strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def _strip_trailing_hr(prefix: str) -> str:
    stripped = prefix.rstrip()
    if stripped == "---":
        return ""
    return re.sub(r"\n+---\s*$", "", stripped).rstrip()


def local_flag_path(root: Path) -> Path:
    return root / ".local" / "learning-mode.json"


def ensure_git_ignored(root: Path) -> None:
    """Bảo đảm `.local/` không bao giờ bị track vào git của dự án."""
    git_dir = root / ".git"
    if not git_dir.exists():
        return
    check = subprocess.run(
        ["git", "-C", str(root), "check-ignore", "-q", ".local/learning-mode.json"],
        capture_output=True,
    )
    if check.returncode == 0:
        return
    exclude_file = git_dir / "info" / "exclude"
    if exclude_file.parent.exists():
        existing = exclude_file.read_text(encoding="utf-8") if exclude_file.exists() else ""
        if ".local/" not in existing.splitlines():
            suffix = "" if (not existing or existing.endswith("\n")) else "\n"
            exclude_file.write_text(existing + suffix + ".local/\n", encoding="utf-8")


def notebook_path(home: Path | None = None) -> Path:
    return _resolve_home(home) / "Documents" / "hoc-tap" / "nhat-ky-hoc-tap.md"


def ensure_notebook(home: Path | None = None) -> Path:
    notebook = notebook_path(home)
    if not notebook.exists():
        notebook.parent.mkdir(parents=True, exist_ok=True)
        notebook.write_text(NOTEBOOK_TEMPLATE, encoding="utf-8")
        return notebook

    current = notebook.read_text(encoding="utf-8")
    outside_comments = _strip_comments(current)
    has_real_cards = any(
        _CARD_HEADING_RE.match(line.strip())
        for line in outside_comments.splitlines()
    )
    if not has_real_cards and any(h in current for h in _LEGACY_NOTEBOOK_HEADINGS):
        notebook.write_text(NOTEBOOK_TEMPLATE, encoding="utf-8")
    return notebook


def strip_marked_block(text: str) -> str:
    for start_marker, end_marker in ((START_MARKER, END_MARKER), *LEGACY_MARKERS):
        if start_marker in text and end_marker in text:
            before, rest = text.split(start_marker, 1)
            _, after = rest.split(end_marker, 1)
            before_clean = _strip_trailing_hr(before)
            cleaned = (before_clean + "\n" + after.lstrip()).strip()
            return (cleaned + "\n") if cleaned else ""
    for heading in LEGACY_HEADINGS:
        if heading in text:
            idx = text.index(heading)
            prefix = _strip_trailing_hr(text[:idx])
            return (prefix + "\n") if prefix else ""
    return text


def upsert_marked_block(path: Path, enable: bool) -> None:
    if not path.parent.exists() and not enable:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    cleaned = strip_marked_block(current).rstrip()
    if not enable:
        if path.exists():
            path.write_text((cleaned + "\n") if cleaned else "", encoding="utf-8")
        return
    block = f"{START_MARKER}\n{RULE_BODY}\n{END_MARKER}"
    separator = "\n\n---\n\n" if cleaned else ""
    path.write_text(f"{cleaned}{separator}{block}\n", encoding="utf-8")


def read_local_enabled(root: Path) -> bool:
    flag = local_flag_path(root)
    if not flag.exists():
        return False
    try:
        data = json.loads(flag.read_text(encoding="utf-8"))
        return bool(data.get("enabled", False))
    except (json.JSONDecodeError, OSError):
        return False


def _has_learning_block(path: Path) -> bool:
    if not path.exists():
        return False
    content = path.read_text(encoding="utf-8")
    return (
        START_MARKER in content
        or any(s in content for s, _ in LEGACY_MARKERS)
        or any(h in content for h in LEGACY_HEADINGS)
    )


def global_states(home: Path | None = None) -> dict[str, bool]:
    resolved_home = _resolve_home(home)
    gemini = resolved_home / ".gemini" / "config" / "rules" / "vua-lam-vua-hoc.md"
    gemini_md = resolved_home / ".gemini" / "GEMINI.md"
    claude = resolved_home / ".claude" / "CLAUDE.md"
    codex = resolved_home / ".codex" / "AGENTS.md"
    return {
        "gemini": gemini.exists(),
        "gemini_md": _has_learning_block(gemini_md),
        "claude": _has_learning_block(claude),
        "codex": _has_learning_block(codex),
    }


def set_local(root: Path, enable: bool, home: Path | None = None) -> None:
    flag = local_flag_path(root)
    if enable:
        flag.parent.mkdir(parents=True, exist_ok=True)
        flag.write_text(
            json.dumps(
                {"enabled": True, "mode": "4C/ID + Active Recall", "version": 2},
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        ensure_git_ignored(root)
        ensure_notebook(home)
    else:
        if flag.exists():
            flag.unlink()


def set_global(enable: bool, home: Path | None = None) -> None:
    resolved_home = _resolve_home(home)
    gemini_rule = resolved_home / ".gemini" / "config" / "rules" / "vua-lam-vua-hoc.md"
    gemini_md = resolved_home / ".gemini" / "GEMINI.md"
    claude_md = resolved_home / ".claude" / "CLAUDE.md"
    codex_md = resolved_home / ".codex" / "AGENTS.md"

    if enable:
        gemini_rule.parent.mkdir(parents=True, exist_ok=True)
        gemini_rule.write_text(GEMINI_RULE_TEXT, encoding="utf-8")
        ensure_notebook(resolved_home)
    elif gemini_rule.exists():
        gemini_rule.unlink()

    # Antigravity đã nạp ~/.gemini/config/rules/vua-lam-vua-hoc.md (always_on),
    # nên luôn gỡ bản trùng khỏi ~/.gemini/GEMINI.md để tránh nạp 2 lần.
    upsert_marked_block(gemini_md, False)
    upsert_marked_block(claude_md, enable)
    upsert_marked_block(codex_md, enable)


def _parse_due_meta(line: str, ref_date: date) -> tuple[str, str] | None:
    """Trích (level, due_str) nếu dòng meta hợp lệ và đến hạn <= ref_date."""
    meta_match = _CARD_META_RE.match(line)
    if not meta_match:
        return None
    level = meta_match.group(1).strip()
    due_str = meta_match.group(2).strip()
    try:
        due_dt = date.fromisoformat(due_str)
    except ValueError:
        return None
    if due_dt > ref_date:
        return None
    return level, due_str


def list_due_cards(
    today: date | None = None,
    home: Path | None = None,
) -> list[dict[str, str]]:
    """Lọc các thẻ đến hạn ôn từ sổ tay, bỏ qua khối comment mẫu."""
    ref_date = today if today is not None else date.today()
    nb = notebook_path(home)
    if not nb.exists():
        return []

    stripped = _strip_comments(nb.read_text(encoding="utf-8"))
    due_cards: list[dict[str, str]] = []
    current_created: str | None = None
    current_title: str | None = None

    for line in stripped.splitlines():
        heading_match = _CARD_HEADING_RE.match(line.strip())
        if heading_match:
            current_created = heading_match.group(1)
            current_title = heading_match.group(2).strip()
            continue
        if current_title is None:
            continue
        parsed = _parse_due_meta(line, ref_date)
        if parsed is None:
            continue
        level, due_str = parsed
        due_cards.append(
            {
                "created": current_created or "",
                "title": current_title,
                "level": level,
                "due_date": due_str,
            }
        )
        current_created = None
        current_title = None

    due_cards.sort(key=lambda item: (item["due_date"], item["title"]))
    return due_cards


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Bật/tắt chế độ Vừa Làm Vừa Học Chuẩn Thực Chiến (4C/ID + Active Recall)."
    )
    parser.add_argument(
        "action",
        choices=["on", "off", "status", "due"],
        help="Hành động cần thực hiện",
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Thư mục gốc dự án (mặc định: thư mục hiện tại)",
    )
    parser.add_argument(
        "--global",
        dest="apply_global",
        action="store_true",
        help="Áp dụng cho rule toàn cục của máy",
    )
    parser.add_argument(
        "--today",
        default=None,
        help="Ngày tham chiếu YYYY-MM-DD cho lệnh due (mặc định: hôm nay)",
    )
    return parser


def _run_due(today_arg: str | None) -> int:
    ref_date = date.fromisoformat(today_arg) if today_arg else date.today()
    cards = list_due_cards(today=ref_date)
    if not cards:
        print(f"Không có thẻ nào đến hạn ôn (tính đến {ref_date.isoformat()}).")
        return 0
    print(f"Thẻ đến hạn ôn tính đến {ref_date.isoformat()} ({len(cards)} thẻ):")
    for idx, card in enumerate(cards, 1):
        print(
            f"  {idx}. [{card['level']}] {card['title']} "
            f"(hạn {card['due_date']}, tạo {card['created']})"
        )
    return 0


def _print_status(root: Path) -> None:
    local_on = read_local_enabled(root)
    g_states = global_states()
    effective = local_on or any(g_states.values())
    print(f"Project root : {root}")
    print(f"Local (.local/learning-mode.json): {'ON' if local_on else 'OFF (default Git)'}")
    print(
        "Global rules : "
        + ", ".join(f"{k}={'ON' if v else 'OFF'}" for k, v in g_states.items())
    )
    print(f"Effective    : {'ON (HARD RULE ACTIVE)' if effective else 'OFF'}")


def main() -> int:
    args = _build_parser().parse_args()
    if args.action == "due":
        return _run_due(args.today)

    root = Path(args.root).resolve()
    if args.action == "on":
        set_local(root, True)
        if args.apply_global:
            set_global(True)
    elif args.action == "off":
        set_local(root, False)
        if args.apply_global:
            set_global(False)

    _print_status(root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
