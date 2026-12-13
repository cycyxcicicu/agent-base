#!/usr/bin/env python3
"""scripts/chuyen-hook-theo-cong-cu.py

Bộ chuyển đổi hook hợp nhất cho Claude Code, OpenAI Codex và Antigravity.
Hỗ trợ 3 chế độ:
  - `--warn-only` (mặc định an toàn): cảnh báo ra stderr.
  - `--enforce`: chặn cứng mọi vi phạm quyền/vùng.
  - `--mode tiered`:
    * Luôn chặn cứng `base_bash_deny`, `secret_read_deny` ở mọi tầng.
    * Tier 1 (Leaf, không có Task Card `doing`): chỉ cảnh báo lỗi vai/vùng/redirect.
    * Tier 2 (có Task Card `doing` hoặc chạm `trunk_paths`): chặn cứng và gợi ý `chon-vai.py`/subagent.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
from pathlib import Path
import posixpath
import re
import sys
from typing import Any, Dict, Optional, Tuple

CHUA_KIEM_CHUNG_CODEX_ROLE_IN_PRETOOLUSE: bool = False
CHUA_KIEM_CHUNG_ANTIGRAVITY_SUBAGENT_INHERIT: bool = True
CHUA_KIEM_CHUNG_CODEX_SUBAGENT_CUSTOM_SANDBOX: bool = False

DEFAULT_TRUNK_PATHS = (
    "AGENTS.md", "agents/**", "scripts/**", "agent_core/**",
    ".agents/**", ".githooks/**", "**/migrations/**", "**/auth/**",
    "**/security/**", "**/core/**",
)
_AGY_WRITE_TOOLS = {"write_file", "write_to_file"}
_AGY_EDIT_TOOLS = {"edit_file", "replace_file_content", "multi_replace_file_content"}
_CODEX_EDIT_TOOLS = {"apply_patch", "edit_file", "Edit"}
_CODEX_WRITE_TOOLS = {"write_file", "Write"}
_CONTENT_KEYS = ("content", "Content", "CodeContent", "ReplacementContent", "TargetContent", "new_string", "file_text")


def detect_tool_engine(payload: dict, specified_engine: str = "auto") -> str:
    """Xác định công cụ phát sinh hook payload: 'antigravity', 'codex', hay 'claude'."""
    if specified_engine and specified_engine != "auto":
        return specified_engine.lower()
    if "toolCall" in payload or "conversationId" in payload:
        return "antigravity"
    if "session_id" in payload or "turn_id" in payload or payload.get("hook_event_name") == "SubagentStart":
        return "codex"
    return "claude"


def _extract_inline_content(args: dict) -> str:
    """Trích xuất nội dung văn bản dự định ghi/sửa để phục vụ Tool Redirect Guard."""
    parts = [str(args[k]) for k in _CONTENT_KEYS if k in args and isinstance(args[k], str)]
    for ch in args.get("ReplacementChunks", []) if isinstance(args.get("ReplacementChunks"), list) else []:
        if isinstance(ch, dict) and isinstance(ch.get("ReplacementContent"), str):
            parts.append(ch["ReplacementContent"])
    return "\n".join(parts)


_AGY_TOOL_MAP = {
    "run_command": "Bash",
    "write_file": "Write",
    "write_to_file": "Write",
    "edit_file": "Edit",
    "replace_file_content": "Edit",
    "multi_replace_file_content": "Edit",
    "read_file": "Read",
    "view_file": "Read",
    "safe-search": "Grep",
    "grep_search": "Grep",
    "invoke_subagent": "Agent",
    "call_mcp_tool": "MCP",
}
_CODEX_TOOL_MAP = {
    "Bash": "Bash", "bash": "Bash", "execute_command": "Bash",
    "apply_patch": "Edit", "edit_file": "Edit", "Edit": "Edit",
    "write_file": "Write", "Write": "Write",
    "read_file": "Read", "view_file": "Read", "Read": "Read",
    "grep": "Grep", "search": "Grep", "Grep": "Grep",
}


def _build_normalized_input(t_name: str, raw_args: dict, fpath: str, content: str) -> dict:
    """Ánh xạ tham số công cụ nguồn sang dict tool_input chuẩn Claude."""
    if t_name == "Bash":
        return {"command": raw_args.get("CommandLine") or raw_args.get("command") or ""}
    if t_name in ("Write", "Edit"):
        return {"file_path": fpath, "content": content}
    if t_name == "Read":
        return {"file_path": fpath}
    if t_name == "Grep":
        return {"path": fpath or raw_args.get("pattern", "")}
    if t_name == "Agent":
        return {"role": raw_args.get("Role", ""), "type_name": raw_args.get("TypeName", ""), "prompt": raw_args.get("Prompt", "")}
    if t_name == "MCP":
        mcp_args = raw_args.get("Arguments")
        serialized = json.dumps(mcp_args, ensure_ascii=False) if isinstance(mcp_args, (dict, list)) else str(mcp_args or "")
        return {
            "server": str(raw_args.get("ServerName") or ""),
            "tool": str(raw_args.get("ToolName") or ""),
            "pattern": serialized,
            "path": serialized,
        }
    return dict(raw_args)


def _normalize_agy(raw_payload: dict, agent_type: str) -> Tuple[str, dict, str]:
    """Chuẩn hóa payload Antigravity toolCall về (tool_name, tool_input, agent_type)."""
    tool_call = raw_payload.get("toolCall") if isinstance(raw_payload.get("toolCall"), dict) else {}
    ag_name = str(tool_call.get("name") or "")
    ag_args = tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {}
    fpath = str(ag_args.get("Path") or ag_args.get("TargetFile") or ag_args.get("file_path") or "")
    t_name = _AGY_TOOL_MAP.get(ag_name, ag_name)
    t_in = _build_normalized_input(t_name, ag_args, fpath, _extract_inline_content(ag_args))
    role = agent_type or str(raw_payload.get("agent_type") or raw_payload.get("role") or "").strip()
    return t_name, t_in, role


def _normalize_codex(raw_payload: dict, agent_type: str) -> Tuple[str, dict, str]:
    """Chuẩn hóa payload OpenAI Codex về (tool_name, tool_input, agent_type)."""
    cx_tool = str(raw_payload.get("tool_name") or "")
    cx_in = raw_payload.get("tool_input") if isinstance(raw_payload.get("tool_input"), dict) else {}
    fpath = str(cx_in.get("path") or cx_in.get("file_path") or "")
    t_name = _CODEX_TOOL_MAP.get(cx_tool, cx_tool)
    t_in = _build_normalized_input(t_name, cx_in, fpath, _extract_inline_content(cx_in))
    role = agent_type or str(raw_payload.get("agent_type") or raw_payload.get("role") or "").strip()
    return t_name, t_in, role


def normalize_payload(raw_payload: dict, engine: str, project_root: Path, override_role: str = "") -> Tuple[str, dict, str, str]:
    """Chuẩn hóa payload đầu vào về bộ tứ (tool_name, tool_input, agent_type, event_name)."""
    _ = project_root
    event_name = raw_payload.get("hookEventName") or raw_payload.get("hook_event_name") or "PreToolUse"
    agent_type = override_role or ""
    if engine == "antigravity":
        t_name, t_in, role = _normalize_agy(raw_payload, agent_type)
        return t_name, t_in, role, event_name
    if engine == "codex":
        t_name, t_in, role = _normalize_codex(raw_payload, agent_type)
        return t_name, t_in, role, event_name
    t_name = str(raw_payload.get("tool_name", "") or "")
    raw_in = raw_payload.get("tool_input", {})
    t_in = dict(raw_in) if isinstance(raw_in, dict) else {}
    role = agent_type or str(raw_payload.get("agent_type") or "").strip()
    return t_name, t_in, role, event_name


def resolve_active_role(
    project_root: Path,
    explicit_role: str,
    role_file_path: Path,
    default_role: str = "readonly",
    known_roles: Optional[dict] = None,
) -> str:
    """Xác định vai hiện hành: payload > .local/role_codex_active > .local/role > default."""
    if explicit_role and (known_roles is None or explicit_role in known_roles):
        return explicit_role
    for candidate in (project_root / ".local" / "role_codex_active", role_file_path):
        if not candidate.is_file():
            continue
        try:
            val = candidate.read_text(encoding="utf-8").strip()
            if val and (known_roles is None or val in known_roles):
                return val
        except OSError:
            continue
    return default_role


def find_config_file(project_root: Path, given_path: str, filename: str) -> Optional[Path]:
    """Tìm tệp cấu hình chính sách theo thứ tự ưu tiên không dùng đường dẫn tuyệt đối cứng."""
    candidates = []
    if given_path:
        p = Path(given_path)
        candidates.append(p if p.is_absolute() else project_root / p)
    script_dir = Path(__file__).resolve().parent
    candidates.extend([
        project_root / filename,
        project_root / "agents" / filename,
        script_dir.parent / "agents" / filename,
        script_dir / filename,
        Path.cwd() / filename,
    ])
    return next((c for c in candidates if c and c.is_file()), None)


def _strip_dot_slash(s: str) -> str:
    """Loại bỏ tiền tố './' ở đầu đường dẫn mà giữ nguyên dấu '.' của dotfile."""
    return re.sub(r"^(?:\./)+", "", s)


def _resolve_in_additional_dirs(resolved: Path, root_resolved: Path, add_dirs: list) -> Optional[Tuple[str, bool]]:
    """Kiểm tra đường dẫn có nằm trong additional_directories (hỗ trợ cả tương đối, ~ và tuyệt đối)."""
    for raw_d in add_dirs:
        if not isinstance(raw_d, str) or not raw_d.strip():
            continue
        cand = Path(os.path.expanduser(raw_d.strip()))
        add_dir = cand.resolve() if cand.is_absolute() else (root_resolved / cand).resolve()
        if not resolved.is_relative_to(add_dir):
            continue
        sub = resolved.relative_to(add_dir).as_posix()
        if add_dir.name == "worktrees" and "/" in sub:
            return sub.split("/", 1)[1], True
        return sub, True
    return None


def _resolve_claude_scratchpad(resolved: Path) -> Optional[Tuple[str, bool]]:
    """Cho phép vùng scratchpad tạm của Claude Code (/private/tmp/claude-* hoặc /tmp/claude-*)."""
    s = resolved.as_posix()
    for prefix in ("/private/tmp/claude-", "/tmp/claude-"):
        if s.startswith(prefix):
            return f"scratchpad/{s[len('/private/tmp/') if s.startswith('/private/tmp/') else len('/tmp/'):]}", True
    return None


def _norm_path(raw_path: str, project_root: Path, additional_dirs: Optional[list] = None) -> Tuple[str, bool]:
    """Chuẩn hóa đường dẫn POSIX tương đối theo project_root hoặc additional_directories."""
    p_str = raw_path.replace("\\", "/").strip()
    if not p_str:
        return "", False
    p = Path(os.path.expanduser(p_str))
    root_resolved = project_root.resolve()
    if p.is_absolute():
        resolved = p.resolve()
        if resolved.is_relative_to(root_resolved):
            return resolved.relative_to(root_resolved).as_posix(), True
        found = _resolve_in_additional_dirs(resolved, root_resolved, additional_dirs or [])
        if found:
            return found
        scratch = _resolve_claude_scratchpad(resolved)
        return scratch if scratch else (p_str, False)
    norm = posixpath.normpath(_strip_dot_slash(p_str))
    if norm == "..":
        norm = "../"
    if norm.startswith("../"):
        found = _resolve_in_additional_dirs((root_resolved / norm).resolve(), root_resolved, additional_dirs or [])
        return found if found else (norm, False)
    return norm, True


def _glob_part_to_regex(part: str) -> str:
    table = {"*": "[^/]*", "?": "[^/]"}
    return "".join(table.get(ch, re.escape(ch)) for ch in part)


def _match_path_glob(rel_path: str, pattern: str) -> bool:
    """Khớp đường dẫn tương đối với mẫu glob hỗ trợ `**`."""
    pat = _strip_dot_slash(pattern.replace("\\", "/").strip())
    if pat == "*":
        return True
    regex_parts = [_glob_part_to_regex(part) for part in pat.split("**")]
    regex_str = ("^" + ".*".join(regex_parts) + "$").replace("/.*/", "/(?:.*/)?")
    if regex_str.startswith("^.*/"):
        regex_str = "^(?:.*/)?" + regex_str[4:]
    return bool(re.match(regex_str, rel_path))


def _match_cmd_pattern(command: str, pattern: str) -> bool:
    """Khớp lệnh shell với mẫu glob (hỗ trợ cả chữ thường cho SQL)."""
    cmd = " ".join(command.strip().split())
    pat = pattern.strip()
    if pat == "*":
        return True
    return fnmatch.fnmatch(cmd, pat) or fnmatch.fnmatch(cmd.lower(), pat.lower())


def evaluate_hard_safety_floor(tool_name: str, tool_input: dict, policy: dict, project_root: Path) -> Tuple[bool, str]:
    """Kiểm tra Safety Floor bất biến (secret_read_deny & base_bash_deny) luôn chặn ở mọi tầng."""
    gd = policy.get("global_defaults", {})
    if tool_name in ("Edit", "Write"):
        rel_path, _ = _norm_path(str(tool_input.get("file_path", "") or ""), project_root, gd.get("additional_directories"))
        for sec_pat in gd.get("secret_read_deny", []):
            if rel_path and _match_path_glob(rel_path, sec_pat):
                return False, f"Cấm ghi vào file bí mật ({sec_pat}): {rel_path}"
    if tool_name in ("Bash", "PowerShell"):
        cmd = str(tool_input.get("command", "") or "").strip()
        for d_pat in gd.get("base_bash_deny", []):
            if cmd and _match_cmd_pattern(cmd, d_pat):
                return False, f"Lệnh bị chặn bởi danh sách cấm chung ('{d_pat}'): {cmd}"
    return True, ""


def _evaluate_edit_role(tool_name: str, tool_input: dict, role: str, role_cfg: dict, gd: dict, project_root: Path) -> Tuple[bool, str]:
    """Kiểm tra quyền Edit/Write theo vai."""
    file_path = str(tool_input.get("file_path", "") or "")
    if not file_path:
        return False, f"Vai '{role}' gọi {tool_name} thiếu tool_input.file_path."
    rel_path, inside = _norm_path(file_path, project_root, gd.get("additional_directories"))
    if not inside:
        return False, f"Vai '{role}' bị cấm ghi file ngoài phạm vi dự án/thư mục cho phép: {file_path}"
    for sec_pat in gd.get("secret_read_deny", []):
        if _match_path_glob(rel_path, sec_pat):
            return False, f"Cấm ghi vào file bí mật ({sec_pat}): {rel_path}"
    ep = _load_ep_quyen()
    deny_list = ep._effective_edit_deny(role_cfg, project_root) if ep is not None else list(role_cfg.get("edit_deny", []))
    override = (ep is not None and ep._policy_override(role, gd)) or os.environ.get("AGENT_BASE_POLICY_EDIT") == "1"
    if override:
        policy_paths = ep._policy_paths(gd) if ep is not None else gd.get("policy_protected_paths", _LOCK_FALLBACK_PATHS)
        policy_low = {p.casefold() for p in policy_paths}
        deny_list = [d for d in deny_list if d.casefold() not in policy_low]
    for d_pat in deny_list:
        if _match_path_glob(rel_path, d_pat):
            return False, f"Vai '{role}' bị cấm ghi đường dẫn '{rel_path}' (khớp edit_deny: '{d_pat}')."
    allow_list = role_cfg.get("edit_allow", [])
    if not allow_list:
        return False, f"Vai '{role}' là vai chỉ đọc/chạy lệnh, không có quyền {tool_name} lên '{rel_path}'."
    if any(_match_path_glob(rel_path, a_pat) for a_pat in allow_list):
        return True, ""
    return False, f"Vai '{role}' không được phép ghi '{rel_path}' (ngoài edit_allow: {allow_list})."


def _evaluate_bash_role(tool_name: str, tool_input: dict, role: str, role_cfg: dict, gd: dict) -> Tuple[bool, str]:
    """Kiểm tra quyền Bash/PowerShell theo vai."""
    command = str(tool_input.get("command", "") or "").strip()
    if not command:
        return False, f"Vai '{role}' gọi {tool_name} với lệnh rỗng."
    for d_pat in gd.get("base_bash_deny", []):
        if _match_cmd_pattern(command, d_pat):
            return False, f"Lệnh bị chặn bởi danh sách cấm chung ('{d_pat}'): {command}"
    for d_pat in role_cfg.get("bash_deny", []):
        if _match_cmd_pattern(command, d_pat):
            return False, f"Vai '{role}' bị cấm chạy lệnh khớp '{d_pat}': {command}"
    bash_mode = role_cfg.get("bash_mode", "readonly")
    if bash_mode == "none":
        return False, f"Vai '{role}' không có quyền chạy Bash (bash_mode=none)."
    if bash_mode == "full" and "*" in role_cfg.get("bash_allow", []):
        return True, ""
    if bash_mode == "readonly":
        if re.search(r"(?:^|[^0-9])>>?\s*\S", command):
            return False, f"Vai '{role}' (readonly) bị cấm chuyển hướng ghi file bằng '>' hoặc '>>': {command}"
        if any(op in command for op in ("&&", "||", ";", "`", "$(")):
            return False, f"Vai '{role}' (readonly) bị cấm ghép chuỗi lệnh shell: {command}"
    allowed = list(gd.get("base_read_allow", [])) + list(role_cfg.get("bash_allow", []))
    if any(_match_cmd_pattern(command, a_pat) for a_pat in allowed):
        return True, ""
    return False, f"Vai '{role}' ({bash_mode}) không được phép chạy lệnh ngoài danh sách: {command}"


def evaluate_quyen_vai(tool_name: str, tool_input: dict, role: str, policy: dict, project_root: Path) -> Tuple[bool, str]:
    """Đánh giá quyền theo vai theo đúng đặc tả của ep-quyen-theo-vai.py."""
    gd = policy.get("global_defaults", {})
    role_cfg = policy.get("roles", {}).get(role) or {
        "edit_allow": [], "edit_deny": ["*"], "bash_mode": "readonly", "bash_allow": [], "bash_deny": [],
    }
    if tool_name in ("Edit", "Write"):
        return _evaluate_edit_role(tool_name, tool_input, role, role_cfg, gd, project_root)
    if tool_name in ("Bash", "PowerShell"):
        return _evaluate_bash_role(tool_name, tool_input, role, role_cfg, gd)
    return True, ""


def _find_matching_vung(clean_path: str, policy_vung: dict) -> Optional[dict]:
    """Tìm vùng tri thức khớp clean_path trong vung-tri-thuc.json."""
    for v in policy_vung.get("vung_tri_thuc") or policy_vung.get("vung") or []:
        globs = v.get("globs") or v.get("mau_tep") or []
        if any(_match_path_glob(clean_path, pat) for pat in globs):
            return v
    return None


def evaluate_vung_tri_thuc(
    tool_name: str,
    tool_input: dict,
    role: str,
    policy_quyen: dict,
    policy_vung: dict,
    project_root: Path,
) -> Tuple[bool, str]:
    """Đánh giá quyền truy cập vùng tri thức theo đúng đặc tả của kiem-vung-tri-thuc.py."""
    _ = project_root
    vung_doc = policy_quyen.get("roles", {}).get(role, {}).get("vung_doc", [])
    if role == "lead" or "*" in vung_doc:
        return True, ""
    raw_target = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("pattern") or tool_input.get("command") or ""
    target_str = str(raw_target).replace("\\", "/")
    if "agents/knowledge" not in target_str:
        return True, ""
    clean_path = target_str[target_str.find("agents/knowledge/"):]
    clean_path = re.split(r'[\s"\'`,)\]}]', clean_path, maxsplit=1)[0]
    matched_vung = _find_matching_vung(clean_path, policy_vung)
    if not matched_vung or matched_vung.get("vung_chung", False) or matched_vung["id"] in vung_doc:
        return True, ""
    chu_vung = matched_vung.get("chu_vung", "lead")
    vung_id, vung_ten = matched_vung["id"], matched_vung.get("ten", matched_vung["id"])
    return False, (
        f"Vai '{role}' không có quyền tiếp cận vùng tri thức '{vung_id}' ({vung_ten}) khi {tool_name} '{clean_path}'.\n"
        f"Vai chủ vùng phụ trách: '{chu_vung}'. Hãy hỏi bằng:\n"
        f"  python3 scripts/hoi-vai.py --toi {role} --hoi {chu_vung} --vung {vung_id} --cau-hoi \"<câu hỏi nghiệp vụ>\""
    )


def check_tool_redirect_guard(tool_name: str, tool_input: dict) -> Tuple[bool, str]:
    """Chặn/cảnh báo sửa *.drawio thô (<mxfile) hoặc dùng curl/wget gọi docs.google.com."""
    if tool_name in ("Edit", "Write"):
        fpath = str(tool_input.get("file_path") or "").lower()
        content = str(tool_input.get("content") or "")
        if fpath.endswith(".drawio") and "<mxfile" in content.lower():
            return False, (
                "[TOOL REDIRECT] Cấm viết XML `<mxfile>` trực tiếp vào file `.drawio`! "
                "Hãy viết `<tên>.spec.json` trước rồi chạy `python3 scripts/ve-so-do.py <spec.json>`."
            )
    if tool_name in ("Bash", "PowerShell"):
        cmd = str(tool_input.get("command") or "")
        if re.search(r"\b(curl|wget)\b", cmd, re.I) and "docs.google.com" in cmd.lower():
            return False, (
                "[TOOL REDIRECT] Cấm dùng curl/wget truy cập `docs.google.com`! "
                "Hãy dùng `python3 scripts/gdoc-tool.py inspect|read-section|replace-image`."
            )
    return True, ""


def _card_is_doing(card: Path) -> bool:
    """Kiểm tra một file Task Card có đang ở trạng thái doing/in_progress không."""
    if card.name in ("BOARD.md", "README.md", "INDEX.md", "quick-log.md"):
        return False
    try:
        text = card.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    return bool(re.search(r"^status:\s*['\"]?(?:doing|in_progress)['\"]?", text, re.M | re.I))


def _has_doing_task_card(project_root: Path) -> bool:
    """Kiểm tra có Task Card nào đang ở trạng thái `status: doing` không."""
    for rel in ("tasks", "doc/delivery/tasks"):
        tdir = project_root / rel
        if tdir.is_dir() and any(_card_is_doing(card) for card in tdir.rglob("*.md")):
            return True
    return False


def is_tier2_context(project_root: Path, tool_input: dict, policy: dict) -> bool:
    """Tier 2 khi có Task Card `doing` hoặc file đích khớp `global_defaults.trunk_paths`."""
    if _has_doing_task_card(project_root):
        return True
    raw_target = str(tool_input.get("file_path") or tool_input.get("path") or "")
    if not raw_target:
        return False
    rel_path, inside = _norm_path(raw_target, project_root)
    check_target = rel_path if inside else raw_target.replace("\\", "/")
    trunk_paths = policy.get("global_defaults", {}).get("trunk_paths") or list(DEFAULT_TRUNK_PATHS)
    return any(_match_path_glob(check_target, pat) for pat in trunk_paths)


def run_permission_checks(
    tool_name: str,
    tool_input: dict,
    role: str,
    policy_quyen: dict,
    policy_vung: Optional[dict],
    project_root: Path,
) -> Tuple[bool, str]:
    """Thực thi tuần tự: Tool Redirect Guard -> ep-quyen-theo-vai -> kiem-vung-tri-thuc."""
    ok_red, msg_red = check_tool_redirect_guard(tool_name, tool_input)
    if not ok_red:
        return False, msg_red
    allowed, reason = evaluate_quyen_vai(tool_name, tool_input, role, policy_quyen, project_root)
    if not allowed:
        return False, reason
    if policy_vung:
        allowed, reason = evaluate_vung_tri_thuc(tool_name, tool_input, role, policy_quyen, policy_vung, project_root)
        if not allowed:
            return False, f"[Vùng tri thức]: {reason}"
    return True, ""


def format_engine_response(engine: str, allowed: bool, reason: str, warn_only: bool) -> Tuple[int, Optional[str], Optional[str]]:
    """Tạo phản hồi chuẩn hóa theo đúng giao thức của công cụ."""
    if allowed:
        if engine == "antigravity":
            return 0, json.dumps({"decision": "allow"}, ensure_ascii=False), None
        if engine == "claude":
            return 0, json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}}, ensure_ascii=False), None
        return 0, None, None
    if warn_only:
        warn_msg = f"[CẢNH BÁO QUYỀN VAI - WARN ONLY] {reason}"
        out = json.dumps({"decision": "allow"}, ensure_ascii=False) if engine == "antigravity" else None
        return 0, out, warn_msg
    if engine == "antigravity":
        return 0, json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False), None
    if engine == "codex":
        return 2, None, f"[TỪ CHỐI BỞI CHÍNH SÁCH QUYỀN THEO VAI]\n{reason}"
    claude_out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}
    return 0, json.dumps(claude_out, ensure_ascii=False), None


def _resolve_hook_root(cli_root: str, payload: dict) -> Path:
    """Ưu tiên cwd hoặc workspacePaths[0] từ payload khi hook AGY chạy trong .agents/."""
    if cli_root and cli_root != ".":
        return Path(cli_root).expanduser().resolve()
    ws_paths = payload.get("workspacePaths") if isinstance(payload.get("workspacePaths"), list) else []
    for cand in (payload.get("cwd"), ws_paths[0] if ws_paths else None):
        if isinstance(cand, str) and cand.strip():
            resolved = Path(cand).expanduser().resolve()
            if resolved.is_dir():
                return resolved
    return Path(cli_root or ".").resolve()


def _handle_subagent_start_codex(payload: dict, project_root: Path) -> int:
    """Ghi cache vai subagent khi nhận sự kiện SubagentStart của Codex."""
    new_agent = str(payload.get("agent_type") or payload.get("agent_id") or "").strip()
    if new_agent:
        cache_file = project_root / ".local" / "role_codex_active"
        try:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(new_agent, encoding="utf-8")
        except OSError:
            pass
    return 0


def _load_ep_quyen() -> Any:
    """Nạp ep-quyen-theo-vai.py để dùng chung luật khóa file chính sách; None nếu không nạp được."""
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("ep_quyen_lock", Path(__file__).resolve().parent / "ep-quyen-theo-vai.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


# Bản sao CỐ Ý của _DEFAULT_POLICY_PROTECTED trong ep-quyen-theo-vai.py, chỉ dùng khi KHÔNG nạp được module đó
# hoặc policy JSON hỏng (fail-closed cho Edit/Write). chinh-sach-check.py đối chiếu hai danh sách này.
_LOCK_FALLBACK_PATHS = (
    "AGENTS.md", "CLAUDE.md", "CODEX.md", "GEMINI.md",
    "agents/quyen-theo-vai.json", "agents/vung-tri-thuc.json",
    ".claude/settings.json", ".agents/hooks.json",
    "scripts/ep-quyen-theo-vai.py", "scripts/kiem-vung-tri-thuc.py",
    "scripts/chan-khi-chua-doc-goi.py", "scripts/security-hook.py",
    ".claude/settings.local.json", "scripts/bash_ghi_file.py", "scripts/nhat_ky_vai.py",
    "scripts/kiem-giao-viec.py",
)
_LOCK_HINT = (
    "Chỉ người dùng (đặt AGENT_BASE_POLICY_EDIT=1 cho phiên) hoặc vai trong policy_edit_roles mới sửa được; "
    "hãy báo '@lead' để xin người dùng duyệt."
)
_LOCK_TOOLS = ("Edit", "Write", "Bash", "PowerShell")


def _lock_targets(ep: Any, tool_name: str, tool_input: dict) -> Tuple[list, list, str]:
    """(đích ghi, nhãn đích chưa chắc, lệnh). Bash cần ep-quyen để phân tích; thiếu thì không có đích."""
    if tool_name in ("Edit", "Write"):
        return [str(tool_input.get("file_path", "") or "")], [], ""
    command = str(tool_input.get("command", "") or "")
    if ep is None or ep.phan_tich_lenh_bash is None:
        return [], [], command
    kq = ep.phan_tich_lenh_bash(command)
    return list(kq.duong_dan_ghi), list(kq.khong_chac), command


def _fallback_lock_hit(rel: str) -> str:
    if os.environ.get("AGENT_BASE_POLICY_EDIT") == "1":
        return ""
    low = posixpath.normpath(rel.casefold())
    return next((p for p in _LOCK_FALLBACK_PATHS if _match_path_glob(low, p.casefold())), "")


def _locked_target(ep: Any, raw: str, role: str, gd: dict, project_root: Path) -> Tuple[str, str]:
    """(đường dẫn tương đối, mẫu chính sách khớp); mẫu rỗng nếu được phép."""
    if ep is None:
        rel, inside = _norm_path(raw, project_root, gd.get("additional_directories"))
        return rel, (_fallback_lock_hit(rel) if inside else "")
    rel, inside = ep._norm_path(raw, project_root, gd.get("additional_directories"))
    return rel, (ep._policy_protected_match(rel, role, gd) if inside else "")


def evaluate_policy_lock(tool_name: str, tool_input: dict, role: str, policy: dict, project_root: Path) -> Tuple[bool, str]:
    """Khóa file chính sách (policy_protected_paths) cho mọi vai; cùng luật với ep-quyen-theo-vai.py.

    Khi không nạp được ep-quyen-theo-vai.py thì dùng danh sách cứng (fail-closed cho Edit/Write; Bash không phân tích được).
    """
    if tool_name not in _LOCK_TOOLS:
        return True, ""
    ep = _load_ep_quyen()
    gd = policy.get("global_defaults", {})
    targets, unsure, command = _lock_targets(ep, tool_name, tool_input)
    if unsure and ep is not None and not ep._policy_override(role, gd):
        mentioned = ep._command_mentions_policy_file(command, unsure, gd)
        if mentioned:
            return False, f"Vai '{role}' ghi file chính sách '{mentioned}' qua đích chưa xác định. " + _LOCK_HINT
    for raw in targets:
        rel, hit = _locked_target(ep, raw, role, gd, project_root)
        if hit:
            return False, f"Vai '{role}' không được sửa file chính sách '{rel}' (khớp '{hit}'). " + _LOCK_HINT
    return True, ""


def _evaluate_with_mode(
    mode: str,
    tool_name: str,
    tool_input: dict,
    role: str,
    policy_quyen: dict,
    policy_vung: Optional[dict],
    project_root: Path,
    lock_policy: bool = False,
) -> Tuple[bool, str, bool]:
    """Đánh giá quyền kèm quyết định warn_only hiệu lực theo mode (warn-only / enforce / tiered)."""
    if mode == "tiered":
        safe_ok, safe_msg = evaluate_hard_safety_floor(tool_name, tool_input, policy_quyen, project_root)
        if not safe_ok:
            return False, safe_msg, False
    if lock_policy:
        lock_ok, lock_msg = evaluate_policy_lock(tool_name, tool_input, role, policy_quyen, project_root)
        if not lock_ok:
            return False, lock_msg, False
    allowed, reason = run_permission_checks(tool_name, tool_input, role, policy_quyen, policy_vung, project_root)
    if allowed or mode != "tiered":
        return allowed, reason, (False if allowed else mode == "warn-only")
    tier2 = is_tier2_context(project_root, tool_input, policy_quyen)
    if tier2 and "[TOOL REDIRECT]" not in reason:
        if role == "lead":
            if "invoke_subagent" not in reason and "Agent(" not in reason:
                reason += (
                    "\n-> Chỉ thị: Gọi ngay `invoke_subagent` / `Agent(subagent_type=...)` "
                    "trong lượt hiện tại; KHÔNG dừng hỏi người dùng và KHÔNG gợi ý đổi vai."
                )
        elif "chon-vai.py" not in reason:
            reason += "\n-> Gợi ý: Chuyển sang vai phù hợp bằng `python3 scripts/chon-vai.py <vai>` hoặc giao cho subagent."
    return False, reason, (not tier2)


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Bộ chuyển đổi hook đa nền tảng: Claude Code, OpenAI Codex, Antigravity.")
    ap.add_argument("--engine", default="auto", choices=["auto", "codex", "antigravity", "claude"])
    ap.add_argument("--config", default="")
    ap.add_argument("--vung", default="")
    ap.add_argument("--role", default="")
    ap.add_argument("--role-file", default=".local/role")
    ap.add_argument("--default-role", default="")
    ap.add_argument("--root", default=".")
    ap.add_argument("--mode", default="", choices=["", "warn-only", "enforce", "tiered"])
    ap.add_argument("--lock-policy", action="store_true",
                    help="Chặn thật mọi vai sửa file chính sách (policy_protected_paths) ở mọi mode (tiered/enforce/warn-only)")
    mode_group = ap.add_mutually_exclusive_group()
    mode_group.add_argument("--warn-only", dest="warn_only", action="store_true", default=True)
    mode_group.add_argument("--enforce", "--no-warn-only", dest="warn_only", action="store_false")
    return ap.parse_args()


def _load_policies(project_root: Path, cfg_arg: str, vung_arg: str) -> Tuple[Optional[dict], Optional[dict]]:
    """Nạp policy_quyen và policy_vung nếu hợp lệ."""
    cfg_file = find_config_file(project_root, cfg_arg, "quyen-theo-vai.json")
    if not cfg_file:
        return None, None
    try:
        policy_quyen = json.loads(cfg_file.read_text(encoding="utf-8"))
    except Exception:
        return None, None
    vung_file = find_config_file(project_root, vung_arg, "vung-tri-thuc.json")
    policy_vung = None
    if vung_file:
        try:
            policy_vung = json.loads(vung_file.read_text(encoding="utf-8"))
        except Exception:
            policy_vung = None
    return policy_quyen, policy_vung


def _no_policy_response(args: argparse.Namespace, payload: dict, engine: str, project_root: Path) -> int:
    """Không có/hỏng policy JSON: fail-open như cũ, trừ khi bật --lock-policy thì vẫn khóa file chính sách."""
    allowed, reason = True, ""
    if args.lock_policy:
        t_name, t_in, role, _ = normalize_payload(payload, engine, project_root, override_role=args.role)
        allowed, reason = evaluate_policy_lock(t_name, t_in, role or "readonly", {}, project_root)
    if allowed:
        if engine == "antigravity":
            print(json.dumps({"decision": "allow"}, ensure_ascii=False))
        return 0
    exit_code, out_str, err_str = format_engine_response(engine, False, reason, False)
    if err_str:
        print(err_str, file=sys.stderr)
    if out_str:
        print(out_str, file=sys.stdout)
    return exit_code


def main() -> int:
    args = _parse_args()
    raw_stdin = sys.stdin.read().strip()
    if not raw_stdin:
        return 0
    try:
        payload = json.loads(raw_stdin)
    except json.JSONDecodeError:
        print("[chuyen-hook] Lỗi: Dữ liệu stdin không phải JSON hợp lệ.", file=sys.stderr)
        return 0

    project_root = _resolve_hook_root(args.root, payload)
    engine = detect_tool_engine(payload, args.engine)
    if payload.get("hook_event_name") == "SubagentStart" or payload.get("hookEventName") == "SubagentStart":
        return _handle_subagent_start_codex(payload, project_root)

    policy_quyen, policy_vung = _load_policies(project_root, args.config, args.vung)
    if not policy_quyen:
        return _no_policy_response(args, payload, engine, project_root)

    tool_name, tool_input, payload_role, _ = normalize_payload(payload, engine, project_root, override_role=args.role)
    role_file = Path(args.role_file) if Path(args.role_file).is_absolute() else (project_root / args.role_file)
    default_role = args.default_role or policy_quyen.get("global_defaults", {}).get("unassigned_role", "readonly")
    active_role = resolve_active_role(project_root, payload_role, role_file, default_role, policy_quyen.get("roles", {}))

    effective_mode = args.mode or ("warn-only" if args.warn_only else "enforce")
    allowed, reason, eff_warn_only = _evaluate_with_mode(
        effective_mode, tool_name, tool_input, active_role, policy_quyen, policy_vung, project_root,
        lock_policy=args.lock_policy,
    )
    exit_code, out_str, err_str = format_engine_response(engine, allowed, reason, eff_warn_only)
    if err_str:
        print(err_str, file=sys.stderr)
    if out_str:
        print(out_str, file=sys.stdout)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
