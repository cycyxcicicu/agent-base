#!/usr/bin/env python3
"""ra-soat/de-xuat/G14/do-chon-dung.py

Bộ đo tự động: "Agent có chọn đúng Tri thức và Skill không".
Đánh giá khách quan độ chính xác của SkillRouter và Knowledge Query trên kho tri thức thực tế.

Tuân thủ:
- Không dùng đường dẫn tuyệt đối (sử dụng Path(__file__), ~, AGENT_BASE_DIR).
- Đọc mã thật của scripts/skill-router.py và scripts/knowledge.py.
- Đo lường Hit@1, Hit@3, Silent Accuracy (im lặng đúng), Knowledge Hit@3, Coverage.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def resolve_agent_base(agent_base_arg: Optional[str] = None) -> Path:
    """Xác định đường dẫn thư mục agent-base mà không dùng đường dẫn tuyệt đối cố định."""
    if agent_base_arg:
        p = Path(os.path.expanduser(agent_base_arg)).resolve()
        if p.exists():
            return p

    env_dir = os.environ.get("AGENT_BASE_DIR")
    if env_dir:
        p = Path(os.path.expanduser(env_dir)).resolve()
        if p.exists():
            return p

    # Thử tìm theo cấu trúc thư mục lân cận hoặc home
    here = Path(__file__).resolve().parent.parent.parent
    candidates = [
        here,
        Path.home() / "Documents" / "agent-base",
        Path.home() / "agent-base",
    ]
    for c in candidates:
        if c.exists() and (c / "scripts" / "skill-router.py").exists():
            return c.resolve()

    return (Path.home() / "Documents" / "agent-base").resolve()


def run_skill_router(
    agent_base: Path,
    task_desc: str,
    top_k: int = 3,
    min_score: float = 0.5,
) -> List[Dict[str, Any]]:
    """Gọi skill-router.py qua subprocess để lấy danh sách kỹ năng gợi ý."""
    router_script = agent_base / "scripts" / "skill-router.py"
    if not router_script.exists():
        return []

    cmd = [
        sys.executable,
        str(router_script),
        "-t",
        task_desc,
        "-k",
        str(top_k),
        "--json",
    ]
    if min_score > 0:
        cmd.extend(["--min-score", str(min_score)])

    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        if res.returncode == 0 and res.stdout.strip():
            return json.loads(res.stdout)
    except Exception:
        pass
    return []


def run_knowledge_query(
    agent_base: Path,
    query_text: str,
    limit: int = 5,
) -> List[Dict[str, Any]]:
    """Gọi knowledge.py query qua subprocess để lấy danh sách nút tri thức."""
    knowledge_script = agent_base / "scripts" / "knowledge.py"
    if not knowledge_script.exists():
        return []

    cmd = [
        sys.executable,
        str(knowledge_script),
        "query",
        "--root",
        str(agent_base),
        "-q",
        query_text,
        "--format",
        "json",
        "--limit",
        str(limit),
    ]

    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        if res.returncode == 0 and res.stdout.strip():
            return json.loads(res.stdout)
    except Exception:
        pass
    return []


def evaluate_scenario(
    scenario: Dict[str, Any],
    skills_got: List[Dict[str, Any]],
    nodes_got: List[Dict[str, Any]],
    top_k_skill: int = 3,
    top_k_knowledge: int = 3,
) -> Dict[str, Any]:
    """Chấm điểm kết quả của một kịch bản đơn lẻ."""
    exp_skill = (scenario.get("skill_ky_vong") or "").strip()
    exp_nodes = scenario.get("nut_ky_vong") or []

    actual_skill_names = [s.get("name") for s in skills_got if isinstance(s, dict) and s.get("name")]
    top1_skill = actual_skill_names[0] if actual_skill_names else ""
    top_k_skill_names = actual_skill_names[:top_k_skill]

    # Đánh giá Skill
    is_silent_expected = (exp_skill == "")
    if is_silent_expected:
        skill_hit_top1 = (len(actual_skill_names) == 0)
        skill_hit_top3 = (len(actual_skill_names) == 0)
        skill_im_lang_dung = (len(actual_skill_names) == 0)
    else:
        skill_hit_top1 = (top1_skill == exp_skill)
        skill_hit_top3 = (exp_skill in top_k_skill_names)
        skill_im_lang_dung = False

    # Đánh giá Knowledge
    actual_node_ids = [n.get("id") for n in nodes_got if isinstance(n, dict) and n.get("id")]
    top_k_node_ids = actual_node_ids[:top_k_knowledge]

    if not exp_nodes:
        # Kịch bản ngoài ngành hoặc không kỳ vọng nút cụ thể
        know_hit_top3 = True
        know_recall = 1.0
        know_matched_nodes = []
    else:
        matched = [nid for nid in exp_nodes if nid in top_k_node_ids]
        know_hit_top3 = (len(matched) > 0)
        know_recall = len(matched) / len(exp_nodes)
        know_matched_nodes = matched

    # Xác định nguyên nhân nếu trượt
    reasons = []
    if not is_silent_expected:
        if not skill_hit_top1 and skill_hit_top3:
            reasons.append(f"Skill mong muốn '{exp_skill}' có trong Top {top_k_skill} nhưng không đạt Top 1 (bị '{top1_skill}' vượt)")
        elif not skill_hit_top3:
            if not actual_skill_names:
                reasons.append(f"Router im lặng (không đạt điểm tối thiểu) khi cần skill '{exp_skill}'")
            else:
                reasons.append(f"Router chọn sai skill: {actual_skill_names[:3]} (thiếu '{exp_skill}')")
    else:
        if not skill_im_lang_dung:
            reasons.append(f"Router không im lặng khi gặp tác vụ không liên quan/không skill, gán nhầm: '{top1_skill}'")

    if exp_nodes and not know_hit_top3:
        reasons.append(f"Không có nút tri thức kỳ vọng nào trong Top {top_k_knowledge} (Thực tế: {top_k_node_ids})")

    passed_all = (skill_hit_top1 if not is_silent_expected else skill_im_lang_dung) and (know_hit_top3 or not exp_nodes)

    return {
        "id": scenario.get("id"),
        "loai": scenario.get("loai"),
        "mo_ta_task": scenario.get("mo_ta_task"),
        "is_silent_expected": is_silent_expected,
        "exp_skill": exp_skill,
        "actual_skills": actual_skill_names,
        "top1_skill": top1_skill,
        "skill_hit_top1": skill_hit_top1,
        "skill_hit_top3": skill_hit_top3,
        "skill_im_lang_dung": skill_im_lang_dung,
        "exp_nodes": exp_nodes,
        "actual_nodes": actual_node_ids,
        "top_k_nodes": top_k_node_ids,
        "know_hit_top3": know_hit_top3,
        "know_recall": round(know_recall, 2),
        "know_matched_nodes": know_matched_nodes,
        "passed_all": passed_all,
        "reasons": reasons,
    }


def compute_metrics(eval_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Tính toán các chỉ số thống kê tổng hợp và theo phân loại."""
    total = len(eval_results)
    if total == 0:
        return {}

    pos_skill_cases = [r for r in eval_results if not r["is_silent_expected"]]
    silent_cases = [r for r in eval_results if r["is_silent_expected"]]
    know_cases = [r for r in eval_results if r["exp_nodes"]]

    pos_total = len(pos_skill_cases)
    silent_total = len(silent_cases)
    know_total = len(know_cases)

    # 1. Skill metrics
    skill_hit1_count = sum(1 for r in pos_skill_cases if r["skill_hit_top1"])
    skill_hit3_count = sum(1 for r in pos_skill_cases if r["skill_hit_top3"])
    silent_correct_count = sum(1 for r in silent_cases if r["skill_im_lang_dung"])

    skill_hit1_rate = (skill_hit1_count / pos_total) if pos_total else 0.0
    skill_hit3_rate = (skill_hit3_count / pos_total) if pos_total else 0.0
    silent_acc_rate = (silent_correct_count / silent_total) if silent_total else 0.0

    # 2. Knowledge metrics
    know_hit3_count = sum(1 for r in know_cases if r["know_hit_top3"])
    know_hit3_rate = (know_hit3_count / know_total) if know_total else 0.0
    know_avg_recall = (sum(r["know_recall"] for r in know_cases) / know_total) if know_total else 0.0

    # 3. Overall pass
    overall_pass_count = sum(1 for r in eval_results if r["passed_all"])
    overall_pass_rate = overall_pass_count / total

    # 4. Group by loai
    by_category: Dict[str, Dict[str, Any]] = {}
    for r in eval_results:
        cat = r["loai"]
        if cat not in by_category:
            by_category[cat] = {
                "total": 0,
                "skill_hit1": 0,
                "skill_hit3": 0,
                "silent_correct": 0,
                "know_hit3": 0,
                "passed_all": 0,
            }
        by_category[cat]["total"] += 1
        if not r["is_silent_expected"]:
            if r["skill_hit_top1"]:
                by_category[cat]["skill_hit1"] += 1
            if r["skill_hit_top3"]:
                by_category[cat]["skill_hit3"] += 1
        else:
            if r["skill_im_lang_dung"]:
                by_category[cat]["silent_correct"] += 1

        if r["know_hit_top3"]:
            by_category[cat]["know_hit3"] += 1
        if r["passed_all"]:
            by_category[cat]["passed_all"] += 1

    return {
        "summary": {
            "total_scenarios": total,
            "positive_skill_scenarios": pos_total,
            "silent_scenarios": silent_total,
            "knowledge_scenarios": know_total,
            "skill_hit_top1_rate": round(skill_hit1_rate, 4),
            "skill_hit_top3_rate": round(skill_hit3_rate, 4),
            "silent_accuracy_rate": round(silent_acc_rate, 4),
            "knowledge_hit_top3_rate": round(know_hit3_rate, 4),
            "knowledge_avg_recall": round(know_avg_recall, 4),
            "overall_pass_rate": round(overall_pass_rate, 4),
        },
        "by_category": by_category,
    }


def print_report(
    eval_results: List[Dict[str, Any]],
    metrics: Dict[str, Any],
    agent_base: Path,
) -> None:
    """In bảng kết quả trực quan trên console."""
    print("=" * 88)
    print("🎯 BÁO CÁO ĐO LƯỜNG TỰ ĐỘNG: ĐỘ CHÍNH XÁC CHỌN TRI THỨC VÀ SKILL (G14)")
    print("=" * 88)
    print(f"• Kho agent-base: {agent_base}")
    print(f"• Tổng số kịch bản kiểm thử: {metrics['summary']['total_scenarios']}")
    print("-" * 88)
    print(f"{'ID':<6} | {'Phân loại':<18} | {'Skill Top 1':<22} | {'Skill Top 3':<11} | {'Know Hit@3':<11} | {'Kết quả':<7}")
    print("-" * 88)

    for r in eval_results:
        st_skill_1 = "PASS" if r["skill_hit_top1"] else "FAIL"
        st_skill_3 = "PASS" if r["skill_hit_top3"] else "FAIL"
        st_know = "PASS" if r["know_hit_top3"] else "FAIL"
        st_all = "PASS" if r["passed_all"] else "FAIL"

        act_skill_display = r["top1_skill"] if r["top1_skill"] else "(im lặng)"
        if r["is_silent_expected"]:
            exp_display = "(im lặng)"
        else:
            exp_display = r["exp_skill"]

        skill_summary_col = f"{act_skill_display[:20]}"
        print(
            f"{r['id']:<6} | {r['loai'][:18]:<18} | {skill_summary_col:<22} | {st_skill_3:<11} | {st_know:<11} | {st_all:<7}"
        )

    print("=" * 88)
    sm = metrics["summary"]
    print("📊 BẢNG TỔNG KẾT CHỈ SỐ TOÀN DIỆN:")
    print(f"  1. Tỷ lệ Skill Hit@1 (Top 1 đúng tuyệt đối)   : {sm['skill_hit_top1_rate'] * 100:.1f}% ({sm['positive_skill_scenarios']} ca)")
    print(f"  2. Tỷ lệ Skill Hit@3 (Nằm trong Top 3)         : {sm['skill_hit_top3_rate'] * 100:.1f}%")
    print(f"  3. Tỷ lệ Im lặng đúng (Silent Accuracy)        : {sm['silent_accuracy_rate'] * 100:.1f}% ({sm['silent_scenarios']} ca bẫy/không skill)")
    print(f"  4. Tỷ lệ Knowledge Hit@3 (Ít nhất 1 nút khớp)  : {sm['knowledge_hit_top3_rate'] * 100:.1f}% ({sm['knowledge_scenarios']} ca)")
    print(f"  5. Tỷ lệ Knowledge Recall (Bao phủ nút kỳ vọng): {sm['knowledge_avg_recall'] * 100:.1f}%")
    print(f"  6. Tỷ lệ Hoàn hảo tất cả tiêu chí (Overall)    : {sm['overall_pass_rate'] * 100:.1f}%")
    print("=" * 88)

    # In phân tích các ca trượt
    failed = [r for r in eval_results if not r["passed_all"]]
    if failed:
        print("\n🔍 DANH SÁCH CÁC KỊCH BẢN TRƯỢT KÈM PHÂN TÍCH NGUYÊN NHÂN:")
        for r in failed:
            print(f"\n  ❌ [{r['id']}] {r['mo_ta_task']}")
            print(f"     • Phân loại      : {r['loai']}")
            print(f"     • Skill kỳ vọng  : '{r['exp_skill'] or '(im lặng)'}'")
            print(f"     • Skill thực tế  : {r['actual_skills'][:3] or '(im lặng)'}")
            print(f"     • Nút kỳ vọng    : {r['exp_nodes']}")
            print(f"     • Nút thực tế    : {r['top_k_nodes']}")
            for reason in r["reasons"]:
                print(f"     ⚠️ Nguyên nhân: {reason}")
    else:
        print("\n🎉 Tất cả kịch bản đều đạt hoàn hảo 100%!")


def main() -> int:
    parser = argparse.ArgumentParser(description="Bộ đo độ chính xác chọn Tri thức và Skill (G14)")
    parser.add_argument(
        "--kich-ban",
        default=str(Path(__file__).resolve().parent.parent.parent / "evals" / "kich-ban.json"),
        help="Đường dẫn file kich-ban.json",
    )
    parser.add_argument(
        "--agent-base",
        default=None,
        help="Đường dẫn kho agent-base (mặc định tự dò qua AGENT_BASE_DIR hoặc ~)",
    )
    parser.add_argument("--top-k-skill", type=int, default=3, help="Top-K kỹ năng xét duyệt (mặc định: 3)")
    parser.add_argument("--top-k-knowledge", type=int, default=3, help="Top-K nút tri thức xét duyệt (mặc định: 3)")
    parser.add_argument("--loai", default=None, help="Lọc theo phân loại kịch bản")
    parser.add_argument("--id", default=None, help="Lọc theo mã ID kịch bản")
    parser.add_argument("--json", dest="json_out", default=None, help="Ghi kết quả chi tiết ra file JSON")
    parser.add_argument("--quiet", action="store_true", help="Không in ra màn hình console")

    args = parser.parse_args()

    kb_path = Path(args.kich-ban if hasattr(args, "kich-ban") else args.kich_ban).resolve()
    if not kb_path.exists():
        sys.stderr.write(f"Lỗi: Không tìm thấy file kịch bản tại: {kb_path}\n")
        return 2

    try:
        scenarios = json.loads(kb_path.read_text(encoding="utf-8"))
    except Exception as e:
        sys.stderr.write(f"Lỗi đọc JSON kịch bản: {e}\n")
        return 2

    if args.loai:
        scenarios = [s for s in scenarios if s.get("loai") == args.loai]
    if args.id:
        scenarios = [s for s in scenarios if s.get("id") == args.id]

    if not scenarios:
        sys.stderr.write("Không tìm thấy kịch bản nào phù hợp bộ lọc.\n")
        return 1

    agent_base = resolve_agent_base(args.agent_base)
    if not (agent_base / "scripts" / "skill-router.py").exists():
        sys.stderr.write(f"Lỗi: Không tìm thấy scripts/skill-router.py trong {agent_base}\n")
        return 2

    eval_results = []
    for s in scenarios:
        task_desc = s.get("mo_ta_task", "")
        skills_got = run_skill_router(agent_base, task_desc, top_k=args.top_k_skill)
        nodes_got = run_knowledge_query(agent_base, task_desc, limit=args.top_k_knowledge)

        res = evaluate_scenario(
            scenario=s,
            skills_got=skills_got,
            nodes_got=nodes_got,
            top_k_skill=args.top_k_skill,
            top_k_knowledge=args.top_k_knowledge,
        )
        eval_results.append(res)

    metrics = compute_metrics(eval_results)

    if not args.quiet:
        print_report(eval_results, metrics, agent_base)

    if args.json_out:
        out_payload = {
            "agent_base": str(agent_base),
            "metrics": metrics,
            "results": eval_results,
        }
        Path(args.json_out).write_text(json.dumps(out_payload, indent=2, ensure_ascii=False), encoding="utf-8")
        if not args.quiet:
            print(f"\n💾 Đã lưu kết quả chi tiết ra: {args.json_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
