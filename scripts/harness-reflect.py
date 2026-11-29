#!/usr/bin/env python3
"""scripts/harness-reflect.py

Experience Reflector (Bộ phản tư kinh nghiệm theo mô hình Harness² của Google Research).
Tự động hóa chu trình học hỏi, phát hiện cơ hội đóng gói CLI tool (toolification) và cập nhật tri thức:
1. Quét các ghi chú bàn giao & bài học trong docs/notes/inbox/.
2. Phân tích tần suất thao tác lặp lại / vi phạm quyền trong .local/role-violations.jsonl & inbox (>= 2 lần).
3. Tổng hợp bẫy, quyết định và bài học vào docs/PROJECT-NOTES.md.
4. Phát hiện đề xuất sửa đổi Quy tắc Cốt lõi -> lập docs/proposals/PRP-xxx.md (không tự sửa AGENTS.md).
5. Đồng bộ Knowledge Graph & Scoped Context.

Usage:
  python scripts/harness-reflect.py              # Quét và phản tư cập nhật tri thức
  python scripts/harness-reflect.py --dry-run    # Xem trước nội dung sẽ gộp và đề xuất
  python scripts/harness-reflect.py --archive    # Di chuyển note đã gộp sang docs/notes/archive/
  python scripts/harness-reflect.py --toolify    # Chỉ phân tích & đề xuất CLI tool từ lặp lại >= 2 lần
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CORE_RULE_KEYWORDS = [
    "agents.md", "hard-rules.md", "quy tắc cốt lõi", "quy tac cot loi",
    "hard rules", "hard rule", "bảo mật git", "bao mat git", "git secret",
    "author: ducnvh", "commit rule", "push rule", "tự ý commit", "tu y commit",
]

SECTION_KEYWORDS = {
    "traps": ("lưu ý", "luu y", "bẫy", "bay", "trap", "gotcha", "warning"),
    "decisions": ("quyết định", "quyet dinh", "decision", "adr"),
    "conventions": ("quy ước", "quy uoc", "đề xuất", "de xuat", "convention", "proposal"),
    "lessons": ("bài học", "bai hoc", "lesson", "takeaway"),
}

STOPWORDS = {
    "trong", "của", "cho", "với", "khi", "này", "các", "những", "được",
    "phải", "không", "trước", "sau", "theo", "từ", "vào", "làm", "dùng",
    "that", "with", "from", "this", "when", "have", "into", "will", "should",
}


def _detect_section(sec_title: str) -> str | None:
    """Ánh xạ tiêu đề mục Markdown sang khóa dữ liệu tương ứng."""
    lowered = sec_title.lower()
    for key, keywords in SECTION_KEYWORDS.items():
        if any(k in lowered for k in keywords):
            return key
    return None


def _parse_header_metadata(lines: list[str], note_data: dict) -> None:
    """Trích xuất summary, task, agent và ngày từ 15 dòng đầu của ghi chú."""
    for line in lines[:15]:
        if line.startswith("> summary:"):
            note_data["summary"] = line.replace("> summary:", "").strip()
        task_match = re.search(r"Task:\s*([A-Za-z0-9_.-]+)", line, re.I)
        if task_match:
            note_data["task"] = task_match.group(1)
        agent_match = re.search(r"Agent:\s*([A-Za-z0-9_.-]+)", line, re.I)
        if agent_match:
            note_data["agent"] = agent_match.group(1)
        date_match = re.search(r"Ngày:\s*(\d{4}-\d{2}-\d{2})", line)
        if date_match:
            note_data["date"] = date_match.group(1)


def _parse_single_note(file_path: Path) -> dict | None:
    """Đọc và phân tích một file ghi chú bàn giao."""
    try:
        content = file_path.read_text(encoding="utf-8")
    except Exception as exc:
        sys.stderr.write(f"Cảnh báo: Không thể đọc file {file_path}: {exc}\n")
        return None
    note_data = {
        "path": file_path, "filename": file_path.name, "task": "N/A", "agent": "N/A",
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "summary": "",
        "traps": [], "decisions": [], "conventions": [], "lessons": [], "skills": [],
    }
    lines = content.splitlines()
    _parse_header_metadata(lines, note_data)
    cur_section = None
    for raw in lines:
        clean = raw.strip()
        if clean.startswith("## "):
            cur_section = _detect_section(clean[3:])
            continue
        if cur_section and clean.startswith(("- ", "* ")):
            item = clean[2:].strip()
            if item and not item.lower().startswith("không có"):
                note_data[cur_section].append(item)
        if "skill đã chọn" in clean.lower():
            note_data["skills"].append(clean)
    return note_data


def parse_inbox_notes(inbox_dir: Path) -> list[dict]:
    """Quét và phân tích toàn bộ ghi chú bàn giao trong docs/notes/inbox/."""
    if not inbox_dir.is_dir():
        return []
    notes = []
    for file_path in sorted(inbox_dir.rglob("*.md")):
        if file_path.name.startswith(".") or file_path.name == ".gitkeep":
            continue
        parsed = _parse_single_note(file_path)
        if parsed:
            notes.append(parsed)
    return notes


def find_next_note_id(project_notes_content: str) -> int:
    """Tìm số thứ tự N-xxx tiếp theo trong docs/PROJECT-NOTES.md."""
    matches = re.findall(r"\bN-(\d{3,})\b", project_notes_content)
    return max(int(m) for m in matches) + 1 if matches else 1


def find_next_proposal_id(proposals_dir: Path) -> int:
    """Tìm số thứ tự PRP-xxx tiếp theo trong docs/proposals/."""
    if not proposals_dir.is_dir():
        return 1
    ids = [int(m.group(1)) for p in proposals_dir.glob("PRP-*.md") if (m := re.match(r"PRP-(\d+)", p.stem))]
    return max(ids) + 1 if ids else 1


def _load_existing_proposal_quotes(proposals_dir: Path | None) -> list[str]:
    """Thu thập trích dẫn từ các file PRP-*.md sẵn có để chống trùng."""
    quotes: list[str] = []
    if not proposals_dir or not proposals_dir.is_dir():
        return quotes
    for p in proposals_dir.glob("PRP-*.md"):
        try:
            p_txt = p.read_text(encoding="utf-8")
            quotes.extend(m.group(1).strip().lower() for m in re.finditer(r'>\s*"(.*?)"', p_txt))
        except Exception:
            continue
    return quotes


def _count_note_repeats(text_lower: str, existing_project_notes: str) -> int:
    """Đếm số dòng trong PROJECT-NOTES.md chứa đồng thời các từ khóa chính."""
    words = [w for w in re.findall(r"\w+", text_lower) if len(w) > 3][:4]
    if not words:
        return 0
    return sum(1 for line in existing_project_notes.splitlines() if all(w in line.lower() for w in words))


def detect_core_rule_proposals(notes: list[dict], existing_project_notes: str, proposals_dir: Path | None = None) -> list[dict]:
    """Phát hiện các lưu ý hoặc bài học chạm đến Quy tắc Cốt lõi hoặc xuất hiện >= 2 lần."""
    proposals_needed: list[dict] = []
    existing_quotes = _load_existing_proposal_quotes(proposals_dir)
    seen_in_batch: set[str] = set()
    for note in notes:
        items = [("trap", t) for t in note["traps"]] + [("convention", c) for c in note["conventions"]] + [("lesson", l) for l in note["lessons"]]
        for c_type, text in items:
            text_lower = text.lower()
            if text_lower[:50] in seen_in_batch or any(text_lower[:50] in ep or ep[:50] in text_lower for ep in existing_quotes):
                continue
            is_core = any(kw in text_lower for kw in CORE_RULE_KEYWORDS)
            repeats = _count_note_repeats(text_lower, existing_project_notes)
            if not (is_core or repeats >= 1):
                continue
            seen_in_batch.add(text_lower[:50])
            proposals_needed.append({
                "source_note": note["filename"], "task": note["task"], "agent": note["agent"],
                "type": c_type, "text": text, "is_core_rule": is_core, "repeat_count": repeats + 1,
            })
    return proposals_needed


def _render_proposal_markdown(prop_data: dict, prp_code: str, today: str) -> str:
    """Render nội dung Markdown đề xuất PRP-xxx theo chuẩn CMMI Level 3."""
    reason_tag = "QUY TẮC CỐT LÕI / BẢO MẬT" if prop_data["is_core_rule"] else f"BÀI HỌC LẶP LẠI ({prop_data['repeat_count']} LẦN)"
    return (
        f"# Đề Xuất Điều Chỉnh Quy Tắc & Quy Ước: {prp_code}\n\n"
        f"> **Mã đề xuất:** `{prp_code}`  \n> **Ngày tạo:** {today}  \n"
        f"> **Nguồn phát hiện:** `{prop_data['source_note']}` (Task: `{prop_data['task']}`, Agent: `{prop_data['agent']}`)  \n"
        f"> **Lý do kích hoạt:** {reason_tag}  \n"
        "> **Trạng thái:** `PENDING_HUMAN_APPROVAL` (Chờ con người thẩm định & nghiệm thu)  \n\n---\n\n"
        f"## 1. Bằng Chứng & Vấn Đề Thực Tế (Evidence)\n\n> \"{prop_data['text']}\"\n\n"
        f"- **Phân loại:** `{prop_data['type']}`\n"
        "- **Ràng buộc an toàn:** Hệ thống **TUYỆT ĐỐI KHÔNG TỰ SỬA** `AGENTS.md` hoặc `hard-rules.md`.\n\n---\n\n"
        "## 2. Ba Phương Án & Một Khuyến Nghị (3 Options & 1 Recommendation)\n\n"
        "### Phương Án 1: Giữ nguyên hiện trạng, chỉ ghi nhận vào PROJECT-NOTES.md\n"
        "- **Ưu điểm:** Không xáo trộn quy trình. **Nhược điểm:** Dễ lặp lại lỗi.\n\n"
        "### Phương Án 2: Bổ sung Scoped Rule cục bộ cho Role thực thi\n"
        "- **Ưu điểm:** Khoanh vùng tác động. **Nhược điểm:** Role khác chưa nắm giới hạn.\n\n"
        "### Phương Án 3: (KHUYẾN NGHỊ DỨT KHOÁT) Con người cập nhật vào AGENTS.md / hard-rules.md\n"
        "- **Lý do:** Đảm bảo mọi agent và subagent đồng bộ tuân thủ 100%.\n\n---\n\n"
        "## 3. Đánh Giá Rủi Ro & Cách Khắc Phục\n\n"
        "| Rủi ro tiềm ẩn | Đánh giá mức độ | Cách khắc phục |\n|---|---|---|\n"
        "| Xung đột với CI/CD hiện hữu | Trung bình | Chạy `scripts/hard-check.py` trước khi duyệt |\n"
        "| Diễn giải sai quy tắc mới | Thấp | Viết câu lệnh mệnh lệnh ngắn gọn |\n\n---\n\n"
        "## 4. Checklist Hành Động Cho Con Người (Human Action Items)\n\n"
        "- [ ] Đọc 3 phương án và tự cập nhật `AGENTS.md` / `hard-rules.md` nếu duyệt Phương án 3.\n"
        "- [ ] Đổi trạng thái file này từ `PENDING_HUMAN_APPROVAL` sang `APPROVED` (hoặc `REJECTED`).\n"
    )


def generate_human_proposal(prop_data: dict, proposals_dir: Path, next_pid: int, dry_run: bool = False) -> str:
    """Tạo file đề xuất docs/proposals/PRP-xxx.md theo chuẩn CMMI Level 3."""
    prp_code = f"PRP-{next_pid:03d}"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    prop_file = proposals_dir / f"{prp_code}.md"
    content = _render_proposal_markdown(prop_data, prp_code, today)
    if not dry_run:
        prop_file.write_text(content, encoding="utf-8")
    try:
        return str(prop_file.relative_to(ROOT))
    except ValueError:
        return str(prop_file)


def _norm_note_text(text: str) -> str:
    """Chuẩn hóa nội dung mục ghi chú để khử trùng lặp."""
    clean = re.sub(r"^\[Bài học\]\s*", "", text.strip(), flags=re.I)
    clean = re.sub(r"\s+", " ", clean.replace("|", "/"))
    return clean.lower()


def _extract_existing_note_texts(content: str) -> set[str]:
    """Thu thập toàn bộ nội dung đã có trong PROJECT-NOTES.md."""
    seen: set[str] = set()
    for line in content.splitlines():
        s = line.strip()
        if s.startswith("- **[N-") and "):" in s:
            seen.add(_norm_note_text(s.split("):", 1)[1]))
        if not s.startswith("| N-"):
            continue
        cols = [c.strip() for c in s.split("|")]
        for idx in (3, 5):
            if idx < len(cols) and cols[idx]:
                seen.add(_norm_note_text(cols[idx]))
    return seen


def _collect_unique_rows(notes: list[dict], next_id: int, seen: set[str]) -> tuple[list[str], list[str], list[str], int]:
    """Gom các dòng mới chưa trùng lặp cho bảng Lưu ý, Quyết định và Quy ước."""
    traps, decisions, conventions = [], [], []
    for note in notes:
        d = note["date"]
        src = f"`{note['filename']}`" if note["task"] == "N/A" else f"`{note['task']}`"
        for text, is_lesson in [(t, False) for t in note["traps"]] + [(l, True) for l in note["lessons"]]:
            norm = _norm_note_text(text)
            if not norm or norm in seen:
                continue
            seen.add(norm)
            label = f"[Bài học] {text}" if is_lesson else text
            traps.append(f"| N-{next_id:03d} | {d} | {src} | Toàn cục | {label.replace('|', '/')} |")
            next_id += 1
        for dec in note["decisions"]:
            norm = _norm_note_text(dec)
            if norm and norm not in seen:
                seen.add(norm)
                decisions.append(f"| N-{next_id:03d} | {d} | {dec.replace('|', '/')} | Theo {src} |")
                next_id += 1
        for conv in note["conventions"]:
            norm = _norm_note_text(conv)
            if norm and norm not in seen:
                seen.add(norm)
                conventions.append(f"- **[N-{next_id:03d} - {d}]** ({src}): {conv}")
                next_id += 1
    return traps, decisions, conventions, next_id


def _insert_after_marker(content: str, marker: str, lines: list[str], blank: str = "\n") -> str:
    """Chèn danh sách dòng ngay sau marker đầu tiên tìm thấy."""
    if not lines or marker not in content:
        return content
    return content.replace(marker, marker + blank + "\n".join(lines), 1)


def update_project_notes(project_notes_path: Path, notes: list[dict], dry_run: bool = False) -> int:
    """Gộp các lưu ý, bẫy, bài học mới (đã khử trùng lặp) vào PROJECT-NOTES.md."""
    if not project_notes_path.is_file():
        sys.stderr.write(f"Lỗi: Không tìm thấy {project_notes_path}\n")
        return 0
    content = project_notes_path.read_text(encoding="utf-8")
    seen = _extract_existing_note_texts(content)
    traps, decisions, conventions, _ = _collect_unique_rows(notes, find_next_note_id(content), seen)
    added_count = len(traps) + len(decisions) + len(conventions)
    if added_count == 0:
        print("ℹ️ Không có lưu ý, bẫy hoặc bài học mới cần gộp.")
        return 0
    content = _insert_after_marker(content, "| ID | Ngày | Nguồn | Phạm vi | Lưu ý |\n|---|---|---|---|---|", traps)
    content = _insert_after_marker(content, "| ID | Ngày | Quyết định | ADR |\n|---|---|---|---|", decisions)
    content = _insert_after_marker(content, "## Quy ước phát hiện thêm", conventions, blank="\n\n")
    if not dry_run:
        project_notes_path.write_text(content, encoding="utf-8")
    tag = "🔍 [DRY-RUN] Sẽ gộp" if dry_run else "📝 Đã gộp thành công"
    print(f"{tag} {added_count} mục mới vào PROJECT-NOTES.md")
    return added_count


def run_catalog_builder() -> None:
    """Kích hoạt bộ biên dịch Knowledge Graph để tự động kiểm chuẩn và phân vùng ngữ cảnh."""
    builder_script = ROOT / "scripts" / "build-knowledge-catalog.py"
    if not builder_script.is_file():
        print(f"⚠️ Cảnh báo: Không tìm thấy {builder_script}")
        return
    print("\n🔄 Đang kích hoạt bộ biên dịch Knowledge Graph (11 Validators)...")
    res = subprocess.run([sys.executable, str(builder_script)], capture_output=True, text=True)
    if res.returncode == 0:
        print("✅ Knowledge Graph và Scoped Context đã được cập nhật đồng bộ hoàn hảo!")
    else:
        sys.stderr.write(f"❌ Lỗi biên dịch Knowledge Graph:\n{res.stderr}\n{res.stdout}\n")


def archive_processed_notes(inbox_dir: Path, archive_dir: Path) -> None:
    """Di chuyển các note đã phản tư sang thư mục lưu trữ archive."""
    archive_month = archive_dir / datetime.now(timezone.utc).strftime("%Y-%m")
    archive_month.mkdir(parents=True, exist_ok=True)
    moved_count = 0
    for file_path in inbox_dir.rglob("*.md"):
        if file_path.name.startswith(".") or file_path.name == ".gitkeep":
            continue
        shutil.move(str(file_path), str(archive_month / file_path.name))
        moved_count += 1
    if moved_count > 0:
        try:
            rel_display = archive_month.relative_to(ROOT)
        except ValueError:
            rel_display = archive_month
        print(f"📦 Đã lưu trữ an toàn {moved_count} note vào: {rel_display}/")


def _add_glossary_term(term_str: str, keywords: set[str], ignore_terms: set[str]) -> None:
    """Làm sạch và bổ sung thuật ngữ (cả cụm trong ngoặc đơn) vào tập từ khóa."""
    if not term_str:
        return
    cleaned = re.sub(r"[`*_#]", "", term_str).strip().lower()
    if not cleaned or cleaned.startswith("---") or cleaned in ignore_terms:
        return
    for p in re.findall(r"\(([^)]+)\)", cleaned):
        p_clean = p.strip()
        if p_clean and p_clean not in ignore_terms and len(p_clean) >= 3:
            keywords.add(p_clean)
    no_paren = re.sub(r"\([^)]*\)", "", cleaned).strip()
    if no_paren and no_paren not in ignore_terms and len(no_paren) >= 3:
        keywords.add(no_paren)


def _extract_terms_from_glossary_line(line: str, keywords: set[str], ignore_terms: set[str]) -> None:
    """Trích xuất thuật ngữ từ một dòng đơn lẻ trong domain-glossary.md."""
    if line.startswith("#") and (m := re.match(r"^#{1,4}\s+(?:\d+[\.\)]\s*)?([^\n#]+)", line)):
        _add_glossary_term(m.group(1), keywords, ignore_terms)
        return
    if line.startswith("|") and line.endswith("|"):
        for part in [p.strip() for p in line.split("|")[1:-1]][:2]:
            _add_glossary_term(part, keywords, ignore_terms)
        return
    if m := re.match(r"^(?:[-*]\s+)?\*{1,2}([^:*(\[]+)\*{1,2}\s*:", line):
        _add_glossary_term(m.group(1), keywords, ignore_terms)
        return
    if line.startswith(("- ", "* ")) and (m := re.match(r"^[-*]\s+\*{0,2}([^:*(\[]+)\*{0,2}", line)):
        _add_glossary_term(m.group(1), keywords, ignore_terms)


def extract_domain_keywords_from_glossary(glossary_path: Path) -> set[str]:
    """Trích xuất danh sách thuật ngữ nghiệp vụ từ file domain-glossary.md."""
    if not glossary_path.is_file():
        return set()
    try:
        content = glossary_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return set()
    ignore_terms = {
        "thuật ngữ", "thuat ngu", "định nghĩa", "dinh nghia", "mô tả", "mo ta",
        "tiếng anh", "tieng anh", "viết tắt", "viet tat", "stt", "no", "term",
        "definition", "meaning", "note", "ghi chú", "ghi chu", "ví dụ", "vi du",
        "nghĩa là", "nghia la", "không phải", "khong phai", "tổng quan", "tong quan",
        "mục đích", "muc dich", "phạm vi", "pham vi", "yêu cầu", "yeu cau",
    }
    keywords: set[str] = set()
    for raw in content.splitlines():
        if line := raw.strip():
            _extract_terms_from_glossary_line(line, keywords, ignore_terms)
    return keywords


def _resolve_violation_files(violations_path: Path | None) -> list[Path]:
    """Tìm các file nhật ký vi phạm JSONL (.local/role-violations.jsonl & vi-pham-vai.jsonl)."""
    if violations_path is not None:
        if violations_path.is_dir():
            return [p for name in ("role-violations.jsonl", "vi-pham-vai.jsonl") if (p := violations_path / name).is_file()]
        return [violations_path] if violations_path.is_file() else []
    candidates = [ROOT / ".local" / "role-violations.jsonl", ROOT / ".local" / "vi-pham-vai.jsonl"]
    return [p for p in candidates if p.is_file()]


def _extract_violation_bucket(tool: str, target: str, reason: str) -> str:
    """Nhóm mục tiêu vi phạm thành mẫu chung để phát hiện thao tác lặp."""
    clean = target.strip()
    if tool in ("Read", "Edit", "Write", "Grep", "Glob", "view_file") and "/" in clean:
        parts = [p for p in clean.replace("\\", "/").lstrip("./").split("/") if p]
        if len(parts) >= 2:
            prefix_len = min(3, len(parts) - 1)
            return "/".join(parts[:prefix_len]) + "/*"
        return clean
    if tool in ("Bash", "PowerShell") and clean:
        return " ".join(clean.split()[:2])
    if tool.startswith("mcp__") and clean:
        return f"{tool}:{clean.split()[0][:40]}"
    return (clean or reason or "unknown")[:60]


def _slugify(text: str) -> str:
    """Tạo tên file script gợi ý an toàn từ mẫu lặp."""
    ascii_ish = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (ascii_ish[:28] or "helper").strip("-")


def _suggest_tool_for_violation(role: str, tool: str, bucket: str) -> tuple[str, str]:
    """Sinh tên CLI tool gợi ý và khuyến nghị hành động cho cụm vi phạm lặp."""
    if tool.startswith("mcp__") or "agents/knowledge" in bucket or "vung" in bucket.lower():
        return (
            "scripts/hoi-vai.py",
            f"Vai `{role}` bị chặn `{tool}` trên `{bucket}` nhiều lần -> dùng `scripts/hoi-vai.py` hoặc bọc CLI truy vấn theo vùng.",
        )
    if tool in ("Bash", "PowerShell"):
        slug = _slugify(f"{role}-{bucket}")
        return (
            f"scripts/{slug}.py",
            f"Đóng gói lệnh `{bucket}` thành `scripts/{slug}.py` có kiểm đầu vào sạch và whitelist cho `{role}`.",
        )
    slug = _slugify(f"{role}-{tool}-{bucket}")
    return (
        f"scripts/{slug}.py",
        f"Tách luồng bàn giao/tool cho `{role}` khi thao tác `{tool}` trên `{bucket}` (tránh tự làm sai phạm vi).",
    )


def _analyze_violation_files(files: list[Path], min_occurrences: int) -> list[dict]:
    """Đọc các file JSONL vi phạm và gom cụm lặp >= min_occurrences."""
    buckets: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for fpath in files:
        for line in fpath.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            role = str(rec.get("vai") or rec.get("role") or "unknown")
            tool = str(rec.get("cong_cu") or rec.get("tool") or "unknown")
            target = str(rec.get("muc_tieu") or rec.get("target") or rec.get("command") or "")
            reason = str(rec.get("ly_do") or rec.get("reason") or "")
            buckets[(role, tool, _extract_violation_bucket(tool, target, reason))].append(
                {"target": target, "reason": reason}
            )
    candidates: list[dict] = []
    for idx, ((role, tool, bucket), items) in enumerate(sorted(buckets.items(), key=lambda kv: -len(kv[1])), 1):
        if len(items) < min_occurrences:
            continue
        suggested_tool, rec_text = _suggest_tool_for_violation(role, tool, bucket)
        candidates.append({
            "id": f"TOOL-V{idx:02d}", "source": "role-violations", "pattern": f"{role}:{tool} -> {bucket}",
            "count": len(items), "roles": [role], "tool": tool, "suggested_tool": suggested_tool,
            "recommendation": rec_text, "evidence": [it["target"] or it["reason"] for it in items[:3]],
        })
    return candidates


def _significant_tokens(text: str) -> set[str]:
    """Tách tập từ khóa đặc trưng phục vụ gom cụm các thao tác thủ công lặp trong inbox."""
    tokens = re.findall(r"[a-zA-Z0-9_\u00C0-\u1EF9]{3,}", text.lower())
    return {t for t in tokens if t not in STOPWORDS}


def _cluster_inbox_items(notes: list[dict]) -> list[list[dict]]:
    """Gom các mục bài học/bẫy/quy ước có chung >= 3 từ khóa hoặc trùng nội dung chuẩn hóa."""
    clusters: list[dict] = []
    for note in notes:
        texts = note.get("traps", []) + note.get("lessons", []) + note.get("conventions", [])
        for text in texts:
            toks = _significant_tokens(text)
            if not toks:
                continue
            matched = next(
                (c for c in clusters if len(c["tokens"] & toks) >= min(3, max(2, len(toks)))),
                None,
            )
            entry = {"filename": note.get("filename", "note.md"), "agent": note.get("agent", "N/A"), "text": text}
            if matched:
                matched["items"].append(entry)
                matched["tokens"] |= toks
            else:
                clusters.append({"tokens": set(toks), "items": [entry]})
    return [c["items"] for c in clusters]


def _analyze_inbox_toolification(notes: list[dict], min_occurrences: int) -> list[dict]:
    """Phát hiện các thao tác lặp lại >= min_occurrences trong inbox cần đóng gói thành CLI tool."""
    candidates: list[dict] = []
    for idx, items in enumerate(_cluster_inbox_items(notes), 1):
        if len(items) < min_occurrences:
            continue
        rep_text = items[0]["text"]
        slug = _slugify(rep_text)
        roles = sorted({it["agent"] for it in items if it["agent"] != "N/A"})
        candidates.append({
            "id": f"TOOL-N{idx:02d}", "source": "inbox-notes", "pattern": rep_text[:80],
            "count": len(items), "roles": roles or ["all"], "tool": "manual-workflow",
            "suggested_tool": f"scripts/{slug}.py",
            "recommendation": f"Mẫu lặp {len(items)} lần trong inbox -> đóng gói thành CLI `scripts/{slug}.py` kèm unit test.",
            "evidence": [f"{it['filename']}: {it['text'][:80]}" for it in items[:3]],
        })
    return candidates


def detect_toolification_candidates(
    violations_path: Path | None = None,
    inbox_dir: Path | None = None,
    notes: list[dict] | None = None,
    min_occurrences: int = 2,
) -> list[dict]:
    """Quét `.local/role-violations.jsonl` và `docs/notes/inbox/` để gợi ý CLI tool cho thao tác lặp >= 2 lần."""
    v_files = _resolve_violation_files(violations_path)
    candidates = _analyze_violation_files(v_files, min_occurrences)
    resolved_notes = notes if notes is not None else parse_inbox_notes(inbox_dir or (ROOT / "docs" / "notes" / "inbox"))
    candidates.extend(_analyze_inbox_toolification(resolved_notes, min_occurrences))
    return sorted(candidates, key=lambda c: (-c["count"], c["id"]))


def print_toolification_report(candidates: list[dict]) -> None:
    """In báo cáo đề xuất đóng gói công cụ CLI (toolification) ra stdout."""
    if not candidates:
        print("ℹ️ [TOOLIFICATION] Chưa phát hiện mẫu lặp/chặn quyền >= 2 lần cần đóng gói CLI tool.")
        return
    print(f"\n🛠️ [TOOLIFICATION ANALYZER] Phát hiện {len(candidates)} mẫu lặp >= 2 lần nên đóng gói CLI tool:")
    for cand in candidates:
        roles_str = ", ".join(cand["roles"])
        print(f"  - [{cand['id']}] ({cand['source']}, {cand['count']}x, vai: {roles_str}) -> {cand['suggested_tool']}")
        print(f"    Khuyến nghị: {cand['recommendation']}")


def _lookup_harvest_project(target: str) -> tuple[Path | None, str]:
    """Tra cứu đường dẫn dự án theo id/name/path trong projects.local.json hoặc projects.json."""
    pf = ROOT / "projects.local.json" if (ROOT / "projects.local.json").is_file() else (ROOT / "projects.json")
    if not pf.is_file():
        return None, ""
    try:
        projects = json.loads(pf.read_text(encoding="utf-8")).get("projects", [])
    except Exception:
        return None, ""
    for p in projects:
        p_raw = str(p.get("path", "") or "")
        if not p_raw:
            continue
        p_resolved = Path(p_raw).expanduser().resolve()
        matched = target in (p.get("id"), p.get("name")) or p_resolved == Path(target).expanduser().resolve()
        if matched and p_resolved.is_dir():
            return p_resolved, str(p.get("doc_dir") or "")
    return None, ""


def _resolve_project_context(args: argparse.Namespace) -> tuple[Path, str]:
    """Xác định project_root và doc_dir_name (hỗ trợ cả --harvest từ projects.json)."""
    project_root, doc_dir_name = ROOT, ""
    if args.harvest:
        target = args.harvest.strip()
        found_root, found_doc = _lookup_harvest_project(target)
        if found_root:
            project_root, doc_dir_name = found_root, found_doc
        elif target:
            project_root = Path(target).resolve()
    if not doc_dir_name:
        doc_dir_name = "doc" if ((project_root / "doc" / "notes" / "inbox").is_dir() or (project_root / "doc").is_dir()) else "docs"
    return project_root, doc_dir_name


def _filter_harvest_notes(raw_notes: list[dict], project_root: Path, doc_dir_name: str) -> list[dict]:
    """Lọc bỏ thuật ngữ nghiệp vụ riêng khi harvest từ dự án khác."""
    candidates = [
        project_root / doc_dir_name / "architecture" / "domain-glossary.md",
        project_root / "doc" / "architecture" / "domain-glossary.md",
        project_root / "docs" / "architecture" / "domain-glossary.md",
        project_root / doc_dir_name / "domain-glossary.md",
    ]
    glossary_file = next((f for f in candidates if f.is_file()), None)
    loaded = extract_domain_keywords_from_glossary(glossary_file) if glossary_file else set()
    domain_keywords = sorted({"accounting-service", "iam-service", "j&t", "pancake", "kế toán", "ke toan", "tiền tệ", "đơn hàng", "don hang"} | loaded)
    filtered: list[dict] = []
    for n in raw_notes:
        fn = dict(n)
        for key in ("traps", "lessons", "conventions", "decisions"):
            fn[key] = [item for item in n[key] if not any(dk in item.lower() for dk in domain_keywords)]
        if fn["traps"] or fn["lessons"] or fn["conventions"] or fn["decisions"] or n["skills"]:
            filtered.append(fn)
    print(f"🔍 Bộ lọc phân loại: Đã trích xuất {len(filtered)} bài học kỹ nghệ chung.")
    return filtered


def _find_project_notes_path() -> Path:
    """Tìm vị trí file PROJECT-NOTES.md hợp lệ trong workspace."""
    for rel in ("docs/PROJECT-NOTES.md", "doc/PROJECT-NOTES.md", "doc/notes/PROJECT-NOTES.md"):
        p = ROOT / rel
        if p.is_file():
            return p
    return ROOT / "docs" / "PROJECT-NOTES.md"


def _emit_human_alerts(created_proposals: list[tuple[dict, str]]) -> None:
    """In cảnh báo nổi bật khi có đề xuất chạm Quy tắc Cốt lõi."""
    if not created_proposals:
        return
    print("\n" + "🚨" * 38)
    print("🚨 [CẢNH BÁO BẬC CAO: YÊU CẦU CON NGƯỜI DUYỆT SỬA ĐỔI QUY TẮC]")
    for p_data, p_file in created_proposals:
        print(f"   👉 Đã lập bản đề xuất: {p_file} | Lý do: {p_data['text'][:70]}...")
    print("🚨" * 38 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Harness² Experience Reflector: Tự động học & gợi ý toolification")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ xem trước các bài học sẽ gộp, không ghi file")
    parser.add_argument("--archive", action="store_true", help="Di chuyển các ghi chú đã gộp sang docs/notes/archive/")
    parser.add_argument("--harvest", help="Đường dẫn tới dự án bên ngoài để tự động thu hoạch bài học kỹ nghệ")
    parser.add_argument("--toolify", action="store_true", help="Phân tích & đề xuất CLI tool từ vi phạm/inbox lặp")
    parser.add_argument("--violations-log", help="Đường dẫn file JSONL nhật ký vi phạm quyền/vùng")
    args = parser.parse_args()

    project_root, doc_dir_name = _resolve_project_context(args)
    inbox_dir = project_root / doc_dir_name / "notes" / "inbox"
    archive_dir = project_root / doc_dir_name / "notes" / "archive"
    raw_notes = parse_inbox_notes(inbox_dir)
    notes = _filter_harvest_notes(raw_notes, project_root, doc_dir_name) if args.harvest else raw_notes

    v_path = Path(args.violations_log) if args.violations_log else (project_root / ".local")
    tool_candidates = detect_toolification_candidates(violations_path=v_path, inbox_dir=inbox_dir, notes=notes)
    if args.toolify:
        print_toolification_report(tool_candidates)
        return

    project_notes_path = _find_project_notes_path()
    proposals_dir = ROOT / "docs" / "proposals"
    proposals_dir.mkdir(parents=True, exist_ok=True)
    existing_content = project_notes_path.read_text(encoding="utf-8") if project_notes_path.is_file() else ""
    proposals = detect_core_rule_proposals(notes, existing_content, proposals_dir)
    created = []
    next_pid = find_next_proposal_id(proposals_dir)
    for prop in proposals:
        created.append((prop, generate_human_proposal(prop, proposals_dir, next_pid, dry_run=args.dry_run)))
        next_pid += 1

    update_project_notes(project_notes_path, notes, dry_run=args.dry_run)
    if tool_candidates:
        print_toolification_report(tool_candidates)
    if not args.dry_run:
        run_catalog_builder()
    if args.archive and not args.dry_run and notes:
        archive_processed_notes(inbox_dir, archive_dir)
        idx_script = ROOT / "scripts" / "notes-index.py"
        if idx_script.exists():
            subprocess.run([sys.executable, str(idx_script)], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _emit_human_alerts(created)


if __name__ == "__main__":
    main()
