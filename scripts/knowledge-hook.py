#!/usr/bin/env python3
"""scripts/knowledge-hook.py

Hook tự động đẩy tri thức & kỹ năng JIT (Just-In-Time) vào đầu mỗi lượt cho Claude Code
(sự kiện UserPromptSubmit) hoặc ghim trước vào Task Card (--task-card).

Hợp nhất G30:
1. Đẩy Con Trỏ Siêu Nhẹ có Số Dòng: Chỉ in con trỏ (id, tóm tắt 1 dòng, file kèm dải dòng chuẩn
   'đường-dẫn:dòng-đầu-dòng-cuối' qua knowledge_pointer.py, hướng dẫn python3 scripts/lay-doan.py <con-trỏ>),
   ngân sách mục tiêu ~300 tokens, trần cứng ≤ 1.200 tokens và < 1.400 ký tự.
2. Khử trùng lặp theo phiên (Session Dedup): Chỉ áp dụng khi có session_id;
   khi không có session_id, kết quả chỉ phụ thuộc nội dung câu và kho tri thức.
3. Im lặng tuyệt đối (Silent by default): Khi prompt không có chủ đề kỹ thuật đạt ngưỡng hoặc là lời
   chào hỏi/giao tiếp thường ngày, hook hoàn toàn im lặng (stdout rỗng), không chèn nhiễu vào context.
4. Chế độ Task Card (--task-card): Tính toán và ghim khối `## Gói tri thức và skill (tự sinh)`
   vào file task card với con trỏ dải dòng chuẩn mà không nhân đôi, chuẩn bị cho Cổng kiểm G2 và PreToolUse.
5. Ghi nhật ký & trạng thái: Tự động điều hướng theo `AGENT_BASE_STATE_DIR` (mặc định `<gốc>/.local`).
   Ghi nhật ký lượt đẩy vào `<thư mục trạng thái>/knowledge-push.jsonl`.
6. Cung cấp hàm công khai ổn định `resolve_task_requirements(task_desc, root)` cho `ap-dung-gate.py`.
"""

from __future__ import annotations

import argparse
import importlib.util
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

try:
    from knowledge_pointer import (
        outline_with_pointers,
        format_pointer,
        resolve_state_dir as _kp_resolve_state_dir,
    )
except ImportError:
    def outline_with_pointers(text: str, rel_path: str = "", max_headings: int = 8):
        lines = text.splitlines()
        headings = [re.sub(r"^#+\s*", "", ln).strip() for ln in lines if ln.startswith("## ")][:max_headings]
        summary = lines[0][:140] if lines else ""
        scoped_items = [{"title": h, "pointer": rel_path} for h in headings]
        formatted_headings = [f"{h} ({rel_path})" for h in headings]
        return summary, scoped_items, formatted_headings

    def format_pointer(rel_path: str, start_line: int, end_line: int) -> str:
        clean = rel_path.replace("\\", "/")
        return f"{clean}:{start_line}-{end_line}"

    _kp_resolve_state_dir = None

# Cấu hình hằng số
MAX_KNOWLEDGE_HITS = 3
MAX_SKILL_HITS = 2
MAX_BUDGET_TOKENS = 1200
MAX_OUTPUT_CHARS = 1280
TARGET_BUDGET_TOKENS = 300
MIN_KNOWLEDGE_SCORE = 180
MIN_STRONG_TOKENS = 2
MIN_SKILL_SCORE = 0.5
SESSION_WINDOW_SEC = 7200  # 2 giờ
STRONG_FIELDS = ("id", "title", "keywords", "headings", "summary")

GENERIC_SKILL_FILTER_TOKENS = {
    "file", "code", "text", "line", "repo", "project", "folder",
    "sua", "loi", "fix", "bug", "nay", "cho", "trong", "giup", "toi",
    "cac", "mot", "nhung", "lam", "chay", "lenh", "xem", "tim",
}

FALLBACK_GENERIC_TOKENS = GENERIC_SKILL_FILTER_TOKENS | {
    "xin", "chao", "ban", "nhe", "nha", "oi", "hom", "tiep", "tuc", "di", "ok", "cam", "on",
    "git", "status", "chinh", "ta", "cua", "va", "la", "de", "khi", "voi", "nao",
    "thi", "bi", "duoc", "ve", "tu", "da", "se", "nhu", "co", "can", "phai", "hay",
    "nen", "ra", "vao", "tren", "duoi", "cung", "rat", "hon", "the", "khong", "minh",
    "gi", "sao", "dung", "cai", "theo", "chi", "mau", "that", "khac",
    "thuc", "hien", "ma", "thoi", "xong", "roi", "chua", "dau", "day", "kia", "chu", "nua",
    "thu", "hoi", "noi", "bao", "nho", "quen", "biet", "hieu", "viec", "ha", "uh", "um",
    "cu", "lai", "kiem", "tra", "cau", "doan", "van", "trien", "khai", "not", "moi", "nhat",
}


def estimate_tokens(content: bytes | str) -> int:
    """Ước lượng bảo thủ số lượng tokens: max(bytes/3, words*1.3)."""
    if isinstance(content, bytes):
        try:
            text = content.decode("utf-8", errors="replace")
        except Exception:
            text = str(content)
        byte_len = len(content)
    else:
        text = str(content)
        byte_len = len(text.encode("utf-8"))

    if not text:
        return 0

    words = text.split()
    bytes_est = math.ceil(byte_len / 3)
    words_est = math.ceil(len(words) * 1.3)
    return max(bytes_est, words_est)


def resolve_root(cli_root: Optional[str] = None) -> Path:
    """
    Xác định thư mục gốc của agent-base, không dùng đường dẫn tuyệt đối cứng.
    Thứ tự tìm kiếm:
      1. Tham số dòng lệnh cli_root (nếu có và tồn tại)
      2. Biến môi trường AGENT_BASE_DIR hoặc AGENT_BASE_ROOT
      3. Đường dẫn tương đối từ vị trí script: Path(__file__).resolve().parent.parent
      4. Thư mục làm việc hiện tại (Path.cwd())
      5. Thư mục chuẩn người dùng: Path.home() / "Documents" / "agent-base"
    """
    if cli_root:
        p = Path(cli_root).resolve()
        if p.exists():
            return p

    for env_name in ("AGENT_BASE_DIR", "AGENT_BASE_ROOT"):
        env_val = os.environ.get(env_name)
        if env_val:
            p = Path(env_val).expanduser().resolve()
            if p.exists():
                return p

    parent_two = Path(__file__).resolve().parent.parent
    if (parent_two / "agents" / "knowledge" / "knowledge-manifest.json").exists():
        return parent_two

    cwd = Path.cwd().resolve()
    if (cwd / "agents" / "knowledge" / "knowledge-manifest.json").exists():
        return cwd

    default_home = Path.home() / "Documents" / "agent-base"
    if default_home.exists():
        return default_home

    return parent_two


def resolve_state_dir(root_path: Path) -> Path:
    """
    Xác định thư mục lưu trạng thái phiên và nhật ký đẩy.
    Ưu tiên biến môi trường AGENT_BASE_STATE_DIR, mặc định <root_path>/.local.
    """
    if _kp_resolve_state_dir is not None:
        return _kp_resolve_state_dir(root_path)
    env_val = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    if env_val:
        return Path(env_val).expanduser().resolve()
    return root_path / ".local"


def load_skill_router(root: Path):
    """Nạp module skill-router từ scripts/skill-router.py."""
    router_file = root / "scripts" / "skill-router.py"
    if not router_file.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("skill_router", str(router_file))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def tokens_of(text: str) -> List[str]:
    """
    Phân tích từ khóa hỗ trợ tiếng Việt không dấu.
    Ưu tiên dùng agent_core.knowledge.search.tokens_of nếu có, fallback tokenizer an toàn nếu chưa nạp được.
    """
    try:
        from agent_core.knowledge.search import tokens_of as _core_toks
        return _core_toks(text)
    except Exception:
        t = (text or "").lower().replace("n+1", "nplus1")
        t = unicodedata.normalize("NFD", t).replace("đ", "d")
        t = "".join(c for c in t if unicodedata.category(c) != "Mn")
        return [w for w in re.findall(r"[a-z0-9_\-]+", t) if len(w) >= 2]


def load_session_state(state_file: Path) -> dict:
    """Đọc file trạng thái phiên làm việc."""
    if state_file.is_file():
        try:
            return json.loads(state_file.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_session_state(state_file: Path, state: dict) -> None:
    """Ghi file trạng thái phiên làm việc."""
    try:
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def get_session_seen(state: dict, session_id: Optional[str], cwd: str, now_ts: float) -> Tuple[str, Set[str], Set[str]]:
    """Lấy danh sách nút và skill đã đẩy trong phiên (chỉ khử trùng lặp khi có session_id)."""
    if not session_id:
        return "", set(), set()
    skey = f"sess:{session_id}"
    sess_data = state.get("sessions", {}).get(skey, {})
    last_ts = sess_data.get("last_ts", now_ts)
    if now_ts - last_ts > SESSION_WINDOW_SEC:
        return skey, set(), set()
    seen_nodes = set(sess_data.get("nodes", []))
    seen_skills = set(sess_data.get("skills", []))
    return skey, seen_nodes, seen_skills


def update_session_seen(
    state: dict,
    session_key: str,
    new_nodes: List[str],
    new_skills: List[str],
    now_ts: float,
) -> None:
    """Cập nhật các nút và skill mới đã đẩy vào trạng thái phiên."""
    if not session_key:
        return
    sessions = state.setdefault("sessions", {})
    sess_data = sessions.setdefault(session_key, {"last_ts": now_ts, "nodes": [], "skills": []})
    sess_data["last_ts"] = now_ts
    sess_data["nodes"] = list(dict.fromkeys(sess_data.get("nodes", []) + new_nodes))
    sess_data["skills"] = list(dict.fromkeys(sess_data.get("skills", []) + new_skills))


def log_push(
    log_file: Path,
    prompt: str,
    pushed_nodes: List[str],
    pushed_skills: List[str],
    tokens: int,
    session_id: Optional[str] = None,
) -> None:
    """Ghi nhật ký vào file knowledge-push.jsonl."""
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "session_id": session_id or "",
            "q": prompt[:200],
            "pushed_nodes": pushed_nodes,
            "pushed_skills": pushed_skills,
            "nodes": pushed_nodes,     # Trường tương thích bổ sung
            "skills": pushed_skills,   # Trường tương thích bổ sung
            "tokens": tokens,
        }
        with open(log_file, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as exc:
        if os.environ.get("DEBUG_KNOWLEDGE_HOOK") == "1":
            sys.stderr.write(f"[knowledge-hook] Cảnh báo không ghi được log push: {exc}\n")


def _load_bilingual_module(root_path: Path):
    """Nạp scripts/bilingual-query.py nếu tồn tại."""
    bq_file = root_path / "scripts" / "bilingual-query.py"
    if not bq_file.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("bilingual_query", str(bq_file))
        if not spec or not spec.loader:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def _expand_bilingual_hints(prompt: str, root_path: Path, meaningful_tokens: List[str]) -> List[str]:
    """Mở rộng từ khóa đồng nghĩa song ngữ Việt-Anh khi đã có tối thiểu 1 token có nghĩa."""
    if not meaningful_tokens:
        return []
    bq_mod = _load_bilingual_module(root_path)
    if not bq_mod or not hasattr(bq_mod, "expand_bilingual_query"):
        return []
    try:
        syn_path = root_path / "agents" / "knowledge" / "synonyms.json"
        syn_dict = bq_mod.load_synonyms(syn_path) if syn_path.is_file() else {}
        res = bq_mod.expand_bilingual_query(prompt, synonyms_dict=syn_dict)
    except Exception:
        return []
    hints = [
        tok.lower().strip()
        for tok in res.get("expanded_en_code_tokens", [])
        if tok.lower().strip() and tok.lower().strip() not in FALLBACK_GENERIC_TOKENS and tok.lower().strip() not in meaningful_tokens
    ]
    return list(dict.fromkeys(hints))


def _extract_node_outline(root_path: Path, content_ref: str, raw_summary: str = "") -> Tuple[str, List[str], str]:
    """Đọc tóm tắt, các mục đầu và con trỏ dòng mặc định của node."""
    summary = raw_summary or ""
    headings: List[str] = []
    default_ptr = content_ref or ""
    content_path = root_path / content_ref if content_ref else None
    if not (content_path and content_path.is_file()):
        return summary[:140], headings, default_ptr
    try:
        text = content_path.read_text(encoding="utf-8", errors="ignore")
        sum_out, heading_dicts, formatted_heads = outline_with_pointers(text, rel_path=content_ref or "")
        summary = raw_summary or sum_out
        headings = formatted_heads[:3]
        if heading_dicts:
            default_ptr = heading_dicts[0]["pointer"]
        elif text:
            default_ptr = format_pointer(content_ref or "", 1, max(1, len(text.splitlines())))
    except Exception:
        pass
    return (summary or "")[:140], headings, default_ptr


def _load_manifest_nodes(root_path: Path) -> List[Dict[str, Any]]:
    """Đọc danh sách node từ manifest cục bộ hoặc manifest gốc."""
    manifest_file = root_path / ".local" / "knowledge-manifest.json"
    if not manifest_file.is_file():
        manifest_file = root_path / "agents" / "knowledge" / "knowledge-manifest.json"
    if not manifest_file.is_file():
        return []
    try:
        return json.loads(manifest_file.read_text(encoding="utf-8")).get("nodes", [])
    except Exception:
        return []


def _score_fallback_node(
    node: Dict[str, Any],
    prompt_toks: Set[str],
    hint_toks: Set[str],
    root_path: Path,
) -> Optional[Tuple[float, Dict[str, Any]]]:
    """Tính điểm dự phòng cho một node tri thức."""
    nid = node.get("id", "")
    if nid.startswith("Skill:") or nid.startswith("Role:"):
        return None
    keywords = node.get("keywords", [])
    kw_str = keywords if isinstance(keywords, str) else " ".join(keywords)
    target_text = f"{nid} {node.get('title', '')} {kw_str} {node.get('summary', '')}"
    node_toks = {t for t in tokens_of(target_text) if t not in FALLBACK_GENERIC_TOKENS}
    direct_hits = len(prompt_toks.intersection(node_toks))
    hint_hits = len(hint_toks.intersection(node_toks))
    if direct_hits < MIN_STRONG_TOKENS and not (direct_hits >= 1 and hint_hits >= 2):
        return None
    score = direct_hits * 120.0 + hint_hits * 70.0
    if score < MIN_KNOWLEDGE_SCORE:
        return None
    cref = node.get("content_ref", "")
    summary, headings, default_ptr = _extract_node_outline(root_path, cref, node.get("summary", ""))
    return (score, {
        "id": nid, "title": node.get("title", ""), "summary": summary,
        "content_ref": cref, "headings": headings, "default_pointer": default_ptr, "score": score,
    })


def _fallback_search_nodes(root_path: Path, prompt: str, max_hits: int = MAX_KNOWLEDGE_HITS) -> List[Dict[str, Any]]:
    """Tìm kiếm tri thức dự phòng khi agent_core chưa được cài đặt."""
    nodes = _load_manifest_nodes(root_path)
    if not nodes:
        return []
    prompt_toks = {t for t in tokens_of(prompt) if t not in FALLBACK_GENERIC_TOKENS}
    if not prompt_toks:
        return []
    hint_toks = set(_expand_bilingual_hints(prompt, root_path, list(prompt_toks)))
    if len(prompt_toks) < MIN_STRONG_TOKENS and not hint_toks:
        return []
    scored = [res for n in nodes if (res := _score_fallback_node(n, prompt_toks, hint_toks, root_path)) is not None]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored[:max_hits]]


PUSH_SKILL_HINTS = False  # đặt True để hiện lại gợi ý skill trong lời nhắc


def _format_bundle(nodes_to_push: List[Dict[str, Any]], skills_to_push: List[Dict[str, Any]], compact: bool = False) -> str:
    """Định dạng gói con trỏ; chế độ compact bỏ tóm tắt/mục để giữ gọn dưới trần ký tự."""
    lines = [
        "💡 Gợi ý tri thức & kỹ năng JIT (chỉ đọc con trỏ cần thiết, không nạp cả file):"
    ]
    if nodes_to_push:
        lines.append("• Tri thức:")
        for n in nodes_to_push:
            ptr = n.get("default_pointer") or n.get("content_ref") or ""
            if compact:
                lines.append(f"  - [{n['id']}] {n['title']}. Đọc: python3 scripts/lay-doan.py {ptr}")
            else:
                head_str = f" (Mục: {' | '.join(n['headings'])})" if n.get("headings") else ""
                sum_str = f": {n['summary']}" if n.get("summary") else ""
                lines.append(f"  - [{n['id']}] {n['title']}{sum_str}. Đọc: python3 scripts/lay-doan.py {ptr}{head_str}")

    if skills_to_push and PUSH_SKILL_HINTS:
        lines.append("• Kỹ năng:")
        for s in skills_to_push:
            if compact:
                lines.append(f"  - [{s['name']}] {s['path']}")
            else:
                desc_str = f" — {s['desc']}" if s.get("desc") else ""
                lines.append(f"  - [{s['name']}] {s['path']}{desc_str}")

    return "\n".join(lines)


def _route_matching_skills(root_path: Path, prompt: str, max_skills: int) -> List[Dict[str, Any]]:
    """Định tuyến top skills phù hợp với prompt qua skill-router.py."""
    router_mod = load_skill_router(root_path)
    if not router_mod:
        return []
    meaningful = set(tokens_of(prompt)) - GENERIC_SKILL_FILTER_TOKENS
    if not meaningful:
        return []
    try:
        ranked = router_mod.route_skills(prompt, router_mod.discover_all_skills(root_path), top_k=max_skills, min_score=MIN_SKILL_SCORE)
    except Exception:
        return []
    matched: List[Dict[str, Any]] = []
    for score, s in ranked:
        s_name = s.get("name", "")
        s_desc = s.get("description", "")
        s_rules = s.get("rules_checklist", [])
        tokens_pool = set(tokens_of(f"{s_name} {s_desc} {' '.join(s_rules)}"))
        if not tokens_pool.intersection(meaningful):
            continue
        spath = s.get("path", "")
        skill_file = spath if spath.endswith("SKILL.md") else f"{spath}/SKILL.md"
        matched.append({
            "name": s_name, "path": skill_file, "desc": s_desc[:120],
            "rules": s_rules[:3], "score": round(score, 2),
        })
    return matched


def _node_passes_threshold(
    node: Any,
    score: float,
    top_score: float,
    meaningful_q: List[str],
    hint_toks: List[str],
    S_mod: Any,
    root_path: Path,
) -> bool:
    """Kiểm tra node có đủ độ khớp trực tiếp hoặc khớp gợi ý song ngữ không."""
    if score < MIN_KNOWLEDGE_SCORE or score < 0.5 * top_score:
        return False
    cand_sets, _ = S_mod._field_sets(node, str(root_path))
    direct_hits = sum(1 for t in meaningful_q if any(S_mod._has(t, cand_sets[f]) for f in STRONG_FIELDS))
    hint_hits = sum(1 for t in hint_toks if any(S_mod._has(t, cand_sets[f]) for f in STRONG_FIELDS))
    return direct_hits >= MIN_STRONG_TOKENS or (direct_hits >= 1 and hint_hits >= 2)


def _search_core_nodes(root_path: Path, prompt: str, max_knowledge: int) -> Tuple[bool, List[Dict[str, Any]]]:
    """Tra cứu tri thức qua agent_core.knowledge với mở rộng song ngữ và ngưỡng chống nhiễu."""
    try:
        from agent_core.knowledge.catalog import load_catalog
        from agent_core.knowledge import search as S

        local_manifest = root_path / ".local" / "knowledge-manifest.json"
        manifest_rel = ".local/knowledge-manifest.json" if local_manifest.is_file() else "agents/knowledge/knowledge-manifest.json"
        meaningful_q = [t for t in S.tokens_of(prompt) if t not in FALLBACK_GENERIC_TOKENS]
        if not meaningful_q:
            return True, []
        hint_toks = _expand_bilingual_hints(prompt, root_path, meaningful_q)
        search_query = f"{prompt} {' '.join(hint_toks[:8])}".strip() if hint_toks else prompt
        catalog = load_catalog(str(root_path), filename=manifest_rel)
        ranked = S.rank(catalog, str(root_path), search_query)
    except Exception:
        return False, []
    candidates = [(sc, n) for sc, n in ranked if not n.id.startswith("Skill:") and not n.id.startswith("Role:")]
    if not candidates:
        return True, []
    top_score = candidates[0][0]
    matched: List[Dict[str, Any]] = []
    for score, node in candidates[:max_knowledge * 2]:
        if not _node_passes_threshold(node, score, top_score, meaningful_q, hint_toks, S, root_path):
            continue
        summary, headings, default_ptr = _extract_node_outline(root_path, node.content_ref or "", node.raw_data.get("summary", ""))
        matched.append({
            "id": node.id, "title": node.title, "summary": summary, "content_ref": node.content_ref,
            "headings": headings, "default_pointer": default_ptr, "score": score,
        })
        if len(matched) >= max_knowledge:
            break
    return True, matched


def _trim_bundle_to_budget(nodes_to_push: List[Dict[str, Any]], skills_to_push: List[Dict[str, Any]]) -> Tuple[str, int]:
    """Định dạng gói con trỏ và cắt gọn nếu vượt ngưỡng token hoặc ký tự."""
    output_text = _format_bundle(nodes_to_push, skills_to_push, compact=False)
    tokens = estimate_tokens(output_text)
    if tokens <= MAX_BUDGET_TOKENS and len(output_text) <= MAX_OUTPUT_CHARS:
        return output_text, tokens
    output_text = _format_bundle(nodes_to_push, skills_to_push, compact=True)
    tokens = estimate_tokens(output_text)
    while len(skills_to_push) > 1 and (tokens > MAX_BUDGET_TOKENS or len(output_text) > MAX_OUTPUT_CHARS):
        skills_to_push.pop()
        output_text = _format_bundle(nodes_to_push, skills_to_push, compact=True)
        tokens = estimate_tokens(output_text)
    while len(nodes_to_push) > 1 and (tokens > MAX_BUDGET_TOKENS or len(output_text) > MAX_OUTPUT_CHARS):
        nodes_to_push.pop()
        output_text = _format_bundle(nodes_to_push, skills_to_push, compact=True)
        tokens = estimate_tokens(output_text)
    return output_text, tokens


def _apply_session_dedup(
    matched_nodes: List[Dict[str, Any]],
    matched_skills: List[Dict[str, Any]],
    session_id: Optional[str],
    cwd: str,
    bypass_dedup: bool,
    state_file: Path,
    now_ts: float,
) -> Tuple[str, dict, List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Lọc bớt nút/skill đã đẩy trong cùng phiên nếu có session_id."""
    if not session_id or bypass_dedup:
        return "", {}, list(matched_nodes), list(matched_skills)
    state = load_session_state(state_file)
    session_key, seen_nodes, seen_skills = get_session_seen(state, session_id, cwd, now_ts)
    nodes_to_push = [n for n in matched_nodes if n["id"] not in seen_nodes]
    skills_to_push = [s for s in matched_skills if s["name"] not in seen_skills]
    return session_key, state, nodes_to_push, skills_to_push


def _record_push_state(
    prompt: str,
    nodes_to_push: List[Dict[str, Any]],
    skills_to_push: List[Dict[str, Any]],
    tokens: int,
    session_id: Optional[str],
    s_key: str,
    state: dict,
    eff_state: Path,
    eff_log: Path,
    now_ts: float,
) -> None:
    """Lưu trạng thái phiên và ghi nhật ký đẩy tri thức."""
    pushed_ids = [n["id"] for n in nodes_to_push]
    pushed_skills = [s["name"] for s in skills_to_push]
    if session_id and s_key:
        update_session_seen(state, s_key, pushed_ids, pushed_skills, now_ts)
        save_session_state(eff_state, state)
    log_push(eff_log, prompt, pushed_ids, pushed_skills, tokens, session_id)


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
    """Phân tích prompt, định tuyến tri thức/skill theo Progressive Disclosure ≤ 1.200 tokens."""
    empty_result = {"output": "", "nodes": [], "skills": [], "tokens": 0}
    prompt = (prompt or "").strip()
    if os.environ.get("AGENT_BASE_NO_HOOK") == "1" or len(prompt) < 12 or prompt.startswith("/"):
        return empty_result
    if not [t for t in tokens_of(prompt) if t not in FALLBACK_GENERIC_TOKENS]:
        return empty_result

    root_path = root or resolve_root()
    if str(root_path) not in sys.path:
        sys.path.insert(0, str(root_path))

    matched_skills = _route_matching_skills(root_path, prompt, max_skills)
    used_core, matched_nodes = _search_core_nodes(root_path, prompt, max_knowledge)
    if not used_core and not matched_nodes:
        matched_nodes = _fallback_search_nodes(root_path, prompt, max_hits=max_knowledge)
    if not matched_nodes and not matched_skills:
        return empty_result

    now_ts = datetime.now(timezone.utc).timestamp()
    state_dir = resolve_state_dir(root_path)
    eff_state = state_file or (state_dir / "knowledge-session-state.json")
    eff_log = log_file or (state_dir / "knowledge-push.jsonl")
    s_key, state, nodes_to_push, skills_to_push = _apply_session_dedup(
        matched_nodes, matched_skills, session_id, cwd or str(Path.cwd()), bypass_dedup, eff_state, now_ts
    )
    if not nodes_to_push and not skills_to_push:
        return empty_result

    output_text, tokens = _trim_bundle_to_budget(nodes_to_push, skills_to_push)
    if not bypass_dedup:
        _record_push_state(prompt, nodes_to_push, skills_to_push, tokens, session_id, s_key, state, eff_state, eff_log, now_ts)
    return {"output": output_text, "nodes": nodes_to_push, "skills": skills_to_push, "tokens": tokens}


def resolve_task_requirements(task_desc: str, root: Optional[Path] = None) -> Tuple[List[str], List[str]]:
    """
    Hàm công khai ổn định cho các công cụ ngoài (như ap-dung-gate.py).
    Trả về (danh_sach_node_id, danh_sach_skill_name) cho mô tả task,
    không phụ thuộc trạng thái phiên và không ghi nhật ký.
    """
    res = suggest(task_desc, root=root, bypass_dedup=True)
    nodes = [n["id"] for n in res.get("nodes", []) if isinstance(n, dict) and "id" in n]
    skills = [s["name"] for s in res.get("skills", []) if isinstance(s, dict) and "name" in s]
    return nodes, skills


def _render_card_block(res: Dict[str, Any]) -> str:
    """Kết xuất khối `## Gói tri thức và skill (tự sinh)` từ kết quả suggest."""
    lines = ["## Gói tri thức và skill (tự sinh)"]
    if not res["nodes"] and not res["skills"]:
        lines.append("(Không có tri thức hoặc kỹ năng chuyên biệt vượt ngưỡng cho thẻ tác vụ này)\n")
        return "\n".join(lines) + "\n"
    if res["nodes"]:
        lines.append("- Tri thức:")
        for n in res["nodes"]:
            ptr = n.get("default_pointer") or n.get("content_ref") or ""
            reason = n.get("summary") or n.get("title") or ""
            lines.append(f"  - `{n['id']}`: `{ptr}` — Lý do: {reason}")
    if res["skills"]:
        lines.append("- Kỹ năng:")
        for s in res["skills"]:
            lines.append(f"  - `{s['name']}`: `{s['path']}` — Lý do: {s.get('desc', 'Áp dụng quy chuẩn kỹ năng')}")
    lines.append("")
    return "\n".join(lines) + "\n"


def update_task_card(card_path: Path, root: Optional[Path] = None) -> bool:
    """Ghim khối `## Gói tri thức và skill (tự sinh)` vào task card mà không nhân đôi."""
    if not card_path.is_file():
        sys.stderr.write(f"❌ Không tìm thấy file task card: {card_path}\n")
        return False
    content = card_path.read_text(encoding="utf-8")
    block_re = re.compile(r"(?ms)^## Gói tri thức và skill \(tự sinh\)\s*.*?(?=(?:^## |\Z))")
    clean_content = block_re.sub("", content).strip()
    res = suggest(clean_content[:2500], root=root, bypass_dedup=True, max_knowledge=MAX_KNOWLEDGE_HITS, max_skills=MAX_SKILL_HITS)
    new_block = _render_card_block(res)
    if block_re.search(content):
        updated = block_re.sub(new_block, content)
    else:
        m = re.search(r"(?m)^##\s+", content)
        updated = (content[:m.start()] + new_block + "\n" + content[m.start():]) if m else (content + "\n\n" + new_block)
    card_path.write_text(updated, encoding="utf-8")
    print(f"✅ Đã cập nhật Gói tri thức và skill (tự sinh) vào: {card_path}")
    return True


def _extract_hook_context(payload: dict, session_id: Optional[str], cwd: str) -> Tuple[str, Optional[str], str, bool]:
    """Trích xuất (prompt, session_id, cwd, is_agy) từ payload Claude Code hoặc Antigravity."""
    ws_paths = payload.get("workspacePaths") if isinstance(payload.get("workspacePaths"), list) else []
    hook_cwd = payload.get("cwd") or (ws_paths[0] if ws_paths else None) or cwd
    is_agy = ("lastUserInput" in payload) or ("conversationId" in payload)
    prompt = str(payload.get("prompt") or payload.get("lastUserInput") or "")
    sid = session_id or payload.get("session_id") or payload.get("conversationId")
    return prompt, sid, str(hook_cwd), is_agy


def _read_hook_stdin(args_prompt: Optional[str], session_id: Optional[str], cwd: str) -> Tuple[str, Optional[str], str, bool]:
    """Đọc prompt, session_id, cwd và nhận diện định dạng AGY từ CLI hoặc JSON stdin."""
    if args_prompt is not None:
        return args_prompt, session_id, cwd, False
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw and raw.strip() else None
    except Exception:
        return "", session_id, cwd, False
    if not isinstance(payload, dict):
        return "", session_id, cwd, False
    return _extract_hook_context(payload, session_id, cwd)


def _parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="knowledge-hook: Tự động đẩy tri thức & kỹ năng JIT hoặc ghim vào Task Card")
    parser.add_argument("-p", "--prompt", help="Nội dung prompt kiểm tra trực tiếp qua CLI")
    parser.add_argument("--task-card", help="Đường dẫn file task card cần ghim gói tri thức và skill")
    parser.add_argument("--root", help="Thư mục gốc của agent-base")
    parser.add_argument("--session-id", help="Session ID thủ công để kiểm tra dedup")
    parser.add_argument("--state-file", help="Đường dẫn file lưu trạng thái phiên")
    parser.add_argument("--log-file", help="Đường dẫn file nhật ký push")
    parser.add_argument("--bypass-dedup", action="store_true", help="Bỏ qua cơ chế khử trùng lặp theo phiên")
    parser.add_argument("--reset-session", action="store_true", help="Xóa lịch sử session hiện tại")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả gợi ý đầy đủ dạng JSON")
    parser.add_argument("--text", action="store_true", help="Xuất plain text thay vì JSON UserPromptSubmit")
    return parser.parse_args()


def _emit_suggest_result(res: Dict[str, Any], as_json: bool, as_text: bool, is_agy: bool = False) -> None:
    """In kết quả suggest theo định dạng JSON đầy đủ, text thuần, Antigravity PreInvocation hoặc UserPromptSubmit JSON."""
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
    hook_payload = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": res["output"]}}
    print(json.dumps(hook_payload, ensure_ascii=False))


def main() -> int:
    args = _parse_cli_args()
    state_path = Path(args.state_file).resolve() if args.state_file else None
    log_path = Path(args.log_file).resolve() if args.log_file else None

    prompt, session_id, cwd, is_agy = _read_hook_stdin(args.prompt, args.session_id or os.environ.get("CLAUDE_SESSION_ID"), os.getcwd())
    root_path = resolve_root(args.root or (cwd if is_agy and cwd else None))

    if args.reset_session:
        target_state = state_path or (resolve_state_dir(root_path) / "knowledge-session-state.json")
        if target_state.is_file():
            target_state.unlink(missing_ok=True)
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
