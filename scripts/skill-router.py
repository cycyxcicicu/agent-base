#!/usr/bin/env python3
"""scripts/skill-router.py

Bộ Định Tuyến Kỹ Năng Thông Minh (SkillRouter - Top-k Retrieve-and-Rerank).
Hiện thực hóa công trình Alibaba SkillRouter & Tsinghua SRA-Bench 2026:
Giải quyết triệt để vấn đề: Kho có 43+ skills nhưng Agent bị "Mù kỹ năng" (Skill Blindness) hoặc chỉ dùng 1 tí.

Tính năng:
- Quét toàn bộ 43 skills có sẵn trong kho `.agents/skills/` (và skills của Antigravity/Kilo).
- Phân tích yêu cầu / ngữ cảnh của task (hỗ trợ cả Tiếng Việt và Tiếng Anh).
- Tính điểm độ tương thích (BM25 + Semantic Keyword Matching).
- Khuyến nghị đúng Top 2–3 skill sát sườn nhất cần nạp, kèm checklist quy tắc bắt buộc của từng skill.
- Hỗ trợ cờ `--json` cho Agent nạp động JIT (Just-In-Time).

Usage:
  python3 scripts/skill-router.py -t "thiết kế REST API cho phân hệ kế toán"
  python3 scripts/skill-router.py -t "sửa lỗi N+1 Hibernate query và deadlock"
  python3 scripts/skill-router.py -t "vẽ sơ đồ kiến trúc luồng dữ liệu" --json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import importlib.util
from agent_core.knowledge.search import normalize, tokens_of

_spec = importlib.util.spec_from_file_location("bilingual_query", str(ROOT / "scripts" / "bilingual-query.py"))
_bilingual_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bilingual_mod)
expand_bilingual_query = _bilingual_mod.expand_bilingual_query


MIN_SCORE = 0.5  # đo ngày 28/11/2026: điểm dưới 0,5 đều là skill sai (0,18 postgres cho Liquibase; 0,4 plan-eng-review cho TestLink)


STRONG_OVERLAP = 4
DISTINCTIVE_MAX_SKILLS = 5  # từ có mặt trong tối đa 5 skill thì coi là đặc trưng
DISTINCTIVE_MIN_LEN = 6  # và dài từ 6 ký tự (loại âm tiết tiếng Việt đã bỏ dấu)
DEFAULT_PROJECT_SUFFIXES = ("-gdt",)
PROJECT_SKILL_MIN_OVERLAP = 2
PROJECT_SKILL_BONUS = 4.0


def load_project_skill_suffixes(root: Path | None = None) -> Tuple[str, ...]:
    """Đọc hậu tố skill đặc thù từ profiles/*/profile.json (không gắn cứng vào code)."""
    root_path = root or ROOT
    suffixes: list[str] = []
    profiles_dir = root_path / "profiles"
    if profiles_dir.is_dir():
        for prof in sorted(profiles_dir.iterdir()):
            meta_file = prof / "profile.json"
            if not meta_file.is_file():
                continue
            try:
                data = json.loads(meta_file.read_text(encoding="utf-8"))
                sfx = str(data.get("skill_suffix", "")).strip()
                if sfx and sfx not in suffixes:
                    suffixes.append(sfx)
            except Exception:
                pass
    return tuple(suffixes) if suffixes else DEFAULT_PROJECT_SUFFIXES


def load_skill_aliases(root: Path | None = None) -> Dict[str, Any]:
    """Nạp từ điển bí danh tiếng Việt agents/bi-danh-skill.json nếu tồn tại."""
    root_path = root or ROOT
    alias_path = root_path / "agents" / "bi-danh-skill.json"
    if not alias_path.exists():
        return {}
    try:
        data = json.loads(alias_path.read_text(encoding="utf-8"))
        return {k: v for k, v in data.items() if isinstance(v, dict)}
    except Exception:
        return {}


GENERIC_PHRASES = {
    "gia dinh", "cap nhat", "thong tin", "thuc hien", "trien khai", "chi tiet",
    "bao cao", "phan tich", "xem lai", "tim kiem", "danh gia", "cho cac", "khi can",
    "nguoi dung", "ngay gio", "quy trinh", "tinh nang", "cong viec",
}


def match_alias_signal(task_desc: str, skill_name: str, aliases: Dict[str, Any]) -> float:
    """Tính điểm khớp bí danh tiếng Việt:
    - khong_dung_khi: trừ điểm nặng (-5.0) nếu xuất hiện cụm từ cấm
    - bi_danh: cụm nhiều từ liền nhau được trọng số cao hơn từ rời
    """
    skill_info = aliases.get(skill_name)
    if not skill_info:
        return 0.0

    norm_task = " " + normalize(task_desc) + " "
    task_words = norm_task.split()

    # 1. Trừ điểm nếu khớp khong_dung_khi
    for neg in skill_info.get("khong_dung_khi", []):
        norm_neg = normalize(neg)
        if not norm_neg:
            continue
        if (" " + norm_neg + " ") in norm_task:
            return -5.0

    # 2. Khớp cụm bí danh tiếng Việt
    max_bonus = 0.0
    for alias in skill_info.get("bi_danh", []):
        norm_alias = normalize(alias)
        if not norm_alias:
            continue
        alias_words = norm_alias.split()
        W = len(alias_words)
        if W == 0:
            continue

        # Khớp toàn bộ cụm bí danh
        if (" " + norm_alias + " ") in norm_task:
            bonus = 3.5 if W >= 4 else 2.5
            if bonus > max_bonus:
                max_bonus = bonus
            continue

        # Khớp cụm con liền nhau từ 3 từ trở lên
        for sub_len in range(min(W, len(task_words)) - 1, 2, -1):
            matched = False
            for start in range(W - sub_len + 1):
                sub_phrase = " ".join(alias_words[start:start + sub_len])
                if sub_phrase in GENERIC_PHRASES:
                    continue
                if (" " + sub_phrase + " ") in norm_task:
                    bonus = 2.8 if sub_len >= 4 else 1.8
                    if bonus > max_bonus:
                        max_bonus = bonus
                    matched = True
                    break
            if matched:
                break

    return max_bonus


def parse_skill_meta(skill_dir: Path) -> Dict[str, Any] | None:
    """Đọc và trích xuất thông tin từ file SKILL.md."""
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        return None

    try:
        content = skill_file.read_text(encoding="utf-8")
    except Exception:
        return None

    name = skill_dir.name
    desc = ""

    # Trích xuất frontmatter nếu có
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            raw_fm = parts[1]
            m_name = re.search(r"^name:\s*(.+)$", raw_fm, re.MULTILINE)
            if m_name:
                name = m_name.group(1).strip()
            m_desc = re.search(r"^description:\s*(.+)$", raw_fm, re.MULTILINE)
            if m_desc:
                desc = m_desc.group(1).strip()

    if not desc:
        # Lấy 3 dòng đầu không rỗng làm mô tả
        lines = [l.strip() for l in content.splitlines() if l.strip() and not l.startswith("#") and not l.startswith("---")]
        desc = " ".join(lines[:3])

    # Trích xuất các tiêu đề chính trong skill làm checklist quy tắc
    headings = re.findall(r"^##+\s+(.+)$", content, re.MULTILINE)
    checklist = [h.strip() for h in headings if not h.strip().lower().startswith("license")][:5]

    return {
        "name": name,
        "path": str(skill_dir.relative_to(ROOT)) if skill_dir.is_relative_to(ROOT) else str(skill_dir),
        "description": desc,
        "rules_checklist": checklist,
        "raw_text": f"{name} {desc} " + " ".join(checklist),
    }


def discover_all_skills(root: Path | None = None, include_profiles: bool = True) -> List[Dict[str, Any]]:
    """Quét thư mục skills trong workspace, profiles/*/skills và kho cá nhân ~/.agents/skills."""
    root_path = root or ROOT
    dirs_to_scan = []

    ws_skills = root_path / ".agents" / "skills"
    if ws_skills.exists():
        dirs_to_scan.append(ws_skills)
    elif (root_path / "skills").exists():
        dirs_to_scan.append(root_path / "skills")

    if include_profiles and (root_path / "profiles").is_dir():
        for prof in sorted((root_path / "profiles").iterdir()):
            p_skills = prof / "skills"
            if prof.is_dir() and p_skills.is_dir():
                dirs_to_scan.append(p_skills)

    home_skills = Path.home() / ".agents" / "skills"
    if home_skills.exists() and home_skills.resolve() != ws_skills.resolve():
        dirs_to_scan.append(home_skills)

    skills = []
    seen_names = set()

    for s_dir in dirs_to_scan:
        for d in s_dir.iterdir():
            if d.is_dir() and not d.name.startswith("."):
                if d.name in seen_names:
                    continue
                meta = parse_skill_meta(d)
                if meta:
                    skills.append(meta)
                    seen_names.add(d.name)

    return skills


def route_skills(
    task_desc: str,
    skills: List[Dict[str, Any]],
    top_k: int = 3,
    min_score: float = 0.0,
    aliases: Dict[str, Any] | None = None,
    project_suffixes: Tuple[str, ...] | None = None,
) -> List[Tuple[float, Dict[str, Any]]]:
    """Chấm điểm và định tuyến các skills phù hợp nhất với task."""
    if aliases is None:
        aliases = load_skill_aliases()
    if project_suffixes is None:
        project_suffixes = load_project_skill_suffixes()

    # 1. Dùng bilingual-query mở rộng từ khóa tiếng Việt sang tiếng Anh
    expanded = expand_bilingual_query(task_desc)
    search_terms = expanded["matched_vi_concepts"] + expanded["expanded_en_code_tokens"]

    query_tokens = set(tokens_of(" ".join(search_terms) + " " + task_desc))
    if not query_tokens:
        return []

    # Ghép từ ghép công nghệ phổ biến (ví dụ "Spring Boot" -> "springboot") để khớp tên skill
    if "spring" in query_tokens and "boot" in query_tokens:
        query_tokens.add("springboot")
        if query_tokens.intersection({"test", "junit", "testcontainers", "tdd"}):
            query_tokens.add("tdd")

    scored: List[Tuple[float, Dict[str, Any]]] = []
    overlaps: Dict[str, int] = {}
    strong_overlaps: Dict[str, int] = {}
    # Số skill chứa mỗi từ của câu hỏi (từ nằm trong nhiều skill là từ chung, không đặc trưng).
    doc_freq: Dict[str, int] = {t: 0 for t in query_tokens}
    for s in skills:
        for t in query_tokens.intersection(set(tokens_of(s["raw_text"]))):
            doc_freq[t] += 1

    for s in skills:
        s_tokens = set(tokens_of(s["raw_text"]))
        overlap = query_tokens.intersection(s_tokens)
        alias_bonus = match_alias_signal(task_desc, s["name"], aliases) if aliases else 0.0

        # Nếu dính khong_dung_khi (alias_bonus < 0), loại hoàn toàn
        if alias_bonus < 0:
            continue

        if not overlap and alias_bonus <= 0:
            continue

        # Điểm thưởng nếu tên skill khớp trực tiếp với từ khóa
        # (so token của tên, vì tên có gạch nối như `liquibase-gdt` không bao giờ nằm nguyên trong tập token)
        name_tokens = set(tokens_of(s["name"]))
        name_bonus = 3.0 if name_tokens and name_tokens.issubset(query_tokens) else 0.0

        # Jaccard + Overlap score + Alias Bonus
        score = (len(overlap) / (len(query_tokens) + 1.0)) + name_bonus + alias_bonus
        # Skill riêng của dự án (đọc hậu tố động từ profiles/*/profile.json) thắng skill chung khi khớp đủ từ ĐẶC TRƯNG.
        if project_suffixes and s["name"].endswith(project_suffixes):
            distinctive = [t for t in overlap if doc_freq[t] <= DISTINCTIVE_MAX_SKILLS and len(t) >= DISTINCTIVE_MIN_LEN]
            if len(distinctive) >= PROJECT_SKILL_MIN_OVERLAP:
                score += PROJECT_SKILL_BONUS
        scored.append((score, s))
        overlaps[s["name"]] = len(overlap)
        strong_overlaps[s["name"]] = sum(1 for t in overlap if len(t) >= DISTINCTIVE_MIN_LEN)

    scored.sort(key=lambda x: x[0], reverse=True)
    # Dưới ngưỡng thì coi như không có skill khớp, tránh kéo agent theo skill sai.
    # Câu mô tả dài làm điểm bị pha loãng, nên chỉ giữ khi khớp đủ nhiều từ khóa dài/đặc trưng.
    kept = [
        (score, s)
        for score, s in scored
        if score >= min_score or (overlaps[s["name"]] >= STRONG_OVERLAP and (strong_overlaps[s["name"]] >= STRONG_OVERLAP or score >= 0.35))
    ]
    return kept[:top_k]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="skill-router: Bộ định tuyến kỹ năng thông minh (Alibaba SkillRouter / SRA-Bench 2026)"
    )
    parser.add_argument("-t", "--task", required=True, help="Nội dung hoặc mục tiêu của task cần làm")
    parser.add_argument("-k", "--top-k", type=int, default=3, help="Số lượng kỹ năng hàng đầu cần khuyến nghị (mặc định: 3)")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dưới định dạng JSON")
    parser.add_argument("--min-score", type=float, default=MIN_SCORE, help=f"Điểm tối thiểu để được gợi ý (mặc định: {MIN_SCORE}); 0 để tắt ngưỡng")

    args = parser.parse_args()

    skills = discover_all_skills()
    if not skills:
        print("[ERROR] Không tìm thấy thư mục skills nào trong kho.")
        return 1

    recommendations = route_skills(args.task, skills, top_k=args.top_k, min_score=args.min_score)

    if args.json:
        out = [
            {
                "score": round(score, 2),
                "name": s["name"],
                "path": s["path"],
                "description": s["description"],
                "rules_checklist": s["rules_checklist"],
            }
            for score, s in recommendations
        ]
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("=" * 70)
        print("🎯 BỘ ĐỊNH TUYẾN KỸ NĂNG THÔNG MINH (SKILL ROUTER)")
        print("=" * 70)
        print(f"• Nhiệm vụ phân tích : {args.task}")
        print(f"• Tổng số skills kho : {len(skills)} skills")
        print("\n✨ TOP KỸ NĂNG ĐƯỢC CHỌN LỌC PHÙ HỢP NHẤT:")

        if not recommendations:
            print("  (Không có skill chuyên biệt khớp, dùng quy trình chuẩn chung)")
        else:
            for idx, (score, s) in enumerate(recommendations, 1):
                print(f"\n{idx}. 📦 Skill: {s['name']} (Độ phù hợp: {round(score, 2)})")
                print(f"   📁 Đường dẫn: {s['path']}/SKILL.md")
                print(f"   📝 Mô tả: {s['description'][:120]}...")
                if s["rules_checklist"]:
                    print("   📋 Các quy tắc bắt buộc áp dụng từ skill này:")
                    for r in s["rules_checklist"]:
                        print(f"      - [ ] {r}")

        print("\n" + "=" * 70)
        print("💡 CHỈ DẪN CHO AGENT: Chỉ đọc file SKILL.md của các kỹ năng được gợi ý ở trên!")
        print("=" * 70)

    return 0


if __name__ == "__main__":
    sys.exit(main())
