#!/usr/bin/env python3
"""nhat-ky-doi.py

Đọc nhật ký hook và công cụ trong thư mục trạng thái (AGENT_BASE_STATE_DIR, mặc định .local)
và in bảng tổng hợp:
1. Ai làm gì (hoạt động theo vai từ knowledge-usage.jsonl & hoi-vai.jsonl)
2. Ai hỏi ai (từ hoi-vai.jsonl)
3. Vai nào bị chặn bao lần (từ hook-blocks.jsonl / quyen-hook.jsonl nếu có)
4. Gói tri thức & skill nào được đẩy và được đọc (từ knowledge-push.jsonl & knowledge-usage.jsonl)

Quy tắc:
- Chỉ đọc trong thư mục trạng thái; không ghi ra ngoài.
- Không dùng đường dẫn tuyệt đối.
- Mã thoát: 0 (thành công), 1 (lỗi đọc dữ liệu), 2 (lỗi tham số).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def _resolve_state_dir(cli_state: Optional[str]) -> Path:
    """Xác định thư mục trạng thái theo --state-dir, AGENT_BASE_STATE_DIR hoặc .local."""
    if cli_state:
        return Path(os.path.expanduser(cli_state))
    env_state = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    if env_state:
        return Path(os.path.expanduser(env_state))
    return Path(".local")


def _doc_jsonl(path: Path) -> List[Dict[str, Any]]:
    """Đọc tệp JSONL an toàn, bỏ qua dòng trống hoặc JSON lỗi."""
    if not path.is_file():
        return []
    records: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            try:
                obj = json.loads(s)
                if isinstance(obj, dict):
                    records.append(obj)
            except json.JSONDecodeError:
                continue
    return records


def tong_hop_nhat_ky(state_dir: Path) -> Dict[str, Any]:
    """Đọc và tổng hợp toàn bộ nhật ký hoạt động của đội agent."""
    hoi_vai_recs = _doc_jsonl(state_dir / "hoi-vai.jsonl")
    push_recs = _doc_jsonl(state_dir / "knowledge-push.jsonl")
    usage_recs = _doc_jsonl(state_dir / "knowledge-usage.jsonl")

    # Đọc log chặn từ hook nếu hệ thống có ghi vào các tệp chuẩn
    block_recs: List[Dict[str, Any]] = []
    block_sources: List[str] = []
    for fname in ("hook-blocks.jsonl", "quyen-hook.jsonl", "hook-events.jsonl"):
        fpath = state_dir / fname
        if fpath.is_file():
            block_sources.append(fname)
            block_recs.extend(_doc_jsonl(fpath))

    # 1. Ai làm gì (tổng hợp theo vai)
    ai_lam_gi: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"tra_cuu_tri_thuc": 0, "gui_cau_hoi": 0, "tra_loi_cau_hoi": 0, "bi_chan": 0}
    )
    for r in usage_recs:
        vai = str(r.get("role") or "chua-khai-vai").strip()
        ai_lam_gi[vai]["tra_cuu_tri_thuc"] += 1

    # 2. Ai hỏi ai
    ai_hoi_ai: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    for r in hoi_vai_recs:
        v_hoi = str(r.get("vai_hoi", "")).strip()
        v_tl = str(r.get("vai_tra_loi", "")).strip()
        vung = str(r.get("vung", "")).strip()
        ts = str(r.get("ts", "")).strip()
        if v_hoi:
            ai_lam_gi[v_hoi]["gui_cau_hoi"] += 1
        if v_tl:
            ai_lam_gi[v_tl]["tra_loi_cau_hoi"] += 1
        key = (v_hoi, v_tl, vung)
        if key not in ai_hoi_ai:
            ai_hoi_ai[key] = {"vai_hoi": v_hoi, "vai_tra_loi": v_tl, "vung": vung, "so_luot": 0, "lan_gan_nhat": ts}
        ai_hoi_ai[key]["so_luot"] += 1
        if ts:
            ai_hoi_ai[key]["lan_gan_nhat"] = ts

    # 3. Vai bị chặn / cảnh báo
    chan_theo_vai: Dict[str, Dict[str, int]] = defaultdict(lambda: {"deny": 0, "warn": 0})
    for r in block_recs:
        vai = str(r.get("role") or r.get("vai") or r.get("agent_type") or "chua-khai-vai").strip()
        dec = str(r.get("decision") or r.get("quyet_dinh") or "deny").lower()
        if "warn" in dec or "canh" in dec:
            chan_theo_vai[vai]["warn"] += 1
        else:
            chan_theo_vai[vai]["deny"] += 1
            ai_lam_gi[vai]["bi_chan"] += 1

    # 4. Gói tri thức & skill được đẩy vs được đọc
    pushed_nodes = Counter()
    pushed_skills = Counter()
    total_push_tokens = 0
    for r in push_recs:
        total_push_tokens += int(r.get("tokens") or 0)
        for nid in r.get("pushed_nodes") or r.get("nodes") or []:
            pushed_nodes[str(nid)] += 1
        for sname in r.get("pushed_skills") or r.get("skills") or []:
            pushed_skills[str(sname)] += 1

    read_nodes = Counter()
    related_nodes = Counter()
    empty_queries = 0
    for r in usage_recs:
        hits = r.get("hits") or []
        if not hits:
            empty_queries += 1
        for nid in hits:
            read_nodes[str(nid)] += 1
        for nid in r.get("related") or []:
            related_nodes[str(nid)] += 1

    return {
        "state_dir": str(state_dir),
        "dem_ban_ghi": {
            "hoi_vai": len(hoi_vai_recs),
            "knowledge_push": len(push_recs),
            "knowledge_usage": len(usage_recs),
            "hook_blocks": len(block_recs),
            "hook_block_sources": block_sources,
        },
        "ai_lam_gi": dict(sorted(ai_lam_gi.items())),
        "ai_hoi_ai": sorted(ai_hoi_ai.values(), key=lambda x: -x["so_luot"]),
        "vai_bi_chan": dict(sorted(chan_theo_vai.items())),
        "goi_tri_thuc": {
            "tong_luot_day": len(push_recs),
            "tong_token_day": total_push_tokens,
            "node_duoc_day": dict(pushed_nodes.most_common()),
            "skill_duoc_day": dict(pushed_skills.most_common()),
            "tong_luot_doc": len(usage_recs),
            "luot_doc_rong": empty_queries,
            "node_duoc_doc": dict(read_nodes.most_common()),
            "node_lien_quan": dict(related_nodes.most_common()),
        },
    }


def in_bao_cao_van_ban(data: Dict[str, Any]) -> None:
    """In bảng tổng hợp rõ ràng ra stdout."""
    dem = data["dem_ban_ghi"]
    print("=" * 88)
    print(f"NHẬT KÝ HOẠT ĐỘNG ĐỘI AGENT (Thư mục trạng thái: {data['state_dir']})")
    print("=" * 88)
    print(
        f"Bản ghi: hoi-vai={dem['hoi_vai']} | knowledge-push={dem['knowledge_push']} "
        f"| knowledge-usage={dem['knowledge_usage']} | hook-blocks={dem['hook_blocks']}"
    )

    print("\n1. AI LÀM GÌ (Tổng hợp theo vai)")
    print("-" * 88)
    if not data["ai_lam_gi"]:
        print("  (Chưa có dữ liệu hoạt động theo vai)")
    else:
        print(f"  {'Vai':<16} | {'Tra tri thức':<13} | {'Gửi hỏi':<9} | {'Trả lời':<9} | {'Bị chặn'}")
        print("  " + "-" * 72)
        for vai, st in data["ai_lam_gi"].items():
            print(
                f"  {vai:<16} | {st['tra_cuu_tri_thuc']:<13} | {st['gui_cau_hoi']:<9} "
                f"| {st['tra_loi_cau_hoi']:<9} | {st['bi_chan']}"
            )

    print("\n2. AI HỎI AI (hoi-vai.jsonl)")
    print("-" * 88)
    if not data["ai_hoi_ai"]:
        print("  (Chưa có lượt hỏi-đáp liên vai nào)")
    else:
        print(f"  {'Vai hỏi':<14} | {'Vai trả lời':<14} | {'Vùng tri thức':<24} | {'Số lượt':<8} | {'Gần nhất'}")
        print("  " + "-" * 84)
        for row in data["ai_hoi_ai"]:
            print(
                f"  {row['vai_hoi']:<14} | {row['vai_tra_loi']:<14} | {row['vung']:<24} "
                f"| {row['so_luot']:<8} | {row['lan_gan_nhat']}"
            )

    print("\n3. VAI NÀO BỊ CHẶN BAO LẦN")
    print("-" * 88)
    if not data["vai_bi_chan"]:
        if not dem["hook_block_sources"]:
            print("  (Chưa có tệp log chặn riêng từ hook; các hook mặc định chạy chế độ cảnh báo stderr)")
        else:
            print("  (Không có vai nào bị chặn trong log hook)")
    else:
        print(f"  {'Vai':<18} | {'Bị chặn (deny)':<16} | {'Cảnh báo (warn)'}")
        print("  " + "-" * 56)
        for vai, st in data["vai_bi_chan"].items():
            print(f"  {vai:<18} | {st['deny']:<16} | {st['warn']}")

    print("\n4. GÓI TRI THỨC & SKILL ĐƯỢC ĐẨY / ĐƯỢC ĐỌC")
    print("-" * 88)
    g = data["goi_tri_thuc"]
    print(f"  - Đẩy con trỏ (knowledge-push): {g['tong_luot_day']} lượt (~{g['tong_token_day']} tokens)")
    if g["node_duoc_day"]:
        print("    * Nút tri thức đã đẩy: " + ", ".join(f"{k} ({v})" for k, v in g["node_duoc_day"].items()))
    if g["skill_duoc_day"]:
        print("    * Skill đã đẩy: " + ", ".join(f"{k} ({v})" for k, v in g["skill_duoc_day"].items()))
    print(f"  - Đọc/tra cứu thật (knowledge-usage): {g['tong_luot_doc']} lượt (trả rỗng: {g['luot_doc_rong']})")
    if g["node_duoc_doc"]:
        print("    * Nút tri thức đã đọc: " + ", ".join(f"{k} ({v})" for k, v in g["node_duoc_doc"].items()))
    if not g["node_duoc_day"] and not g["node_duoc_doc"]:
        print("  (Chưa có dữ liệu đẩy hoặc đọc gói tri thức)")
    print("=" * 88)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Đọc nhật ký hook (hoi-vai.jsonl, knowledge-push.jsonl, knowledge-usage.jsonl) và in bảng tổng hợp đội agent."
    )
    parser.add_argument(
        "--state-dir",
        default=None,
        help="Thư mục chứa nhật ký trạng thái (mặc định: AGENT_BASE_STATE_DIR hoặc .local).",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Định dạng đầu ra (text hoặc json).",
    )
    args = parser.parse_args()

    state_dir = _resolve_state_dir(args.state_dir)
    try:
        data = tong_hop_nhat_ky(state_dir)
    except Exception as exc:
        sys.stderr.write(f"Lỗi đọc nhật ký trạng thái: {exc}\n")
        return 1

    if args.format == "json":
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        in_bao_cao_van_ban(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
