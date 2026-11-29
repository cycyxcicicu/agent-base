#!/usr/bin/env python3
"""
build-doc-index.py
Bộ sinh mục lục tài liệu dự án theo MỤC ĐÍCH (DOC-INDEX.json & DOC-INDEX.md).

Quét các file .md trong doc/ và docs/ (cùng CLAUDE.md) của các repo con cấp 1, cấp 2.
- Nếu có khối YAML front-matter chuẩn (purpose, read_when, scope, keywords, status, owner_role), trích xuất trực tiếp.
- Nếu có sidecar purpose-bo-sung.json, ưu tiên purpose khai báo từ sidecar và đánh dấu nguồn 'khai-bao'.
- Nếu thiếu, tự suy diễn đề xuất từ tiêu đề, đoạn đầu, đường dẫn và đánh dấu "suy-ra": true ("nguon": "suy-ra").
- Phát hiện tài liệu đã thay thế (status: superseded, STATUS: SUPERSEDED BY, hoặc nằm trong archive/).
- Không ghi đè vào repo nguồn; đường dẫn đầu ra truyền qua tham số.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

IGNORED_DIRS = {
    ".git", "node_modules", "target", "dist", "build",
    ".idea", ".vscode", "__pycache__", ".venv", "venv",
}

SUPERSEDED_RE = re.compile(
    r"(?:status\s*[:=]\s*(?:superseded|thay\s*thế)|superseded\s+by\b|đã\s+thay\s+thế\s+bởi|không\s+dùng\s+để\s+code)",
    re.IGNORECASE,
)


def parse_frontmatter(lines: list[str]) -> tuple[dict[str, Any], int]:
    """Phân tích khối YAML front-matter đơn giản bằng thư viện chuẩn."""
    if not lines or lines[0].strip() != "---":
        return {}, 0

    end_idx = None
    for i in range(1, min(len(lines), 80)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, 0

    fm: dict[str, Any] = {}
    current_key: str | None = None
    for raw in lines[1:end_idx]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_key:
            val = stripped[2:].strip().strip("'\"")
            if not isinstance(fm.get(current_key), list):
                fm[current_key] = []
            if val:
                fm[current_key].append(val)
            continue
        if ":" in stripped:
            k, v = stripped.split(":", 1)
            k = k.strip().lower()
            # Bỏ comment cuối dòng ngoài dấu nháy
            v_clean = v.strip()
            if v_clean and not (v_clean.startswith('"') or v_clean.startswith("'")):
                v_clean = re.sub(r"\s+#.*$", "", v_clean).strip()
            current_key = k
            if v_clean == "":
                fm[k] = []
            elif v_clean.startswith("[") and v_clean.endswith("]"):
                items = [x.strip().strip("'\"") for x in v_clean[1:-1].split(",") if x.strip()]
                fm[k] = items
            else:
                fm[k] = v_clean.strip("'\"")
    return fm, end_idx + 1


def extract_sections(lines: list[str], body_start: int) -> list[dict[str, Any]]:
    """Trích xuất các heading Markdown kèm số dòng (1-based)."""
    sections: list[dict[str, Any]] = []
    in_code = False
    for idx in range(body_start, len(lines)):
        ln = lines[idx].strip()
        if ln.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^(#{1,4})\s+(.+?)\s*#*$", ln)
        if m:
            sections.append({"level": len(m.group(1)), "title": m.group(2).strip(), "line": idx + 1})
    return sections


def infer_purpose_and_read_when(
    rel_path: str,
    lines: list[str],
    body_start: int,
    sections: list[dict[str, Any]],
) -> tuple[str, list[str], list[str], str]:
    """Suy diễn purpose, read_when, keywords, scope từ tiêu đề, đoạn đầu và đường dẫn."""
    title = ""
    if sections:
        title = sections[0]["title"]
    else:
        title = Path(rel_path).stem.replace("-", " ").replace("_", " ")

    # Tìm đoạn mô tả đầu tiên (bỏ qua bảng, code, hr, dòng trống)
    lead = ""
    in_code = False
    for ln in lines[body_start : body_start + 35]:
        s = ln.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s:
            continue
        if s.startswith(("#", "|", "---", "===", "![", "<")):
            continue
        # Bỏ blockquote đánh dấu >
        cleaned = re.sub(r"^>\s*", "", s).strip()
        cleaned = re.sub(r"\*\*(.+?)\*\*", r"\1", cleaned)
        if len(cleaned) >= 15:
            lead = cleaned
            break

    if lead and title and lead.lower() != title.lower():
        purpose = f"{title} — {lead}"
    else:
        purpose = title or f"Tài liệu {Path(rel_path).name}"
    if len(purpose) > 180:
        purpose = purpose[:177].rstrip() + "..."

    # Suy ra read_when từ tiêu đề và các heading chính
    read_when: list[str] = []
    if title:
        read_when.append(f"Tìm hiểu hoặc thực hiện công việc liên quan: {title}")
    for sec in sections[1:4]:
        st = sec["title"]
        if len(st) >= 4 and st not in read_when:
            read_when.append(st)

    # Suy ra scope từ đường dẫn
    parts = Path(rel_path).parts
    if len(parts) >= 2 and parts[0] in ("business", "frontend", "platform"):
        scope = f"{parts[0]}/{parts[1]}"
    elif len(parts) >= 3 and parts[0] == "doc" and parts[1] == "features":
        scope = f"doc/features/{parts[2]}"
    elif len(parts) >= 2 and parts[0] == "doc":
        scope = f"doc/{parts[1]}"
    else:
        scope = parts[0] if parts else "workspace"

    # Suy ra keywords từ tên thư mục/file và tiêu đề
    kw_raw = re.findall(r"[A-Za-z0-9À-ỹ_.\-]{2,}", f"{Path(rel_path).stem} {scope} {title}")
    keywords: list[str] = []
    seen_kw: set[str] = set()
    for tok in kw_raw:
        low = tok.lower().strip(".-_")
        if len(low) < 2 or low in seen_kw or low in ("md", "doc", "docs", "readme"):
            continue
        seen_kw.add(low)
        keywords.append(tok.strip(".-_"))
        if len(keywords) >= 8:
            break

    return purpose, read_when, keywords, scope


def normalize_status(raw_status: str, rel_path: str, head_text: str) -> str:
    """Chuẩn hóa trạng thái thành active | superseded | draft."""
    s = (raw_status or "").strip().lower()
    if s in ("superseded", "thay thế", "thay_the", "deprecated", "cancelled", "canceled", "obsolete"):
        return "superseded"
    if s in ("active", "hien_hanh", "hiện hành"):
        return "active"
    if s in ("draft", "nháp", "wip"):
        return "draft"
    norm_path = rel_path.replace("\\", "/").lower()
    if "/archive/" in f"/{norm_path}" or norm_path.startswith("archive/") or "backup_" in norm_path:
        return "superseded"
    if SUPERSEDED_RE.search(head_text):
        return "superseded"
    return "active"


def process_markdown_file(
    file_path: Path,
    ws_root: Path,
    sidecar_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Đọc 1 file Markdown và trả về mục từ điển chuẩn cho DOC-INDEX."""
    rel_path = file_path.relative_to(ws_root).as_posix()
    text = file_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    fm, body_start = parse_frontmatter(lines)
    sections = extract_sections(lines, body_start)
    head_text = "\n".join(lines[: min(len(lines), 25)])

    sidecar_entry = (sidecar_data or {}).get(rel_path) or {}

    has_fm_purpose = bool(isinstance(fm.get("purpose"), str) and fm["purpose"].strip())
    has_sidecar_purpose = bool(isinstance(sidecar_entry.get("purpose"), str) and sidecar_entry["purpose"].strip())
    has_purpose = has_fm_purpose or has_sidecar_purpose

    inferred_purpose, inferred_rw, inferred_kw, inferred_scope = infer_purpose_and_read_when(
        rel_path, lines, body_start, sections
    )

    if has_fm_purpose:
        purpose = fm["purpose"].strip()
        nguon = "khai-bao"
    elif has_sidecar_purpose:
        purpose = sidecar_entry["purpose"].strip()
        nguon = "khai-bao"
    else:
        purpose = inferred_purpose
        nguon = "suy-ra"

    raw_rw = fm.get("read_when") or sidecar_entry.get("read_when")
    if isinstance(raw_rw, list) and raw_rw:
        read_when = [str(x).strip() for x in raw_rw if str(x).strip()]
    elif isinstance(raw_rw, str) and raw_rw.strip():
        read_when = [raw_rw.strip()]
    else:
        read_when = inferred_rw

    raw_kw = fm.get("keywords") or sidecar_entry.get("keywords")
    if isinstance(raw_kw, list) and raw_kw:
        keywords = [str(x).strip() for x in raw_kw if str(x).strip()]
    elif isinstance(raw_kw, str) and raw_kw.strip():
        keywords = [x.strip() for x in raw_kw.split(",") if x.strip()]
    else:
        keywords = inferred_kw

    raw_scope = fm.get("scope") or sidecar_entry.get("scope")
    if isinstance(raw_scope, list):
        scope = ", ".join(str(x).strip() for x in raw_scope if str(x).strip())
    elif isinstance(raw_scope, str) and raw_scope.strip():
        scope = raw_scope.strip()
    else:
        scope = inferred_scope

    raw_status = str(fm.get("status") or sidecar_entry.get("status") or "")
    status = normalize_status(raw_status, rel_path, head_text)
    superseded_by = str(fm.get("superseded_by") or sidecar_entry.get("superseded_by") or "").strip()
    owner_role = str(fm.get("owner_role") or sidecar_entry.get("owner_role") or "").strip() or "unknown"
    title = sections[0]["title"] if sections else Path(rel_path).stem

    return {
        "path": rel_path,
        "title": title,
        "purpose": purpose,
        "read_when": read_when,
        "scope": scope,
        "keywords": keywords,
        "status": status,
        "superseded_by": superseded_by,
        "owner_role": owner_role,
        "suy-ra": not has_purpose,
        "nguon": nguon,
        "sections": sections[:20],
    }


def discover_default_doc_dirs(ws_root: Path) -> tuple[list[Path], list[Path]]:
    """Tìm doc/, docs/ các repo con cấp 1-2 và CLAUDE.md của các repo con."""
    doc_dirs: list[Path] = []
    extra_files: list[Path] = []

    if (ws_root / "doc").is_dir():
        doc_dirs.append(ws_root / "doc")
    if (ws_root / "docs").is_dir():
        doc_dirs.append(ws_root / "docs")

    for lvl1 in sorted(ws_root.iterdir()):
        if not lvl1.is_dir() or lvl1.name.startswith(".") or lvl1.name in ("doc", "docs") or lvl1.name in IGNORED_DIRS:
            continue
        if (lvl1 / "docs").is_dir():
            doc_dirs.append(lvl1 / "docs")
        if (lvl1 / "CLAUDE.md").is_file():
            extra_files.append(lvl1 / "CLAUDE.md")
        for lvl2 in sorted(lvl1.iterdir()):
            if not lvl2.is_dir() or lvl2.name.startswith(".") or lvl2.name in IGNORED_DIRS:
                continue
            if (lvl2 / "docs").is_dir():
                doc_dirs.append(lvl2 / "docs")
            if (lvl2 / "CLAUDE.md").is_file():
                extra_files.append(lvl2 / "CLAUDE.md")

    return doc_dirs, extra_files


def collect_markdown_files(ws_root: Path, custom_dirs: list[str] | None) -> list[Path]:
    """Thu thập toàn bộ file .md từ các thư mục cấu hình."""
    files: list[Path] = []
    seen: set[Path] = set()

    if custom_dirs:
        scan_dirs = [
            (ws_root / d).resolve() if not Path(d).is_absolute() else Path(d).resolve()
            for d in custom_dirs
        ]
        extra_files: list[Path] = []
    else:
        scan_dirs, extra_files = discover_default_doc_dirs(ws_root)

    for ef in extra_files:
        res = ef.resolve()
        if res.is_relative_to(ws_root) and res not in seen and res.is_file():
            seen.add(res)
            files.append(res)

    for d in scan_dirs:
        if not d.is_dir() or d.is_symlink():
            continue
        for root, dirs, fnames in os.walk(d):
            dirs[:] = sorted(
                sub for sub in dirs
                if sub not in IGNORED_DIRS and not sub.startswith(".") and not (Path(root) / sub).is_symlink()
            )
            for fname in sorted(fnames):
                if not fname.lower().endswith(".md"):
                    continue
                raw_fp = Path(root) / fname
                if raw_fp.is_symlink():
                    continue
                fp = raw_fp.resolve()
                if fp.is_relative_to(ws_root) and fp not in seen:
                    seen.add(fp)
                    files.append(fp)

    files.sort(key=lambda p: p.relative_to(ws_root).as_posix())
    return files


def render_markdown(entries: list[dict[str, Any]], stats: dict[str, int]) -> str:
    """Xuất bảng DOC-INDEX.md dễ đọc cho người và agent."""
    lines = [
        "# Mục Lục Tài Liệu Dự Án Theo Mục Đích (`DOC-INDEX`)",
        "",
        f"> Sinh tự động bởi `build-doc-index.py` · Tổng: **{stats['total']}** tài liệu · "
        f"Hiện hành: **{stats['active']}** · Đã thay thế: **{stats['superseded']}** · "
        f"Có sẵn `purpose`: **{stats['explicit']}** · Suy diễn (`suy-ra: true`): **{stats['inferred']}**.",
        "",
        "| Đường dẫn | Mục đích | Đọc khi nào | Trạng thái |",
        "|---|---|---|---|",
    ]
    for e in entries:
        rw = "; ".join(e["read_when"][:2]) if e["read_when"] else "—"
        purpose_cell = e["purpose"].replace("|", "\\|").replace("\n", " ")
        rw_cell = rw.replace("|", "\\|").replace("\n", " ")
        st_label = e["status"]
        if e["suy-ra"]:
            st_label += " (suy-ra)"
        lines.append(f"| `{e['path']}` | {purpose_cell} | {rw_cell} | `{st_label}` |")
    return "\n".join(lines) + "\n"


def load_sidecar_data(ws_root: Path, sidecar_arg: str | None) -> tuple[dict[str, Any], Path | None]:
    """Tải dữ liệu sidecar mục đích bổ sung nếu có."""
    resolved: Path | None = None
    if sidecar_arg:
        candidate = Path(sidecar_arg)
        if candidate.is_absolute():
            resolved = candidate
        elif (ws_root / candidate).is_file():
            resolved = ws_root / candidate
        elif candidate.is_file():
            resolved = candidate.resolve()
        else:
            resolved = ws_root / candidate
    else:
        default_p = ws_root / "doc" / "purpose-bo-sung.json"
        if default_p.is_file():
            resolved = default_p

    if resolved and resolved.is_file():
        try:
            data = json.loads(resolved.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data, resolved
        except Exception as exc:
            sys.stderr.write(f"Cảnh báo: Không thể nạp sidecar {resolved}: {exc}\n")
    return {}, resolved


def build_index(
    ws_root: Path,
    custom_dirs: list[str] | None = None,
    include_archive: bool = True,
    sidecar_path: str | None = None,
) -> tuple[dict[str, Any], str]:
    """Xây dựng payload JSON và nội dung Markdown cho DOC-INDEX."""
    ws_root = ws_root.resolve()
    sidecar_data, loaded_sidecar_path = load_sidecar_data(ws_root, sidecar_path)
    md_files = collect_markdown_files(ws_root, custom_dirs)
    entries: list[dict[str, Any]] = []
    for fp in md_files:
        entry = process_markdown_file(fp, ws_root, sidecar_data)
        if not include_archive and entry["status"] == "superseded":
            continue
        entries.append(entry)

    stats = {
        "total": len(entries),
        "active": sum(1 for e in entries if e["status"] == "active"),
        "draft": sum(1 for e in entries if e["status"] == "draft"),
        "superseded": sum(1 for e in entries if e["status"] == "superseded"),
        "explicit": sum(1 for e in entries if not e["suy-ra"]),
        "inferred": sum(1 for e in entries if e["suy-ra"]),
    }

    rel_sidecar_str = None
    if loaded_sidecar_path:
        try:
            rel_sidecar_str = loaded_sidecar_path.relative_to(ws_root).as_posix()
        except ValueError:
            rel_sidecar_str = str(loaded_sidecar_path)

    payload = {
        "version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sidecar": rel_sidecar_str,
        "stats": stats,
        "documents": entries,
    }
    md_text = render_markdown(entries, stats)
    return payload, md_text


def main() -> int:
    parser = argparse.ArgumentParser(description="Sinh mục lục tài liệu dự án theo mục đích")
    parser.add_argument("--root", default=".", help="Thư mục gốc workspace cần quét")
    parser.add_argument("--dirs", nargs="*", help="Danh sách thư mục con cần quét (mặc định: doc/ và docs/ các repo)")
    parser.add_argument("--out-json", default="DOC-INDEX.json", help="Đường dẫn file DOC-INDEX.json đầu ra")
    parser.add_argument("--out-md", default="DOC-INDEX.md", help="Đường dẫn file DOC-INDEX.md đầu ra")
    parser.add_argument("--exclude-superseded", action="store_true", help="Loại bỏ tài liệu status=superseded khỏi index")
    parser.add_argument("--check-missing", action="store_true", help="Báo cảnh báo (exit 1) nếu có tài liệu active thiếu khối purpose")
    parser.add_argument("--purpose-sidecar", default=None, help="Đường dẫn file purpose-bo-sung.json (mặc định doc/purpose-bo-sung.json nếu có)")
    args = parser.parse_args()

    ws_root = Path(args.root).resolve()
    if not ws_root.is_dir():
        sys.stderr.write(f"Lỗi: Không tìm thấy thư mục gốc: {args.root}\n")
        return 2

    payload, md_text = build_index(
        ws_root,
        args.dirs,
        include_archive=not args.exclude_superseded,
        sidecar_path=args.purpose_sidecar,
    )

    out_json = Path(args.out_json)
    out_md = Path(args.out_md)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    out_md.write_text(md_text, encoding="utf-8")

    st = payload["stats"]
    print(
        f"Đã sinh DOC-INDEX: {st['total']} tài liệu "
        f"(active={st['active']}, draft={st['draft']}, superseded={st['superseded']}, "
        f"có purpose={st['explicit']}, suy-ra={st['inferred']})."
    )

    if args.check_missing:
        missing_active = [d["path"] for d in payload["documents"] if d["status"] == "active" and d["suy-ra"]]
        if missing_active:
            print(f"Cảnh báo: {len(missing_active)} tài liệu active thiếu khối purpose (đang dùng suy-ra: true).")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
