#!/usr/bin/env python3
"""scripts/knowledge-hook.py

Bộ Định Tuyến Tri Thức & Công Cụ 4-trong-1 (UserPromptSubmit / PreInvocation / --task-card):
1. Tài liệu Active của Dự án nối (`doc/DOC-INDEX.json` / `docs/DOC-INDEX.json`), kiểm stale.
2. Tri thức Hub ưu tiên `vung_doc` của vai hiện tại + Inline Micro-Digest (3-5 gạch đầu dòng).
3. Hot/Cold Skills (`skills_bat_buoc` + `skill-router.py` + `skill-graph.json`).
4. CLI Tool Router (`agents/tool-catalog.json`).
5. Bắt tín hiệu uốn nắn (non-blocking) gọi `auto-learn-detect.py --from-prompt`.
Trần ngân sách: <= 1.200 tokens và < 1.500 ký tự; im lặng tuyệt đối với câu giao tiếp thường.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CURRENT_DIR = Path(__file__).resolve().parent
SCRIPT_HUB_ROOT = CURRENT_DIR.parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

try:
    from knowledge_pointer import outline_with_pointers, format_pointer, resolve_state_dir as _kp_resolve_state_dir
except ImportError:
    def outline_with_pointers(text: str, rel_path: str = "", max_headings: int = 8):
        lines = text.splitlines()
        heads = [re.sub(r"^#+\s*", "", ln).strip() for ln in lines if ln.startswith("## ")][:max_headings]
        return (lines[0][:140] if lines else ""), [{"title": h, "pointer": rel_path} for h in heads], [f"{h} ({rel_path})" for h in heads]

    def format_pointer(rel_path: str, start_line: int, end_line: int) -> str:
        return f"{rel_path.replace(chr(92), '/')}:{start_line}-{end_line}"

    _kp_resolve_state_dir = None

MAX_KNOWLEDGE_HITS = 2
MAX_SKILL_HITS = 2
MAX_BUDGET_TOKENS = 1200
MAX_OUTPUT_CHARS = 1380
MIN_KNOWLEDGE_SCORE = 300  # đo bằng tools/evals/do-goi-y.py trước khi đổi
MIN_FALLBACK_SCORE = 180  # thang điểm của đường dự phòng (không có agent_core) khác đường chính
MIN_STRONG_TOKENS = 2
KNOWLEDGE_RELATIVE_SCORE = 0.5
MIN_SKILL_SCORE = 0.5
SESSION_WINDOW_SEC = 7200
STRONG_FIELDS = ("id", "title", "keywords", "headings", "summary")

GENERIC_SKILL_FILTER_TOKENS = {
    "file", "code", "text", "line", "repo", "project", "folder",
    "sua", "loi", "fix", "bug", "nay", "cho", "trong", "giup", "toi",
    "cac", "mot", "nhung", "lam", "chay", "lenh", "xem", "tim",
}
FALLBACK_GENERIC_TOKENS = GENERIC_SKILL_FILTER_TOKENS | {
    "xin", "chao", "ban", "nhe", "nha", "oi", "hom", "tiep", "tuc", "di", "ok", "cam", "on",
    "git", "status", "chinh", "ta", "cua", "va", "la", "de", "khi", "voi", "nao", "thi", "bi",
    "duoc", "ve", "tu", "da", "se", "nhu", "co", "can", "phai", "hay", "nen", "ra", "vao",
    "tren", "duoi", "cung", "rat", "hon", "the", "khong", "minh", "gi", "sao", "dung", "cai",
    "theo", "chi", "mau", "that", "khac", "thuc", "hien", "ma", "thoi", "xong", "roi", "chua",
    "dau", "day", "kia", "chu", "nua", "thu", "hoi", "noi", "bao", "nho", "quen", "biet",
    "hieu", "viec", "ha", "uh", "um", "cu", "lai", "kiem", "tra", "cau", "doan", "van",
    "trien", "khai", "not", "moi", "nhat", "buoi", "sang", "chieu", "vui", "khoe", "alo",
    "con", "luu", "den", "het", "sot", "bo", "thieu", "nhac", "xac", "them", "vua", "truoc",
    "sau", "luc", "dang", "chac", "chan", "may", "nguoi", "hien", "tai", "tuong", "ung",
    "ap", "tri", "thuc", "loi", "sai", "chuan", "chi", "nhi", "ay", "vay", "lan", "no",
}
CORRECTION_SIGNALS = ("lần sau đừng", "lan sau dung", "cứ phải nhắc", "cu phai nhac", "sai rồi", "sai roi", "tại sao không dùng", "tai sao khong dung", "nhớ là phải", "nho la phai")

_PLAYBOOK_BUG_RE = re.compile(
    r"\b(?:bug|fix|crash|exception|stacktrace|500|400|fail|lỗi(?!\s+chính\s+tả)|loi(?!\s+chinh\s+ta))\b",
    re.IGNORECASE,
)
_PLAYBOOK_ANALYZE_RE = re.compile(
    r"\b(?:phân\s+tích|phan\s+tich|thiết\s+kế|thiet\s+ke|review|đối\s+chiếu|doi\s+chieu|spec|schema|kiến\s+trúc|kien\s+truc)\b",
    re.IGNORECASE,
)
_PLAYBOOK_CODE_RE = re.compile(
    r"\b(?:implement|migration|liquibase|thêm\s+chức\s+năng|them\s+chuc\s+nang|viết\s+api|viet\s+api|sửa\s+code|sua\s+code)\b",
    re.IGNORECASE,
)
_PLAYBOOK_QA_RE = re.compile(
    r"\b(?:test\s*case|testlink|uat|kiểm\s+thử|kiem\s+thu|e2e|integration\s+test|unit\s+test|qa\s+(?:test|check|verify|soi|kiểm))\b",
    re.IGNORECASE,
)
_PLAYBOOK_REVIEW_RE = re.compile(
    r"\b(?:code\s+review|review\s+(?:code|pr|mr|diff|nhánh|nhanh)|duyệt\s+(?:code|pr|mr)|duyet\s+(?:code|pr|mr))\b",
    re.IGNORECASE,
)
_PLAYBOOK_REFACTOR_RE = re.compile(
    r"\b(?:refactor|dọn\s+nợ|don\s+no|tối\s+giản|toi\s+gian|simplify|mã\s+chết|ma\s+chet)\b",
    re.IGNORECASE,
)
_PLAYBOOK_RELEASE_RE = re.compile(
    r"\b(?:bàn\s+giao|ban\s+giao|release|phát\s+hành|phat\s+hanh|tạo\s+mr|tao\s+mr|mantis|launch\s+gate)\b",
    re.IGNORECASE,
)


def _read_project_xerj_prefix(project_root: Path) -> str:
    """Đọc XERJ prefix từ .agentbase/project.json (nếu có)."""
    cfg_path = project_root / ".agentbase" / "project.json"
    if not cfg_path.is_file():
        return ""
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        return str(data.get("prefix") or "").strip()
    except Exception:
        return ""


def _detect_workflow_playbook(prompt: str, project_root: Path) -> str:
    """Trả về playbook bắt buộc phối hợp XERJ + Graphify + Architecture Graph cho Bug / Phân tích / Code."""
    prefix = _read_project_xerj_prefix(project_root) or "<prefix>"
    has_arch_graph = (project_root / "engineering-knowledge" / "scripts" / "graph.py").is_file()
    has_proj_graph = any(
        (project_root / rel).is_file()
        for rel in ("doc/architecture/project-graph.json", "docs/architecture/project-graph.json")
    )
    if has_arch_graph:
        arch_hint = "; liên service->graph.py impact/check-seams"
    elif has_proj_graph:
        arch_hint = "; API/Entity/Feign->project-graph.json"
    else:
        arch_hint = ""
    if _PLAYBOOK_BUG_RE.search(prompt):
        return (
            f"[PLAYBOOK BUG] 1) Symbol/dòng code->xerj_def/xerj_search(prefix={prefix}); "
            f"luồng gọi hàm->graphify(neighbors/path){arch_hint}; "
            "2) Đọc code/SQL/log thật (TRUTH.md); 3) Red->Root cause->Fix->Green."
        )
    if _PLAYBOOK_QA_RE.search(prompt):
        return (
            "[PLAYBOOK QA] 1) Đọc skill khớp việc (testlink-qa-writing/qa-web/springboot-tdd) + `knowledge.py query --role qa`; "
            f"2) Kiểm 3 lớp: DB/API thật -> đối chiếu TRUTH.md/User -> Chrome DevTools (Console=0); "
            "3) Sai lệch -> sinh phiếu `lesson-draft.py`."
        )
    if _PLAYBOOK_REVIEW_RE.search(prompt):
        return (
            "[PLAYBOOK REVIEW] 1) Đọc skill open-code-review + luật ngôn ngữ (agents/knowledge/review-rules/); "
            f"2) Dùng graphify(get_pr_impact/neighbors) + xerj(prefix={prefix}) soi ảnh hưởng; "
            "3) Phân loại Blocking vs Non-Blocking, cấm tự review code mình."
        )
    if _PLAYBOOK_REFACTOR_RE.search(prompt):
        return (
            "[PLAYBOOK REFACTOR] 1) Đọc skill simplify-codebase + ub-mode + ponytail-debt; "
            f"2) Dùng graphify(god_nodes/impact) + xerj(prefix={prefix}) kiểm chứng không xóa nhầm symbol; "
            "3) Test xanh trước & sau khi rút gọn."
        )
    if _PLAYBOOK_RELEASE_RE.search(prompt):
        return (
            "[PLAYBOOK RELEASE/HANDOVER] 1) Đọc skill delivery-handover-gdt / ship-gdt + careful; "
            "2) Chạy verify-gate / check-workspace-gates / launch-gate.py; "
            "3) Đủ bằng chứng QA 3 lớp & TestLink trước khi chốt Mantis/MR."
        )
    if _PLAYBOOK_ANALYZE_RE.search(prompt):
        return (
            "[PLAYBOOK PHÂN TÍCH] 1) Đọc TRUTH.md + Code/SQL/Ảnh gốc; "
            f"2) Reuse-first (graphify+xerj prefix={prefix}{arch_hint}), thiếu tri thức thì search web hệ thống lớn; "
            "3) Chốt tài liệu/phương án phải có phản biện đa vai (BA/User + Architect/DB + QA soi UAT & lỗi tài liệu) + `signoff-gate.py`."
        )
    if _PLAYBOOK_CODE_RE.search(prompt):
        return (
            f"[PLAYBOOK CODE] 1) Reuse-first: tra xerj(prefix={prefix})+graphify(impact){arch_hint} & đọc Skill khớp loại file "
            "(SQL->liquibase-gdt, Entity/Repo->jpa-patterns, FE->ui-ux-pro-max); "
            "2) Khóa Contract/Schema; 3) Test + verify-gate."
        )
    return ""


def estimate_tokens(content: bytes | str) -> int:
    """Ước lượng bảo thủ số lượng tokens: max(bytes/3, words*1.3)."""
    text = content.decode("utf-8", errors="replace") if isinstance(content, bytes) else str(content or "")
    if not text:
        return 0
    byte_len = len(content) if isinstance(content, bytes) else len(text.encode("utf-8"))
    return max(math.ceil(byte_len / 3), math.ceil(len(text.split()) * 1.3))


def resolve_root(cli_root: Optional[str] = None) -> Path:
    """Xác định thư mục gốc dự án hoặc hub (ưu tiên cli_root rồi env rồi hub)."""
    if cli_root and Path(cli_root).expanduser().exists():
        return Path(cli_root).expanduser().resolve()
    for env_name in ("CLAUDE_PROJECT_DIR", "AGENT_BASE_DIR", "AGENT_BASE_ROOT"):
        env_val = os.environ.get(env_name)
        if env_val and Path(env_val).expanduser().exists():
            return Path(env_val).expanduser().resolve()
    if (SCRIPT_HUB_ROOT / "agents" / "knowledge" / "knowledge-manifest.json").exists():
        return SCRIPT_HUB_ROOT
    return Path.cwd().resolve()


def _resolve_hub_and_project(project_root: Path) -> Tuple[Path, Path]:
    """Tách hub_root và project_root; nếu project_root là mock/hub đầy đủ thì hub_root=project_root."""
    has_local_hub = (project_root / "agents" / "knowledge" / "knowledge-manifest.json").is_file()
    hub_root = project_root if has_local_hub else SCRIPT_HUB_ROOT
    return hub_root, project_root


def resolve_state_dir(root_path: Path) -> Path:
    """Xác định thư mục lưu trạng thái phiên (AGENT_BASE_STATE_DIR hoặc <root>/.local)."""
    if _kp_resolve_state_dir is not None:
        return _kp_resolve_state_dir(root_path)
    env_val = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    return Path(env_val).expanduser().resolve() if env_val else (root_path / ".local")


def _load_python_module(name: str, file_path: Path):
    """Nạp động một script Python trong scripts/."""
    if not file_path.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location(name, str(file_path))
        if not spec or not spec.loader:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def load_skill_router(root: Path):
    """Nạp module skill-router từ root/scripts hoặc SCRIPT_HUB_ROOT/scripts."""
    for base in (root, SCRIPT_HUB_ROOT):
        mod = _load_python_module("skill_router", base / "scripts" / "skill-router.py")
        if mod:
            return mod
    return None


def tokens_of(text: str) -> List[str]:
    """Phân tích từ khóa hỗ trợ tiếng Việt không dấu."""
    try:
        from agent_core.knowledge.search import tokens_of as _core_toks
        return _core_toks(text)
    except Exception:
        t = unicodedata.normalize("NFD", (text or "").lower().replace("n+1", "nplus1")).replace("đ", "d")
        t = "".join(c for c in t if unicodedata.category(c) != "Mn")
        return [w for w in re.findall(r"[a-z0-9_\-]+", t) if len(w) >= 2]


def load_session_state(state_file: Path) -> dict:
    """Đọc file trạng thái phiên làm việc."""
    if not state_file.is_file():
        return {}
    try:
        return json.loads(state_file.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_session_state(state_file: Path, state: dict) -> None:
    """Ghi file trạng thái phiên làm việc."""
    try:
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def get_session_seen(state: dict, session_id: Optional[str], cwd: str, now_ts: float) -> Tuple[str, Set[str], Set[str]]:
    """Lấy danh sách nút và skill đã đẩy trong phiên."""
    _ = cwd
    if not session_id:
        return "", set(), set()
    skey = f"sess:{session_id}"
    sess_data = state.get("sessions", {}).get(skey, {})
    if now_ts - sess_data.get("last_ts", now_ts) > SESSION_WINDOW_SEC:
        return skey, set(), set()
    return skey, set(sess_data.get("nodes", [])), set(sess_data.get("skills", []))


def update_session_seen(state: dict, session_key: str, new_nodes: List[str], new_skills: List[str], now_ts: float) -> None:
    """Cập nhật các nút và skill mới đã đẩy vào trạng thái phiên."""
    if not session_key:
        return
    sess = state.setdefault("sessions", {}).setdefault(session_key, {"last_ts": now_ts, "nodes": [], "skills": []})
    sess["last_ts"] = now_ts
    sess["nodes"] = list(dict.fromkeys(sess.get("nodes", []) + new_nodes))
    sess["skills"] = list(dict.fromkeys(sess.get("skills", []) + new_skills))


def log_push(log_file: Path, prompt: str, pushed_nodes: List[str], pushed_skills: List[str], tokens: int, session_id: Optional[str] = None) -> None:
    """Ghi nhật ký vào file knowledge-push.jsonl."""
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "session_id": session_id or "",
            "q": prompt[:200], "pushed_nodes": pushed_nodes, "pushed_skills": pushed_skills,
            "nodes": pushed_nodes, "skills": pushed_skills, "tokens": tokens,
        }
        with open(log_file, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _expand_bilingual_hints(prompt: str, hub_root: Path, meaningful_tokens: List[str]) -> List[str]:
    """Mở rộng từ khóa đồng nghĩa song ngữ Việt-Anh."""
    if not meaningful_tokens:
        return []
    bq_mod = _load_python_module("bilingual_query", hub_root / "scripts" / "bilingual-query.py") or _load_python_module("bilingual_query", SCRIPT_HUB_ROOT / "scripts" / "bilingual-query.py")
    if not bq_mod or not hasattr(bq_mod, "expand_bilingual_query"):
        return []
    try:
        syn_path = hub_root / "agents" / "knowledge" / "synonyms.json"
        syn_dict = bq_mod.load_synonyms(syn_path) if syn_path.is_file() else {}
        res = bq_mod.expand_bilingual_query(prompt, synonyms_dict=syn_dict)
    except Exception:
        return []
    return list(dict.fromkeys(
        t.lower().strip() for t in res.get("expanded_en_code_tokens", [])
        if t.lower().strip() and t.lower().strip() not in FALLBACK_GENERIC_TOKENS and t.lower().strip() not in meaningful_tokens
    ))


def _extract_micro_digest(content_path: Path, max_bullets: int = 3, max_chars: int = 180) -> str:
    """Đọc nhanh 3-5 gạch đầu dòng cốt lõi (<= 250 tokens) từ file tri thức."""
    try:
        lines = content_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return ""
    bullets = [ln.strip() for ln in lines if ln.strip().startswith(("- ", "* ")) and len(ln.strip()) > 6][:max_bullets]
    joined = " | ".join(b[2:].strip() for b in bullets)
    return (joined[:max_chars - 3] + "...") if len(joined) > max_chars else joined


def _extract_node_outline(hub_root: Path, content_ref: str, raw_summary: str = "") -> Tuple[str, List[str], str, str]:
    """Đọc tóm tắt, các mục đầu, con trỏ dòng mặc định và micro-digest của node."""
    summary, headings, default_ptr, digest = raw_summary or "", [], content_ref or "", ""
    content_path = hub_root / content_ref if content_ref else None
    if not (content_path and content_path.is_file()):
        return summary[:140], headings, default_ptr, digest
    try:
        text = content_path.read_text(encoding="utf-8", errors="ignore")
        sum_out, h_dicts, f_heads = outline_with_pointers(text, rel_path=content_ref or "")
        summary = raw_summary or sum_out
        headings = f_heads[:3]
        default_ptr = h_dicts[0]["pointer"] if h_dicts else format_pointer(content_ref or "", 1, max(1, len(text.splitlines())))
        digest = _extract_micro_digest(content_path)
    except Exception:
        pass
    return (summary or "")[:140], headings, default_ptr, digest


def _load_role_zone_profile(hub_root: Path, project_root: Path) -> Tuple[str, Set[str], List[str], Dict[str, Any]]:
    """Đọc vai hiện hành, tập vung_doc được phép và skills_bat_buoc của vai."""
    role = ""
    sdir = resolve_state_dir(project_root)
    for rf in (sdir / "role", project_root / ".local" / "role"):
        if rf.is_file():
            role = rf.read_text(encoding="utf-8", errors="ignore").strip().splitlines()[0].strip() if rf.read_text(encoding="utf-8", errors="ignore").strip() else ""
            if role:
                break
    cfg_path = next((p for p in (project_root / "agents" / "quyen-theo-vai.json", hub_root / "agents" / "quyen-theo-vai.json") if p.is_file()), None)
    if not cfg_path:
        return role, set(), [], {}
    try:
        policy = json.loads(cfg_path.read_text(encoding="utf-8"))
        rcfg = policy.get("roles", {}).get(role, {}) if role else {}
        return role, set(rcfg.get("vung_doc") or []), list(rcfg.get("skills_bat_buoc") or []), rcfg
    except Exception:
        return role, set(), [], {}


def _load_allowed_zone_globs(hub_root: Path, allowed_zones: Set[str]) -> List[str]:
    """Lấy danh sách glob của các vùng trong vung_doc (gồm cả vùng chung)."""
    if not allowed_zones or "*" in allowed_zones:
        return []
    vpath = hub_root / "agents" / "vung-tri-thuc.json"
    if not vpath.is_file():
        return []
    try:
        vlist = json.loads(vpath.read_text(encoding="utf-8")).get("vung_tri_thuc", [])
    except Exception:
        return []
    globs: List[str] = []
    for v in vlist:
        if v.get("vung_chung") or v.get("id") in allowed_zones:
            globs.extend(v.get("globs") or [])
    return globs


def _is_in_allowed_zone(content_ref: str, zone_globs: List[str]) -> bool:
    """Kiểm tra content_ref có thuộc vùng được phép đọc không."""
    if not zone_globs or not content_ref:
        return True
    norm = content_ref.replace("\\", "/")
    for pat in zone_globs:
        rx = "^" + re.escape(pat).replace(r"\*\*", ".*").replace(r"\*", "[^/]*") + "$"
        if re.match(rx, norm):
            return True
    return False


def _load_manifest_nodes(hub_root: Path) -> List[Dict[str, Any]]:
    """Đọc danh sách node từ manifest cục bộ hoặc manifest gốc."""
    for mfile in (hub_root / ".local" / "knowledge-manifest.json", hub_root / "agents" / "knowledge" / "knowledge-manifest.json"):
        if mfile.is_file():
            try:
                return json.loads(mfile.read_text(encoding="utf-8")).get("nodes", [])
            except Exception:
                continue
    return []


def _score_fallback_node(node: Dict[str, Any], prompt_toks: Set[str], hint_toks: Set[str], hub_root: Path, zone_globs: List[str]) -> Optional[Tuple[float, Dict[str, Any]]]:
    """Tính điểm dự phòng cho một node tri thức."""
    nid = node.get("id", "")
    if nid.startswith(("Skill:", "Role:")):
        return None
    kw = node.get("keywords", [])
    kw_str = kw if isinstance(kw, str) else " ".join(kw)
    node_toks = {t for t in tokens_of(f"{nid} {node.get('title', '')} {kw_str} {node.get('summary', '')}") if t not in FALLBACK_GENERIC_TOKENS}
    direct_hits, hint_hits = len(prompt_toks & node_toks), len(hint_toks & node_toks)
    if direct_hits < MIN_STRONG_TOKENS and not (direct_hits >= 1 and hint_hits >= 2):
        return None
    score = direct_hits * 120.0 + hint_hits * 70.0
    cref = node.get("content_ref", "")
    if zone_globs and _is_in_allowed_zone(cref, zone_globs):
        score += 30.0
    if score < MIN_FALLBACK_SCORE:
        return None
    summary, headings, default_ptr, digest = _extract_node_outline(hub_root, cref, node.get("summary", ""))
    return (score, {"id": nid, "title": node.get("title", ""), "summary": summary, "content_ref": cref, "headings": headings, "default_pointer": default_ptr, "digest": digest, "score": score})


def _fallback_search_nodes(hub_root: Path, prompt: str, max_hits: int = MAX_KNOWLEDGE_HITS, zone_globs: List[str] | None = None) -> List[Dict[str, Any]]:
    """Tìm kiếm tri thức dự phòng khi agent_core chưa được cài đặt."""
    nodes = _load_manifest_nodes(hub_root)
    prompt_toks = {t for t in tokens_of(prompt) if len(t) >= 2 and t not in FALLBACK_GENERIC_TOKENS}
    if not nodes or not prompt_toks:
        return []
    hint_toks = set(_expand_bilingual_hints(prompt, hub_root, list(prompt_toks)))
    if len(prompt_toks) < MIN_STRONG_TOKENS and not hint_toks:
        return []
    scored = [res for n in nodes if (res := _score_fallback_node(n, prompt_toks, hint_toks, hub_root, zone_globs or [])) is not None]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored[:max_hits]]


def _is_newer_doc(fpath: Path, idx_mtime: float) -> bool:
    """Kiểm tra 1 file tài liệu có mới hơn DOC-INDEX.json không."""
    norm = fpath.as_posix().lower()
    if "/archive/" in norm or fpath.name in ("DOC-INDEX.json", "INDEX.md", "BOARD.md"):
        return False
    try:
        return fpath.stat().st_mtime > idx_mtime + 1.0
    except OSError:
        return False


def _check_doc_index_stale(index_path: Path) -> bool:
    """Kiểm tra có file .docx/.xlsx/.md nào trong thư mục tài liệu mới hơn DOC-INDEX.json không."""
    try:
        idx_mtime = index_path.stat().st_mtime
    except OSError:
        return False
    doc_dir = index_path.parent
    for ext in ("*.md", "*.docx", "*.xlsx"):
        if any(_is_newer_doc(fpath, idx_mtime) for fpath in doc_dir.rglob(ext)):
            return True
    return False


def _search_project_active_docs(project_root: Path, prompt: str, limit: int = 2) -> Tuple[List[Dict[str, Any]], bool]:
    """Tìm Top-2 tài liệu Active trên project_root nếu có doc/DOC-INDEX.json hoặc docs/DOC-INDEX.json."""
    idx_path = next((p for p in (project_root / "doc" / "DOC-INDEX.json", project_root / "docs" / "DOC-INDEX.json") if p.is_file()), None)
    if not idx_path:
        return [], False
    ttl_mod = _load_python_module("tim_tai_lieu", SCRIPT_HUB_ROOT / "scripts" / "tim-tai-lieu.py")
    if not ttl_mod or not hasattr(ttl_mod, "search_docs"):
        return [], False
    try:
        idx_data = json.loads(idx_path.read_text(encoding="utf-8"))
        hits = ttl_mod.search_docs(idx_data, prompt, limit=limit + 3, include_superseded=False)
    except Exception:
        return [], False
    active = [
        h for h in hits
        if "/archive/" not in h.get("path", "").lower() and "cancelled" not in h.get("path", "").lower()
    ][:limit]
    return active, _check_doc_index_stale(idx_path)


def _load_merged_catalog_tools(hub_root: Path, project_root: Path) -> List[Tuple[Dict[str, Any], bool]]:
    """Gộp agents/tool-catalog.json của hub và dự án con theo id (dự án con ghi đè nếu trùng id)."""
    merged: Dict[str, Tuple[Dict[str, Any], bool]] = {}
    sources: List[Tuple[Path, bool]] = [(hub_root / "agents" / "tool-catalog.json", True)]
    if project_root.resolve() != hub_root.resolve():
        sources.append((project_root / "agents" / "tool-catalog.json", False))
        sources.append((project_root / ".agentbase" / "tool-catalog.json", False))
    for cat_path, from_hub in sources:
        if not cat_path.is_file():
            continue
        try:
            items = json.loads(cat_path.read_text(encoding="utf-8")).get("tools", [])
        except Exception:
            continue
        for item in items:
            if isinstance(item, dict) and item.get("id"):
                merged[str(item["id"])] = (item, from_hub)
    return list(merged.values())


def _resolve_hub_cmd_template(cmd: str, from_hub: bool, is_downstream: bool) -> str:
    """Resolve đường dẫn script hub khi chạy ở dự án con để copy-paste chạy được ngay."""
    if not (from_hub and is_downstream) or "${AGENT_BASE_DIR" in cmd:
        return cmd
    for prefix in ("scripts/", "tools/"):
        if cmd.startswith(prefix):
            return f'"${{AGENT_BASE_DIR:-$HOME/Documents/agent-base}}/{cmd}"'
        cmd = cmd.replace(f" {prefix}", f' "${{AGENT_BASE_DIR:-$HOME/Documents/agent-base}}/{prefix}')
    return cmd


def _match_cli_tools(hub_root: Path, project_root: Path, prompt: str, role: str, limit: int = 2) -> List[Dict[str, str]]:
    """So khớp agents/tool-catalog.json (gộp hub + dự án con) để gợi ý tối đa 1-2 lệnh CLI sẵn dùng."""
    catalog_entries = _load_merged_catalog_tools(hub_root, project_root)
    if not catalog_entries:
        return []
    is_downstream = project_root.resolve() != hub_root.resolve()
    norm_p = " " + " ".join(tokens_of(prompt)) + " "
    p_toks = set(tokens_of(prompt)) - FALLBACK_GENERIC_TOKENS
    scored: List[Tuple[int, Dict[str, str]]] = []
    for t, from_hub in catalog_entries:
        intents = t.get("intents") or []
        hits = sum(2 if (" " + " ".join(tokens_of(i)) + " ") in norm_p and len(tokens_of(i)) >= 2 else 0 for i in intents)
        intent_toks = {tok for i in intents for tok in tokens_of(i) if tok not in FALLBACK_GENERIC_TOKENS}
        tok_hits = len(p_toks & intent_toks)
        total = hits + (tok_hits if tok_hits >= 2 else 0)
        if total >= 2:
            bonus = 1 if (not role or role in (t.get("roles") or [])) else 0
            cmd = _resolve_hub_cmd_template(str(t["command_template"]), from_hub, is_downstream)
            scored.append((total + bonus, {"id": t["id"], "cmd": cmd}))
    scored.sort(key=lambda kv: -kv[0])
    return [item for _, item in scored[:limit]]


def _resolve_skill_path(hub_root: Path, name: str, rel_source: str = "") -> str:
    """Tìm đường dẫn SKILL.md thực tế (local repo, ~/.agents/skills, hoặc Cold Library)."""
    candidates = [
        hub_root / ".agents" / "skills" / name / "SKILL.md",
        Path.home() / ".agents" / "skills" / name / "SKILL.md",
    ]
    if rel_source:
        candidates.append(Path.home() / "Documents" / "skill" / rel_source)
    for c in candidates:
        if c.is_file():
            return str(c)
    return str(candidates[0])


def _match_required_skills(hub_root: Path, prompt: str, req_skills: List[str], existing: List[Dict[str, Any]], max_skills: int) -> List[Dict[str, Any]]:
    """Bổ sung skills_bat_buoc của vai khi câu hỏi nhắc tới.

    Không lấy từ skill-graph.json: kho đó gồm cả skill chưa cài, công cụ Skill không gọi được.
    """
    merged = list(existing)
    seen = {s["name"] for s in merged}
    p_toks = set(tokens_of(prompt)) - FALLBACK_GENERIC_TOKENS
    for sk in req_skills:
        if sk not in seen and any(t in sk for t in p_toks):
            seen.add(sk)
            merged.append({"name": sk, "path": _resolve_skill_path(hub_root, sk), "desc": "Skill bắt buộc của vai", "score": 2.0})
    return merged[:max_skills]


def _route_matching_skills(hub_root: Path, prompt: str, max_skills: int) -> List[Dict[str, Any]]:
    """Định tuyến top skills phù hợp qua skill-router.py."""
    router_mod = load_skill_router(hub_root)
    if not router_mod:
        return []
    meaningful = set(tokens_of(prompt)) - GENERIC_SKILL_FILTER_TOKENS
    if not meaningful:
        return []
    try:
        ranked = router_mod.route_skills(prompt, router_mod.discover_all_skills(hub_root), top_k=max_skills, min_score=MIN_SKILL_SCORE)
    except Exception:
        return []
    matched: List[Dict[str, Any]] = []
    for score, s in ranked:
        pool = set(tokens_of(f"{s.get('name', '')} {s.get('description', '')} {' '.join(s.get('rules_checklist', []))}"))
        if not (pool & meaningful):
            continue
        spath = s.get("path", "")
        matched.append({"name": s.get("name", ""), "path": spath if spath.endswith("SKILL.md") else f"{spath}/SKILL.md", "desc": s.get("description", "")[:120], "rules": s.get("rules_checklist", [])[:3], "score": round(score, 2)})
    return matched


def _node_passes_threshold(node: Any, score: float, top_score: float, meaningful_q: List[str], hint_toks: List[str], S_mod: Any, hub_root: Path) -> bool:
    """Kiểm tra node có đủ độ khớp trực tiếp hoặc khớp gợi ý song ngữ không."""
    if score < MIN_KNOWLEDGE_SCORE or score < KNOWLEDGE_RELATIVE_SCORE * top_score:
        return False
    cand_sets, _ = S_mod._field_sets(node, str(hub_root))
    direct_hits = sum(1 for t in meaningful_q if any(S_mod._has(t, cand_sets[f]) for f in STRONG_FIELDS))
    hint_hits = sum(1 for t in hint_toks if any(S_mod._has(t, cand_sets[f]) for f in STRONG_FIELDS))
    return direct_hits >= MIN_STRONG_TOKENS or (direct_hits >= 1 and hint_hits >= 2)


def _search_core_nodes(hub_root: Path, prompt: str, max_knowledge: int, zone_globs: List[str]) -> Tuple[bool, List[Dict[str, Any]]]:
    """Tra cứu tri thức qua agent_core.knowledge với ưu tiên vùng của vai."""
    try:
        from agent_core.knowledge.catalog import load_catalog
        from agent_core.knowledge import search as S
        manifest_rel = ".local/knowledge-manifest.json" if (hub_root / ".local" / "knowledge-manifest.json").is_file() else "agents/knowledge/knowledge-manifest.json"
        meaningful_q = [t for t in S.tokens_of(prompt) if len(t) >= 2 and t not in FALLBACK_GENERIC_TOKENS]
        if not meaningful_q:
            return True, []
        hint_toks = _expand_bilingual_hints(prompt, hub_root, meaningful_q)
        search_q = " ".join(meaningful_q + hint_toks[:8]).strip()
        ranked = S.rank(load_catalog(str(hub_root), filename=manifest_rel), str(hub_root), search_q)
    except Exception:
        return False, []
    cands = [(sc, n) for sc, n in ranked if not n.id.startswith(("Skill:", "Role:"))]
    if not cands:
        return True, []
    top_score = cands[0][0]
    matched: List[Dict[str, Any]] = []
    for score, node in cands[:max_knowledge * 2]:
        if not _node_passes_threshold(node, score, top_score, meaningful_q, hint_toks, S, hub_root):
            continue
        cref = node.content_ref or ""
        summary, headings, ptr, digest = _extract_node_outline(hub_root, cref, node.raw_data.get("summary", ""))
        matched.append({"id": node.id, "title": node.title, "summary": summary, "content_ref": cref, "headings": headings, "default_pointer": ptr, "digest": digest, "in_zone": _is_in_allowed_zone(cref, zone_globs), "score": score})
    matched.sort(key=lambda item: (1 if item.get("in_zone", True) else 0, item["score"]), reverse=True)
    return True, matched[:max_knowledge]


def _format_bundle(
    nodes_to_push: List[Dict[str, Any]],
    skills_to_push: List[Dict[str, Any]],
    project_docs: List[Dict[str, Any]] | None = None,
    stale_doc_idx: bool = False,
    cli_tools: List[Dict[str, str]] | None = None,
    compact: bool = False,
) -> str:
    """Định dạng gói 4-trong-1 gọn dưới trần token & ký tự (không dùng nhãn `Kỹ năng:`)."""
    lines = ["💡 Gợi ý tri thức JIT (chỉ đọc con trỏ cần thiết):"]
    if stale_doc_idx:
        lines.append("⚠️ DOC-INDEX cũ hơn tài liệu mới -> chạy `python3 scripts/doc-preflight.py` / `build-doc-index.py`.")
    if project_docs:
        lines.append("• Tài liệu dự án:")
        for d in project_docs:
            lines.append(f"  - {d.get('locator', d.get('path', ''))} ({d.get('section', '')[:45]})")
    if nodes_to_push:
        lines.append("• Tri thức:")
        for n in nodes_to_push:
            ptr = n.get("default_pointer") or n.get("content_ref") or ""
            lines.append(f"  - [{n['id']}] {n['title']}. Đọc: python3 scripts/lay-doan.py {ptr}")
    if skills_to_push and not compact and any(s.get("desc") for s in skills_to_push):
        lines.append("• Skill gợi ý: " + ", ".join(f"`{s['name']}` ({s['path']})" for s in skills_to_push[:2]))
    if cli_tools and not compact:
        lines.append("• Tool CLI: " + " | ".join(f"`{t['cmd']}`" for t in cli_tools[:2]))
    return "\n".join(lines)


def _trim_bundle_to_budget(
    nodes_to_push: List[Dict[str, Any]],
    skills_to_push: List[Dict[str, Any]],
    project_docs: List[Dict[str, Any]],
    stale_doc_idx: bool,
    cli_tools: List[Dict[str, str]],
) -> Tuple[str, int]:
    """Cắt tỉa gói đầu ra để đảm bảo <= MAX_BUDGET_TOKENS và <= MAX_OUTPUT_CHARS."""
    for compact in (False, True):
        out = _format_bundle(nodes_to_push, skills_to_push, project_docs, stale_doc_idx, cli_tools, compact=compact)
        tok = estimate_tokens(out)
        if tok <= MAX_BUDGET_TOKENS and len(out) <= MAX_OUTPUT_CHARS:
            return out, tok
    while len(nodes_to_push) > 1:
        nodes_to_push.pop()
        out = _format_bundle(nodes_to_push, skills_to_push, project_docs, stale_doc_idx, [], compact=True)
        tok = estimate_tokens(out)
        if tok <= MAX_BUDGET_TOKENS and len(out) <= MAX_OUTPUT_CHARS:
            return out, tok
    out = _format_bundle(nodes_to_push, [], project_docs[:1], stale_doc_idx, [], compact=True)[:MAX_OUTPUT_CHARS]
    return out, estimate_tokens(out)


def _maybe_trigger_auto_learn(prompt: str, project_root: Path, bypass_dedup: bool) -> None:
    """Kích hoạt ngầm auto-learn-detect --from-prompt khi có tín hiệu uốn nắn (không làm gãy hook)."""
    if bypass_dedup or os.environ.get("AGENT_BASE_NO_AUTO_LEARN") == "1":
        return
    low = prompt.lower()
    if not any(sig in low for sig in CORRECTION_SIGNALS):
        return
    al_script = SCRIPT_HUB_ROOT / "scripts" / "auto-learn-detect.py"
    if not al_script.is_file():
        return
    try:
        subprocess.run([sys.executable, str(al_script), "--from-prompt", prompt, "--root", str(project_root)], timeout=2, check=False, capture_output=True)
    except Exception:
        pass


def _apply_session_dedup(matched_nodes: List[Dict[str, Any]], matched_skills: List[Dict[str, Any]], session_id: Optional[str], cwd: str, bypass_dedup: bool, state_file: Path, now_ts: float) -> Tuple[str, dict, List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Lọc bớt nút/skill đã đẩy trong cùng phiên nếu có session_id."""
    if not session_id or bypass_dedup:
        return "", {}, list(matched_nodes), list(matched_skills)
    state = load_session_state(state_file)
    skey, seen_nodes, seen_skills = get_session_seen(state, session_id, cwd, now_ts)
    return skey, state, [n for n in matched_nodes if n["id"] not in seen_nodes], [s for s in matched_skills if s["name"] not in seen_skills]


def _record_push_state(prompt: str, nodes_to_push: List[Dict[str, Any]], skills_to_push: List[Dict[str, Any]], tokens: int, session_id: Optional[str], s_key: str, state: dict, eff_state: Path, eff_log: Path, now_ts: float) -> None:
    """Lưu trạng thái phiên và ghi nhật ký đẩy tri thức."""
    pids, pskills = [n["id"] for n in nodes_to_push], [s["name"] for s in skills_to_push]
    if session_id and s_key:
        update_session_seen(state, s_key, pids, pskills, now_ts)
        save_session_state(eff_state, state)
    log_push(eff_log, prompt, pids, pskills, tokens, session_id)


def suggest(
    prompt: str,
    root: Optional[Path] = None,
    session_id: Optional[str] = None,
    cwd: Optional[str] = None,
    max_knowledge: int = MAX_KNOWLEDGE_HITS,
    max_skills: int = MAX_SKILL_HITS,
    bypass_dedup: bool = False,
    state_file: Optional[Path] = None,
    log_file: Optional[Path] = None,
) -> Dict[str, Any]:
    """Phân tích prompt theo bộ định tuyến 4-trong-1 <= 1.200 tokens."""
    empty_result = {"output": "", "nodes": [], "skills": [], "project_docs": [], "tools": [], "tokens": 0}
    prompt = (prompt or "").strip()
    if os.environ.get("AGENT_BASE_NO_HOOK") == "1" or len(prompt) < 12 or prompt.startswith("/"):
        return empty_result
    if not [t for t in tokens_of(prompt) if len(t) >= 2 and t not in FALLBACK_GENERIC_TOKENS]:
        return empty_result

    hub_root, project_root = _resolve_hub_and_project(root or resolve_root())
    if str(hub_root) not in sys.path:
        sys.path.insert(0, str(hub_root))
    _maybe_trigger_auto_learn(prompt, project_root, bypass_dedup)
    role, allowed_zones, req_skills, _ = _load_role_zone_profile(hub_root, project_root)
    zone_globs = _load_allowed_zone_globs(hub_root, allowed_zones)

    project_docs, stale_doc_idx = _search_project_active_docs(project_root, prompt, limit=2)
    matched_skills = _match_required_skills(hub_root,prompt, req_skills, _route_matching_skills(hub_root, prompt, max_skills), max_skills)
    used_core, matched_nodes = _search_core_nodes(hub_root, prompt, max_knowledge, zone_globs)
    if not used_core and not matched_nodes:
        matched_nodes = _fallback_search_nodes(hub_root, prompt, max_hits=max_knowledge, zone_globs=zone_globs)
    cli_tools = _match_cli_tools(hub_root, project_root, prompt, role, limit=2)
    playbook_line = _detect_workflow_playbook(prompt, project_root)
    if not matched_nodes and not matched_skills and not project_docs and not cli_tools and not playbook_line:
        return empty_result

    now_ts = datetime.now(timezone.utc).timestamp()
    state_dir = resolve_state_dir(project_root)
    eff_state, eff_log = state_file or (state_dir / "knowledge-session-state.json"), log_file or (state_dir / "knowledge-push.jsonl")
    s_key, state, nodes_push, skills_push = _apply_session_dedup(matched_nodes, matched_skills, session_id, cwd or str(Path.cwd()), bypass_dedup, eff_state, now_ts)
    if not nodes_push and not skills_push and not project_docs and not cli_tools and not playbook_line:
        return empty_result
    if nodes_push or skills_push or project_docs or cli_tools:
        output_text, tokens = _trim_bundle_to_budget(nodes_push, skills_push, project_docs, stale_doc_idx, cli_tools)
        if playbook_line:
            output_text = f"{playbook_line}\n{output_text}"[:MAX_OUTPUT_CHARS]
            tokens = estimate_tokens(output_text)
    else:
        output_text = playbook_line[:MAX_OUTPUT_CHARS]
        tokens = estimate_tokens(output_text)
    if not bypass_dedup:
        _record_push_state(prompt, nodes_push, skills_push, tokens, session_id, s_key, state, eff_state, eff_log, now_ts)
    return {"output": output_text, "nodes": nodes_push, "skills": skills_push, "project_docs": project_docs, "tools": cli_tools, "tokens": tokens}


def resolve_task_requirements(task_desc: str, root: Optional[Path] = None) -> Tuple[List[str], List[str]]:
    """Hàm công khai trả về (danh_sach_node_id, danh_sach_skill_name) không ghi state/log."""
    res = suggest(task_desc, root=root, bypass_dedup=True)
    return [n["id"] for n in res.get("nodes", []) if isinstance(n, dict) and "id" in n], [s["name"] for s in res.get("skills", []) if isinstance(s, dict) and "name" in s]


def _render_card_block(res: Dict[str, Any]) -> str:
    """Kết xuất khối `## Gói tri thức và skill (tự sinh)` từ kết quả suggest."""
    lines = ["## Gói tri thức và skill (tự sinh)"]
    if not res["nodes"] and not res["skills"]:
        return "\n".join(lines + ["(Không có tri thức hoặc kỹ năng chuyên biệt vượt ngưỡng cho thẻ tác vụ này)\n"]) + "\n"
    if res["nodes"]:
        lines.append("- Tri thức:")
        lines.extend(f"  - `{n['id']}`: `{n.get('default_pointer') or n.get('content_ref') or ''}` — Lý do: {n.get('summary') or n.get('title') or ''}" for n in res["nodes"])
    if res["skills"]:
        lines.append("- Kỹ năng:")
        lines.extend(f"  - `{s['name']}`: `{s['path']}` — Lý do: {s.get('desc', 'Áp dụng quy chuẩn kỹ năng')}" for s in res["skills"])
    return "\n".join(lines + [""]) + "\n"


def update_task_card(card_path: Path, root: Optional[Path] = None) -> bool:
    """Ghim khối `## Gói tri thức và skill (tự sinh)` vào task card mà không nhân đôi."""
    if not card_path.is_file():
        sys.stderr.write(f"❌ Không tìm thấy file task card: {card_path}\n")
        return False
    content = card_path.read_text(encoding="utf-8")
    block_re = re.compile(r"(?ms)^## Gói tri thức và skill \(tự sinh\)\s*.*?(?=(?:^## |\Z))")
    res = suggest(block_re.sub("", content).strip()[:2500], root=root, bypass_dedup=True, max_knowledge=MAX_KNOWLEDGE_HITS, max_skills=MAX_SKILL_HITS)
    new_block = _render_card_block(res)
    if block_re.search(content):
        updated = block_re.sub(new_block, content)
    else:
        m = re.search(r"(?m)^##\s+", content)
        updated = (content[:m.start()] + new_block + "\n" + content[m.start():]) if m else (content + "\n\n" + new_block)
    card_path.write_text(updated, encoding="utf-8")
    print(f"✅ Đã cập nhật Gói tri thức và skill (tự sinh) vào: {card_path}")
    return True


def _read_hook_stdin(args_prompt: Optional[str], session_id: Optional[str]) -> Tuple[str, Optional[str], str, bool]:
    """Đọc prompt, session_id, payload_cwd và nhận diện định dạng AGY từ CLI hoặc JSON stdin."""
    if args_prompt is not None:
        return args_prompt, session_id, "", False
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw and raw.strip() else None
    except Exception:
        return "", session_id, "", False
    if not isinstance(payload, dict):
        return "", session_id, "", False
    ws_paths = payload.get("workspacePaths") if isinstance(payload.get("workspacePaths"), list) else []
    payload_cwd = str(payload.get("cwd") or (ws_paths[0] if ws_paths else "") or "")
    is_agy = ("lastUserInput" in payload) or ("conversationId" in payload)
    prompt = str(payload.get("prompt") or payload.get("lastUserInput") or "")
    sid = session_id or payload.get("session_id") or payload.get("conversationId")
    return prompt, sid, payload_cwd, is_agy


def _parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="knowledge-hook: Bộ định tuyến 4-trong-1 JIT")
    parser.add_argument("-p", "--prompt")
    parser.add_argument("--task-card")
    parser.add_argument("--root")
    parser.add_argument("--session-id")
    parser.add_argument("--state-file")
    parser.add_argument("--log-file")
    parser.add_argument("--bypass-dedup", action="store_true")
    parser.add_argument("--reset-session", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--text", action="store_true")
    return parser.parse_args()


def _emit_suggest_result(res: Dict[str, Any], as_json: bool, as_text: bool, is_agy: bool = False) -> None:
    """In kết quả suggest theo JSON đầy đủ, text thuần, Antigravity PreInvocation hoặc UserPromptSubmit."""
    if as_json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return
    if is_agy and not as_text:
        steps = [{"systemMessage": {"systemMessage": res["output"]}}] if res["output"] else []
        print(json.dumps({"injectSteps": steps}, ensure_ascii=False))
        return
    if not res["output"]:
        return
    if as_text:
        print(res["output"])
        return
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": res["output"]}}, ensure_ascii=False))


def main() -> int:
    args = _parse_cli_args()
    state_path = Path(args.state_file).resolve() if args.state_file else None
    log_path = Path(args.log_file).resolve() if args.log_file else None
    env_sid = os.environ.get("CLAUDE_CODE_SESSION_ID") or os.environ.get("CLAUDE_SESSION_ID")
    prompt, session_id, payload_cwd, is_agy = _read_hook_stdin(args.prompt, args.session_id or env_sid)
    root_path = resolve_root(args.root or payload_cwd or None)
    cwd = payload_cwd or os.getcwd()

    if args.reset_session:
        t_state = state_path or (resolve_state_dir(root_path) / "knowledge-session-state.json")
        if t_state.is_file():
            t_state.unlink(missing_ok=True)
            print("✅ Đã xóa trạng thái session.")
        return 0
    if args.task_card:
        return 0 if update_task_card(Path(args.task_card), root=root_path) else 1
    if not prompt:
        if is_agy and not args.json and not args.text:
            print(json.dumps({"injectSteps": []}))
        return 0
    try:
        res = suggest(prompt, root=root_path, session_id=session_id, cwd=cwd, bypass_dedup=args.bypass_dedup, state_file=state_path, log_file=log_path)
        _emit_suggest_result(res, args.json, args.text, is_agy=is_agy)
    except Exception:
        if is_agy and not args.json and not args.text:
            print(json.dumps({"injectSteps": []}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
