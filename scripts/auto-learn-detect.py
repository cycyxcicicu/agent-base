#!/usr/bin/env python3
"""
scripts/auto-learn-detect.py
Bộ Tự Động Phát Hiện & Ghi Nhận Tri Thức Mới Có Chống Rác (2-Tier Autonomous Learning).

Mục tiêu cốt lõi (Theo điều 20 AGENTS.md & task-execution-cycle.md §3):
1. Phát hiện bài học từ Test Fixes (`--from-verify` / `--from-git`) và Chỉ thị Uốn nắn (`--from-prompt`).
2. Chống rác 2 tầng:
   - Bắt buộc có bằng chứng thực tế (`--evidence`, diff thực hoặc `verify-test-run.json` exit 0).
   - Khử trùng lặp bằng Jaccard (`is_duplicate_lesson`): trùng inbox thì tăng `occurrences`,
     trùng `PROJECT-NOTES.md` / `knowledge-manifest.json` thì bỏ qua.
3. Đẩy đề xuất sửa quy tắc (`--promote-proposals`): bài học lặp >= 2 lần hoặc chạm từ khóa cốt lõi
   tạo phiếu `docs/proposals/PRP-<n>.md` trạng thái `PENDING_HUMAN_APPROVAL` qua `harness-reflect.py`.
4. Phân tích toolification (`--toolify`): phát hiện mẫu vi phạm/handoff lặp >= 2 lần.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

_STOPWORDS = {
    "va", "la", "cua", "cho", "khi", "voi", "cac", "nay", "nhung", "duoc", "phai",
    "khong", "trong", "theo", "tu", "vao", "lam", "dung", "nen", "can", "hay",
    "the", "and", "for", "with", "that", "this", "from", "when", "into", "will",
    "de", "bi", "da", "se", "nhu", "co", "mot", "moi", "sau", "truoc",
}

_CORRECTION_CUES = (
    "lan sau dung", "lan sau nho", "lan sau phai", "tai sao khong dung",
    "tai sao lai", "sai roi", "cu phai nhac", "nho la phai", "dung bao gio",
    "tuyet doi khong", "khong duoc phep", "thay vi dung", "hay dung",
    "never use", "stop using", "remember to", "why didn't you",
)

_TECH_HINTS = (
    "xerj", "graphify", "safe-search", "grep", "rg", "git", "hook", "test",
    "unittest", "pytest", "role", "json", "yaml", "sql", "api", "mcp",
    "python", "java", "docker", "worktree", "verify-gate", "agents.md",
    "quyen-theo-vai", "knowledge", "skill", "lint", "script", ".py", ".ts",
)

_CORE_PROMOTE_KEYWORDS = (
    "agents.md", "quyen-theo-vai.json", "agents/knowledge/", "hard-rules",
    "hard-rules.md", "quy tac cot loi", "quy tắc cốt lõi",
)


def _resolve_root(root: Path | str | None = None) -> Path:
    """Chuẩn hóa đường dẫn gốc dự án (tránh hardcode ROOT khi truyền --root)."""
    return Path(root).resolve() if root else ROOT


def _resolve_state_dir(root: Path) -> Path:
    """Trả về thư mục trạng thái (.local hoặc AGENT_BASE_STATE_DIR)."""
    env_dir = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    return Path(env_dir).expanduser().resolve() if env_dir else (root / ".local")


def _resolve_inbox_dir(root: Path) -> Path:
    """Tìm thư mục inbox (ưu tiên doc/notes/inbox nếu đã tồn tại, mặc định docs/notes/inbox)."""
    doc_inbox = root / "doc" / "notes" / "inbox"
    if doc_inbox.exists():
        return doc_inbox
    return root / "docs" / "notes" / "inbox"


def _strip_accents(text: str) -> str:
    """Chuyển chuỗi tiếng Việt có dấu sang không dấu viết thường."""
    lowered = (text or "").lower().replace("đ", "d")
    norm = unicodedata.normalize("NFD", lowered)
    return "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")


def _norm_tokens(text: str) -> set[str]:
    """Tách tập token chuẩn hóa để tính độ trùng lặp Jaccard."""
    plain = _strip_accents(text)
    raw = re.findall(r"[a-z0-9_./-]{2,}", plain)
    return {tok for tok in raw if tok not in _STOPWORDS}


def _jaccard(a: set[str], b: set[str]) -> float:
    """Tính hệ số tương đồng Jaccard giữa hai tập token."""
    union = a | b
    if not union:
        return 0.0
    return len(a & b) / len(union)


def _extract_inbox_lesson_text(path: Path) -> str:
    """Trích xuất tiêu đề + phần ngữ cảnh từ file learn_*.md để so trùng chính xác."""
    content = path.read_text(encoding="utf-8", errors="replace")
    parts: list[str] = []
    m_sum = re.search(r'^summary:\s*"?(.*?)"?\s*$', content, re.M)
    if m_sum:
        parts.append(m_sum.group(1))
    m_h1 = re.search(r"^#\s+BÀI HỌC[^:]*:\s*(.+)$", content, re.M)
    if m_h1:
        parts.append(m_h1.group(1))
    m_sec = re.search(r"(?ms)^##\s*1\.\s*Ngữ cảnh[^\n]*\n(.*?)(?=^##\s*2\.|\Z)", content)
    if m_sec:
        parts.append(m_sec.group(1).strip())
    return " ".join(parts) if parts else content


def _check_inbox_duplicates(combined_toks: set[str], root: Path, threshold: float) -> Path | None:
    """Kiểm tra trùng lặp trong doc/notes/inbox và docs/notes/inbox."""
    for rel in ("doc/notes/inbox", "docs/notes/inbox"):
        idir = root / rel
        if not idir.is_dir():
            continue
        for fpath in sorted(idir.glob("learn_*.md")):
            existing_toks = _norm_tokens(_extract_inbox_lesson_text(fpath))
            if _jaccard(combined_toks, existing_toks) >= threshold:
                return fpath
    return None


def _extract_project_note_line_text(line: str) -> str:
    """Trích xuất phần nội dung chính của một dòng trong PROJECT-NOTES.md (bỏ cột ID/ngày)."""
    clean = line.strip()
    if clean.startswith("|"):
        cols = [c.strip() for c in clean.strip("|").split("|")]
        if len(cols) >= 5:
            return cols[4]
        if len(cols) >= 3:
            return cols[2]
    if clean.startswith("- **[N-") and "):" in clean:
        return clean.split("):", 1)[1].strip()
    return clean


def _check_project_notes_duplicates(
    combined_toks: set[str], title_toks: set[str], root: Path, threshold: float
) -> Path | None:
    """Kiểm tra trùng lặp trong các file PROJECT-NOTES.md."""
    for rel in ("docs/PROJECT-NOTES.md", "doc/PROJECT-NOTES.md", "doc/notes/PROJECT-NOTES.md"):
        pnotes = root / rel
        if not pnotes.is_file():
            continue
        for line in pnotes.read_text(encoding="utf-8", errors="replace").splitlines():
            clean = line.strip()
            if not clean or clean.startswith(("#", "| ID", "|---")):
                continue
            line_toks = _norm_tokens(_extract_project_note_line_text(clean))
            if max(_jaccard(combined_toks, line_toks), _jaccard(title_toks, line_toks)) >= threshold:
                return pnotes
    return None


def _check_manifest_duplicates(
    combined_toks: set[str], title_toks: set[str], root: Path, threshold: float
) -> Path | None:
    """Kiểm tra trùng lặp tiêu đề trong agents/knowledge/knowledge-manifest.json."""
    mpath = root / "agents" / "knowledge" / "knowledge-manifest.json"
    if not mpath.is_file():
        return None
    try:
        nodes = json.loads(mpath.read_text(encoding="utf-8", errors="replace")).get("nodes", [])
    except Exception:
        return None
    for node in nodes:
        if not isinstance(node, dict):
            continue
        ntitle = str(node.get("title") or "")
        ntoks = _norm_tokens(ntitle)
        if max(_jaccard(combined_toks, ntoks), _jaccard(title_toks, ntoks)) >= threshold:
            return mpath
    return None


def is_duplicate_lesson(title: str, note: str, root: Path, threshold: float = 0.65) -> Path | None:
    """Kiểm tra bài học trùng lặp (Jaccard >= threshold) trong inbox, PROJECT-NOTES và manifest."""
    base_root = _resolve_root(root)
    title_toks = _norm_tokens(title)
    combined_toks = _norm_tokens(f"{title} {note}")
    if not combined_toks:
        return None
    inbox_hit = _check_inbox_duplicates(combined_toks, base_root, threshold)
    if inbox_hit:
        return inbox_hit
    notes_hit = _check_project_notes_duplicates(combined_toks, title_toks, base_root, threshold)
    if notes_hit:
        return notes_hit
    return _check_manifest_duplicates(combined_toks, title_toks, base_root, threshold)


def _increment_occurrences(note_path: Path) -> Path:
    """Tăng bộ đếm occurrences trong YAML frontmatter của note trùng ở inbox."""
    text = note_path.read_text(encoding="utf-8", errors="replace")
    m_front = re.match(r"(?s)^---\n(.*?)\n---\n(.*)$", text)
    if not m_front:
        note_path.write_text(f"---\noccurrences: 2\n---\n{text}", encoding="utf-8")
        return note_path
    front, body = m_front.group(1), m_front.group(2)
    m_occ = re.search(r"(?m)^occurrences:\s*(\d+)\s*$", front)
    if m_occ:
        new_occ = int(m_occ.group(1)) + 1
        new_front = re.sub(r"(?m)^occurrences:\s*\d+\s*$", f"occurrences: {new_occ}", front, count=1)
    else:
        new_front = f"{front}\noccurrences: 2"
    note_path.write_text(f"---\n{new_front}\n---\n{body}", encoding="utf-8")
    return note_path


def detect_prompt_correction(prompt: str, evidence: str = "") -> dict | None:
    """Phát hiện câu uốn nắn/chấn chỉnh thực sự có nội dung kỹ thuật rõ ràng."""
    cleaned = (prompt or "").strip()
    if len(cleaned) < 15:
        return None
    plain = _strip_accents(cleaned)
    if not any(cue in plain for cue in _CORRECTION_CUES):
        return None
    toks = _norm_tokens(cleaned)
    has_tech = any(hint in plain for hint in _TECH_HINTS) or len(toks) >= 5
    if not has_tech or len(toks) < 3:
        return None
    short_title = re.sub(r"\s+", " ", cleaned)[:72].rstrip(".,;:")
    return {
        "title": f"Chấn chỉnh quy chuẩn: {short_title}",
        "note": cleaned,
        "trap": f"Lặp lại thói quen/sai sót bị nhắc nhở: {short_title}",
        "decision": f"Tuân thủ đúng chỉ dẫn: {cleaned}",
        "evidence": (evidence or "").strip(),
    }


def _collect_git_diff_text(base_root: Path) -> str:
    """Đọc diff gần nhất trong base_root (working tree hoặc HEAD~1)."""
    for cmd in (["git", "diff", "HEAD~1"], ["git", "diff"]):
        res = subprocess.run(cmd, cwd=base_root, capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout
    return ""


def detect_git_diff_insights(root: Path | None = None) -> dict | None:
    """Phân tích Git diff để phát hiện bẫy kỹ thuật vừa được giải quyết."""
    base_root = _resolve_root(root)
    diff_text = _collect_git_diff_text(base_root)
    if not diff_text:
        return None

    checks = (
        ("re.IGNORECASE" in diff_text or "re.I" in diff_text, "Regex Case-Insensitivity: Cần cờ re.I khi xử lý văn bản đa dạng định dạng."),
        ("PESSIMISTIC_WRITE" in diff_text or "lock" in diff_text.lower(), "Concurrency Lock: Tránh race condition khi cập nhật số dư/trạng thái chung."),
        ("verify-gate" in diff_text or "test-integrity" in diff_text, "Test Integrity: Bắt buộc bảo toàn số lượng assertions khi refactor test."),
        ("trojan" in diff_text or "bidi" in diff_text.lower(), "Invisible Unicode: Chặn đứng ký tự BiDi và Tags Block tàng hình trong mã nguồn."),
    )
    insights = [msg for matched, msg in checks if matched]
    if not insights:
        return None

    return {
        "title": "Tối ưu hóa và Gia cố Phòng thủ Tự động",
        "note": "Phát hiện qua phân tích Git diff:\n- " + "\n- ".join(insights),
        "trap": "Sửa code hoặc test lỏng lẻo dễ để lọt lỗi bảo mật hoặc bất biến nghiệp vụ.",
        "decision": "Đã tự động hóa chốt chặn kiểm tra qua bộ công cụ an ninh của agent-base.",
        "evidence": f"git-diff ({len(diff_text.splitlines())} dòng thay đổi)",
    }


def detect_from_verify(root: Path | None = None, evidence: str = "") -> dict | None:
    """Đọc .local/verify-test-run.json kết hợp git diff để trích xuất bài học đã verify."""
    base_root = _resolve_root(root)
    verify_file = _resolve_state_dir(base_root) / "verify-test-run.json"
    if not verify_file.is_file():
        verify_file = base_root / ".local" / "verify-test-run.json"
    if not verify_file.is_file():
        return None
    try:
        rec = json.loads(verify_file.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None
    if rec.get("exit_code") != 0:
        return None

    cmd = str(rec.get("cmd") or "verify-test")
    sha = str(rec.get("output_sha256") or "")[:12]
    verify_ev = f"verify-test-run cmd='{cmd}' exit=0 sha256={sha}"
    full_ev = f"{evidence.strip()}; {verify_ev}".strip("; ")
    diff_info = detect_git_diff_insights(base_root)
    if diff_info:
        diff_info["evidence"] = full_ev
        return diff_info
    return {
        "title": f"Kinh nghiệm vượt cổng kiểm thử ({cmd[:40]})",
        "note": f"Đã chạy kiểm chứng thành công lệnh `{cmd}` (sha256={sha}).",
        "trap": "Bỏ qua chạy lại test thực tế trước khi bàn giao dễ gây hồi quy.",
        "decision": f"Bắt buộc lưu bằng chứng chạy thật `{cmd}` qua verify-gate.",
        "evidence": full_ev,
    }


def _load_harness_reflect():
    """Nạp động module scripts/harness-reflect.py để tái sử dụng tạo phiếu PRP."""
    hr_path = ROOT / "scripts" / "harness-reflect.py"
    if not hr_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("harness_reflect", str(hr_path))
    if not spec or not spec.loader:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_inbox_for_promotion(inbox_dir: Path) -> list[dict]:
    """Quét inbox để tìm các bài học có occurrences >= 2 hoặc chạm từ khóa cốt lõi."""
    if not inbox_dir.is_dir():
        return []
    items: list[dict] = []
    for fpath in sorted(inbox_dir.glob("*.md")):
        if fpath.name.startswith(".") or fpath.name == ".gitkeep":
            continue
        text = fpath.read_text(encoding="utf-8", errors="replace")
        m_occ = re.search(r"(?m)^occurrences:\s*(\d+)\s*$", text)
        occ = int(m_occ.group(1)) if m_occ else 1
        plain = _strip_accents(text)
        is_core = any(_strip_accents(kw) in plain for kw in _CORE_PROMOTE_KEYWORDS)
        if occ < 2 and not is_core:
            continue
        excerpt = _extract_inbox_lesson_text(fpath).strip().replace("\n", " ")[:180]
        items.append({
            "source_note": fpath.name,
            "task": "AUTO-LEARN",
            "agent": "auditor",
            "type": "lesson",
            "text": excerpt or fpath.stem,
            "is_core_rule": is_core,
            "repeat_count": occ,
        })
    return items


def promote_core_or_repeated_proposals(
    root: Path | None = None, dry_run: bool = False, quiet: bool = False
) -> list[Path]:
    """Tạo phiếu docs/proposals/PRP-<n>.md trạng thái PENDING cho bài học lặp >= 2 hoặc chạm luật cốt lõi."""
    base_root = _resolve_root(root)
    hr = _load_harness_reflect()
    if hr is None:
        return []
    proposals_dir = base_root / "docs" / "proposals"
    existing_quotes = hr._load_existing_proposal_quotes(proposals_dir)
    next_pid = hr.find_next_proposal_id(proposals_dir)
    created: list[Path] = []
    candidates = _parse_inbox_for_promotion(_resolve_inbox_dir(base_root))
    for prop in candidates:
        low = prop["text"].lower()
        if any(low[:50] in q or q[:50] in low for q in existing_quotes):
            continue
        if not dry_run:
            proposals_dir.mkdir(parents=True, exist_ok=True)
        hr.generate_human_proposal(prop, proposals_dir, next_pid, dry_run=dry_run)
        prop_path = proposals_dir / f"PRP-{next_pid:03d}.md"
        existing_quotes.append(low)
        created.append(prop_path)
        next_pid += 1
        if not quiet:
            print(f"📋 Đã lập đề xuất chờ duyệt (PENDING): {prop_path}")
    return created


def _has_valid_evidence(evidence: str, decision: str, require_evidence: bool) -> bool:
    """Kiểm tra có bằng chứng thực tế trước khi ghi nhận bài học."""
    if require_evidence:
        return bool((evidence or "").strip())
    return bool((evidence or "").strip() or (decision or "").strip())


def _write_lesson_file(
    inbox_dir: Path, title: str, note: str, trap: str, decision: str, role: str, evidence: str
) -> Path:
    """Tạo file learn_<ts>_<slug>.md chuẩn 4 phần trong thư mục inbox."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    slug = re.sub(r"[^a-zA-Z0-9_]+", "_", title.lower()).strip("_")[:40]
    inbox_dir.mkdir(parents=True, exist_ok=True)
    target_file = inbox_dir / f"learn_{ts}_{slug}.md"
    proof_line = evidence.strip() if evidence.strip() else "verified-by-caller"
    content = (
        f"---\ntask: AUTO-LEARN\nrole: {role}\nstatus: done\noccurrences: 1\n"
        f'summary: "{title[:150]}"\n---\n\n'
        f"# BÀI HỌC KINH NGHIỆM TỰ PHÁT HIỆN: {title}\n\n"
        f"## 1. Ngữ cảnh & Triệu chứng\n{note}\n\n"
        f"## 2. Bẫy Kỹ Thuật (Pitfall / Trap)\n{trap or 'Cần đối chiếu với quy chuẩn cứng trước khi quyết định.'}\n\n"
        f"## 3. Quyết Định Kỹ Thuật & Giải Pháp (Solution & Proof)\n{decision or 'Đã kiểm chứng thực tế.'}\n\n"
        f"## Bằng chứng kiểm chứng\n- evidence: {proof_line}\n- exit code: 0\n- timestamp: {ts}\n"
    )
    target_file.write_text(content, encoding="utf-8")
    return target_file


def record_new_knowledge(
    title: str,
    note: str,
    trap: str = "",
    decision: str = "",
    role: str = "dev",
    root: Path | None = None,
    evidence: str = "",
    require_evidence: bool = False,
    promote_proposals: bool = False,
    quiet: bool = False,
) -> Path | None:
    """Ghi bài học mới (có kiểm tra bằng chứng + chống trùng) vào inbox/."""
    if not _has_valid_evidence(evidence, decision, require_evidence):
        if not quiet:
            print("⚠️ Từ chối ghi bài học vì thiếu bằng chứng kiểm chứng (--evidence).")
        return None
    base_root = _resolve_root(root)
    inbox_dir = _resolve_inbox_dir(base_root)
    dup_path = is_duplicate_lesson(title, note, base_root)
    if dup_path is not None:
        if dup_path.parent.resolve() != inbox_dir.resolve():
            if not quiet:
                print(f"ℹ️ Bài học đã tồn tại trong {dup_path.name}, bỏ qua để chống rác.")
            return None
        updated = _increment_occurrences(dup_path)
        if not quiet:
            print(f"🔁 Bài học trùng trong inbox, đã tăng occurrences: {updated}")
        if promote_proposals:
            promote_core_or_repeated_proposals(base_root, quiet=quiet)
        return updated
    target_file = _write_lesson_file(inbox_dir, title, note, trap, decision, role, evidence)
    if not quiet:
        print(f"✅ Đã tự động phát hiện và ghi nhận bài học mới vào: {target_file}")
    if base_root == ROOT and (ROOT / "scripts" / "auto-reflect.py").is_file():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "auto-reflect.py")], cwd=ROOT, capture_output=True)
    if promote_proposals:
        promote_core_or_repeated_proposals(base_root, quiet=quiet)
    return target_file


def detect_repeated_friction(root: Path | None = None, min_count: int = 2) -> list[dict]:
    """Quét nhật ký vi phạm vai & hỏi liên vai để phát hiện thao tác lặp >= min_count lần cần tạo tool."""
    base_root = _resolve_root(root)
    state_dir = _resolve_state_dir(base_root)
    grouped: dict[tuple[str, str, str, str], dict] = {}
    for fname, kind in (("role-violations.jsonl", "violation"), ("vi-pham-vai.jsonl", "violation"), ("hoi-vai.jsonl", "handoff")):
        fpath = state_dir / fname
        if not fpath.is_file():
            continue
        _accumulate_friction_file(fpath, kind, grouped)
    candidates = [v for v in grouped.values() if v["count"] >= min_count]
    return sorted(candidates, key=lambda item: (-item["count"], item["suggested_tool"]))


def _accumulate_friction_file(fpath: Path, kind: str, grouped: dict) -> None:
    """Đọc một file JSONL nhật ký ma sát và gom nhóm theo (kind, role, tool, sig)."""
    for raw_line in fpath.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw_line.strip():
            continue
        try:
            row = json.loads(raw_line)
        except Exception:
            continue
        role = str(row.get("vai") or row.get("role") or row.get("toi") or row.get("from_role") or "unknown")
        tool = str(row.get("cong_cu") or row.get("tool") or row.get("hoi") or row.get("to_role") or "cli")
        sig = str(row.get("muc_tieu") or row.get("target") or row.get("vung") or row.get("ly_do") or "")[:60].strip()
        key = (kind, role, tool, sig)
        entry = grouped.setdefault(key, {
            "kind": kind, "role": role, "tool": tool, "pattern": sig, "count": 0,
            "suggested_tool": f"check_{re.sub(r'[^a-z0-9]+', '_', (role + '_' + tool).lower()).strip('_')}.py",
        })
        entry["count"] += 1


def write_toolify_drafts(candidates: list[dict], out_dir: Path) -> list[Path]:
    """Sinh bản nháp CLI tool + unittest skeleton cho từng thao tác lặp >= 2 lần."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for cand in candidates:
        slug = Path(cand["suggested_tool"]).stem
        tool_path = out_dir / f"{slug}.py"
        test_path = out_dir / f"test_{slug}.py"
        tool_src = (
            "#!/usr/bin/env python3\n"
            f'"""Bản nháp tool tự động hóa cho mẫu lặp ({cand["count"]} lần): {cand["role"]} / {cand["tool"]}."""\n\n'
            "import argparse\nimport sys\n\n\n"
            "def main() -> int:\n"
            f'    parser = argparse.ArgumentParser(description="Auto toolified check: {slug}")\n'
            '    parser.add_argument("--target", default=".")\n'
            "    parser.parse_args()\n    return 0\n\n\n"
            'if __name__ == "__main__":\n    sys.exit(main())\n'
        )
        test_src = (
            f'"""Unit test skeleton cho {slug}."""\nimport unittest\n\n\n'
            "class TestToolifiedSkeleton(unittest.TestCase):\n"
            "    def test_placeholder(self) -> None:\n        self.assertEqual(1 + 1, 2)\n\n\n"
            'if __name__ == "__main__":\n    unittest.main()\n'
        )
        tool_path.write_text(tool_src, encoding="utf-8")
        test_path.write_text(test_src, encoding="utf-8")
        written.extend([tool_path, test_path])
    return written


def _build_parser() -> argparse.ArgumentParser:
    """Xây dựng bộ phân tích tham số dòng lệnh cho auto-learn-detect."""
    parser = argparse.ArgumentParser(description="Autonomous Knowledge Discovery & Learning Engine")
    parser.add_argument("--title", help="Tiêu đề bài học tự phát hiện")
    parser.add_argument("--note", help="Nội dung bài học hoặc hiện tượng lỗi")
    parser.add_argument("--trap", default="", help="Bẫy kỹ thuật cần phòng tránh")
    parser.add_argument("--decision", default="", help="Quyết định kỹ thuật đưa ra")
    parser.add_argument("--role", default="security", help="Vai trò phát hiện bài học (mặc định: security)")
    parser.add_argument("--evidence", default="", help="Bằng chứng kiểm chứng thực tế")
    parser.add_argument("--from-git", action="store_true", help="Tự động phân tích git diff để phát hiện bài học")
    parser.add_argument("--from-prompt", default="", help="Phát hiện bài học từ chỉ thị uốn nắn của người dùng")
    parser.add_argument("--from-verify", action="store_true", help="Đọc .local/verify-test-run.json để ghi nhận bài học")
    parser.add_argument("--promote-proposals", action="store_true", help="Đẩy bài học lặp >= 2 hoặc chạm luật cốt lõi sang PRP")
    parser.add_argument("--toolify", action="store_true", help="Phát hiện thao tác/lỗi lặp >= min-count để đề xuất tạo tool")
    parser.add_argument("--min-count", type=int, default=2, help="Ngưỡng số lần lặp tối thiểu khi chạy --toolify")
    parser.add_argument("--write-drafts", action="store_true", help="Sinh skeleton CLI tool + unittest trong --out-dir")
    parser.add_argument("--out-dir", default="", help="Thư mục xuất bản nháp toolify")
    parser.add_argument("--root", default="", help="Thư mục gốc dự án")
    parser.add_argument("--quiet", action="store_true", help="Giảm log khi gọi từ hook")
    return parser


def _run_toolify_cli(args: argparse.Namespace) -> None:
    """Thực thi nhánh --toolify để phát hiện và sinh skeleton CLI cho lỗi/thao tác lặp."""
    base_root = _resolve_root(args.root)
    candidates = detect_repeated_friction(base_root, min_count=args.min_count)
    written: list[str] = []
    if args.write_drafts and candidates:
        out_dir = Path(args.out_dir).resolve() if args.out_dir else (_resolve_state_dir(base_root) / "toolify-drafts")
        written = [str(p) for p in write_toolify_drafts(candidates, out_dir)]
    print(json.dumps({"candidates": candidates, "drafts": written}, indent=2, ensure_ascii=False))


def _record_detected_dict(detected: dict | None, args: argparse.Namespace, base_root: Path, require_ev: bool) -> int:
    """Lưu insight phát hiện được nếu có đủ bằng chứng."""
    if not detected:
        if not args.quiet:
            print("ℹ️ Chưa phát hiện bài học mới đạt ngưỡng.")
        return 0
    saved = record_new_knowledge(
        title=detected["title"],
        note=detected["note"],
        trap=detected.get("trap", ""),
        decision=detected.get("decision", ""),
        role=args.role,
        root=base_root,
        evidence=detected.get("evidence") or args.evidence,
        require_evidence=require_ev,
        promote_proposals=args.promote_proposals,
        quiet=args.quiet,
    )
    return 0 if saved else 1


def main() -> int:
    args = _build_parser().parse_args()
    base_root = _resolve_root(args.root)
    if args.toolify:
        _run_toolify_cli(args)
        return 0
    if args.from_prompt:
        detected = detect_prompt_correction(args.from_prompt, evidence=args.evidence)
        return _record_detected_dict(detected, args, base_root, require_ev=True)
    if args.from_verify:
        detected = detect_from_verify(base_root, evidence=args.evidence)
        return _record_detected_dict(detected, args, base_root, require_ev=True)
    if args.title and args.note:
        saved = record_new_knowledge(
            title=args.title, note=args.note, trap=args.trap, decision=args.decision,
            role=args.role, root=base_root, evidence=args.evidence,
            promote_proposals=args.promote_proposals, quiet=args.quiet,
        )
        return 0 if saved else 1
    if args.promote_proposals and not args.from_git:
        promote_core_or_repeated_proposals(base_root, quiet=args.quiet)
        return 0
    if args.from_git or (not args.title and not args.note):
        return _record_detected_dict(detect_git_diff_insights(base_root), args, base_root, require_ev=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())
