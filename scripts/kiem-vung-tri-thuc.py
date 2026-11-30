#!/usr/bin/env python3
"""
kiem-vung-tri-thuc.py
Hook PreToolUse kiểm tra quyền truy cập vùng tri thức theo vai trên Claude Code.

Chức năng:
1. Đọc JSON hook từ stdin (theo đặc tả PreToolUse):
   - tool_name: "Read" | "Grep" | "Glob" | "Bash" | "PowerShell"
   - tool_input: file_path / path / pattern / command
2. Xác định vai hiện hành theo thứ tự ưu tiên:
   - `agent_type` do Claude Code gửi qua payload
   - `.local/role`
   - Thiếu vai (phiên chính không khai): không chặn, chỉ ghi chú cảnh báo.
3. Đối chiếu tệp tri thức trong `agents/knowledge/` với bản đồ `vung-tri-thuc.json`:
   - Nếu tệp thuộc vùng chung (`vung_chung: true`): CHO PHÉP.
   - Nếu tệp thuộc vùng nằm trong `vung_doc` của vai: CHO PHÉP.
   - Nếu tệp thuộc vùng ngoài `vung_doc`: TỪ CHỐI (hoặc CẢNH BÁO).
     Lý do nêu rõ: mã vùng, tên vùng, vai chủ vùng sở hữu, và câu lệnh mẫu:
     `python3 scripts/hoi-vai.py --toi <vai> --hoi <vai chủ vùng> --vung <id> --cau-hoi "..."`
4. Chế độ thực thi:
   - Mặc định: `--warn-only` (cảnh báo ra stderr, trả exit 0, không chặn).
   - Chặn cứng: `--enforce` (hoặc `--no-warn-only`), trả JSON deny với permissionDecision.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

try:  # nhật ký vi phạm dùng chung; thiếu module thì hook vẫn chạy bình thường
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from nhat_ky_vai import ghi_vi_pham
except ImportError:
    def ghi_vi_pham(*_args, **_kwargs) -> None:
        return None


_INDEX_TO_ZONE_HINTS = {
    "srs": "nghiep-vu-va-srs",
    "nghiep-vu": "nghiep-vu-va-srs",
    "diagrams": "so-do-thiet-ke",
    "so-do": "so-do-thiet-ke",
    "architecture": "kien-truc-phan-mem",
    "kien-truc": "kien-truc-phan-mem",
    "review-rules": "phat-trien-phan-mem",
    "phat-trien": "phat-trien-phan-mem",
    "testing": "kiem-thu-chat-luong",
    "kiem-thu": "kiem-thu-chat-luong",
    "cso": "an-ninh-bao-mat",
    "an-ninh": "an-ninh-bao-mat",
    "security": "an-ninh-bao-mat",
    "csdl": "csdl-va-du-lieu",
    "ai-va-prompt": "ai-va-prompt",
    "ha-tang": "ha-tang-va-van-hanh",
    "mobile": "giao-dien-va-di-dong",
    "research": "nghien-cuu-cong-nghe",
}


def _load_role_fn_from_file(p: Path, ten_ham: str = "load_active_role") -> Optional[Callable]:
    """Nạp một hàm (mặc định load_active_role) từ một tệp Python cụ thể."""
    try:
        spec = importlib.util.spec_from_file_location("ep_quyen_theo_vai", p)
        mod = importlib.util.module_from_spec(spec) if spec and spec.loader else None
        if mod is None:
            return None
        spec.loader.exec_module(mod)
        return getattr(mod, ten_ham, None)
    except Exception:
        return None


def _gop_executors(policy: dict) -> dict:
    """Gộp `executors` (agent bọc như agy) vào `roles` bằng gop_executors của ep-quyen-theo-vai.py để hook nhận ra chúng.
    Executor có vung_doc rỗng nghĩa là không đọc vùng tri thức nào (agent bọc không cần vùng này)."""
    current_dir = Path(__file__).resolve().parent
    for p in (current_dir / "ep-quyen-theo-vai.py", Path.cwd() / "scripts" / "ep-quyen-theo-vai.py"):
        if p.is_file():
            fn = _load_role_fn_from_file(p, "gop_executors")
            if fn is not None:
                return fn(policy)
    return policy


def _tim_ham_load_active_role() -> Callable:
    """Tái sử dụng hàm load_active_role từ ep-quyen-theo-vai.py (không chép lại code)."""
    current_dir = Path(__file__).resolve().parent
    candidates = [
        current_dir / "ep-quyen-theo-vai.py",
        current_dir.parent / "ep-quyen-theo-vai.py",
        Path.cwd() / "scripts" / "ep-quyen-theo-vai.py",
        Path.home() / "Documents" / "agent-base" / "scripts" / "ep-quyen-theo-vai.py",
    ]
    for p in candidates:
        if p.is_file():
            fn = _load_role_fn_from_file(p)
            if fn is not None:
                return fn

    if "ep-quyen-theo-vai" in sys.modules:
        return sys.modules["ep-quyen-theo-vai"].load_active_role

    def _fallback(role_file: Path, default_role: str = "readonly", agent_type: str = "", known_roles: dict | None = None) -> str:
        if agent_type and known_roles and agent_type in known_roles:
            return agent_type
        return role_file.read_text(encoding="utf-8").strip() if role_file.is_file() else default_role

    return _fallback


def _strip_dot_slash(s: str) -> str:
    """Loại bỏ tiền tố './' hoặc '/' ở đầu đường dẫn mà không làm mất dấu '.' của dotfile (.env, .claude)."""
    return re.sub(r"^(?:\./)+", "", s.lstrip("/"))


def _match_path_glob(rel_path: str, pattern: str) -> bool:
    """Khớp đường dẫn tương đối với mẫu glob hỗ trợ `**`."""
    pat = _strip_dot_slash(pattern.replace("\\", "/").strip())
    if pat == "*":
        return True
    parts = [re.escape(p).replace(r"\*", "[^/]*").replace(r"\?", "[^/]") for p in pat.split("**")]
    regex_str = ("^" + ".*".join(parts) + "$").replace("/.*/", "/(?:.*/)?")
    return bool(re.match(regex_str, rel_path))


def _norm_path(raw_path: str, project_root: Path) -> str:
    """Chuẩn hóa đường dẫn về POSIX tương đối với thư mục dự án."""
    p_str = raw_path.replace("\\", "/").strip().strip("\"'")
    if not p_str:
        return ""
    p = Path(p_str)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(project_root.resolve()).as_posix()
        except ValueError:
            return p_str
    return _strip_dot_slash(p_str)


def xac_dinh_vung(rel_path: str, vung_policy: dict) -> Optional[dict]:
    """Tìm vùng tri thức tương ứng với đường dẫn tệp trong agents/knowledge/."""
    norm = _strip_dot_slash(rel_path.replace("\\", "/"))
    for vung in vung_policy.get("vung_tri_thuc", []):
        if any(_match_path_glob(norm, pat) for pat in vung.get("globs", [])):
            return vung
    return None


def _extract_knowledge_paths_from_text(text: str) -> List[str]:
    """Trích xuất mọi đường dẫn agents/knowledge/... từ chuỗi văn bản bất kỳ."""
    found: List[str] = []
    for m in re.findall(r"(?:[^\s\"']*/)?agents/knowledge/[a-zA-Z0-9_\-\./]+", text or ""):
        clean = _strip_dot_slash(m.strip().strip("\"'"))
        idx = clean.find("agents/knowledge/")
        if idx != -1:
            found.append(clean[idx:])
    return found


def trich_xuat_duong_dan_tu_bash(command: str) -> List[str]:
    """Phát hiện các tệp tri thức agents/knowledge/ bị đọc qua câu lệnh Bash."""
    verbs = (r"\bcat\b", r"\bhead\b", r"\btail\b", r"\bsed\b", r"\bless\b", r"\bmore\b", r"\bbat\b", r"\bnl\b", r"\bpython3?\b")
    if not re.search("|".join(verbs), command, re.IGNORECASE):
        return []
    return _extract_knowledge_paths_from_text(command)


def _extract_mcp_targets(tool_input: dict, policy_vung: dict, project_root: Path) -> Tuple[List[str], List[str]]:
    """Trích xuất đường dẫn tri thức và mã vùng đích từ tham số lời gọi MCP XERJ/Graphify."""
    paths: List[str] = []
    zone_ids: List[str] = []
    for key in ("file_path", "path", "ax_path", "path_prefix", "file", "source_file", "target", "graph_path"):
        val = str(tool_input.get(key) or "").strip()
        if val and "agents/knowledge" in val.replace("\\", "/"):
            paths.append(_norm_path(val, project_root))
    for key in ("query", "q", "symbol", "node", "node_id", "label", "pattern"):
        paths.extend(_extract_knowledge_paths_from_text(str(tool_input.get(key) or "")))

    known_zones = {v["id"]: v for v in policy_vung.get("vung_tri_thuc", [])}
    for key in ("index", "zone", "vung"):
        raw = str(tool_input.get(key) or "").strip().lower()
        if not raw:
            continue
        for zid in known_zones:
            if zid in raw and zid not in zone_ids:
                zone_ids.append(zid)
        for hint, zid in _INDEX_TO_ZONE_HINTS.items():
            if re.search(rf"(?<![a-z0-9]){re.escape(hint)}(?![a-z0-9])", raw) and zid not in zone_ids:
                zone_ids.append(zid)
    return list(dict.fromkeys(paths)), zone_ids


def _format_zone_deny_reason(role: str, tool_name: str, target_desc: str, vung: dict) -> str:
    """Định dạng thông báo từ chối vùng tri thức kèm lệnh hoi-vai.py và SendMessage."""
    vung_id = vung["id"]
    chu_vung = vung.get("chu_vung", "lead")
    vung_ten = vung.get("ten", vung_id)
    return (
        f"Vai '{role}' không có quyền tiếp cận vùng tri thức '{vung_id}' ({vung_ten}) "
        f"khi thực hiện thao tác {tool_name} lên '{target_desc}'.\n"
        f"Vai chủ vùng phụ trách: '{chu_vung}'.\n"
        f"Quy tắc vùng tri thức: Vai '{role}' KHÔNG tự ý đọc mà phải gửi câu hỏi tới vai chủ vùng bằng:\n"
        f"  python3 scripts/hoi-vai.py --toi {role} --hoi {chu_vung} --vung {vung_id} --cau-hoi \"<câu hỏi nghiệp vụ>\"\n"
        f"  Hoặc dùng SendMessage / invoke_subagent tới vai '{chu_vung}' để hỏi tóm tắt có dẫn nguồn rồi làm tiếp."
    )


def _check_zone_permission(vung: Optional[dict], role: str, vung_doc: List[str], tool_name: str, target_desc: str) -> Tuple[bool, str]:
    """Kiểm tra quyền đọc một vùng tri thức cụ thể."""
    if not vung or vung.get("vung_chung", False):
        return True, ""
    if vung["id"] in vung_doc:
        return True, ""
    return False, _format_zone_deny_reason(role, tool_name, target_desc, vung)


def danh_gia_vung_tri_thuc(
    tool_name: str,
    tool_input: dict,
    role: str,
    policy_quyen: dict,
    policy_vung: dict,
    project_root: Path,
) -> Tuple[bool, str]:
    """Đánh giá lời gọi công cụ (Read/Bash/MCP XERJ/Graphify) có vi phạm ranh giới vùng tri thức hay không."""
    vung_doc = policy_quyen.get("roles", {}).get(role, {}).get("vung_doc", [])
    if role == "lead" or "*" in vung_doc:
        return True, ""

    target_paths: List[str] = []
    target_zones: List[str] = []
    if tool_name in ("Read", "Grep", "Glob", "view_file"):
        raw = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("pattern") or tool_input.get("directory") or ""
        norm = _norm_path(str(raw), project_root) if raw else ""
        if "agents/knowledge" in norm:
            target_paths.append(norm)
    elif tool_name in ("Bash", "PowerShell"):
        target_paths = trich_xuat_duong_dan_tu_bash(str(tool_input.get("command", "") or ""))
    elif tool_name.startswith(("mcp__xerj__", "mcp__graphify__")):
        target_paths, target_zones = _extract_mcp_targets(tool_input, policy_vung, project_root)

    for t_path in target_paths:
        if not (t_path.startswith("agents/knowledge/") or "/agents/knowledge/" in t_path):
            continue
        clean = t_path[t_path.find("agents/knowledge/"):] if "/agents/knowledge/" in t_path else t_path
        ok, reason = _check_zone_permission(xac_dinh_vung(clean, policy_vung), role, vung_doc, tool_name, clean)
        if not ok:
            return False, reason

    zone_map = {v["id"]: v for v in policy_vung.get("vung_tri_thuc", [])}
    for zid in target_zones:
        ok, reason = _check_zone_permission(zone_map.get(zid), role, vung_doc, tool_name, f"index/zone:{zid}")
        if not ok:
            return False, reason
    return True, ""


def make_deny_output(reason: str) -> dict:
    """Tạo cấu trúc JSON deny chuẩn PreToolUse của Claude Code."""
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def _resolve_policy_file(raw_path: str, default_name: str, project_root: Path) -> Path:
    """Phân giải đường dẫn tệp chính sách trong project_root hoặc agent-base."""
    p = Path(raw_path)
    if not p.is_absolute():
        p = project_root / p
    if p.is_file():
        return p
    return Path(__file__).resolve().parent.parent / "agents" / default_name


def _resolve_active_role(payload: dict, role_file: Path, known_roles: dict) -> str:
    """Xác định vai hiện hành: agent_type -> .local/role -> chuỗi rỗng."""
    _tim_ham_load_active_role()
    agent_type = str(payload.get("agent_type", "") or "").strip()
    if agent_type and agent_type in known_roles:
        return agent_type
    if role_file.is_file():
        return role_file.read_text(encoding="utf-8").strip()
    return ""


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Hook PreToolUse kiểm tra vùng tri thức theo vai.")
    ap.add_argument("--config", default="quyen-theo-vai.json", help="Đường dẫn file quyen-theo-vai.json")
    ap.add_argument("--vung", default="vung-tri-thuc.json", help="Đường dẫn file vung-tri-thuc.json")
    ap.add_argument("--role-file", default=".local/role", help="Đường dẫn file lưu vai hiện hành")
    ap.add_argument("--root", default=".", help="Thư mục gốc dự án")
    mode_group = ap.add_mutually_exclusive_group()
    mode_group.add_argument("--warn-only", dest="warn_only", action="store_true", default=True, help="Chỉ cảnh báo ra stderr, không chặn")
    mode_group.add_argument("--enforce", "--no-warn-only", dest="warn_only", action="store_false", help="Chặn cứng bằng permissionDecision=deny")
    return ap.parse_args()


def main() -> int:
    args = _parse_args()
    raw_stdin = sys.stdin.read().strip()
    if not raw_stdin:
        return 0
    try:
        payload = json.loads(raw_stdin)
    except json.JSONDecodeError:
        return 0

    project_root = Path(args.root).resolve()
    cfg_path = _resolve_policy_file(args.config, "quyen-theo-vai.json", project_root)
    vung_path = _resolve_policy_file(args.vung, "vung-tri-thuc.json", project_root)
    if not cfg_path.is_file() or not vung_path.is_file():
        print("[kiem-vung-tri-thuc] CẢNH BÁO: thiếu quyen-theo-vai.json hoặc vung-tri-thuc.json.", file=sys.stderr)
        return 0

    try:
        policy_quyen = _gop_executors(json.loads(cfg_path.read_text(encoding="utf-8")))
        policy_vung = json.loads(vung_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[kiem-vung-tri-thuc] CẢNH BÁO: lỗi đọc chính sách ({exc}).", file=sys.stderr)
        return 0

    role_file = Path(args.role_file) if Path(args.role_file).is_absolute() else (project_root / args.role_file)
    active_role = _resolve_active_role(payload, role_file, policy_quyen.get("roles", {}))
    if not active_role or active_role not in policy_quyen.get("roles", {}):
        if args.warn_only:
            print(f"[kiem-vung-tri-thuc] Thiếu vai cụ thể (agent_type='{payload.get('agent_type', '')}'), cho qua.", file=sys.stderr)
        return 0

    tool_name = str(payload.get("tool_name", "") or "")
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    allowed, reason = danh_gia_vung_tri_thuc(tool_name, tool_input, active_role, policy_quyen, policy_vung, project_root)
    if allowed:
        return 0

    muc_tieu = str(tool_input.get("file_path") or tool_input.get("path") or tool_input.get("ax_path")
                   or tool_input.get("index") or tool_input.get("query") or tool_input.get("command") or "")
    if args.warn_only:
        ghi_vi_pham("vung", active_role, tool_name, reason, "canh-bao", project_root, muc_tieu)
        print(f"[WARN-ONLY][role={active_role}][vung-tri-thuc]\n{reason}", file=sys.stderr)
        return 0
    ghi_vi_pham("vung", active_role, tool_name, reason, "chan", project_root, muc_tieu)
    print(json.dumps(make_deny_output(reason), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
