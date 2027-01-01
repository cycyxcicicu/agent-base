#!/usr/bin/env python3
"""scripts/chan-khi-chua-doc-goi.py

Hook PreToolUse kiểm tra và chặn sửa mã nguồn khi Agent chưa đọc gói tri thức và kỹ năng được ghim trong Task Card.
Nâng cấp G30:
- Đọc JSON hook từ stdin theo đặc tả Anthropic Claude Code Hooks (PreToolUse).
- Kiểm tra công cụ Edit / Write lên file mã nguồn (.java, .ts, .tsx, .py, .sql, .yaml...).
- Đối chiếu với khối `## Gói tri thức và skill (tự sinh)` trong Task Card và nhật ký tra cứu thực tế:
  * .local/knowledge-usage.jsonl (từ knowledge.py query)
  * .local/knowledge-push.jsonl (từ knowledge-hook.py)
  * Tự động điều hướng theo AGENT_BASE_STATE_DIR qua module dùng chung knowledge_pointer.py.
- Mặc định: Chế độ chỉ cảnh báo (--warn-only hoặc không truyền --enforce), trả allow kèm additionalContext cảnh báo.
- Chặn cứng: Chỉ khi có cờ --enforce hoặc biến môi trường AGENT_BASE_ENFORCE_GATE=1.
- Chế độ cho qua rõ ràng (Bypass):
  * Biến môi trường AGENT_BASE_NO_GATE=1 hoặc cờ --bypass.
  * Chưa có Task Card (chế độ ad-hoc / việc nhỏ).
  * Task Card không có khối gói tri thức hoặc khối rỗng.
  * File không phải mã nguồn (tài liệu .md, .txt, .csv, .drawio...).
  * File là bài kiểm thử mới (hỗ trợ TDD Fast-Path).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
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
REPO_ROOT = CURRENT_DIR.parent
for _p in (str(REPO_ROOT), str(CURRENT_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from knowledge_pointer import resolve_state_dir, find_knowledge_log_paths
except ImportError:
    def resolve_state_dir(root_path: Optional[Path] = None) -> Path:
        env_val = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
        if env_val:
            return Path(env_val).expanduser().resolve()
        base = root_path or Path.cwd()
        return (base / ".local").resolve()

    def find_knowledge_log_paths(root_dir: Optional[Path] = None) -> List[Path]:
        base = root_dir or Path.cwd()
        sdir = resolve_state_dir(base)
        candidates = [
            sdir / "knowledge-usage.jsonl",
            sdir / "knowledge-push.jsonl",
            sdir / "knowledge-hook.jsonl",
            base / ".local" / "knowledge-usage.jsonl",
            base / ".local" / "knowledge-push.jsonl",
            base / ".local" / "knowledge-hook.jsonl",
        ]
        existing = [p for p in candidates if p.is_file()]
        seen = set()
        res = []
        for p in existing:
            r = p.resolve()
            if r not in seen:
                seen.add(r)
                res.append(p)
        return res

SOURCE_EXTENSIONS = {
    ".java", ".ts", ".tsx", ".js", ".jsx", ".py", ".sql",
    ".go", ".kt", ".rs", ".c", ".cpp", ".h", ".cs", ".rb", ".php",
}
EDIT_TOOL_NAMES = {
    "Edit", "Write", "MultiEdit",
    "edit_file", "write_file", "write_to_file", "replace_file_content", "multi_replace_file_content",
}

MCP_SKILL_GUARD_MAP: Dict[str, Dict[str, Any]] = {
    "mcp__testlink__testlink_create_test_case": {
        "any_of": ("testlink-qa-writing", "testlink-happycase-gdt"),
        "enforce_allowed": True,
    },
    "mcp__testlink__testlink_update_test_case": {
        "any_of": ("testlink-qa-writing", "testlink-happycase-gdt"),
        "enforce_allowed": True,
    },
    "mcp__chrome-devtools__navigate_page": {
        "any_of": ("chrome-devtools", "browse", "qa-web"),
        "enforce_allowed": False,
    },
    "mcp__mantisbt__create_issue": {
        "any_of": ("delivery-handover-gdt",),
        "enforce_allowed": True,
    },
    "mcp__mantisbt__update_issue": {
        "any_of": ("delivery-handover-gdt",),
        "enforce_allowed": True,
    },
}
DEFAULT_TRUNK_PATHS = (
    "AGENTS.md", "agents/**", "scripts/**", "agent_core/**",
    ".agents/**", ".githooks/**", "**/migrations/**", "**/auth/**",
    "**/security/**", "**/core/**",
)
HUMAN_DOC_GLOBS = (
    "README.md", "docs/spec/**", "docs/requirements/**", "docs/product/**",
    "doc/spec/**", "doc/requirements/**", "doc/product/**",
)

TEST_FILE_PATTERNS = [
    r"[\\/]test[\\/]",
    r"[\\/]tests[\\/]",
    r"[\\/]__tests__[\\/]",
    r"Test\.java$",
    r"Tests\.java$",
    r"TestCase\.java$",
    r"(?:^|[\\/])test_.*\.py$",
    r"(?:^|[\\/]).*_test\.py$",
    r"\.spec\.[jt]sx?$",
    r"\.test\.[jt]sx?$",
]


def _strip_dot_slash(s: str) -> str:
    """Loại bỏ tiền tố './' hoặc '/' ở đầu đường dẫn mà không làm mất dấu '.' của dotfile."""
    return re.sub(r"^(?:\./)+", "", s.lstrip("/"))


def _rel_posix(file_path: str, root_dir: Path) -> str:
    """Chuẩn hóa đường dẫn về dạng POSIX tương đối theo root_dir."""
    raw = (file_path or "").replace("\\", "/").strip()
    if not raw:
        return ""
    p = Path(raw)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(root_dir.resolve()).as_posix()
        except ValueError:
            return raw
    return _strip_dot_slash(raw)


def _match_glob(rel_path: str, pattern: str) -> bool:
    """Khớp đường dẫn với glob hỗ trợ `**`."""
    pat = _strip_dot_slash(pattern.replace("\\", "/").strip())
    if pat == "*":
        return True
    parts = [re.escape(p).replace(r"\*", "[^/]*").replace(r"\?", "[^/]") for p in pat.split("**")]
    regex_str = ("^" + ".*".join(parts) + "$").replace("/.*/", "/(?:.*/)?")
    if regex_str.startswith("^.*/"):
        regex_str = "^(?:.*/)?" + regex_str[4:]
    return bool(re.match(regex_str, rel_path))


def is_source_code_file(file_path: str) -> bool:
    """Kiểm tra đường dẫn có phải là file mã nguồn hay không."""
    return Path(file_path).suffix.lower() in SOURCE_EXTENSIONS


def is_test_file(file_path: str) -> bool:
    """Kiểm tra xem file có phải là file kiểm thử (test) hay không."""
    normalized = file_path.replace("\\", "/")
    return any(re.search(pattern, normalized, re.IGNORECASE) for pattern in TEST_FILE_PATTERNS)


def normalize_node_id(node_id: str) -> str:
    """Chuẩn hóa node ID để so sánh không phân biệt hoa thường và tiền tố namespace."""
    nid = node_id.strip().lower()
    return nid.split(":", 1)[1] if ":" in nid else nid


def resolve_project_root(cli_root: Optional[str] = None, hook_cwd: Optional[str] = None) -> Path:
    """Xác định thư mục gốc làm việc."""
    for candidate in (cli_root, hook_cwd, os.environ.get("AGENT_BASE_DIR"), os.environ.get("CLAUDE_PROJECT_DIR")):
        if candidate:
            p = Path(candidate).expanduser().resolve()
            if p.is_dir():
                return p
    return Path.cwd().resolve()


def _read_current_task_pointer(root_dir: Path) -> Optional[Path]:
    """Đọc đường dẫn card từ file current-task trong state dir."""
    state_dir = resolve_state_dir(root_dir)
    for sdir in (state_dir, root_dir / ".local"):
        ptr_file = sdir / "current-task"
        if not ptr_file.is_file():
            continue
        try:
            lines = ptr_file.read_text(encoding="utf-8").strip().splitlines()
            if not lines:
                continue
            p = Path(lines[0].strip())
            resolved = p if p.is_absolute() else (root_dir / p).resolve()
            if resolved.is_file():
                return resolved
        except Exception:
            continue
    return None


def _parse_card_frontmatter_scope(text: str) -> Tuple[List[str], List[str], str]:
    """Trích xuất scope_edit, scope_deny và branch từ frontmatter của Task Card."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    if not m:
        return [], [], ""
    scope_edit: List[str] = []
    scope_deny: List[str] = []
    branch = ""
    active_list: Optional[List[str]] = None
    for raw_line in m.group(1).splitlines():
        s = raw_line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("- ") and active_list is not None:
            active_list.append(s[2:].strip().strip("\"'"))
            continue
        active_list = scope_edit if s.startswith("scope_edit:") else (scope_deny if s.startswith("scope_deny:") else None)
        if s.startswith("branch:"):
            branch = s.split(":", 1)[1].strip().strip("\"'")
    return scope_edit, scope_deny, branch


def _current_git_branch(root_dir: Path) -> str:
    """Lấy tên nhánh git hiện tại (rỗng nếu không phải repo git)."""
    if not (root_dir / ".git").exists():
        return ""
    try:
        import subprocess
        res = subprocess.run(
            ["git", "-C", str(root_dir), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, check=False,
        )
        return res.stdout.strip() if res.returncode == 0 else ""
    except Exception:
        return ""


def _card_matches_target(card_text: str, rel_target: str, current_branch: str) -> Tuple[bool, bool]:
    """Kiểm tra card `doing` có khớp file mục tiêu và nhánh hiện tại không. Trả về (matched, has_scope)."""
    scope_edit, scope_deny, branch = _parse_card_frontmatter_scope(card_text)
    if branch and current_branch and branch != current_branch:
        return False, bool(scope_edit)
    if scope_edit:
        if not rel_target:
            return True, True
        in_edit = any(_match_glob(rel_target, pat) for pat in scope_edit)
        in_deny = any(_match_glob(rel_target, pat) for pat in scope_deny)
        return (in_edit and not in_deny), True
    return True, False


def find_active_task_card(root_dir: Path, cli_card: Optional[str] = None, target_file: str = "") -> Optional[Path]:
    """Tìm task card đang thực hiện; không bám nhầm card `doing` cũ lệch scope khi chưa ghim current-task."""
    if cli_card:
        p = Path(cli_card)
        resolved = p if p.is_absolute() else (root_dir / p).resolve()
        if resolved.is_file():
            return resolved
    pinned = _read_current_task_pointer(root_dir)
    if pinned:
        return pinned

    rel_target = _rel_posix(target_file, root_dir)
    current_branch = _current_git_branch(root_dir)
    unscoped_candidates: List[Path] = []
    for td in (root_dir / "tasks", root_dir / "doc" / "delivery" / "tasks", root_dir / "doc" / "features"):
        if not td.is_dir():
            continue
        for card in sorted(td.rglob("*.md")):
            if card.name in ("BOARD.md", "README.md", "INDEX.md", "quick-log.md"):
                continue
            text = card.read_text(encoding="utf-8", errors="replace")
            if not re.search(r"status:\s*['\"]?(doing|in_progress|DOING)['\"]?", text):
                continue
            matched, has_scope = _card_matches_target(text, rel_target, current_branch)
            if matched and has_scope:
                return card
            if matched and not has_scope:
                unscoped_candidates.append(card)
    return unscoped_candidates[0] if len(unscoped_candidates) == 1 and not rel_target else None


def _extract_backtick_items(section_text: str) -> List[str]:
    """Trích xuất các mã định danh nằm trong backtick ở từng dòng danh sách."""
    items: List[str] = []
    for line in section_text.splitlines():
        s = line.strip()
        if not s or not (s.startswith("-") or s.startswith("*")):
            continue
        m_id = re.search(r"`([^`]+)`", s)
        if m_id:
            val = m_id.group(1).strip()
            if val and val.lower() != "không có":
                items.append(val)
    return items


def extract_required_knowledge_from_card(card_path: Path) -> Tuple[Set[str], Set[str]]:
    """Trích xuất tập hợp các node tri thức và skill được yêu cầu từ Task Card."""
    if not card_path.is_file():
        return set(), set()
    content = card_path.read_text(encoding="utf-8", errors="replace")
    block_match = re.search(r"(?ms)^## Gói tri thức và skill \(tự sinh\)\s*(.*?)(?=(?:^## |\Z))", content)
    if not block_match:
        block_match = re.search(r"(?ms)^## (?:Tri thức & Kỹ năng yêu cầu|Knowledge & Skills)\s*(.*?)(?=(?:^## |\Z))", content)
    if not block_match:
        return set(), set()
    block_text = block_match.group(1).strip()
    if not block_text or "Không có tri thức hoặc kỹ năng" in block_text:
        return set(), set()

    m_know = re.search(r"[-*]\s*Tri\s+thức\s*:(.*?)(?=[-*\s]+Kỹ\s+năng\s*:|\Z)", block_text, re.DOTALL | re.IGNORECASE)
    req_nodes = _extract_backtick_items(m_know.group(1)) if m_know else re.findall(r"`([A-Za-z0-9_-]+:[A-Za-z0-9_-]+)`", block_text)

    m_skill = re.search(r"[-*]\s*Kỹ\s+năng\s*:(.*?)(?=[-*\s]+Tri\s+thức\s*:|\Z)", block_text, re.DOTALL | re.IGNORECASE)
    if m_skill:
        req_skills = _extract_backtick_items(m_skill.group(1))
    else:
        sec = re.search(r"(?ms)(?:Kỹ năng|Skills):\s*(.*?)(?=(?:- Tri thức|\Z))", block_text)
        req_skills = re.findall(r"`([a-z0-9_-]+(?:-gdt)?)`", sec.group(1)) if sec else []
    return set(req_nodes), set(req_skills)


def _record_node_variants(target: Set[str], raw_val: str) -> None:
    """Thêm các biến thể chuẩn hóa của node ID vào tập đã dùng."""
    s = raw_val.strip()
    if not s:
        return
    target.add(s)
    target.add(s.lower())
    target.add(normalize_node_id(s))


def _record_skill_variants(target: Set[str], raw_val: str) -> None:
    """Thêm các biến thể chuẩn hóa của skill vào tập đã dùng."""
    s = raw_val.strip()
    if s:
        target.add(s)
        target.add(s.lower())


def _ingest_usage_record(data: dict, used_nodes: Set[str], used_skills: Set[str]) -> None:
    """Trích xuất node và skill từ một bản ghi JSON log."""
    for field in ("hits", "related", "pushed_nodes", "nodes"):
        for item in (data.get(field) if isinstance(data.get(field), list) else []):
            if isinstance(item, str):
                _record_node_variants(used_nodes, item)
    if isinstance(data.get("node_id"), str):
        _record_node_variants(used_nodes, data["node_id"])
    for field in ("pushed_skills", "skills"):
        for item in (data.get(field) if isinstance(data.get(field), list) else []):
            if isinstance(item, str):
                _record_skill_variants(used_skills, item)
    if isinstance(data.get("skill_name"), str):
        _record_skill_variants(used_skills, data["skill_name"])


def _ingest_jsonl_file(path: Path, used_nodes: Set[str], used_skills: Set[str], session_id: str = "") -> None:
    """Đọc một tệp jsonl nhật ký và nạp vào tập đã tra cứu (lọc theo session_id nếu có)."""
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return
    for line in lines:
        if not line.strip():
            continue
        try:
            data = json.loads(line)
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        src = str(data.get("source") or "")
        if src not in ("post_read", "post_skill", "lay_doan"):
            continue
        if str(data.get("session_id") or "").strip() != session_id.strip():
            continue
        _ingest_usage_record(data, used_nodes, used_skills)


def load_knowledge_usage_history(root_dir: Path, session_id: str = "") -> Tuple[Set[str], Set[str]]:
    """Đọc nhật ký tra cứu THẬT từ knowledge-usage.jsonl (chỉ tính post_read/post_skill/lay_doan, lọc session_id)."""
    used_nodes: Set[str] = set()
    used_skills: Set[str] = set()
    for lf in find_knowledge_log_paths(root_dir):
        if lf.name != "knowledge-usage.jsonl":
            continue
        _ingest_jsonl_file(lf, used_nodes, used_skills, session_id=session_id)
    return used_nodes, used_skills


def _find_missing_items(
    required_nodes: Set[str],
    required_skills: Set[str],
    used_nodes: Set[str],
    used_skills: Set[str],
) -> Tuple[Set[str], Set[str]]:
    """Tìm các nút tri thức và kỹ năng được ghim nhưng chưa có trong nhật ký tra cứu."""
    missing_nodes = {
        rn for rn in required_nodes
        if rn not in used_nodes and rn.lower() not in used_nodes and normalize_node_id(rn) not in used_nodes
    }
    missing_skills = {
        rs for rs in required_skills
        if rs not in used_skills and rs.lower() not in used_skills
    }
    return missing_nodes, missing_skills


def _build_missing_result(
    card_path: Path,
    missing_nodes: Set[str],
    missing_skills: Set[str],
    enforce: bool,
) -> Dict[str, Any]:
    """Tạo phản hồi warn/deny khi thiếu tri thức hoặc kỹ năng được ghim."""
    missing_parts = []
    if missing_skills:
        missing_parts.append(f"kỹ năng: {', '.join(sorted(missing_skills))}")
    if missing_nodes:
        missing_parts.append(f"nút tri thức: {', '.join(sorted(missing_nodes))}")
    reason_detail = (
        f"Bạn chưa đọc gói tri thức bắt buộc trong Task Card '{card_path.name}': thiếu {' và '.join(missing_parts)}. "
        "Vui lòng gọi `Skill('<tên>')`, đọc file `SKILL.md` / tri thức bằng `Read`, hoặc chạy `python3 scripts/lay-doan.py <file>:<dòng>` trước khi sửa mã nguồn."
    )
    is_enforced = enforce or (os.environ.get("AGENT_BASE_ENFORCE_GATE") == "1")
    decision = "deny" if is_enforced else "warn"
    prefix = "BỊ CHẶN (Pre-Code Knowledge Gate)" if is_enforced else "⚠️ CẢNH BÁO PRE-CODE (Chưa chặn)"
    return {
        "decision": decision, "reason": f"{prefix}: {reason_detail}",
        "missing_nodes": list(missing_nodes), "missing_skills": list(missing_skills), "card": str(card_path),
    }


def _load_quyen_policy(root_dir: Path) -> Dict[str, Any]:
    """Đọc agents/quyen-theo-vai.json từ project_root hoặc fallback sang hub_root."""
    hub_root = Path(__file__).resolve().parent.parent
    for cand in (root_dir / "agents" / "quyen-theo-vai.json", hub_root / "agents" / "quyen-theo-vai.json"):
        if not cand.is_file():
            continue
        try:
            data = json.loads(cand.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            continue
    return {}


def _read_active_role(root_dir: Path, payload_role: str = "") -> str:
    """Đọc vai hiện hành từ payload hoặc .local/role."""
    if payload_role.strip():
        return payload_role.strip()
    state_dir = resolve_state_dir(root_dir)
    for cand in (state_dir / "role", root_dir / ".local" / "role"):
        if not cand.is_file():
            continue
        try:
            lines = cand.read_text(encoding="utf-8").strip().splitlines()
        except Exception:
            continue
        if lines and lines[0].strip():
            return lines[0].strip()
    return ""


def _collect_tiered_requirements(
    rel_target: str,
    root_dir: Path,
    card_path: Optional[Path],
    policy: Dict[str, Any],
    role: str,
) -> Tuple[Set[str], Set[str], bool, bool]:
    """Hợp nhất yêu cầu từ Task Card, skills_bat_buoc của vai, file_knowledge_map và human doc."""
    req_nodes: Set[str] = set()
    req_skills: Set[str] = set()
    if card_path:
        cn, cs = extract_required_knowledge_from_card(card_path)
        req_nodes |= cn
        req_skills |= cs
    gd = policy.get("global_defaults", {})
    role_cfg = policy.get("roles", {}).get(role, {}) if role else {}
    for sk in role_cfg.get("skills_bat_buoc", []) or []:
        if isinstance(sk, str) and sk.strip():
            req_skills.add(sk.strip())
    map_matched = False
    for entry in gd.get("file_knowledge_map", []) or []:
        globs = entry.get("globs") or []
        if rel_target and any(_match_glob(rel_target, g) for g in globs):
            map_matched = True
            req_nodes.update(str(k).strip() for k in (entry.get("knowledge_ids") or []) if str(k).strip())
            req_skills.update(str(s).strip() for s in (entry.get("skills") or []) if str(s).strip())
    is_human_doc = bool(
        role_cfg.get("writing_audience") == "human"
        and rel_target
        and any(_match_glob(rel_target, g) for g in HUMAN_DOC_GLOBS)
    )
    return req_nodes, req_skills, map_matched, is_human_doc


def _has_any_doing_card(root_dir: Path) -> bool:
    """Kiểm tra có Task Card nào đang ở trạng thái doing/in_progress trong tasks/ hoặc doc/delivery/tasks/."""
    for rel in ("tasks", "doc/delivery/tasks"):
        tdir = root_dir / rel
        if not tdir.is_dir():
            continue
        for card in tdir.rglob("*.md"):
            if card.name in ("BOARD.md", "README.md", "INDEX.md", "quick-log.md"):
                continue
            if re.search(r"^status:\s*['\"]?(?:doing|in_progress|DOING)['\"]?", card.read_text(encoding="utf-8", errors="ignore"), re.M):
                return True
    return False


def _is_tier2(card_path: Optional[Path], rel_target: str, policy: Dict[str, Any], root_dir: Path) -> bool:
    """Xác định Tier 2: có Task Card doing hoặc file đích thuộc trunk_paths."""
    if card_path is not None or _has_any_doing_card(root_dir):
        return True
    trunk_paths = policy.get("global_defaults", {}).get("trunk_paths") or list(DEFAULT_TRUNK_PATHS)
    return bool(rel_target and any(_match_glob(rel_target, pat) for pat in trunk_paths))


def _check_tiered_gate(
    target_file: str,
    root_dir: Path,
    cli_card: Optional[str],
    role_hint: str,
    session_id: str = "",
) -> Dict[str, Any]:
    """Kiểm tra cổng tri thức theo 2 tầng (Tier 1 Leaf nhắc nhẹ, Tier 2/Card/Trunk ép đọc)."""
    if is_test_file(target_file):
        return {"decision": "allow", "reason": f"File '{Path(target_file).name}' là kiểm thử (TDD Fast-Path), cho phép sửa."}
    policy = _load_quyen_policy(root_dir)
    role = _read_active_role(root_dir, role_hint)
    rel_target = _rel_posix(target_file, root_dir)
    card_path = find_active_task_card(root_dir, cli_card, target_file=target_file)
    tier2 = _is_tier2(card_path, rel_target, policy, root_dir)
    req_nodes, req_skills, map_matched, is_human_doc = _collect_tiered_requirements(
        rel_target, root_dir, card_path, policy, role
    )
    if not is_source_code_file(target_file) and not (tier2 and is_human_doc):
        return {"decision": "allow", "reason": f"File '{Path(target_file).name}' phi mã nguồn, cho phép sửa."}
    if not tier2:
        if map_matched:
            sys.stderr.write(f"[Tier 1 nhắc nhẹ] Nên đọc trước: {', '.join(sorted(req_skills | req_nodes))}\n")
        return {"decision": "allow", "reason": "Tier 1 (Leaf không có Task Card): cho phép Fast-Path."}
    used_nodes, used_skills = load_knowledge_usage_history(root_dir, session_id=session_id)
    if is_human_doc and ("in-your-own-words" in used_skills or "humanizer" in used_skills):
        req_skills.discard("in-your-own-words")
        req_skills.discard("humanizer")
    missing_nodes, missing_skills = _find_missing_items(req_nodes, req_skills, used_nodes, used_skills)
    if not missing_nodes and not missing_skills:
        return {"decision": "allow", "reason": "Tier 2: đã đọc đủ gói tri thức & kỹ năng bắt buộc."}
    label = card_path or Path(rel_target or target_file)
    return _build_missing_result(label, missing_nodes, missing_skills, enforce=True)


def _resolve_mcp_guard_spec(tool_name: str, root_dir: Path) -> Optional[Dict[str, Any]]:
    """Lấy quy tắc MCP guard theo cấu hình dự án (.agentbase/project.json) hoặc fallback mặc định."""
    cfg_path = root_dir / ".agentbase" / "project.json"
    if cfg_path.is_file():
        try:
            from agent_core.core.project_config import load_project_config
            cfg = load_project_config(root_dir, hub_root=REPO_ROOT)
            proj_guards = cfg.get("mcp_skill_guards") or {}
        except ImportError:
            try:
                raw_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
                proj_guards = raw_cfg.get("mcp_skill_guards") if isinstance(raw_cfg, dict) else {}
            except Exception:
                proj_guards = {}
        if isinstance(proj_guards, dict) and tool_name in proj_guards:
            return proj_guards[tool_name]
        if tool_name.startswith("mcp__testlink__"):
            return None
    return MCP_SKILL_GUARD_MAP.get(tool_name)


def _check_mcp_skill_guard(
    tool_name: str,
    root_dir: Path,
    enforce: bool,
    session_id: str = "",
) -> Optional[Dict[str, Any]]:
    """Kiểm tra skill bắt buộc trước khi gọi các công cụ MCP trọng yếu (TestLink, Chrome DevTools)."""
    spec = _resolve_mcp_guard_spec(tool_name, root_dir)
    if not spec:
        return None
    _, used_skills = load_knowledge_usage_history(root_dir, session_id=session_id)
    any_of = tuple(spec.get("any_of", ()))
    if any(s in used_skills or s.lower() in used_skills for s in any_of):
        return {"decision": "allow", "reason": f"Đã nạp skill phù hợp cho MCP '{tool_name}'."}
    skills_hint = " hoặc ".join(f"`Skill('{s}')`" for s in any_of)
    should_deny = bool(spec.get("enforce_allowed")) and (enforce or os.environ.get("AGENT_BASE_ENFORCE_GATE") == "1")
    decision = "deny" if should_deny else "warn"
    prefix = "BỊ CHẶN (MCP Skill Gate)" if should_deny else "⚠️ CẢNH BÁO MCP SKILL"
    return {
        "decision": decision,
        "reason": f"{prefix}: Trước khi gọi `{tool_name}`, hãy gọi {skills_hint} để nạp chuẩn nghiệp vụ.",
        "missing_nodes": [],
        "missing_skills": list(any_of),
    }


def check_knowledge_gate(
    target_file: str,
    tool_name: str,
    root_dir: Path,
    cli_card: Optional[str] = None,
    enforce: bool = False,
    bypass: bool = False,
    mode: str = "",
    role_hint: str = "",
    session_id: str = "",
) -> Dict[str, Any]:
    """Hàm lõi kiểm tra cổng tri thức trước khi sửa file mã nguồn hoặc gọi MCP trọng yếu."""
    if bypass or os.environ.get("AGENT_BASE_NO_GATE") == "1":
        return {"decision": "allow", "reason": "Cổng kiểm đã được bỏ qua qua AGENT_BASE_NO_GATE=1 hoặc cờ bypass."}
    mcp_res = _check_mcp_skill_guard(tool_name, root_dir, enforce=enforce, session_id=session_id)
    if mcp_res is not None:
        return mcp_res
    if tool_name not in EDIT_TOOL_NAMES:
        return {"decision": "allow", "reason": f"Công cụ '{tool_name}' không thuộc đối tượng kiểm soát sửa mã nguồn."}
    if Path(target_file).suffix.lower() == ".drawio":
        return {
            "decision": "deny",
            "reason": (
                "BỊ CHẶN (Diagram Gate): Cấm viết/sửa XML `.drawio` bằng tay. "
                "Hãy sửa file `.spec.json` và sinh bằng `python3 ~/Documents/agent-base/scripts/ve-so-do.py <spec.json>`."
            ),
        }
    if mode == "tiered":
        return _check_tiered_gate(target_file, root_dir, cli_card, role_hint, session_id=session_id)
    if not is_source_code_file(target_file):
        return {"decision": "allow", "reason": f"File '{Path(target_file).name}' là tài liệu/cấu hình phi mã nguồn, được phép sửa mà không cần chặn."}
    if is_test_file(target_file):
        return {"decision": "allow", "reason": f"File '{Path(target_file).name}' là kiểm thử đơn vị/chấp nhận (TDD Fast-Path), được phép sửa trước."}

    card_path = find_active_task_card(root_dir, cli_card, target_file=target_file)
    if not card_path:
        policy = _load_quyen_policy(root_dir)
        rel_target = _rel_posix(target_file, root_dir)
        req_n, req_s, map_matched, _ = _collect_tiered_requirements(rel_target, root_dir, None, policy, role="")
        if map_matched and (req_n or req_s):
            used_nodes, used_skills = load_knowledge_usage_history(root_dir, session_id=session_id)
            miss_n, miss_s = _find_missing_items(req_n, req_s, used_nodes, used_skills)
            if miss_n or miss_s:
                items = ", ".join(sorted(miss_s | miss_n))
                return {
                    "decision": "warn",
                    "reason": f"[CẢNH BÁO FILE MAP] Chưa có task card nhưng file khớp vùng kiến thức; nên đọc/gọi trước: {items}",
                    "missing_nodes": sorted(miss_n),
                    "missing_skills": sorted(miss_s),
                }
        return {"decision": "allow", "reason": "Chưa có task card (chế độ ad-hoc / việc nhỏ không ép buộc task card), cho phép sửa."}

    required_nodes, required_skills = extract_required_knowledge_from_card(card_path)
    if not required_nodes and not required_skills:
        return {"decision": "allow", "reason": f"Task Card '{card_path.name}' không có khối gói tri thức hoặc gói rỗng, cho phép sửa."}

    used_nodes, used_skills = load_knowledge_usage_history(root_dir, session_id=session_id)
    missing_nodes, missing_skills = _find_missing_items(required_nodes, required_skills, used_nodes, used_skills)
    if not missing_nodes and not missing_skills:
        return {"decision": "allow", "reason": "Đã tra cứu đầy đủ toàn bộ tri thức và kỹ năng được ghim trong Task Card."}
    return _build_missing_result(card_path, missing_nodes, missing_skills, enforce)


def _emit_gate_output(res: Dict[str, Any], engine: str = "claude") -> None:
    """Xuất JSON chuẩn Claude Code PreToolUse hoặc Antigravity và ghi stderr nếu cảnh báo/chặn."""
    decision = res["decision"]
    reason = res["reason"]
    if engine == "antigravity":
        if decision == "deny":
            print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))
            sys.stderr.write(f"{reason}\n")
            return
        if decision == "warn":
            sys.stderr.write(f"{reason}\n")
        print(json.dumps({"decision": "allow"}, ensure_ascii=False))
        return
    if decision == "deny":
        payload = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        sys.stderr.write(f"{reason}\n")
        return
    if decision == "warn":
        payload = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse", "permissionDecision": "allow",
                "permissionDecisionReason": "Cảnh báo (warn-only): chưa đọc gói tri thức.", "additionalContext": reason,
            }
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        sys.stderr.write(f"{reason}\n")
        return
    payload = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow", "permissionDecisionReason": reason}}
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def _read_stdin_payload() -> Dict[str, Any]:
    """Đọc JSON payload từ stdin khi chạy dạng hook."""
    if sys.stdin.isatty():
        return {}
    try:
        raw_in = sys.stdin.read()
        return json.loads(raw_in) if raw_in.strip() else {}
    except Exception:
        return {}


def _nodes_from_manifest_file(mpath: Path) -> List[dict]:
    """Đọc danh sách nút từ knowledge-manifest.json nếu file tồn tại và hợp lệ."""
    if not mpath.is_file():
        return []
    try:
        return list(json.loads(mpath.read_text(encoding="utf-8")).get("nodes", []))
    except Exception:
        return []


def _lookup_manifest_node_ids(rel_posix_path: str, root_dir: Path) -> List[str]:
    """Tra ID nút tri thức từ knowledge-manifest.json theo content_ref (hậu tố đường dẫn)."""
    manifest_candidates = (
        root_dir / "agents" / "knowledge" / "knowledge-manifest.json",
        Path(__file__).resolve().parent.parent / "agents" / "knowledge" / "knowledge-manifest.json",
    )
    nodes: List[dict] = []
    for mpath in manifest_candidates:
        nodes = _nodes_from_manifest_file(mpath)
        if nodes:
            break
    found: List[str] = []
    for node in nodes:
        cref = str(node.get("content_ref") or "").replace("\\", "/")
        nid = str(node.get("id") or "").strip()
        if not cref or not nid or nid in found:
            continue
        if rel_posix_path == cref or rel_posix_path.endswith("/" + cref) or cref.endswith("/" + rel_posix_path):
            found.append(nid)
    return found


def record_skill_usage(skill_name: str, root_dir: Path, session_id: str = "") -> bool:
    """Ghi nhận lượt gọi công cụ Skill thật vào knowledge-usage.jsonl."""
    clean = (skill_name or "").strip().split(":")[-1]
    if not clean:
        return False
    eff_session = (session_id or os.environ.get("CLAUDE_CODE_SESSION_ID", "")).strip()
    usage_file = resolve_state_dir(root_dir) / "knowledge-usage.jsonl"
    usage_file.parent.mkdir(parents=True, exist_ok=True)
    record = {"source": "post_skill", "session_id": eff_session, "skills": [clean], "hits": []}
    with usage_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return True


def record_read_usage(file_path: str, root_dir: Path, session_id: str = "") -> bool:
    """Ghi nhận lượt đọc trực tiếp SKILL.md (trong hoặc ngoài repo) hoặc tài liệu tri thức."""
    raw = (file_path or "").replace("\\", "/").strip()
    if not raw:
        return False
    p = Path(raw)
    skills: List[str] = []
    hits: List[str] = []
    if p.name.upper() == "SKILL.MD" and p.parent.name and p.parent.name not in (".", "/"):
        skills.append(p.parent.name)
    norm_rel = _rel_posix(raw, root_dir)
    knowledge_marker = "agents/knowledge/"
    if knowledge_marker in raw or knowledge_marker in norm_rel:
        target_ref = raw[raw.find(knowledge_marker):] if knowledge_marker in raw else norm_rel[norm_rel.find(knowledge_marker):]
        hits.extend(_lookup_manifest_node_ids(target_ref, root_dir))
        if p.stem and p.stem.lower() != "readme":
            hits.append(p.stem)
    if not skills and not hits:
        return False
    eff_session = (session_id or os.environ.get("CLAUDE_CODE_SESSION_ID", "")).strip()
    usage_file = resolve_state_dir(root_dir) / "knowledge-usage.jsonl"
    usage_file.parent.mkdir(parents=True, exist_ok=True)
    record = {"source": "post_read", "session_id": eff_session, "skills": list(dict.fromkeys(skills)), "hits": list(dict.fromkeys(hits)), "path": norm_rel}
    with usage_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return True


def _parse_cli_args() -> argparse.Namespace:
    """Phân tích tham số dòng lệnh của chan-khi-chua-doc-goi."""
    parser = argparse.ArgumentParser(description="Hook PreToolUse/PostToolUse kiểm tra & ghi nhận đọc gói tri thức/skill.")
    parser.add_argument("--root", type=str, default=None, help="Thư mục gốc làm việc.")
    parser.add_argument("--card", type=str, default=None, help="Đường dẫn trực tiếp tới file Task Card.")
    parser.add_argument("--event", default="", choices=("", "PreToolUse", "PostToolUse"), help="Loại sự kiện hook.")
    parser.add_argument("--engine", default="auto", choices=("auto", "claude", "antigravity"), help="Nền tảng hook.")
    parser.add_argument("--mode", default="", choices=("", "warn-only", "enforce", "tiered"), help="Chế độ thực thi.")
    parser.add_argument("--enforce", action="store_true", help="Bật chế độ chặn cứng.")
    parser.add_argument("--warn-only", action="store_true", help="Chỉ cảnh báo, không chặn.")
    parser.add_argument("--bypass", action="store_true", help="Bỏ qua kiểm tra.")
    parser.add_argument("--tool", type=str, default=None, help="Tên công cụ (dùng khi test CLI).")
    parser.add_argument("--file", type=str, default=None, help="Tệp tin mục tiêu (dùng khi test CLI).")
    return parser.parse_args()


def main() -> int:
    args = _parse_cli_args()
    hook_input = _read_stdin_payload()
    tool_call = hook_input.get("toolCall") if isinstance(hook_input.get("toolCall"), dict) else {}
    tool_name = args.tool or hook_input.get("tool_name", "") or tool_call.get("name", "")
    if not tool_name:
        return 0
    tool_input = hook_input.get("tool_input") if isinstance(hook_input.get("tool_input"), dict) else (
        tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {}
    )
    if tool_name == "call_mcp_tool":
        srv = str(tool_input.get("ServerName") or tool_input.get("server_name") or "").strip()
        tname = str(tool_input.get("ToolName") or tool_input.get("tool_name") or "").strip()
        if srv and tname:
            tool_name = f"mcp__{srv}__{tname}"
    file_path = args.file or tool_input.get("file_path", "") or tool_input.get("path", "") or tool_input.get("Path", "") or tool_input.get("TargetFile", "")
    ws_paths = hook_input.get("workspacePaths") if isinstance(hook_input.get("workspacePaths"), list) else []
    hook_cwd = hook_input.get("cwd") or (ws_paths[0] if ws_paths else None)
    root_dir = resolve_project_root(args.root, hook_cwd)
    is_agy = (args.engine == "antigravity") or (args.engine == "auto" and ("toolCall" in hook_input or "conversationId" in hook_input))
    session_id = str(hook_input.get("session_id") or hook_input.get("conversationId") or os.environ.get("CLAUDE_CODE_SESSION_ID", "")).strip()
    event_name = args.event or str(hook_input.get("hook_event_name") or hook_input.get("hookEventName") or "PreToolUse")
    if event_name == "PostToolUse":
        if tool_name == "Skill":
            skill_val = str(tool_input.get("skill") or tool_input.get("skill_name") or "")
            record_skill_usage(skill_val, root_dir, session_id=session_id)
        else:
            record_read_usage(str(file_path), root_dir, session_id=session_id)
        if is_agy:
            print("{}")
        return 0
    enforce_mode = args.enforce and (not args.warn_only)
    eff_mode = args.mode or ("enforce" if enforce_mode else "warn-only")
    role_hint = str(hook_input.get("agent_type") or hook_input.get("role") or "")
    res = check_knowledge_gate(
        file_path, tool_name, root_dir, cli_card=args.card,
        enforce=(eff_mode in ("enforce", "tiered")), bypass=args.bypass, mode=eff_mode, role_hint=role_hint,
        session_id=session_id,
    )
    _emit_gate_output(res, engine=("antigravity" if is_agy else "claude"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
