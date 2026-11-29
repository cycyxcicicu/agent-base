#!/usr/bin/env python3
"""
quet-dung-lan.py (Chỉ đọc)

Rà soát và phát hiện việc dùng lẫn thuật ngữ quy trình, kiểm thử và quản lý dự án:
1. Cách gọi cũ của các thuật ngữ đã chốt (Business flow, Happy path, Happy case, Golden Thread, GATE 0, GATE 1, WBS 6 tầng, Release Train, RTM, User Story, Test Case, Test Scenario, UAT).
2. Hai thuật ngữ khác nhau dùng cho cùng một khái niệm (Test Case vs Kịch bản kiểm thử, WBS 4 tầng vs WBS 6 tầng, Vòng đời 4-5 pha vs CMMI 6 giai đoạn, Gate 2 nhầm Gate 1).
3. Lẫn lộn tiếng Anh và tiếng Việt cho cùng một thuật ngữ trong cùng một file.

Chế độ chạy khô (Dry run): CHỈ ĐỌC, KHÔNG SỬA BẤT KỲ FILE NÀO.
Không sử dụng đường dẫn tuyệt đối trong mã nguồn và báo cáo.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Danh mục thư mục loại trừ theo yêu cầu nhiệm vụ
EXCLUDED_SUBPATHS = [
    "doc/governance/phan-tich-agentbase/nguon",
    "doc/governance/phan-tich-agentbase/ket-qua",
    "doc/governance/phan-tich-agentbase/ra-soat",
    "doc/governance/standards/12-video-dao-tao",
    "doc/governance/standards/13-nguon-ngoai",
    # Thư mục hệ thống & lưu trữ không quét
    ".git",
    "node_modules",
    "__pycache__",
    "target",
    ".idea",
    ".vscode",
]

# File từ điển / đối chiếu quy chuẩn được miễn trừ kiểm tra lẫn ngữ nghĩa song ngữ
EXCLUDED_FILES_FOR_MIXING = {
    "thuat-ngu-chuan-cong-ty.md",
    "quy-chuan-da-chot.md",
    "GLOSSARY.json",
    "GLOSSARY-DE-XUAT.json",
    "BAO-CAO-DUNG-LAN.md",
}

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB


@dataclass
class Finding:
    category: str
    file_rel: str
    line_no: int
    matched_term: str
    preferred_term: str
    context_snippet: str
    suggested_fix: str


def find_workspace_roots(base_dir: Path) -> tuple[Path, Path]:
    """Tìm thư mục gốc gdt-workspace và agent-base dựa trên đường dẫn tương đối."""
    curr = base_dir.resolve()
    gdt_root = None
    agent_base_root = None

    for _ in range(8):
        if (curr / "doc").is_dir() and (curr / "PROJECT.md").is_file():
            gdt_root = curr
            if (curr.parent / "agent-base").is_dir():
                agent_base_root = curr.parent / "agent-base"
            break
        curr = curr.parent

    if not gdt_root:
        # Fallback thử từ cwd
        cwd = Path.cwd().resolve()
        if (cwd / "PROJECT.md").is_file():
            gdt_root = cwd
        elif (cwd / "../../../PROJECT.md").resolve().is_file():
            gdt_root = (cwd / "../../..").resolve()

    if not agent_base_root and gdt_root:
        cand = gdt_root.parent / "agent-base"
        if cand.is_dir():
            agent_base_root = cand

    if not gdt_root or not agent_base_root:
        raise RuntimeError("Không xác định được gdt-workspace và agent-base qua đường dẫn tương đối.")

    return gdt_root, agent_base_root


# Định nghĩa bộ quy tắc phát hiện: Nhóm 1 - Cách gọi cũ của thuật ngữ đã chốt
DEPRECATED_TERM_RULES = [
    {
        "id": "term-golden-thread",
        "pattern": r"(?<!\w)Golden\s+Thread(?!\w)",
        "preferred": "Business flow (hoặc End-to-End Happy Path)",
        "reason": "Khái niệm ngoại lai du nhập vào agent-base; công ty dùng 'Business flow' cho luồng toàn trình.",
        "fix_template": "Thay 'Golden Thread' bằng 'Business flow' (nếu là luồng toàn trình) hoặc 'End-to-End Happy Path'.",
    },
    {
        "id": "term-business-flow-deprecated",
        "pattern": r"(?<!\w)(?:Luồng nghiệp vụ|Business Process|Sơ đồ quy trình|User flow)(?!\w)",
        "preferred": "Business flow",
        "reason": "Chuẩn hóa theo bảng thuật ngữ công ty: Dùng 'Business flow' cho toàn bộ tiến trình nghiệp vụ.",
        "fix_template": "Thay bằng 'Business flow'.",
    },
    {
        "id": "term-happy-path-deprecated",
        "pattern": r"(?<!\w)(?:Luồng chính|Main flow|Basic flow|Đường đi thuận lợi|Case dễ nhất)(?!\w)",
        "preferred": "Happy path",
        "reason": "Chuẩn hóa theo bảng thuật ngữ công ty: Dùng 'Happy path' cho đường đi thuận lợi nhất không lỗi.",
        "fix_template": "Thay bằng 'Happy path'.",
    },
    {
        "id": "term-happy-case-deprecated",
        "pattern": r"(?<!\w)(?:Positive test case|Smoke test case|Ca kiểm thử luồng chính|Test case thành công)(?!\w)",
        "preferred": "Happy case",
        "reason": "Chuẩn hóa theo bảng thuật ngữ công ty: Dùng 'Happy case' cho ca kiểm thử cụ thể từ Happy path.",
        "fix_template": "Thay bằng 'Happy case'.",
    },
    {
        "id": "term-gate-0-deprecated",
        "pattern": r"(?<!\w)(?:Cổng 0|Cổng phê duyệt yêu cầu|DoR của Sprint)(?!\w)",
        "preferred": "GATE 0",
        "reason": "Chuẩn hóa: Dùng 'GATE 0' cho cổng kiểm soát phê duyệt yêu cầu trong RTM.xlsx.",
        "fix_template": "Thay bằng 'GATE 0'.",
    },
    {
        "id": "term-gate-1-deprecated",
        "pattern": r"(?<!\w)(?:Cổng 1|Duyệt WBS|Approval of breakdown CDD)(?!\w)",
        "preferred": "GATE 1",
        "reason": "Chuẩn hóa: Dùng 'GATE 1' cho cổng phê duyệt phân rã kỹ thuật WBS trong RTM.xlsx.",
        "fix_template": "Thay bằng 'GATE 1'.",
    },
    {
        "id": "term-release-train-deprecated",
        "pattern": r"(?<!\w)(?:Đoàn tàu phát hành|Lịch release|Release Cycle)(?!\w)",
        "preferred": "Release Train",
        "reason": "Chuẩn hóa: Dùng 'Release Train' cho cơ chế phát hành theo nhịp cố định.",
        "fix_template": "Thay bằng 'Release Train'.",
    },
    {
        "id": "term-rtm-deprecated",
        "pattern": r"(?<!\w)(?:Function_RTM|Ma trận yêu cầu)(?!\w)",
        "preferred": "RTM (Requirements Traceability Matrix)",
        "reason": "Chuẩn hóa: Dùng 'RTM' thay cho tên sheet Excel cũ Function_RTM.",
        "fix_template": "Thay bằng 'RTM (Requirements Traceability Matrix)'.",
    },
    {
        "id": "term-user-story-deprecated",
        "pattern": r"(?<!\w)(?:Câu chuyện người dùng|Feature ticket)(?!\w)",
        "preferred": "User Story",
        "reason": "Chuẩn hóa: Dùng 'User Story' thống nhất theo chuẩn Agile công ty.",
        "fix_template": "Thay bằng 'User Story'.",
    },
    {
        "id": "term-wbs-name-deprecated",
        "pattern": r"(?<!\w)(?:Bảng phân rã công việc|WBS_Planning)(?!\w)",
        "preferred": "WBS (Work Breakdown Structure)",
        "reason": "Chuẩn hóa: Dùng 'WBS' cho cấu trúc phân rã công việc.",
        "fix_template": "Thay bằng 'WBS (Work Breakdown Structure)'.",
    },
]

# Định nghĩa bộ quy tắc: Nhóm 2 - Hai thuật ngữ khác nhau dùng cho cùng một khái niệm
CONCEPT_CONFLICT_RULES = [
    {
        "id": "conflict-wbs-tier",
        "pattern": r"(?<!\w)(?:WBS\s+(?:4|bốn)\s+(?:tầng|cấp|level)|WBS\s+(?:của\s+)?Wrike)(?!\w)",
        "preferred": "WBS 6 tầng (Russian Doll)",
        "reason": "Quyết định 28/11/2026 (quy-chuan-da-chot.md): Chuẩn là WBS 6 tầng (Russian Doll) + tầng 7 mở rộng CRUD. WBS 4 tầng của Wrike chỉ là tài liệu tham khảo cũ.",
        "fix_template": "Sửa thành 'WBS 6 tầng (Russian Doll)' theo quy chuẩn đã chốt 28/11/2026.",
    },
    {
        "id": "conflict-project-lifecycle",
        "pattern": r"(?<!\w)(?:Vòng đời\s+(?:dự án\s+)?(?:4|5|bốn|năm)\s+(?:pha|giai đoạn))(?!\w)",
        "preferred": "CMMI 6 giai đoạn (Initiation, Definition, Solution, Construction, Transition, Termination)",
        "reason": "Quyết định 28/11/2026 (quy-chuan-da-chot.md): Vòng đời dự án chuẩn hóa theo CMMI 6 giai đoạn.",
        "fix_template": "Sửa thành 'CMMI 6 giai đoạn (Initiation, Definition, Solution, Construction, Transition, Termination)'.",
    },
    {
        "id": "conflict-testcase-vs-scenario",
        "pattern": r"(?<!\w)(?:kịch bản kiểm thử\s*\(\s*Test\s*Cases?\s*\)|Test\s*Cases?\s*\(\s*kịch bản kiểm thử\s*\)|kịch bản kiểm thử\s+(?:TC-\w+|gồm\s+\d+\s+bước))(?!\w)",
        "preferred": "Test Case (nếu là ca chi tiết) hoặc Test Scenario (nếu là kịch bản bao quát)",
        "reason": "'Kịch bản kiểm thử' đang bị dùng lẫn lộn: đánh đồng 'Test Case' thành 'Kịch bản kiểm thử' (trong khi Test Case là Ca kiểm thử, còn Kịch bản kiểm thử là Test Scenario).",
        "fix_template": "Phân định rõ: 'Test Case' cho ca chi tiết (4 thành phần: Tiền điều kiện, Dữ liệu, Bước, Kỳ vọng); 'Test Scenario' cho kịch bản tổng thể.",
    },
    {
        "id": "conflict-gate-2-breakdown",
        "pattern": r"(?<!\w)Gate\s+2\s+(?:phê duyệt\s+WBS|duyệt\s+phân rã\s+CDD)(?!\w)",
        "preferred": "GATE 1",
        "reason": "Cổng duyệt WBS và phân rã kỹ thuật CDD trong RTM là GATE 1. Gate 2 trong agent-base là thẩm định chéo kỹ thuật trước khi code.",
        "fix_template": "Sửa thành 'GATE 1' (nếu là duyệt WBS trên RTM.xlsx) hoặc làm rõ là 'Gate 2 Thẩm định chéo kỹ thuật'.",
    },
]

# Định nghĩa các cặp thuật ngữ Anh - Việt đối ứng để kiểm tra dùng lẫn trong cùng 1 file
BILINGUAL_PAIRS = [
    ("term-bilingual-testcase", r"(?<!\w)Test\s+Case(?!\w)", r"(?<!\w)Ca\s+kiểm\s+thử(?!\w)", "Test Case", "Ca kiểm thử"),
    ("term-bilingual-userstory", r"(?<!\w)User\s+Story(?!\w)", r"(?<!\w)Câu\s+chuyện\s+người\s+dùng(?!\w)", "User Story", "Câu chuyện người dùng"),
    ("term-bilingual-businessflow", r"(?<!\w)Business\s+flow(?!\w)", r"(?<!\w)Luồng\s+nghiệp\s+vụ(?!\w)", "Business flow", "Luồng nghiệp vụ"),
    ("term-bilingual-happypath", r"(?<!\w)Happy\s+path(?!\w)", r"(?<!\w)Luồng\s+chính(?!\w)", "Happy path", "Luồng chính"),
    ("term-bilingual-happycase", r"(?<!\w)Happy\s+case(?!\w)", r"(?<!\w)Ca\s+kiểm\s+thử\s+thành\s+công(?!\w)", "Happy case", "Ca kiểm thử thành công"),
    ("term-bilingual-releasetrain", r"(?<!\w)Release\s+Train(?!\w)", r"(?<!\w)Đoàn\s+tàu\s+phát\s+hành(?!\w)", "Release Train", "Đoàn tàu phát hành"),
    ("term-bilingual-rtm", r"(?<!\w)RTM(?!\w)", r"(?<!\w)Ma\s+trận\s+truy\s+vết\s+yêu\s+cầu(?!\w)", "RTM", "Ma trận truy vết yêu cầu"),
    ("term-bilingual-wbs", r"(?<!\w)WBS(?!\w)", r"(?<!\w)Bảng\s+phân\s+rã\s+công\s+việc(?!\w)", "WBS", "Bảng phân rã công việc"),
    ("term-bilingual-scenario", r"(?<!\w)Test\s+Scenario(?!\w)", r"(?<!\w)Kịch\s+bản\s+kiểm\s+thử(?!\w)", "Test Scenario", "Kịch bản kiểm thử"),
]


def is_path_excluded(rel_path_str: str) -> bool:
    """Kiểm tra đường dẫn có nằm trong danh mục loại trừ không."""
    normalized = rel_path_str.replace("\\", "/")
    for exc in EXCLUDED_SUBPATHS:
        if exc in normalized or normalized.startswith(exc):
            return True
    return False


def collect_scan_files(gdt_root: Path, agent_base_root: Path) -> list[tuple[str, Path]]:
    """Thu thập danh sách tất cả các file cần quét với nhãn tương đối."""
    files_to_scan = []

    # 1. agent-base/agents/
    agents_dir = agent_base_root / "agents"
    if agents_dir.is_dir():
        for p in sorted(agents_dir.rglob("*.md")):
            rel = f"agent-base/{p.relative_to(agent_base_root).as_posix()}"
            if not is_path_excluded(rel) and p.stat().st_size <= MAX_FILE_BYTES:
                files_to_scan.append((rel, p))

    # 2. agent-base/.agents/skills/
    skills_dir = agent_base_root / ".agents" / "skills"
    if skills_dir.is_dir():
        for p in sorted(skills_dir.rglob("*.md")):
            rel = f"agent-base/{p.relative_to(agent_base_root).as_posix()}"
            if not is_path_excluded(rel) and p.stat().st_size <= MAX_FILE_BYTES:
                files_to_scan.append((rel, p))

    # 3. gdt-workspace/doc/
    gdt_doc_dir = gdt_root / "doc"
    if gdt_doc_dir.is_dir():
        for p in sorted(gdt_doc_dir.rglob("*.md")):
            rel_in_gdt = p.relative_to(gdt_root).as_posix()
            if not is_path_excluded(rel_in_gdt) and p.stat().st_size <= MAX_FILE_BYTES:
                files_to_scan.append((f"gdt-workspace/{rel_in_gdt}", p))

    # 4. .ai-rules/
    for root_cand, label in [(gdt_root, "gdt-workspace"), (agent_base_root, "agent-base")]:
        rules_dir = root_cand / ".ai-rules"
        if rules_dir.is_dir():
            for p in sorted(rules_dir.rglob("*.md")):
                rel_cand = p.relative_to(root_cand).as_posix()
                if not is_path_excluded(rel_cand) and p.stat().st_size <= MAX_FILE_BYTES:
                    files_to_scan.append((f"{label}/{rel_cand}", p))

    return files_to_scan


def sanitize_snippet(text: str) -> str:
    """Loại bỏ đường dẫn tuyệt đối khỏi đoạn trích dẫn để đảm bảo không dùng đường dẫn tuyệt đối trong tài liệu."""
    # Loại bỏ tiền tố đường dẫn tuyệt đối (file:///<root>/... hoặc /<root>/...) thành đường dẫn tương đối
    cleaned = re.sub(r"(?:file:///)?/[^/\s'\"]+/[^/\s'\"]+/Documents/", "", text)
    cleaned = re.sub(r"(?:file:///)?/[a-zA-Z0-9_.-]+/[^/\s'\"]+/", "~/", cleaned)
    return cleaned


def scan_file_content(rel_path: str, file_path: Path) -> list[Finding]:
    """Quét nội dung một file tìm các vi phạm 3 nhóm."""
    findings = []
    file_name = file_path.name

    try:
        lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return []

    # Bỏ qua dòng comment ignore (glossary-ignore / noqa)
    def is_ignored(line_text: str, prev_text: str, rule_id: str) -> bool:
        pat = rf"glossary-ignore:\s*(?:{re.escape(rule_id)}|\*|all)\b"
        if re.search(pat, line_text, re.IGNORECASE):
            return True
        if prev_text and re.search(pat, prev_text, re.IGNORECASE):
            return True
        return False

    # Quét từng dòng: Nhóm 1 và Nhóm 2
    for idx, line in enumerate(lines, 1):
        prev_line = lines[idx - 2] if idx >= 2 else ""

        # Nhóm 1: Cách gọi cũ của thuật ngữ đã chốt
        for rule in DEPRECATED_TERM_RULES:
            if is_ignored(line, prev_line, rule["id"]):
                continue
            match = re.search(rule["pattern"], line, re.IGNORECASE)
            if match:
                matched_val = match.group(0)
                # Bỏ qua nếu dòng này nằm trong bảng đối chiếu hoặc định nghĩa
                if "thuat-ngu-chuan" in file_name or "quy-chuan-da-chot" in file_name:
                    continue
                # Trích đoạn dòng
                snippet = sanitize_snippet(line.strip())
                if len(snippet) > 120:
                    snippet = snippet[:117] + "..."
                # Đề xuất sửa
                clean_pref = rule["preferred"].split(" (")[0].strip()
                suggested_example = re.sub(re.escape(matched_val), clean_pref, snippet, flags=re.IGNORECASE)
                findings.append(Finding(
                    category="1. Cách gọi cũ của thuật ngữ đã chốt",
                    file_rel=rel_path,
                    line_no=idx,
                    matched_term=matched_val,
                    preferred_term=rule["preferred"],
                    context_snippet=snippet,
                    suggested_fix=f"{rule['fix_template']} Ví dụ: `{suggested_example}`",
                ))

        # Nhóm 2: Hai thuật ngữ khác nhau dùng cho cùng một khái niệm
        for rule in CONCEPT_CONFLICT_RULES:
            if is_ignored(line, prev_line, rule["id"]):
                continue
            match = re.search(rule["pattern"], line, re.IGNORECASE)
            if match:
                matched_val = match.group(0)
                if "quy-chuan-da-chot" in file_name:
                    continue
                snippet = sanitize_snippet(line.strip())
                if len(snippet) > 120:
                    snippet = snippet[:117] + "..."
                findings.append(Finding(
                    category="2. Mâu thuẫn khái niệm / Hai thuật ngữ cho cùng khái niệm",
                    file_rel=rel_path,
                    line_no=idx,
                    matched_term=matched_val,
                    preferred_term=rule["preferred"],
                    context_snippet=snippet,
                    suggested_fix=rule["fix_template"],
                ))

    # Nhóm 3: Lẫn lộn tiếng Anh và tiếng Việt cho cùng một thuật ngữ trong CÙNG một file
    if file_name not in EXCLUDED_FILES_FOR_MIXING:
        full_text = "\n".join(lines)
        for pair_id, en_pat, vi_pat, en_name, vi_name in BILINGUAL_PAIRS:
            en_matches = list(re.finditer(en_pat, full_text, re.IGNORECASE))
            vi_matches = list(re.finditer(vi_pat, full_text, re.IGNORECASE))

            if en_matches and vi_matches:
                # Tìm dòng xuất hiện đầu tiên của từ tiếng Việt bị dùng lẫn
                first_vi = vi_matches[0]
                char_pos = first_vi.start()
                line_no = full_text[:char_pos].count("\n") + 1
                line_snippet = sanitize_snippet(lines[line_no - 1].strip()) if line_no <= len(lines) else ""
                if len(line_snippet) > 120:
                    line_snippet = line_snippet[:117] + "..."

                prev_line = lines[line_no - 2] if line_no >= 2 else ""
                if is_ignored(line_snippet, prev_line, pair_id):
                    continue

                matched_vi_word = first_vi.group(0)
                findings.append(Finding(
                    category="3. Lẫn lộn tiếng Anh và tiếng Việt trong cùng một file",
                    file_rel=rel_path,
                    line_no=line_no,
                    matched_term=f"Lẫn '{en_name}' ({len(en_matches)} lần) và '{vi_name}' ({len(vi_matches)} lần)",
                    preferred_term=en_name,
                    context_snippet=line_snippet,
                    suggested_fix=f"Thống nhất 100% dùng thuật ngữ chuẩn '{en_name}' xuyên suốt file; thay thế `{matched_vi_word}` bằng `{en_name}`.",
                ))

    return findings


def generate_markdown_report(findings: list[Finding], scanned_files_count: int) -> str:
    """Sinh báo cáo markdown BAO-CAO-DUNG-LAN.md chuẩn hóa."""
    cat1 = [f for f in findings if f.category.startswith("1.")]
    cat2 = [f for f in findings if f.category.startswith("2.")]
    cat3 = [f for f in findings if f.category.startswith("3.")]

    # Thống kê theo thuật ngữ
    stats_by_term: dict[str, int] = {}
    for f in findings:
        key = f.preferred_term
        stats_by_term[key] = stats_by_term.get(key, 0) + 1

    lines = []
    lines.append("# Báo Cáo Rà Soát Dùng Lẫn Thuật Ngữ và Quy Chuẩn Văn Phong")
    lines.append("")
    lines.append("> **Chế độ kiểm tra**: Chạy khô (Dry run) — Chỉ đọc, KHÔNG sửa file nào.")
    lines.append(f"> **Tổng số file đã quét**: {scanned_files_count} file markdown/tài liệu.")
    lines.append(f"> **Tổng số vị trí phát hiện dùng lẫn/sai chuẩn**: {len(findings)} điểm.")
    lines.append(f"> - *Nhóm 1 (Cách gọi cũ của thuật ngữ đã chốt)*: {len(cat1)} vị trí.")
    lines.append(f"> - *Nhóm 2 (Mâu thuẫn khái niệm / phân cấp)*: {len(cat2)} vị trí.")
    lines.append(f"> - *Nhóm 3 (Lẫn tiếng Anh & tiếng Việt trong cùng file)*: {len(cat3)} vị trí.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Bảng Thống Kê Số Lượng Dùng Lẫn Theo Thuật Ngữ Chuẩn")
    lines.append("")
    lines.append("| STT | Thuật ngữ chuẩn quy định | Số chỗ dùng sai/dùng lẫn | Mức độ ưu tiên sửa | Căn cứ chuẩn |")
    lines.append("|:---:|:---|:---:|:---:|:---|")

    sorted_stats = sorted(stats_by_term.items(), key=lambda x: x[1], reverse=True)
    for idx, (term, count) in enumerate(sorted_stats, 1):
        prio = "Cao (P1)" if count >= 10 else ("Trung bình (P2)" if count >= 3 else "Thấp (P3)")
        lines.append(f"| {idx} | **{term}** | {count} | {prio} | `thuat-ngu-chuan-cong-ty.md`, `quy-chuan-da-chot.md` |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Chi Tiết Phát Hiện: Nhóm 1 - Cách Gọi Cũ Của Thuật Ngữ Đã Chốt")
    lines.append("")
    if not cat1:
        lines.append("*Không phát hiện vi phạm nhóm 1.*")
    else:
        lines.append("| File | Dòng | Đoạn trích vi phạm | Thuật ngữ chuẩn | Bản sửa đề xuất |")
        lines.append("|:---|:---:|:---|:---|:---|")
        for f in cat1:
            snippet_clean = f.context_snippet.replace("|", "\\|")
            lines.append(f"| `{f.file_rel}` | {f.line_no} | `{snippet_clean}` | **{f.preferred_term}** | {f.suggested_fix} |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. Chi Tiết Phát Hiện: Nhóm 2 - Hai Thuật Ngữ Khác Nhau Dùng Cho Cùng Khái Niệm")
    lines.append("")
    if not cat2:
        lines.append("*Không phát hiện vi phạm nhóm 2.*")
    else:
        lines.append("| File | Dòng | Đoạn trích vi phạm | Khái niệm chuẩn | Bản sửa đề xuất |")
        lines.append("|:---|:---:|:---|:---|:---|")
        for f in cat2:
            snippet_clean = f.context_snippet.replace("|", "\\|")
            lines.append(f"| `{f.file_rel}` | {f.line_no} | `{snippet_clean}` | **{f.preferred_term}** | {f.suggested_fix} |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. Chi Tiết Phát Hiện: Nhóm 3 - Lẫn Tiếng Anh và Tiếng Việt Trong Cùng Một File")
    lines.append("")
    if not cat3:
        lines.append("*Không phát hiện vi phạm nhóm 3.*")
    else:
        lines.append("| File | Dòng phát hiện | Cặp thuật ngữ lẫn lộn | Thuật ngữ chuẩn thống nhất | Bản sửa đề xuất |")
        lines.append("|:---|:---:|:---|:---|:---|")
        for f in cat3:
            snippet_clean = f.context_snippet.replace("|", "\\|")
            lines.append(f"| `{f.file_rel}` | {f.line_no} | {f.matched_term} | **{f.preferred_term}** | {f.suggested_fix} |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 5. Hướng Dẫn Khắc Phục và Kế Hoạch Chuẩn Hóa")
    lines.append("1. **Quy tắc trích dẫn lịch sử**: Đối với các tài liệu đối chiếu cũ cần giữ nguyên từ ngữ gốc của tài liệu nguồn (ví dụ trích dẫn R5, tài liệu đối chiếu), bổ sung comment `<!-- glossary-ignore: <id> <lý do> -->` ở dòng tương ứng để tránh bị cổng kiểm chặn.")
    lines.append("2. **Thống nhất ngôn ngữ**: Ưu tiên giữ nguyên tên thuật ngữ tiếng Anh chuẩn (`Business flow`, `Happy path`, `Happy case`, `Test Case`, `Test Scenario`, `User Story`, `Release Train`, `RTM`, `GATE 0`, `GATE 1`) thay vì dịch nửa vời hoặc dùng lẫn lộn song ngữ trong cùng một tài liệu.")
    lines.append("3. **Chuẩn hóa WBS**: Toàn bộ tài liệu quy trình và quản lý dự án phải ghi nhận cấu trúc `WBS 6 tầng (Russian Doll)` theo quyết định chốt ngày 28/11/2026, loại bỏ triệt để các tham chiếu WBS 4 tầng.")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Quét dùng lẫn thuật ngữ và rà văn phong (Dry run).")
    parser.add_argument("--output", "-o", default=None, help="Đường dẫn file đầu ra markdown.")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    gdt_root, agent_base_root = find_workspace_roots(script_dir)

    out_path = Path(args.output) if args.output else Path.cwd() / ".local" / "BAO-CAO-DUNG-LAN.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    files_to_scan = collect_scan_files(gdt_root, agent_base_root)
    all_findings: list[Finding] = []

    for rel_path, file_path in files_to_scan:
        file_findings = scan_file_content(rel_path, file_path)
        all_findings.extend(file_findings)

    report_content = generate_markdown_report(all_findings, len(files_to_scan))
    out_path.write_text(report_content, encoding="utf-8")

    print(f"Quét hoàn tất: {len(files_to_scan)} files, {len(all_findings)} vi phạm.")
    print(f"Đã xuất báo cáo tại: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
