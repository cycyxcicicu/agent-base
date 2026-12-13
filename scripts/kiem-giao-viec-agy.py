#!/usr/bin/env python3
"""scripts/kiem-giao-viec-agy.py

Hook PreToolUse (matcher `invoke_subagent|send_message`) giám sát giao việc/hỏi giữa các vai cho Antigravity.
Tái sử dụng luật đánh giá và danh sách model cấm từ `scripts/kiem-giao-viec.py` và `scripts/ep-quyen-theo-vai.py`.
Luôn xuất JSON chuẩn Antigravity (`{"decision": "allow"}` hoặc `{"decision": "deny", "reason": "..."}`) và thoát mã 0.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

_AGY_TOOL_LOAI = {"invoke_subagent": "giao", "send_message": "hoi"}
_SCRIPTS_DIR = Path(__file__).resolve().parent


def _load_mod(name: str, filename: str):
    """Nạp module dùng chung trong scripts/ theo đường dẫn tương đối."""
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _resolve_uuid_role(thu_muc: Path, conv_id: str) -> str:
    """Tra vai theo conversationId trong subagent-sessions.jsonl nếu có."""
    log_path = thu_muc / "subagent-sessions.jsonl"
    if not log_path.is_file():
        return conv_id
    for line in reversed(log_path.read_text(encoding="utf-8", errors="replace").splitlines()):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("conversationId") == conv_id or rec.get("conversation_id") == conv_id:
            role = str(rec.get("role") or rec.get("agent_type") or "").strip()
            if role:
                return role
    return conv_id


def _extract_target(loai: str, args: dict, thu_muc: Path, known_roles: dict) -> str:
    """Trích tên vai đích từ tham số invoke_subagent hoặc send_message."""
    if loai == "giao":
        raw = str(args.get("TypeName") or "").strip()
        if not raw or raw.lower() in ("self", "research", "image-generator"):
            raw = str(args.get("AgentName") or args.get("Role") or raw).strip()
        cand = raw.lstrip("@").lower()
        cand = re.sub(r"-t-\d+(?:\.\d+)?$", "", cand)
    else:
        raw = str(args.get("Recipient") or "").strip().lstrip("@")
        cand = _resolve_uuid_role(thu_muc, raw).lower()
    if cand == "main":
        return "lead"
    return cand if cand in known_roles else cand


def _agy_response(decision: str, reason: str = "") -> int:
    """In JSON quyết định chuẩn Antigravity và thoát 0."""
    out = {"decision": decision}
    if reason:
        out["reason"] = reason
    print(json.dumps(out, ensure_ascii=False))
    return 0


def _finish_violation(enforce: bool, kgv, thu_muc: Path, ban_ghi: dict, ly_do: str) -> int:
    """Ghi nhật ký vi phạm (không chứa prompt) rồi cho qua kèm cảnh báo hoặc deny."""
    ban_ghi["quyet_dinh"] = "deny" if enforce else "warn"
    ban_ghi["ly_do"] = ly_do[:300]
    kgv._ghi_nhat_ky(thu_muc, ban_ghi)
    if enforce:
        print(f"[kiem-giao-viec-agy][CHẶN] {ly_do}", file=sys.stderr)
        return _agy_response("deny", ly_do)
    print(f"[WARN-ONLY][kiem-giao-viec-agy] {ly_do}", file=sys.stderr)
    return _agy_response("allow")


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Hook PreToolUse giám sát giao việc Antigravity.")
    ap.add_argument("--config", default="agents/quyen-theo-vai.json")
    ap.add_argument("--role", default="")
    ap.add_argument("--role-file", default=".local/role")
    ap.add_argument("--root", default=".")
    ap.add_argument("--default-role", default=None)
    ap.add_argument("--enforce", action="store_true", help="Trả decision=deny thay vì cảnh báo")
    return ap.parse_args()


def _resolve_root(cli_root: str, payload: dict) -> Path:
    if cli_root and cli_root != ".":
        return Path(cli_root).expanduser().resolve()
    ws = payload.get("workspacePaths") if isinstance(payload.get("workspacePaths"), list) else []
    for cand in (payload.get("cwd"), ws[0] if ws else None):
        if isinstance(cand, str) and cand.strip() and Path(cand).is_dir():
            return Path(cand).expanduser().resolve()
    return Path(cli_root or ".").resolve()


def _check_delegation(args: argparse.Namespace, payload: dict, kgv, ep, root: Path, thu_muc: Path, nen: dict) -> int:
    """Đánh giá lời gọi invoke_subagent hoặc send_message theo quyen-theo-vai.json."""
    tc = payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    loai = _AGY_TOOL_LOAI.get(str(tc.get("name") or ""))
    if loai is None:
        return _agy_response("allow")

    tc_args = tc.get("args") if isinstance(tc.get("args"), dict) else {}
    model = str(tc_args.get("Model") or tc_args.get("model") or "").strip().lower() if loai == "giao" else ""
    if model and any(c in model for c in kgv._model_cam(root)):
        dich_raw = _extract_target(loai, tc_args, thu_muc, {})
        msg = f"model-bi-cam: model '{model[:40]}' bị cấm theo agents/model-theo-tang.json"
        return _finish_violation(True, kgv, thu_muc, dict(nen, loai=loai, dich=dich_raw), msg)

    cfg_path = Path(args.config) if Path(args.config).is_absolute() else root / args.config
    try:
        policy = kgv._doc_chinh_sach(cfg_path)
    except (OSError, ValueError) as exc:
        return _finish_violation(args.enforce, kgv, thu_muc, dict(nen, loai=loai), f"lỗi cấu hình ({type(exc).__name__})")

    role_file = Path(args.role_file) if Path(args.role_file).is_absolute() else root / args.role_file
    default_role = args.default_role or policy.get("global_defaults", {}).get("unassigned_role", "readonly")
    agent_type = str(args.role or payload.get("agent_type") or "").strip()
    vai_goi = ep.load_active_role(role_file, default_role=default_role, agent_type=agent_type, known_roles=policy["roles"])
    dich = _extract_target(loai, tc_args, thu_muc, policy["roles"])
    session = str(payload.get("conversationId") or payload.get("session_id") or "")
    ban_ghi = dict(nen, vai_goi=vai_goi, dich=dich, loai=loai, session_id=session, task="")
    ket_qua, ly_do = kgv.danh_gia(loai, vai_goi, dich, "", session, policy, kgv._doc_nhat_ky(thu_muc))
    if ket_qua == "allow":
        ban_ghi["quyet_dinh"] = "allow"
        kgv._ghi_nhat_ky(thu_muc, ban_ghi)
        return _agy_response("allow")
    return _finish_violation(args.enforce and ket_qua != "chi-canh-bao", kgv, thu_muc, ban_ghi, ly_do)


def main() -> int:
    args = _parse_args()
    kgv = _load_mod("kiem_giao_viec", "kiem-giao-viec.py")
    ep = _load_mod("ep_quyen", "ep-quyen-theo-vai.py")
    raw = sys.stdin.read().strip()
    if not raw:
        return _agy_response("allow")
    root = Path(args.root).resolve()
    thu_muc = ep.thu_muc_trang_thai(root)
    nen = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "vai_goi": args.role or "?",
           "dich": "?", "loai": "?", "session_id": "", "task": "", "che_do": "enforce" if args.enforce else "canh-bao"}
    try:
        payload = kgv._doc_doi_tuong(raw)
    except ValueError as exc:
        return _finish_violation(args.enforce, kgv, thu_muc, nen, f"stdin hook không đọc được ({type(exc).__name__})")
    root = _resolve_root(args.root, payload)
    thu_muc = ep.thu_muc_trang_thai(root)
    return _check_delegation(args, payload, kgv, ep, root, thu_muc, nen)


if __name__ == "__main__":
    sys.exit(main())
