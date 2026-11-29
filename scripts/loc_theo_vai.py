#!/usr/bin/env python3
"""
loc_theo_vai.py
Module lọc tri thức theo vai trước khi xếp hạng (Authorization-First Retrieval) cho knowledge.py.

Nguyên lý:
Tuân thủ khuyến nghị ACL 2026 TrustNLP ("Authorization-First Retrieval"):
Kiểm quyền TRƯỚC khi truy xuất, ở lớp truy xuất, không lọc sau khi đã xếp hạng.
Nếu vai không có quyền đọc vùng X, toàn bộ các node thuộc vùng X sẽ bị loại bỏ
ngay từ đầu danh mục (Catalog), không bao giờ được đưa vào thuật toán chấm điểm
hay cắt top-k, kể cả khi node đó có điểm khớp từ khóa cao nhất.

Xác định vai:
Lấy từ tham số truyền vào, hoặc cờ `--role`, hoặc biến môi trường `AGENT_BASE_ROLE`.
"""

from __future__ import annotations

import copy
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Union


def _match_path_glob(rel_path: str, pattern: str) -> bool:
    """Khớp đường dẫn tương đối với mẫu glob hỗ trợ `**`."""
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


def lay_vai_hien_hanh(arg_role: Optional[str] = None) -> str:
    """Xác định vai trò: cờ --role > biến môi trường AGENT_BASE_ROLE > .local/role > readonly."""
    if arg_role and arg_role.strip():
        return arg_role.strip()

    env_role = os.environ.get("AGENT_BASE_ROLE", "").strip()
    if env_role:
        return env_role

    # Thử đọc .local/role nếu có
    state_dir = os.environ.get("AGENT_BASE_STATE_DIR", ".local")
    role_file = Path(state_dir) / "role"
    if role_file.is_file():
        try:
            val = role_file.read_text(encoding="utf-8").strip()
            if val:
                return val
        except Exception:
            pass

    return "readonly"


def nap_cau_hinh(
    quyen_path: Optional[Union[Path, str]] = None,
    vung_path: Optional[Union[Path, str]] = None
) -> Tuple[dict, dict]:
    """Nạp cấu hình quyen-theo-vai.json và vung-tri-thuc.json với fallback tự động."""
    current_dir = Path(__file__).resolve().parent

    def _resolve_file(given: Optional[Union[Path, str]], name: str) -> Path:
        if given:
            p = Path(given)
            if p.is_file():
                return p
        candidates = [
            current_dir / name,
            Path.cwd() / "agents" / name,
            Path.cwd() / "ra-soat" / "de-xuat" / "G31" / name,
            Path.home() / "Documents" / "agent-base" / "agents" / name,
        ]
        for c in candidates:
            if c.is_file():
                return c
        return Path(name)

    qp = _resolve_file(quyen_path, "quyen-theo-vai.json")
    vp = _resolve_file(vung_path, "vung-tri-thuc.json")

    policy_quyen = json.loads(qp.read_text(encoding="utf-8")) if qp.is_file() else {"roles": {}}
    policy_vung = json.loads(vp.read_text(encoding="utf-8")) if vp.is_file() else {"vung_tri_thuc": []}
    return policy_quyen, policy_vung


def lay_cac_vung_duoc_doc(
    role: str,
    policy_quyen: Optional[dict] = None,
    policy_vung: Optional[dict] = None
) -> Set[str]:
    """Trả về tập hợp các mã vùng (zone_id) mà vai này được phép tiếp cận.

    Luôn bao gồm các vùng có vung_chung = True.
    """
    if policy_quyen is None or policy_vung is None:
        p_q, p_v = nap_cau_hinh()
        policy_quyen = policy_quyen or p_q
        policy_vung = policy_vung or p_v

    vung_list = policy_vung.get("vung_tri_thuc", [])
    all_zones = {v["id"] for v in vung_list}

    # Lead hoặc vai có quyền '*' được đọc tất cả các vùng
    if role == "lead":
        return all_zones

    roles_cfg = policy_quyen.get("roles", {})
    role_info = roles_cfg.get(role, {})
    vung_doc = set(role_info.get("vung_doc", []))

    if "*" in vung_doc:
        return all_zones

    # Luôn cộng thêm các vùng chung
    for v in vung_list:
        if v.get("vung_chung", False):
            vung_doc.add(v["id"])

    return vung_doc


def xac_dinh_vung_cua_duong_dan(rel_path: str, policy_vung: dict) -> Optional[dict]:
    """Tìm vùng tri thức tương ứng của một tệp dựa trên danh sách globs."""
    norm = rel_path.replace("\\", "/").strip().lstrip("./")
    for v in policy_vung.get("vung_tri_thuc", []):
        for pat in v.get("globs", []):
            if _match_path_glob(norm, pat):
                return v
    return None


def xac_dinh_vung_cua_node(node: Any, policy_vung: dict) -> Optional[str]:
    """Xác định mã vùng của một Node (từ content_ref)."""
    content_ref = getattr(node, "content_ref", None)
    if content_ref is None and isinstance(node, dict):
        content_ref = node.get("content_ref") or node.get("file") or ""
    if not content_ref:
        return None

    vung = xac_dinh_vung_cua_duong_dan(content_ref, policy_vung)
    return vung["id"] if vung else None


def loc_catalog_theo_vai(
    catalog: Any,
    role: str,
    quyen_path: Optional[Union[Path, str]] = None,
    vung_path: Optional[Union[Path, str]] = None
) -> Any:
    """Lọc danh mục tri thức (Catalog) trước khi thực hiện tìm kiếm / xếp hạng.

    Trả về một bản Catalog nông mới, trong đó catalog.nodes chỉ chứa các node
    thuộc các vùng được phép đọc của vai `role`.
    """
    policy_quyen, policy_vung = nap_cau_hinh(quyen_path, vung_path)
    allowed_zones = lay_cac_vung_duoc_doc(role, policy_quyen, policy_vung)

    # Nếu vai có quyền đọc tất cả các vùng, không cần lọc
    vung_list = policy_vung.get("vung_tri_thuc", [])
    if len(allowed_zones) >= len(vung_list):
        return catalog

    # Tạo bản sao Catalog để không ảnh hưởng dữ liệu gốc
    filtered_catalog = copy.copy(catalog)
    filtered_nodes = {}

    for node_id, node in catalog.nodes.items():
        zone_id = xac_dinh_vung_cua_node(node, policy_vung)
        # Nếu node thuộc một vùng cụ thể: kiểm tra vùng đó có trong allowed_zones không
        if zone_id is not None:
            if zone_id in allowed_zones:
                filtered_nodes[node_id] = node
        else:
            # Node ngoài thư mục agents/knowledge (ví dụ role/protocol/skill):
            # Giữ lại nếu là vùng chung hoặc node không bị hạn chế vùng
            filtered_nodes[node_id] = node

    filtered_catalog.nodes = filtered_nodes
    return filtered_catalog


def loc_danh_sach_nodes(
    nodes: List[Any],
    role: str,
    quyen_path: Optional[Union[Path, str]] = None,
    vung_path: Optional[Union[Path, str]] = None
) -> List[Any]:
    """Lọc danh sách các Node hoặc Dict theo quyền vùng của vai."""
    policy_quyen, policy_vung = nap_cau_hinh(quyen_path, vung_path)
    allowed_zones = lay_cac_vung_duoc_doc(role, policy_quyen, policy_vung)

    out = []
    for node in nodes:
        zone_id = xac_dinh_vung_cua_node(node, policy_vung)
        if zone_id is not None:
            if zone_id in allowed_zones:
                out.append(node)
        else:
            out.append(node)
    return out
