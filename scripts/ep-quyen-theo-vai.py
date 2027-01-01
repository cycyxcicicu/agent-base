#!/usr/bin/env python3
"""
ep-quyen-theo-vai.py
Hook PreToolUse / SubagentStart / SubagentStop ép quyền theo vai trên Claude Code.

Đọc JSON hook từ stdin:
  - tool_name: "Edit" | "Write" | "Bash" | "PowerShell" | ...
  - tool_input.file_path (Edit/Write) hoặc tool_input.command (Bash/PowerShell)
Đọc vai theo thứ tự: agent_type -> .local/role -> --default-role -> unassigned_role ("readonly").
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import posixpath
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from nhat_ky_vai import ghi_vi_pham, thu_muc_trang_thai
except ImportError:
    def ghi_vi_pham(*_args, **_kwargs) -> None:
        return None

    def thu_muc_trang_thai(goc_du_an: Path | None = None) -> Path:
        return ((goc_du_an or Path.cwd()) / ".local").resolve()

try:
    from bash_ghi_file import _tach_lenh_con, _tokenize_lenh, phan_tich_lenh_bash
except ImportError:
    _tach_lenh_con = None
    _tokenize_lenh = None
    phan_tich_lenh_bash = None

_SAFE_ENV_TEMPLATES = frozenset({
    ".env.example", ".env.template", ".env.sample", ".env.dist", ".env.schema",
})
_PIPE_FILTER_CMDS = frozenset({
    "grep", "egrep", "fgrep", "rg", "head", "tail", "wc", "sort", "uniq",
    "cut", "tr", "jq", "sed", "awk", "cat", "nl", "tee",
})


def _resolve_in_additional_dirs(resolved: Path, root_resolved: Path, add_dirs: list[str]) -> tuple[str, bool] | None:
    """Kiểm tra đường dẫn có nằm trong additional_directories (vd: ../worktrees) không."""
    for raw_d in add_dirs:
        if not isinstance(raw_d, str) or not raw_d.strip():
            continue
        add_dir = (root_resolved / Path(raw_d).expanduser()).resolve()
        if not resolved.is_relative_to(add_dir):
            continue
        sub = resolved.relative_to(add_dir).as_posix()
        if add_dir.name == "worktrees" and "/" in sub:
            return sub.split("/", 1)[1], True
        return sub, True
    return None


def _resolve_claude_scratchpad(resolved: Path) -> tuple[str, bool] | None:
    """Cho phép vùng scratchpad tạm của Claude Code (/private/tmp/claude-* hoặc /tmp/claude-*)."""
    s = resolved.as_posix()
    for prefix in ("/private/tmp/claude-", "/tmp/claude-"):
        if s.startswith(prefix):
            return f"scratchpad/{s[len('/private/tmp/') if s.startswith('/private/tmp/') else len('/tmp/'):]}", True
    return None


def _norm_path(raw_path: str, project_root: Path, additional_dirs: list[str] | None = None) -> tuple[str, bool]:
    """Chuẩn hóa đường dẫn về dạng POSIX tương đối theo project_root hoặc worktree."""
    p_str = raw_path.replace("\\", "/").strip()
    if not p_str:
        return "", False
    p = Path(p_str)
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
    norm = posixpath.normpath(re.sub(r"^(?:\./)+", "", p_str))
    if norm == "..":
        norm = "../"
    if norm.startswith("../"):
        found = _resolve_in_additional_dirs((root_resolved / norm).resolve(), root_resolved, additional_dirs or [])
        return found if found else (norm, False)
    return norm, True


def _glob_part_to_regex(part: str) -> str:
    """Chuyển một đoạn glob không chứa `**` sang biểu thức regex."""
    table = {"*": "[^/]*", "?": "[^/]"}
    return "".join(table.get(ch, re.escape(ch)) for ch in part)


def _match_path_glob(rel_path: str, pattern: str) -> bool:
    """Khớp đường dẫn tương đối với mẫu glob hỗ trợ `**`."""
    pat = re.sub(r"^(?:\./)+", "", pattern.replace("\\", "/").strip())
    if pat == "*":
        return True
    regex_parts = [_glob_part_to_regex(part) for part in pat.split("**")]
    regex_str = "^" + ".*".join(regex_parts) + "$"
    regex_str = regex_str.replace("/.*/", "/(?:.*/)?")
    return bool(re.match(regex_str, rel_path))


def _match_cmd_pattern(command: str, pattern: str) -> bool:
    """Khớp lệnh shell với mẫu glob (không phân biệt hoa thường cho từ khóa SQL)."""
    cmd = " ".join(command.strip().split())
    pat = pattern.strip()
    if pat == "*":
        return True
    return fnmatch.fnmatch(cmd, pat) or fnmatch.fnmatch(cmd.lower(), pat.lower())


def load_active_role(role_file: Path, default_role: str = "readonly", agent_type: str = "", known_roles: dict | None = None) -> str:
    """Xác định vai: agent_type thắng .local/role, cuối cùng là default_role."""
    if agent_type and known_roles and agent_type in known_roles:
        return agent_type
    if role_file.is_file():
        val = role_file.read_text(encoding="utf-8").strip()
        if val:
            return val
    return default_role


def _is_safe_env_template(rel_path: str) -> bool:
    """Cho phép file mẫu .env.example/.env.template hoặc fixture test."""
    name = Path(rel_path).name.lower()
    if name in _SAFE_ENV_TEMPLATES:
        return True
    norm = f"/{rel_path.lower()}"
    return "/fixtures/" in norm or "/testdata/" in norm


def _suggest_edit_roles(rel_path: str, policy: dict, exclude_role: str) -> list[str]:
    """Tìm danh sách vai có quyền ghi đường dẫn rel_path để gợi ý ủy quyền/hỏi."""
    specific, generic = [], []
    for rname, rcfg in policy.get("roles", {}).items():
        if rname in (exclude_role, "lead"):
            continue
        allow = rcfg.get("edit_allow", [])
        deny = rcfg.get("edit_deny", [])
        if any(_match_path_glob(rel_path, d) for d in deny):
            continue
        if not any(_match_path_glob(rel_path, a) for a in allow):
            continue
        (generic if "*" in allow else specific).append(rname)
    return (specific + generic)[:3] or ["dev"]


def _format_edit_deny_reason(role: str, tool_name: str, rel_path: str, detail: str, policy: dict) -> str:
    """Sinh thông báo chặn kèm hướng dẫn bàn giao/hỏi đúng vai."""
    targets = _suggest_edit_roles(rel_path, policy, role)
    target_str = "/".join(targets)
    if role == "lead":
        return (
            f"Vai 'lead' chỉ điều phối, không trực tiếp {tool_name} '{rel_path}' ({detail}). "
            f"Hãy giao cho subagent '{target_str}' qua Agent(subagent_type='{targets[0]}', ...) hoặc invoke_subagent."
        )
    return (
        f"Vai '{role}' không có quyền {tool_name} lên '{rel_path}' ({detail}). "
        f"Hãy báo '@lead' điều phối hoặc trao đổi với '{target_str}' qua SendMessage / hoi-vai.py."
    )


def _is_agent_base_hub(project_root: Path) -> bool:
    """Nhận diện kho trung tâm agent-base (nơi scripts/ và agent_core/ là mã nguồn chính của dự án)."""
    resolved = project_root.resolve()
    return (resolved / "agent_core").is_dir() and (resolved / "agents" / "quyen-theo-vai.json").is_file()


def _is_hub_synced_script(rel_path: str, project_root: Path) -> bool:
    """Kiểm tra rel_path có phải script do hub agent-base đồng bộ sang dự án con hay không (case-insensitive)."""
    norm = rel_path.replace("\\", "/").lstrip("./").casefold()
    if not norm.startswith("scripts/"):
        return False
    for meta_name in (".agent-base.json", ".agentbase.json"):
        meta_path = project_root / meta_name
        if meta_path.is_file():
            try:
                data = json.loads(meta_path.read_text(encoding="utf-8"))
                files_map = data.get("files") if isinstance(data, dict) else None
                if isinstance(files_map, dict) and files_map:
                    return norm in {str(k).replace("\\", "/").lstrip("./").casefold() for k in files_map}
            except Exception:
                pass
    hub_scripts_dir = Path(__file__).resolve().parent.parent / "scripts"
    if hub_scripts_dir.is_dir():
        rel_sub = norm[len("scripts/"):]
        for f in hub_scripts_dir.rglob("*"):
            if f.is_file() and f.relative_to(hub_scripts_dir).as_posix().casefold() == rel_sub:
                return True
    return False


def _effective_edit_deny(role_cfg: dict, project_root: Path) -> list[str]:
    """Trả về danh sách edit_deny hiệu lực (chỉ áp downstream_edit_deny ngoài repo hub agent-base)."""
    deny = list(role_cfg.get("edit_deny", []))
    if not _is_agent_base_hub(project_root):
        deny.extend(role_cfg.get("downstream_edit_deny", []))
    return deny


_DEFAULT_POLICY_PROTECTED = (
    "AGENTS.md", "CLAUDE.md", "CODEX.md", "GEMINI.md",
    "agents/quyen-theo-vai.json", "agents/vung-tri-thuc.json",
    ".claude/settings.json", ".agents/hooks.json",
    "scripts/ep-quyen-theo-vai.py", "scripts/kiem-vung-tri-thuc.py",
    "scripts/chan-khi-chua-doc-goi.py", "scripts/security-hook.py",
    ".claude/settings.local.json", "scripts/bash_ghi_file.py", "scripts/nhat_ky_vai.py",
    "scripts/kiem-giao-viec.py",
)
_POLICY_OVERRIDE_HINT = (
    "Chỉ người dùng (đặt AGENT_BASE_POLICY_EDIT=1 cho phiên Claude Code, bỏ qua cả edit_deny nhóm chính sách) "
    "hoặc vai trong policy_edit_roles mới sửa được; hãy báo '@lead' để xin người dùng duyệt."
)


def _policy_paths(gd: dict) -> list[str]:
    """Danh sách file chính sách; rơi về mặc định cứng nếu khóa thiếu/sai kiểu."""
    paths = gd.get("policy_protected_paths")
    if isinstance(paths, list) and paths:
        return [p for p in paths if isinstance(p, str)]
    return list(_DEFAULT_POLICY_PROTECTED)


def _policy_override(role: str, gd: dict) -> bool:
    """Người dùng bật AGENT_BASE_POLICY_EDIT=1 hoặc vai nằm trong policy_edit_roles (chỉ nhận kiểu list)."""
    if os.environ.get("AGENT_BASE_POLICY_EDIT") == "1":
        return True
    roles = gd.get("policy_edit_roles") or []
    return isinstance(roles, list) and role in roles


def _policy_protected_match(rel_path: str, role: str, gd: dict) -> str:
    """Trả mẫu file chính sách khớp rel_path (không phân biệt hoa thường) nếu vai không được miễn."""
    if _policy_override(role, gd):
        return ""
    low = rel_path.casefold()
    for pat in _policy_paths(gd):
        if _match_path_glob(low, pat.casefold()):
            return pat
    return ""


def _deconcat_command(low: str) -> tuple[str, ...]:
    """Gộp chuỗi tách bằng +, dấu cách hoặc nhiều literal cùng loại nháy để bắt lách ghép chuỗi."""
    folded = re.sub(r"""['"`]\s*(?:[+,]\s*)?['"`]""", "", low)
    sq = "".join(re.findall(r"'([^']*)'", low))
    dq = "".join(re.findall(r'"([^"]*)"', low))
    bq = "".join(re.findall(r"`([^`]*)`", low))
    return folded, sq, dq, bq


def _command_mentions_policy_file(command: str, labels: list[str], gd: dict) -> str:
    """Mẫu file chính sách mà lệnh nhắc tới (tên đầy đủ, tên file, hoặc glob đích khớp); rỗng nếu không."""
    low = command.casefold()
    haystacks = (low, *_deconcat_command(low))
    for pat in _policy_paths(gd):
        p = pat.casefold()
        name = Path(p).name
        if any(p in h or name in h for h in haystacks):
            return pat
        for lbl in labels:
            if any(c in lbl for c in "*?[") and fnmatch.fnmatch(p, lbl.casefold().lstrip("./")):
                return pat
    return ""


def _check_path_write(
    file_path: str,
    tool_name: str,
    role: str,
    role_cfg: dict,
    gd: dict,
    policy: dict,
    project_root: Path,
) -> tuple[bool, str]:
    """Áp dụng edit_allow / edit_deny / secret_read_deny cho đường dẫn đích."""
    rel_path, inside = _norm_path(file_path, project_root, gd.get("additional_directories"))
    if not inside:
        return False, f"Vai '{role}' bị cấm ghi file ngoài phạm vi dự án/worktree: {file_path}"
    if not _is_safe_env_template(rel_path):
        for sec_pat in gd.get("secret_read_deny", []):
            if _match_path_glob(rel_path, sec_pat):
                return False, f"Vai '{role}' bị cấm ghi file bí mật ({sec_pat}): {rel_path}"
    protected = _policy_protected_match(rel_path, role, gd)
    if protected:
        return False, (
            f"Vai '{role}' không được {tool_name} file chính sách/hook '{rel_path}' (khớp '{protected}'). "
            + _POLICY_OVERRIDE_HINT
        )
    deny_list = _effective_edit_deny(role_cfg, project_root)
    if _policy_override(role, gd):
        policy_low = {p.casefold() for p in _policy_paths(gd)}
        deny_list = [d for d in deny_list if d.casefold() not in policy_low]
    for d_pat in deny_list:
        if _match_path_glob(rel_path, d_pat):
            if d_pat == "scripts/**" and not _is_agent_base_hub(project_root) and not _is_hub_synced_script(rel_path, project_root):
                continue
            return False, _format_edit_deny_reason(role, tool_name, rel_path, f"khớp edit_deny: '{d_pat}'", policy)
    allow_list = role_cfg.get("edit_allow", [])
    if not allow_list:
        return False, _format_edit_deny_reason(role, tool_name, rel_path, "vai chỉ đọc/chạy lệnh", policy)
    if any(_match_path_glob(rel_path, a_pat) for a_pat in allow_list):
        return True, ""
    return False, _format_edit_deny_reason(role, tool_name, rel_path, f"ngoài edit_allow: {allow_list}", policy)


def _uncertain_prefix_allowed(label: str, allow_list: list[str], deny_list: list[str]) -> bool:
    """Cho qua glob cục bộ (vd tests/tmp_*.json) nếu tiền tố tĩnh nằm gọn trong edit_allow."""
    if not label or label.startswith(("$", "~", "<")) or "$" in label:
        return False
    clean_lbl = re.sub(r"^(?:\./)+", "", label.replace("\\", "/"))
    static = re.split(r"[*?\[\]]", clean_lbl, maxsplit=1)[0]
    if not static or "/" not in static:
        return False
    probe = static.rstrip("/") + "/probe.tmp"
    if any(_match_path_glob(probe, d) for d in deny_list):
        return False
    return any(_match_path_glob(probe, a) for a in allow_list)


def _check_bash_writes(
    command: str,
    tool_name: str,
    role: str,
    role_cfg: dict,
    gd: dict,
    policy: dict,
    project_root: Path,
) -> tuple[bool, str]:
    """Kiểm tra các tệp đích bị ghi/xóa/đổi qua Bash theo edit_allow/edit_deny."""
    if phan_tich_lenh_bash is None:
        return True, ""
    kq = phan_tich_lenh_bash(command)
    for target_path in kq.duong_dan_ghi:
        ok, ly_do = _check_path_write(target_path, tool_name, role, role_cfg, gd, policy, project_root)
        if not ok:
            return False, f"[Bash ghi file] {ly_do}"
    if kq.khong_chac and not _policy_override(role, gd):
        mentioned = _command_mentions_policy_file(command, kq.khong_chac, gd)
        if mentioned:
            return False, (
                f"Vai '{role}' chạy {tool_name} có đích ghi chưa xác định được ({', '.join(kq.khong_chac)}) "
                f"mà lệnh nhắc tới file chính sách '{mentioned}': {command}. " + _POLICY_OVERRIDE_HINT
            )
    allow_list = role_cfg.get("edit_allow", [])
    deny_list = _effective_edit_deny(role_cfg, project_root)
    unapproved = [u for u in kq.khong_chac if not _uncertain_prefix_allowed(u, allow_list, deny_list)]
    if unapproved and ("*" not in allow_list or "*" in deny_list):
        chi_tiet = ", ".join(unapproved)
        return False, f"Vai '{role}' chạy {tool_name} có đích ghi chưa xác định được ({chi_tiet}): {command}"
    return True, ""


def _is_safe_pipe_filter(segment: str) -> bool:
    """Cho phép bộ lọc stdout vô hại sau dấu `|` (vd: pytest | grep FAIL, git log | head)."""
    toks = _tokenize_lenh(segment) if _tokenize_lenh else []
    if not toks:
        return False
    cmd = Path(toks[0].gia_tri.replace("\\", "/")).name.lower()
    if cmd not in _PIPE_FILTER_CMDS:
        return False
    args = [t.gia_tri for t in toks[1:]]
    if cmd in ("grep", "egrep", "fgrep", "rg"):
        return not any(a in ("-r", "-R", "--recursive") for a in args)
    if cmd == "sed":
        return not any(a == "-i" or a.startswith("-i") or a.startswith("--in-place") for a in args)
    if cmd == "awk":
        return "system(" not in segment
    if cmd == "tee":
        return all(a in ("/dev/null", "-a") for a in args)
    return True


def _readonly_bash_deny_msg(role: str, command: str) -> str:
    """Thông báo từ chối lệnh Bash ngoài whitelist kèm gợi ý điều phối."""
    if role == "lead":
        return (
            f"Vai 'lead' (readonly) không chạy lệnh ngoài danh sách điều phối: {command}. "
            "Hãy giao cho subagent 'dev', 'qa' hoặc 'runner' qua Agent / invoke_subagent."
        )
    return (
        f"Vai '{role}' (readonly) không được phép chạy lệnh ngoài danh sách: {command}. "
        "Hãy báo '@lead' điều phối hoặc nhờ 'dev'/'runner' thực thi."
    )


def _check_readonly_bash(
    command: str,
    tool_name: str,
    role: str,
    role_cfg: dict,
    gd: dict,
    policy: dict,
    project_root: Path,
) -> tuple[bool, str]:
    """Đánh giá Bash cho vai readonly: cho phép pipe lọc stdout và chuỗi đọc an toàn."""
    ok, write_err = _check_bash_writes(command, tool_name, role, role_cfg, gd, policy, project_root)
    if not ok:
        return False, write_err
    if phan_tich_lenh_bash is not None and phan_tich_lenh_bash(command).co_ghi_file:
        return False, f"Vai '{role}' (readonly) không được chuyển hướng ghi file qua Bash: {command}"

    segments = _tach_lenh_con(command) if _tach_lenh_con else [("", command)]
    allowed_patterns = list(gd.get("base_read_allow", [])) + list(role_cfg.get("bash_allow", []))
    for op, seg in segments:
        if op in ("|", "|&") and _is_safe_pipe_filter(seg):
            continue
        if seg.startswith("cd ") and not any(c in seg for c in ("$", "`", "~")):
            continue
        if not any(_match_cmd_pattern(seg, pat) for pat in allowed_patterns):
            return False, _readonly_bash_deny_msg(role, command)
    return True, ""


def _evaluate_bash(
    command: str,
    tool_name: str,
    role: str,
    role_cfg: dict,
    gd: dict,
    policy: dict,
    project_root: Path,
) -> tuple[bool, str]:
    """Kiểm tra lệnh Bash/PowerShell theo Safety Floor và quyền của vai."""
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
        return False, f"Vai '{role}' không có quyền chạy Bash (bash_mode=none). Hãy báo '@lead' điều phối."
    if bash_mode == "full" and "*" in role_cfg.get("bash_allow", []):
        return _check_bash_writes(command, tool_name, role, role_cfg, gd, policy, project_root)
    if bash_mode == "readonly":
        return _check_readonly_bash(command, tool_name, role, role_cfg, gd, policy, project_root)
    allowed_patterns = list(gd.get("base_read_allow", [])) + list(role_cfg.get("bash_allow", []))
    if any(_match_cmd_pattern(command, pat) for pat in allowed_patterns):
        return _check_bash_writes(command, tool_name, role, role_cfg, gd, policy, project_root)
    return False, _readonly_bash_deny_msg(role, command)


def evaluate_tool_call(
    tool_name: str,
    tool_input: dict,
    role: str,
    policy: dict,
    project_root: Path,
) -> tuple[bool, str]:
    """Đánh giá một lời gọi công cụ. Trả về (allowed, reason)."""
    gd = policy.get("global_defaults", {})
    roles = policy.get("roles", {})
    role_cfg = roles.get(role) or {
        "edit_allow": [], "edit_deny": ["*"], "bash_mode": "readonly", "bash_allow": [], "bash_deny": [],
    }
    if tool_name in ("Edit", "Write"):
        file_path = str(tool_input.get("file_path", "") or "")
        if not file_path:
            return False, f"Vai '{role}' gọi {tool_name} thiếu tool_input.file_path."
        return _check_path_write(file_path, tool_name, role, role_cfg, gd, policy, project_root)
    if tool_name in ("Bash", "PowerShell"):
        command = str(tool_input.get("command", "") or "").strip()
        return _evaluate_bash(command, tool_name, role, role_cfg, gd, policy, project_root)
    return True, ""


def make_deny_output(reason: str) -> dict:
    """Tạo JSON đầu ra đúng schema PreToolUse của Claude Code."""
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def _handle_subagent_event(event_name: str, payload: dict, policy: dict, project_root: Path) -> int:
    """Ghi nhận vòng đời SubagentStart/SubagentStop và tiêm nhắc nhở ranh giới vai."""
    agent_type = str(payload.get("agent_type") or "unknown").strip()
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "event": event_name,
        "agent_type": agent_type,
        "agent_id": str(payload.get("agent_id") or ""),
        "session_id": str(payload.get("session_id") or ""),
    }
    try:
        log_path = thu_muc_trang_thai(project_root) / "subagent-sessions.jsonl"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass
    if event_name == "SubagentStart" and agent_type in policy.get("roles", {}):
        rcfg = policy["roles"][agent_type]
        allow = ", ".join(rcfg.get("edit_allow", [])) or "chỉ đọc (không sửa file)"
        ctx = (
            f"[Role Envelope: {agent_type}] Phạm vi ghi: {allow}. "
            "Khi cần tài liệu ngoài vùng hoặc sửa file ngoài phạm vi, dùng `hoi-vai.py` / `SendMessage` hỏi vai chủ vùng."
        )
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": ctx}}, ensure_ascii=False))
    return 0


def _resolve_policy_path(raw_cfg: str, project_root: Path) -> Path | None:
    """Tìm đường dẫn file quyen-theo-vai.json."""
    cfg_path = Path(raw_cfg)
    if cfg_path.is_absolute():
        return cfg_path if cfg_path.is_file() else None
    rel_path = project_root / cfg_path
    if rel_path.is_file():
        return rel_path
    fallback = Path(__file__).resolve().parent.parent / "agents" / "quyen-theo-vai.json"
    return fallback if fallback.is_file() else None


def _fail_startup(args: argparse.Namespace, reason: str) -> int:
    """Chặn fail-closed khi --enforce và cảnh báo khi --warn-only nếu stdin/cấu hình lỗi."""
    msg = f"[ep-quyen-theo-vai] {reason}"
    if args.warn_only:
        print(msg, file=sys.stderr)
        return 0
    print(json.dumps(make_deny_output(msg), ensure_ascii=False))
    return 0


def gop_executors(policy: dict) -> dict:
    """Gộp `executors` (agent bọc không phải vai, ví dụ agy) vào `roles` để hook nhận agent_type của chúng.
    Tên trùng vai thì vai thắng (không cho executor ghi đè quyền của vai)."""
    executors = policy.get("executors")
    if not isinstance(executors, dict) or not isinstance(policy.get("roles"), dict):
        return policy
    return {**policy, "roles": {**executors, **policy["roles"]}}


def _load_policy_safe(raw_cfg: str, project_root: Path) -> tuple[dict | None, str]:
    """Nạp và kiểm tra JSON cấu hình quyền theo vai an toàn."""
    cfg_path = _resolve_policy_path(raw_cfg, project_root)
    if not cfg_path:
        return None, f"Không tìm thấy cấu hình {raw_cfg}."
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return None, f"Không đọc được cấu hình {cfg_path}: {exc}"
    if not isinstance(data, dict):
        return None, f"Cấu hình {cfg_path} không phải JSON object."
    return gop_executors(data), ""


def _parse_args() -> argparse.Namespace:
    """Phân tích tham số dòng lệnh của hook."""
    ap = argparse.ArgumentParser(description="Hook PreToolUse / Subagent ép quyền theo vai.")
    ap.add_argument("--config", default="quyen-theo-vai.json", help="Đường dẫn file quyen-theo-vai.json")
    ap.add_argument("--role-file", default=".local/role", help="Đường dẫn file lưu vai hiện hành")
    ap.add_argument("--root", default=".", help="Thư mục gốc dự án")
    ap.add_argument("--default-role", default=None, help="Vai mặc định khi thiếu agent_type và .local/role")
    ap.add_argument("--event", default="", choices=("", "PreToolUse", "SubagentStart", "SubagentStop"))
    mode_group = ap.add_mutually_exclusive_group()
    mode_group.add_argument("--warn-only", dest="warn_only", action="store_true", default=True)
    mode_group.add_argument("--enforce", "--no-warn-only", dest="warn_only", action="store_false")
    return ap.parse_args()


def main() -> int:
    args = _parse_args()
    raw_stdin = sys.stdin.read().strip()
    if not raw_stdin:
        return 0
    try:
        payload = json.loads(raw_stdin)
    except json.JSONDecodeError:
        return _fail_startup(args, "Dữ liệu stdin không phải JSON hợp lệ.")
    if not isinstance(payload, dict):
        return _fail_startup(args, "Dữ liệu stdin không phải JSON object.")

    project_root = Path(args.root).resolve()
    policy, err = _load_policy_safe(args.config, project_root)
    if policy is None:
        return _fail_startup(args, err)

    event_name = args.event or str(payload.get("hook_event_name") or payload.get("hookEventName") or "PreToolUse")
    if event_name in ("SubagentStart", "SubagentStop"):
        return _handle_subagent_event(event_name, payload, policy, project_root)

    role_file = Path(args.role_file) if Path(args.role_file).is_absolute() else (project_root / args.role_file)
    default_role = args.default_role or policy.get("global_defaults", {}).get("unassigned_role", "readonly")
    agent_type = str(payload.get("agent_type", "") or "").strip()
    role = load_active_role(role_file, default_role=default_role, agent_type=agent_type, known_roles=policy.get("roles", {}))

    tool_name = str(payload.get("tool_name", "") or "")
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    allowed, reason = evaluate_tool_call(tool_name, tool_input, role, policy, project_root)
    if allowed:
        return 0

    muc_tieu = str(tool_input.get("file_path") or tool_input.get("path") or tool_input.get("command") or "")
    if args.warn_only:
        ghi_vi_pham("quyen", role, tool_name, reason, "canh-bao", project_root, muc_tieu)
        print(f"[WARN-ONLY][role={role}] {reason}", file=sys.stderr)
        return 0
    ghi_vi_pham("quyen", role, tool_name, reason, "chan", project_root, muc_tieu)
    print(json.dumps(make_deny_output(reason), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
