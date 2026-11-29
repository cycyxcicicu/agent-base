#!/usr/bin/env python3
"""
chuyen-hook-theo-cong-cu.py
Bộ chuyển đổi hook hợp nhất cho Claude Code, OpenAI Codex và Antigravity.

Nhiệm vụ G32:
1. Nhận dữ liệu hook trên stdin từ Codex, Antigravity hoặc Claude Code.
2. Chuẩn hóa payload về định dạng chuẩn của Claude Code:
   - tool_name: "Edit" | "Write" | "Bash" | "Read" | "Grep" | "Glob"
   - tool_input: dict (chứa file_path, command, path...)
   - agent_type: tên vai (ví dụ: "dev", "reviewer", "ba"...)
3. Gọi chung logic kiểm tra từ:
   - ep-quyen-theo-vai.py (quyền sửa tệp, lệnh bash, bí mật)
   - kiem-vung-tri-thuc.py (quyền truy cập vùng tri thức)
4. Chuyển đổi phản hồi về đúng giao thức của công cụ nguồn:
   - Claude Code: JSON stdout {"hookSpecificOutput": {"permissionDecision": "deny"|"allow", ...}}
   - OpenAI Codex: Thoát exit code 2 kèm stderr khi deny; exit 0 khi allow.
   - Antigravity: JSON stdout {"decision": "deny"|"allow", "reason": "..."} exit 0.

Quy tắc bảo mật:
- Mặc định chạy ở chế độ --warn-only: chỉ cảnh báo ra stderr, không chặn.
- Truyền --enforce (hoặc --no-warn-only) để kích hoạt chế độ chặn cứng.
- Không sử dụng đường dẫn tuyệt đối; chú thích tiếng Việt.
"""

from __future__ import annotations

import argparse
import fnmatch
import importlib.util
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


# ==============================================================================
# HẰNG SỐ ĐÁNH DẤU CÁC ĐẶC TẢ CHƯA KIỂM CHỨNG TRÊN MÁY THỰC TẾ
# ==============================================================================

# CHƯA KIỂM CHỨNG: Tài liệu Codex chính thức ghi nhận `agent_type` có trong
# sự kiện SubagentStart nhưng chưa khẳng định rõ liệu PreToolUse có luôn nhận được
# agent_type hay không. Ta mặc định cơ chế đọc kèm qua .local/role hoặc cache.
CHUA_KIEM_CHUNG_CODEX_ROLE_IN_PRETOOLUSE: bool = False

# CHƯA KIỂM CHỨNG: Chưa có thí nghiệm xác nhận liệu Antigravity khi gọi
# `invoke_subagent` có tự động kích hoạt PreToolUse trong .agents/hooks.json cho
# tiến trình subagent hay không.
CHUA_KIEM_CHUNG_ANTIGRAVITY_SUBAGENT_INHERIT: bool = True

# CHƯA KIỂM CHỨNG: Nguồn bên thứ ba cho rằng .codex/agents/*.toml có thể có
# trường `sandbox_mode` riêng, nhưng tài liệu chính thức OpenAI ghi nhận
# subagent kế thừa toàn bộ sandbox và approval_policy từ phiên cha.
CHUA_KIEM_CHUNG_CODEX_SUBAGENT_CUSTOM_SANDBOX: bool = False


# ==============================================================================
# BỘ NHẬN DIỆN VÀ CHUẨN HÓA DỮ LIỆU ĐẦU VÀO (INPUT NORMALIZATION)
# ==============================================================================

def detect_tool_engine(payload: dict, specified_engine: str = "auto") -> str:
    """Xác định công cụ phát sinh hook payload: 'antigravity', 'codex', hay 'claude'."""
    if specified_engine and specified_engine != "auto":
        return specified_engine.lower()

    # Nhận diện Antigravity: có trường 'toolCall' hoặc 'conversationId'
    if "toolCall" in payload or "conversationId" in payload:
        return "antigravity"

    # Nhận diện Codex: có trường 'session_id' hoặc 'turn_id'
    if "session_id" in payload or "turn_id" in payload or payload.get("hook_event_name") == "SubagentStart":
        return "codex"

    # Mặc định là Claude Code nếu có tool_name hoặc tool_input
    return "claude"


def normalize_payload(
    raw_payload: dict,
    engine: str,
    project_root: Path,
    override_role: str = "",
) -> Tuple[str, dict, str, str]:
    """Chuẩn hóa payload đầu vào về bộ ba (tool_name, tool_input, agent_type, event_name).

    Ánh xạ tên công cụ và tham số của từng nền tảng về chuẩn Claude Code:
    - Shell: run_command (Antigravity) / Bash (Codex/Claude) -> tool_name="Bash", command=...
    - File edit: edit_file / apply_patch / Edit -> tool_name="Edit", file_path=...
    - File write: write_file / Write -> tool_name="Write", file_path=...
    - File read: read_file / view_file / Read -> tool_name="Read", file_path=...
    """
    event_name = raw_payload.get("hookEventName") or raw_payload.get("hook_event_name") or "PreToolUse"
    tool_name = ""
    tool_input: Dict[str, Any] = {}
    agent_type = override_role or ""

    if engine == "antigravity":
        tool_call = raw_payload.get("toolCall", {})
        ag_name = tool_call.get("name", "")
        ag_args = tool_call.get("args", {})
        if not isinstance(ag_args, dict):
            ag_args = {}

        # Ánh xạ tên công cụ Antigravity -> Claude Code
        if ag_name == "run_command":
            tool_name = "Bash"
            tool_input = {"command": ag_args.get("CommandLine", "")}
        elif ag_name == "write_file":
            tool_name = "Write"
            tool_input = {"file_path": ag_args.get("Path", "")}
        elif ag_name == "edit_file":
            tool_name = "Edit"
            tool_input = {"file_path": ag_args.get("Path", "")}
        elif ag_name in ("read_file", "view_file"):
            tool_name = "Read"
            tool_input = {"file_path": ag_args.get("Path", "")}
        elif ag_name in ("safe-search", "grep_search"):
            tool_name = "Grep"
            tool_input = {"path": ag_args.get("Path", "")}
        elif ag_name == "invoke_subagent":
            tool_name = "Agent"
            tool_input = {
                "role": ag_args.get("Role", ""),
                "type_name": ag_args.get("TypeName", ""),
                "prompt": ag_args.get("Prompt", ""),
            }
        else:
            tool_name = ag_name
            tool_input = dict(ag_args)

        if not agent_type:
            agent_type = str(raw_payload.get("agent_type") or raw_payload.get("role") or "").strip()

    elif engine == "codex":
        cx_tool = raw_payload.get("tool_name", "")
        cx_input = raw_payload.get("tool_input", {})
        if not isinstance(cx_input, dict):
            cx_input = {}

        # Ánh xạ tên công cụ Codex -> Claude Code
        if cx_tool in ("Bash", "bash", "execute_command"):
            tool_name = "Bash"
            tool_input = {"command": cx_input.get("command", "")}
        elif cx_tool in ("apply_patch", "edit_file", "Edit"):
            tool_name = "Edit"
            tool_input = {"file_path": cx_input.get("path") or cx_input.get("file_path", "")}
        elif cx_tool in ("write_file", "Write"):
            tool_name = "Write"
            tool_input = {"file_path": cx_input.get("path") or cx_input.get("file_path", "")}
        elif cx_tool in ("read_file", "view_file", "Read"):
            tool_name = "Read"
            tool_input = {"file_path": cx_input.get("path") or cx_input.get("file_path", "")}
        elif cx_tool in ("grep", "search", "Grep"):
            tool_name = "Grep"
            tool_input = {"path": cx_input.get("path") or cx_input.get("pattern", "")}
        else:
            tool_name = cx_tool
            tool_input = dict(cx_input)

        if not agent_type:
            agent_type = str(raw_payload.get("agent_type") or raw_payload.get("role") or "").strip()

    else:
        # Chuẩn Claude Code
        tool_name = str(raw_payload.get("tool_name", "") or "")
        t_in = raw_payload.get("tool_input", {})
        tool_input = dict(t_in) if isinstance(t_in, dict) else {}
        if not agent_type:
            agent_type = str(raw_payload.get("agent_type") or "").strip()

    return tool_name, tool_input, agent_type, event_name


# ==============================================================================
# QUẢN LÝ VAI VÀ NẠP CHÍNH SÁCH BẢO MẬT
# ==============================================================================

def resolve_active_role(
    project_root: Path,
    explicit_role: str,
    role_file_path: Path,
    default_role: str = "readonly",
    known_roles: Optional[dict] = None,
) -> str:
    """Xác định vai hiện hành theo thứ tự ưu tiên:
    1. Vai chỉ định rõ (agent_type từ payload hoặc cờ dòng lệnh).
    2. Vai ghi nhận từ cache sự kiện SubagentStart (.local/role_codex_active).
    3. Nội dung trong tệp trạng thái .local/role.
    4. Vai mặc định unassigned_role (mặc định: readonly).
    """
    if explicit_role:
        if known_roles is None or explicit_role in known_roles:
            return explicit_role

    # Ưu tiên vai subagent đang hoạt động nếu có cache SubagentStart
    codex_role_file = project_root / ".local" / "role_codex_active"
    if codex_role_file.is_file():
        try:
            val = codex_role_file.read_text(encoding="utf-8").strip()
            if val and (known_roles is None or val in known_roles):
                return val
        except OSError:
            pass

    if role_file_path.is_file():
        try:
            val = role_file_path.read_text(encoding="utf-8").strip()
            if val and (known_roles is None or val in known_roles):
                return val
        except OSError:
            pass

    return default_role


def find_config_file(project_root: Path, given_path: str, filename: str) -> Optional[Path]:
    """Tìm tệp cấu hình chính sách theo thứ tự ưu tiên không dùng đường dẫn tuyệt đối."""
    candidates = []
    if given_path:
        p = Path(given_path)
        candidates.append(p if p.is_absolute() else project_root / p)

    script_dir = Path(__file__).resolve().parent
    candidates.extend([
        project_root / filename,
        project_root / "agents" / filename,
        script_dir.parent / "agents" / filename,
        project_root / "ra-soat" / "de-xuat" / "G31" / filename,
        script_dir / filename,
        script_dir.parent / "G31" / filename,
        script_dir.parent.parent / "G31" / filename,
        project_root / "doc" / "governance" / "phan-tich-agentbase" / "ra-soat" / "de-xuat" / "G31" / filename,
        Path.cwd() / filename,
        Path.cwd() / "ra-soat" / "de-xuat" / "G31" / filename,
    ])

    for c in candidates:
        if c and c.is_file():
            return c
    return None


# ==============================================================================
# LOGIC ĐÁNH GIÁ CHÍNH SÁCH BẢO MẬT & VÙNG TRI THỨC
# ==============================================================================

def _norm_path(raw_path: str, project_root: Path) -> Tuple[str, bool]:
    p_str = raw_path.replace("\\", "/").strip()
    if not p_str:
        return "", False
    p = Path(p_str)
    root_resolved = project_root.resolve()
    if p.is_absolute():
        try:
            rel = p.resolve().relative_to(root_resolved).as_posix()
            return rel, True
        except ValueError:
            return p_str, False
    norm = p_str.lstrip("./")
    if norm.startswith("../"):
        return norm, False
    return norm, True


def _match_path_glob(rel_path: str, pattern: str) -> bool:
    pat = pattern.replace("\\", "/").strip().lstrip("./")
    if pat == "*":
        return True
    parts = pat.split("**")
    regex_parts = []
    for part in parts:
        escaped = ""
        for ch in part:
            if ch == "*":
                escaped += "[^/]*"
            elif ch == "?":
                escaped += "[^/]"
            else:
                escaped += re.escape(ch)
        regex_parts.append(escaped)
    regex_str = "^" + ".*".join(regex_parts) + "$"
    regex_str = regex_str.replace("/.*/", "/(?:.*/)?")
    return bool(re.match(regex_str, rel_path))


def _match_cmd_pattern(command: str, pattern: str) -> bool:
    cmd = " ".join(command.strip().split())
    pat = pattern.strip()
    if pat == "*":
        return True
    if fnmatch.fnmatch(cmd, pat) or fnmatch.fnmatch(cmd.lower(), pat.lower()):
        return True
    return False


def evaluate_quyen_vai(
    tool_name: str,
    tool_input: dict,
    role: str,
    policy: dict,
    project_root: Path,
) -> Tuple[bool, str]:
    """Đánh giá quyền theo vai theo đúng đặc tả của ep-quyen-theo-vai.py."""
    gd = policy.get("global_defaults", {})
    roles = policy.get("roles", {})

    if role not in roles:
        role_cfg = {
            "edit_allow": [],
            "edit_deny": ["*"],
            "bash_mode": "readonly",
            "bash_allow": [],
            "bash_deny": [],
        }
    else:
        role_cfg = roles[role]

    if tool_name in ("Edit", "Write"):
        file_path = str(tool_input.get("file_path", "") or "")
        if not file_path:
            return False, f"Vai '{role}' gọi {tool_name} thiếu tool_input.file_path."

        rel_path, inside = _norm_path(file_path, project_root)
        if not inside:
            return False, f"Vai '{role}' bị cấm ghi file ngoài thư mục dự án: {file_path}"

        for sec_pat in gd.get("secret_read_deny", []):
            if _match_path_glob(rel_path, sec_pat):
                return False, f"Cấm ghi vào file bí mật ({sec_pat}): {rel_path}"

        for d_pat in role_cfg.get("edit_deny", []):
            if _match_path_glob(rel_path, d_pat):
                return False, f"Vai '{role}' bị cấm ghi đường dẫn '{rel_path}' (khớp edit_deny: '{d_pat}')."

        allow_list = role_cfg.get("edit_allow", [])
        if not allow_list:
            return False, f"Vai '{role}' là vai chỉ đọc/chạy lệnh, không có quyền {tool_name} lên '{rel_path}'."

        if any(_match_path_glob(rel_path, a_pat) for a_pat in allow_list):
            return True, ""

        return False, f"Vai '{role}' không được phép ghi '{rel_path}' (ngoài edit_allow: {allow_list})."

    if tool_name in ("Bash", "PowerShell"):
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

        allowed_patterns = list(gd.get("base_read_allow", [])) + list(role_cfg.get("bash_allow", []))
        if any(_match_cmd_pattern(command, a_pat) for a_pat in allowed_patterns):
            return True, ""

        return False, f"Vai '{role}' ({bash_mode}) không được phép chạy lệnh ngoài danh sách: {command}"

    return True, ""


def evaluate_vung_tri_thuc(
    tool_name: str,
    tool_input: dict,
    role: str,
    policy_quyen: dict,
    policy_vung: dict,
    project_root: Path,
) -> Tuple[bool, str]:
    """Đánh giá quyền truy cập vùng tri thức theo đúng đặc tả của kiem-vung-tri-thuc.py."""
    roles_cfg = policy_quyen.get("roles", {})
    role_info = roles_cfg.get(role, {})
    vung_doc = role_info.get("vung_doc", [])

    if role == "lead" or "*" in vung_doc:
        return True, ""

    raw_target = (
        tool_input.get("file_path")
        or tool_input.get("path")
        or tool_input.get("pattern")
        or tool_input.get("command")
        or ""
    )
    target_str = str(raw_target).replace("\\", "/")
    if "agents/knowledge" not in target_str:
        return True, ""

    idx = target_str.find("agents/knowledge/")
    clean_path = target_str[idx:]

    vung_list = policy_vung.get("vung_tri_thuc") or policy_vung.get("vung") or []
    matched_vung = None
    for v in vung_list:
        globs = v.get("globs") or v.get("mau_tep") or []
        for pat in globs:
            if _match_path_glob(clean_path, pat):
                matched_vung = v
                break
        if matched_vung:
            break

    if not matched_vung:
        return True, ""

    if matched_vung.get("vung_chung", False):
        return True, ""

    vung_id = matched_vung["id"]
    if vung_id in vung_doc:
        return True, ""

    chu_vung = matched_vung.get("chu_vung", "lead")
    vung_ten = matched_vung.get("ten", vung_id)
    reason = (
        f"Vai '{role}' không có quyền tiếp cận vùng tri thức '{vung_id}' ({vung_ten}) "
        f"khi thực hiện thao tác {tool_name} lên tệp '{clean_path}'.\n"
        f"Vai chủ vùng phụ trách: '{chu_vung}'.\n"
        f"Quy tắc vùng tri thức: Vai '{role}' KHÔNG tự ý đọc mà phải gửi câu hỏi tới vai chủ vùng bằng lệnh:\n"
        f"  python3 scripts/hoi-vai.py --toi {role} --hoi {chu_vung} --vung {vung_id} --cau-hoi \"<câu hỏi nghiệp vụ>\""
    )
    return False, reason


def run_permission_checks(
    tool_name: str,
    tool_input: dict,
    role: str,
    policy_quyen: dict,
    policy_vung: Optional[dict],
    project_root: Path,
) -> Tuple[bool, str]:
    """Thực thi kiểm tra quyền tuần tự:
    1. Kiểm tra ep-quyen-theo-vai
    2. Kiểm tra kiem-vung-tri-thuc
    """
    allowed, reason = evaluate_quyen_vai(tool_name, tool_input, role, policy_quyen, project_root)
    if not allowed:
        return False, reason

    if policy_vung:
        allowed, reason = evaluate_vung_tri_thuc(
            tool_name, tool_input, role, policy_quyen, policy_vung, project_root
        )
        if not allowed:
            return False, f"[Vùng tri thức]: {reason}"

    return True, ""


# ==============================================================================
# PHẢN HỒI KẾT QUẢ THEO TỪNG CÔNG CỤ (RESPONSE FORMATTERS)
# ==============================================================================

def format_engine_response(
    engine: str,
    allowed: bool,
    reason: str,
    warn_only: bool,
) -> Tuple[int, Optional[str], Optional[str]]:
    """Tạo phản hồi chuẩn hóa theo đúng giao thức của công cụ.

    Trả về (exit_code, stdout_str, stderr_str).
    """
    if allowed:
        if engine == "antigravity":
            return 0, json.dumps({"decision": "allow"}, ensure_ascii=False), None
        elif engine == "claude":
            return 0, json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}}, ensure_ascii=False), None
        else:  # codex
            return 0, None, None

    if warn_only:
        warn_msg = f"[CẢNH BÁO QUYỀN VAI - WARN ONLY] {reason}"
        if engine == "antigravity":
            return 0, json.dumps({"decision": "allow"}, ensure_ascii=False), warn_msg
        elif engine == "codex":
            return 0, None, warn_msg
        else:  # claude
            return 0, None, warn_msg

    # Chặn cứng (enforce)
    deny_msg = f"[TỪ CHỐI BỞI CHÍNH SÁCH QUYỀN THEO VAI]\n{reason}"
    if engine == "antigravity":
        ag_output = {
            "decision": "deny",
            "reason": reason
        }
        return 0, json.dumps(ag_output, ensure_ascii=False), None

    elif engine == "codex":
        return 2, None, deny_msg

    else:  # claude
        claude_output = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason
            }
        }
        return 0, json.dumps(claude_output, ensure_ascii=False), None


# ==============================================================================
# HÀM ĐIỀU PHỐI CHÍNH (MAIN ENTRYPOINT)
# ==============================================================================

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


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Bộ chuyển đổi hook đa nền tảng: Claude Code, OpenAI Codex, Antigravity."
    )
    ap.add_argument("--engine", default="auto", choices=["auto", "codex", "antigravity", "claude"],
                    help="Công cụ phát sinh hook (mặc định: auto tự phát hiện)")
    ap.add_argument("--config", default="", help="Đường dẫn file quyen-theo-vai.json")
    ap.add_argument("--vung", default="", help="Đường dẫn file vung-tri-thuc.json")
    ap.add_argument("--role", default="", help="Chỉ định cưỡng bức tên vai")
    ap.add_argument("--role-file", default=".local/role", help="Đường dẫn file lưu vai hiện hành")
    ap.add_argument("--root", default=".", help="Thư mục gốc dự án")

    mode_group = ap.add_mutually_exclusive_group()
    mode_group.add_argument("--warn-only", dest="warn_only", action="store_true", default=True,
                            help="Chỉ cảnh báo ra stderr, không chặn (mặc định an toàn)")
    mode_group.add_argument("--enforce", "--no-warn-only", dest="warn_only", action="store_false",
                            help="Chặn cứng khi vi phạm chính sách")
    args = ap.parse_args()

    raw_stdin = sys.stdin.read().strip()
    if not raw_stdin:
        return 0

    try:
        payload = json.loads(raw_stdin)
    except json.JSONDecodeError:
        print("[chuyen-hook] Lỗi: Dữ liệu stdin không phải JSON hợp lệ.", file=sys.stderr)
        return 0

    project_root = _resolve_hook_root(args.root, payload)

    # 1. Phát hiện công cụ và chuẩn hóa payload
    engine = detect_tool_engine(payload, args.engine)

    # Xử lý sự kiện SubagentStart của Codex
    if payload.get("hook_event_name") == "SubagentStart" or payload.get("hookEventName") == "SubagentStart":
        new_agent = str(payload.get("agent_type") or payload.get("agent_id") or "").strip()
        if new_agent:
            cache_file = project_root / ".local" / "role_codex_active"
            try:
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(new_agent, encoding="utf-8")
            except OSError:
                pass
        return 0

    tool_name, tool_input, payload_role, event_name = normalize_payload(
        payload, engine, project_root, override_role=args.role
    )

    # 2. Tải chính sách quyền
    cfg_file = find_config_file(project_root, args.config, "quyen-theo-vai.json")
    if not cfg_file:
        print("[chuyen-hook] Cảnh báo: Không tìm thấy quyen-theo-vai.json, cho qua.", file=sys.stderr)
        if engine == "antigravity":
            print(json.dumps({"decision": "allow"}, ensure_ascii=False))
        return 0

    try:
        policy_quyen = json.loads(cfg_file.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[chuyen-hook] Lỗi đọc quyen-theo-vai.json: {e}", file=sys.stderr)
        if engine == "antigravity":
            print(json.dumps({"decision": "allow"}, ensure_ascii=False))
        return 0

    # 3. Tải chính sách vùng tri thức
    policy_vung = None
    vung_file = find_config_file(project_root, args.vung, "vung-tri-thuc.json")
    if vung_file:
        try:
            policy_vung = json.loads(vung_file.read_text(encoding="utf-8"))
        except Exception:
            policy_vung = None

    # 4. Xác định vai
    known_roles = policy_quyen.get("roles", {})
    default_role = policy_quyen.get("global_defaults", {}).get("unassigned_role", "readonly")
    role_file_path = Path(args.role_file)
    if not role_file_path.is_absolute():
        role_file_path = project_root / role_file_path

    active_role = resolve_active_role(
        project_root,
        explicit_role=payload_role,
        role_file_path=role_file_path,
        default_role=default_role,
        known_roles=known_roles,
    )

    # 5. Đánh giá quyền
    allowed, reason = run_permission_checks(
        tool_name=tool_name,
        tool_input=tool_input,
        role=active_role,
        policy_quyen=policy_quyen,
        policy_vung=policy_vung,
        project_root=project_root,
    )

    # 6. Định dạng phản hồi theo công cụ
    exit_code, out_str, err_str = format_engine_response(engine, allowed, reason, args.warn_only)

    if err_str:
        print(err_str, file=sys.stderr)
    if out_str:
        print(out_str, file=sys.stdout)

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
