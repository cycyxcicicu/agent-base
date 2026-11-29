#!/usr/bin/env python3
"""
scripts/learning-mode.py
Công tắc bật/tắt chế độ Vừa Làm Vừa Học Chuẩn (F.A.C.T + 1) ở mức Local (gitignored) hoặc Global.

- Mặc định trên Git: OFF (không ép người dùng khác khi clone repo).
- Khi bật ON (Local `.local/learning-mode.json` hoặc Global rule): trở thành RULE CỨNG bắt buộc.

Usage:
  python3 scripts/learning-mode.py status [--root .]
  python3 scripts/learning-mode.py on [--root .] [--global]
  python3 scripts/learning-mode.py off [--root .] [--global]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

START_MARKER = "<!-- FACT_LEARNING_START -->"
END_MARKER = "<!-- FACT_LEARNING_END -->"

RULE_BODY = """# Vừa Làm Vừa Học Chuẩn F.A.C.T + 1

Áp dụng như **RULE CỨNG BẮT BUỘC** ở **câu trả lời cuối cùng** cho mọi tác vụ kỹ thuật (fix bug, tính năng mới, refactor, SQL/DB, system design, test case, review, đặc tả). Bỏ qua nếu người dùng nói `"bỏ qua góc học"` hoặc hỏi tra cứu hành chính/lệnh đơn giản.

## 1. Nhịp thực thi (không làm chậm việc)
- **Fix bug / việc nhỏ:** Tìm nguyên nhân, sửa code và chạy kiểm tra trước; gắn hộp `F.A.C.T + 1` ở cuối báo cáo kết quả.
- **Thiết kế / task vừa & lớn:** Nêu tên Pattern hoặc kỹ thuật dự kiến áp dụng ngay trong Plan; chốt hộp `F.A.C.T + 1` khi hoàn thành.
- **Phạm vi hiển thị:** Chỉ xuất hiện ở phản hồi cuối gửi người dùng, gọn **8–12 dòng**, dựa hoàn toàn vào code, dữ liệu và tài liệu thực tế vừa xử lý.

## 2. Định dạng bắt buộc: `F.A.C.T + 1`
- **F (Điểm gãy / Nỗi đau gốc):** Chỉ đúng cơ chế gây lỗi hoặc chỗ code ngây thơ sẽ gãy khi mở rộng/tăng tải.
- **A (Kiến thức / Pattern áp dụng):** Gọi đúng tên khái niệm chuẩn và dẫn tên file trong `knowledge/` hoặc `skills/` khi liên quan.
- **C (Bản chất + Dịch ngược số thật):** Dịch cơ chế tầng dưới hoặc công thức thành giải thích đời thường gắn với **con số, file hoặc dòng code thật** vừa làm, đúng trọng tâm loại việc:
  - *Fix bug:* Giả định sai của code vs cách máy/DB/mạng chạy thật.
  - *Code / Refactor:* Code thường vs Pattern (giảm coupling hoặc mở rộng nhánh mới).
  - *DB / System Design:* Điểm nghẽn lock, transaction, I/O hoặc độ tin cậy khi tải 10x.
  - *Test case / Đặc tả:* Giải thích vì sao ra đúng số case đó (biên, phân vùng, trạng thái).
- **T (Bẫy & Phòng ngừa):** 1 sai lầm hay mắc khi dùng kỹ thuật này + 1 cách test/review chặn lỗi từ sớm.
- **+1 (Active Recall):** 1 câu hỏi ngắn (30 giây) gắn với bài vừa làm để người dùng tự chốt trí nhớ.

## 3. Vòng lặp kiểm chứng & Lưu sổ tay
- **Chấm phản hồi:** Khi người dùng trả lời câu `+1` hoặc tự tóm tắt theo ý hiểu, nhận xét thẳng trong **2–3 dòng** (điểm đã đúng, điểm còn hổng/bẫy sót) trước khi sang bước tiếp theo.
- **Lưu dài hạn:** Khi người dùng nói `"lưu bài học"`, ghi nối tiếp 1 thẻ gọn 4 dòng (`Ngày · Khái niệm · Bẫy hay dính · File mẫu`) vào `~/Documents/hoc-tap/nhat-ky-hoc-tap.md`."""

GEMINI_RULE_TEXT = (
    '---\n'
    'trigger: always_on\n'
    'description: "Áp dụng bắt buộc phương pháp học chuẩn F.A.C.T + 1 (có trọng tâm theo loại task, chấm phản hồi +1 và lưu sổ tay học tập) cho mọi tác vụ kỹ thuật."\n'
    '---\n\n'
    + RULE_BODY
    + '\n'
)

NOTEBOOK_TEMPLATE = """# Nhật Ký Học Tập Thực Chiến (`F.A.C.T + 1`)

> Mỗi thẻ ghi tối đa 4 dòng để cuối tuần đọc lướt trong 5 phút và ôn sâu lại chủ đề hay vướng.
> Cách dùng trong chat với mọi agent (Antigravity / Claude Code / Codex): nhắn **"lưu bài học"** sau khi xong một task hay.

---
<!-- Mẫu thẻ:
### [YYYY-MM-DD] Tên khái niệm / Pattern (Dự án / Task)
- **Bản chất (1 câu):** ...
- **Bẫy hay dính:** ...
- **File mẫu:** `...`
-->
"""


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


def ensure_notebook() -> Path:
    notebook = Path.home() / "Documents" / "hoc-tap" / "nhat-ky-hoc-tap.md"
    if not notebook.exists():
        notebook.parent.mkdir(parents=True, exist_ok=True)
        notebook.write_text(NOTEBOOK_TEMPLATE, encoding="utf-8")
    return notebook


def strip_marked_block(text: str) -> str:
    if START_MARKER in text and END_MARKER in text:
        before, rest = text.split(START_MARKER, 1)
        _, after = rest.split(END_MARKER, 1)
        cleaned = (before.rstrip() + "\n" + after.lstrip()).strip()
        return (cleaned + "\n") if cleaned else ""
    heading = "# Vừa Làm Vừa Học Chuẩn F.A.C.T + 1"
    if heading in text:
        idx = text.index(heading)
        prefix = text[:idx].rstrip()
        if prefix.endswith("---"):
            prefix = prefix[:-3].rstrip()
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


def global_states() -> dict[str, bool]:
    home = Path.home()
    gemini = home / ".gemini" / "config" / "rules" / "vua-lam-vua-hoc.md"
    claude = home / ".claude" / "CLAUDE.md"
    codex = home / ".codex" / "AGENTS.md"
    return {
        "gemini": gemini.exists(),
        "claude": claude.exists() and "# Vừa Làm Vừa Học Chuẩn F.A.C.T + 1" in claude.read_text(encoding="utf-8"),
        "codex": codex.exists() and "# Vừa Làm Vừa Học Chuẩn F.A.C.T + 1" in codex.read_text(encoding="utf-8"),
    }


def set_local(root: Path, enable: bool) -> None:
    flag = local_flag_path(root)
    if enable:
        flag.parent.mkdir(parents=True, exist_ok=True)
        flag.write_text(
            json.dumps({"enabled": True, "mode": "F.A.C.T + 1"}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        ensure_git_ignored(root)
        ensure_notebook()
    else:
        if flag.exists():
            flag.unlink()


def set_global(enable: bool) -> None:
    home = Path.home()
    gemini_rule = home / ".gemini" / "config" / "rules" / "vua-lam-vua-hoc.md"
    claude_md = home / ".claude" / "CLAUDE.md"
    codex_md = home / ".codex" / "AGENTS.md"

    if enable:
        gemini_rule.parent.mkdir(parents=True, exist_ok=True)
        gemini_rule.write_text(GEMINI_RULE_TEXT, encoding="utf-8")
        ensure_notebook()
    elif gemini_rule.exists():
        gemini_rule.unlink()

    upsert_marked_block(claude_md, enable)
    upsert_marked_block(codex_md, enable)


def main() -> int:
    parser = argparse.ArgumentParser(description="Bật/tắt chế độ Vừa Làm Vừa Học Chuẩn (F.A.C.T + 1).")
    parser.add_argument("action", choices=["on", "off", "status"], help="Hành động cần thực hiện")
    parser.add_argument("--root", default=".", help="Thư mục gốc dự án (mặc định: thư mục hiện tại)")
    parser.add_argument("--global", dest="apply_global", action="store_true", help="Áp dụng cho rule toàn cục của máy")
    args = parser.parse_args()

    root = Path(args.root).resolve()

    if args.action == "on":
        set_local(root, True)
        if args.apply_global:
            set_global(True)
    elif args.action == "off":
        set_local(root, False)
        if args.apply_global:
            set_global(False)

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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
