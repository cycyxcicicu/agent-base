#!/usr/bin/env python3
"""
kiem-giao-viec.py
Hook PreToolUse (matcher Agent|SendMessage) giám sát việc giao việc / hỏi giữa các vai.

- `Agent`: đích = tool_input.subagent_type, loại "giao" -> kiểm `co_the_giao` của vai gọi.
- `SendMessage`: đích = tool_input.to, loại "hoi" -> kiểm `co_the_hoi` (hoặc `co_the_giao`) của vai gọi,
  và giới hạn số lượt hỏi mỗi cặp (vai gọi, đích, task) trong một phiên (MAX_LUOT).
- Đích không phải vai (general-purpose, mã agent, tên đồng đội) được ghi nhật ký và cho qua.
- Mặc định chỉ cảnh báo (stderr, exit 0). `--enforce` chặn bằng exit 2; cấu hình/stdin lỗi thì chặn (fail-closed).
- `Agent` kèm `tool_input.model`: giá trị thuộc `cam` của agents/model-theo-tang.json (mặc định `fable`) bị chặn ở MỌI
  chế độ (lý do `model-bi-cam`); `opus` chỉ cảnh báo và ghi log `nang-opus`.
- Nhật ký `<thư mục trạng thái>/giao-viec.jsonl` chỉ có siêu dữ liệu, KHÔNG có nội dung tin nhắn/prompt.
Vai gọi xác định như ep-quyen-theo-vai.py: agent_type -> .local/role -> --default-role.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

MAX_LUOT = 2
TEN_TEP = "giao-viec.jsonl"
_TASK_RE = re.compile(r"^[A-Za-z0-9._-]{1,40}$")
_TOOL_LOAI = {"Agent": "giao", "SendMessage": "hoi"}


def _nap_ep_quyen():
    """Dùng lại hàm xác định vai và thư mục trạng thái của ep-quyen-theo-vai.py."""
    spec = importlib.util.spec_from_file_location("ep_quyen", Path(__file__).resolve().parent / "ep-quyen-theo-vai.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _doc_nhat_ky(thu_muc: Path) -> list[dict]:
    tep = thu_muc / TEN_TEP
    if not tep.is_file():
        return []
    ket_qua = []
    for dong in tep.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ket_qua.append(json.loads(dong))
        except json.JSONDecodeError:
            continue
    return ket_qua


def _ghi_nhat_ky(thu_muc: Path, ban_ghi: dict) -> None:
    """Lỗi ghi nhật ký không được làm hỏng hook."""
    try:
        thu_muc.mkdir(parents=True, exist_ok=True)
        with (thu_muc / TEN_TEP).open("a", encoding="utf-8") as f:
            f.write(json.dumps(ban_ghi, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _la_danh_sach(gia_tri) -> list[str]:
    return [x for x in gia_tri if isinstance(x, str)] if isinstance(gia_tri, list) else []


def _chuan_hoa_dich(loai: str, tool_input: dict) -> str:
    raw = tool_input.get("subagent_type") if loai == "giao" else tool_input.get("to")
    dich = str(raw or "").strip().lstrip("@")
    return "lead" if dich == "main" else dich


def _task(tool_input: dict) -> str:
    """Chỉ nhận mã task dạng ngắn (T-10...), bỏ mọi chuỗi khác để không lộ nội dung."""
    for khoa in ("task", "task_id"):
        gia_tri = tool_input.get(khoa)
        if isinstance(gia_tri, str) and _TASK_RE.match(gia_tri):
            return gia_tri
    return ""


def _doc_doi_tuong(raw: str) -> dict:
    """Phân tích JSON thành đối tượng; sai định dạng -> ValueError (JSONDecodeError là con của ValueError)."""
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("payload không phải đối tượng")
    return data


def _doc_chinh_sach(cfg_path: Path) -> dict:
    policy = json.loads(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(policy.get("roles"), dict):
        raise ValueError("thiếu roles")
    return _nap_ep_quyen().gop_executors(policy)  # agy (executor) là đích hợp lệ, kiểm co_the_giao như vai


def _nhac_opus() -> str:
    print("[kiem-giao-viec][CANH-BAO] nâng lên opus: ghi điều kiện nâng (xem agents/model-theo-tang.json) "
          "vào Nhật ký phiên của card.", file=sys.stderr)
    return "nang-opus"


def _model_goi(loai: str, tool_input: dict) -> str:
    """Model do bên gọi truyền vào tool Agent (alias hoặc id), chữ thường; không phải Agent -> rỗng."""
    return str(tool_input.get("model") or "").strip().lower() if loai == "giao" else ""


def _model_cam(root: Path) -> list[str]:
    """Danh sách `cam` trong agents/model-theo-tang.json; luôn gồm 'fable' kể cả khi thiếu file."""
    try:
        cam = json.loads((root / "agents" / "model-theo-tang.json").read_text(encoding="utf-8")).get("cam", [])
    except (OSError, ValueError, AttributeError):
        cam = []
    return sorted({"fable"} | {str(x).strip().lower() for x in _la_danh_sach(cam) if str(x).strip()})


def danh_gia(loai: str, vai_goi: str, dich: str, task: str, session: str, policy: dict,
             lich_su: list[dict]) -> tuple[str, str]:
    """Trả (quyet_dinh_goc, ly_do): 'allow', 'vi-pham' hoặc 'chi-canh-bao' (không bao giờ chặn)."""
    roles = policy.get("roles", {})
    if dich not in roles or dich == vai_goi:
        return "allow", ""
    cfg = roles.get(vai_goi) or {}
    giao = _la_danh_sach(cfg.get("co_the_giao"))
    duoc_giao = "*" in giao or dich in giao
    if loai == "giao":
        if duoc_giao:
            return "allow", ""
        return "vi-pham", f"vai '{vai_goi}' không có '{dich}' trong co_the_giao; hãy nhờ '@lead' giao việc"
    if not duoc_giao and dich not in _la_danh_sach(cfg.get("co_the_hoi")):
        return "vi-pham", f"vai '{vai_goi}' không có '{dich}' trong co_the_hoi; hãy hỏi qua '@lead'"
    if "*" in giao:  # chỉ lead (co_the_giao chứa "*") được miễn giới hạn lượt
        return "allow", ""
    da_hoi = sum(
        1 for r in lich_su
        if r.get("loai") == "hoi" and r.get("session_id") == session and r.get("vai_goi") == vai_goi
        and r.get("dich") == dich and r.get("task", "") == task
    )
    if da_hoi >= MAX_LUOT:
        ly_do = f"vai '{vai_goi}' đã hỏi '{dich}' {da_hoi} lượt trong phiên (tối đa {MAX_LUOT} lượt); hãy báo '@lead'"
        if not session:  # thiếu session_id: bộ đếm dùng chung "" nên không đủ tin cậy để khóa
            return "chi-canh-bao", ly_do + " (thiếu session_id nên chỉ cảnh báo)"
        return "vi-pham", ly_do
    return "allow", ""


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Hook giám sát giao việc/hỏi giữa các vai.")
    ap.add_argument("--config", default="quyen-theo-vai.json")
    ap.add_argument("--role-file", default=".local/role")
    ap.add_argument("--root", default=".")
    ap.add_argument("--default-role", default=None)
    ap.add_argument("--enforce", action="store_true", help="Chặn (exit 2) thay vì chỉ cảnh báo")
    return ap.parse_args()


def _ket_thuc(enforce: bool, thu_muc: Path, ban_ghi: dict, ly_do: str) -> int:
    """Ghi nhật ký rồi in cảnh báo hoặc chặn theo chế độ."""
    ban_ghi["quyet_dinh"] = "deny" if enforce else "warn"
    ban_ghi["ly_do"] = ly_do[:300]
    _ghi_nhat_ky(thu_muc, ban_ghi)
    if enforce:
        print(f"[kiem-giao-viec][CHẶN] {ly_do}", file=sys.stderr)
        return 2
    print(f"[WARN-ONLY][kiem-giao-viec] {ly_do}", file=sys.stderr)
    return 0


def main() -> int:
    args = _parse_args()
    root = Path(args.root).resolve()
    ep = _nap_ep_quyen()
    thu_muc = ep.thu_muc_trang_thai(root)
    nen = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "vai_goi": "?", "dich": "?",
           "loai": "?", "session_id": "", "task": "", "che_do": "enforce" if args.enforce else "canh-bao"}

    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = _doc_doi_tuong(raw)
    except ValueError as exc:
        return _ket_thuc(args.enforce, thu_muc, nen, f"stdin hook không đọc được ({type(exc).__name__})")

    loai = _TOOL_LOAI.get(str(payload.get("tool_name") or ""))
    if loai is None:
        return 0

    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    model = _model_goi(loai, tool_input)
    if any(c in model for c in _model_cam(root)):  # model bị cấm: chặn ở MỌI chế độ, không ghi nội dung prompt
        return _ket_thuc(True, thu_muc, dict(nen, loai=loai, dich=_chuan_hoa_dich(loai, tool_input)),
                         f"model-bi-cam: model '{model[:40]}' bị cấm theo agents/model-theo-tang.json")

    cfg_path = Path(args.config) if Path(args.config).is_absolute() else root / args.config
    try:
        policy = _doc_chinh_sach(cfg_path)
    except (OSError, ValueError) as exc:
        return _ket_thuc(args.enforce, thu_muc, dict(nen, loai=loai),
                         f"không đọc được cấu hình quyền ({type(exc).__name__}): {cfg_path.name}")

    role_file = Path(args.role_file) if Path(args.role_file).is_absolute() else root / args.role_file
    default_role = args.default_role or policy.get("global_defaults", {}).get("unassigned_role", "readonly")
    vai_goi = ep.load_active_role(role_file, default_role=default_role,
                                  agent_type=str(payload.get("agent_type") or "").strip(),
                                  known_roles=policy["roles"])
    dich = _chuan_hoa_dich(loai, tool_input)
    task = _task(tool_input)
    session = str(payload.get("session_id") or "")
    ban_ghi = dict(nen, vai_goi=vai_goi, dich=dich, loai=loai, session_id=session, task=task)
    if model == "opus":  # không chặn: nhắc ghi điều kiện nâng vào card và ghi log
        ban_ghi["ly_do"] = _nhac_opus()

    ket_qua, ly_do = danh_gia(loai, vai_goi, dich, task, session, policy, _doc_nhat_ky(thu_muc))
    if ket_qua == "allow":
        ban_ghi["quyet_dinh"] = "allow"
        _ghi_nhat_ky(thu_muc, ban_ghi)
        return 0
    return _ket_thuc(args.enforce and ket_qua != "chi-canh-bao", thu_muc, ban_ghi, ly_do)


if __name__ == "__main__":
    sys.exit(main())
