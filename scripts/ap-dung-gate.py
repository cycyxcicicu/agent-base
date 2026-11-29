#!/usr/bin/env python3
"""scripts/ap-dung-gate.py

Cổng kiểm chứng thực tế việc áp dụng tri thức và kỹ năng (Real Evidence Knowledge & Skill Adherence Gate).
Hiện thực hóa cơ chế RAE (Retrieval-Invoked Actual-Use Effect) kết hợp đối chiếu 3 bên:
  1. Thẻ tác vụ (Task Card - khối "## Gói tri thức và skill (tự sinh)" từ G1) hoặc Bộ định tuyến Task.
  2. Nhật ký sử dụng tri thức khách quan (.local/knowledge-usage.jsonl hoặc .local/knowledge-push.jsonl).
  3. Ghi chú bàn giao (Handoff Note) với bằng chứng trích dẫn cụ thể (file, dòng, hành động) và giải trình.

Mã thoát (Exit code):
  0: Đạt toàn bộ cổng kiểm (hoặc có cảnh báo nhưng ở chế độ --warn-only).
  1: Vi phạm bằng chứng (thiếu tra cứu tri thức, chép tên skill không có bằng chứng, bỏ qua skill không giải thích).
  2: Lỗi tham số đầu vào hoặc không tìm thấy file.

Usage:
  python3 scripts/ap-dung-gate.py --card tasks/T-12.md --handoff docs/notes/inbox/T-12-dev.md
  python3 scripts/ap-dung-gate.py --task "tối ưu truy vấn N+1 JPA" --handoff docs/notes/inbox/T-50-dev.md
  python3 scripts/ap-dung-gate.py --card tasks/T-12.md --handoff docs/notes/inbox/T-12-dev.md --warn-only
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

PLACEHOLDER_RE = re.compile(
    r"\b(?:todo|fixme|xxx|chưa\s+áp\s+dụng|đang\s+cập\s+nhật|xem\s+sau|chưa\s+test|sẽ\s+làm\s+sau|bỏ\s+qua)\b",
    re.IGNORECASE,
)
FILE_LINE_RE = re.compile(
    r"([\w\.\-\/]+\.(?:java|py|ts|tsx|js|go|rs|sql|xml|json|md|ya?ml))(?:\s*#\s*L?\d+|\s*:\s*\d+)",
    re.IGNORECASE,
)
EXPLANATION_KEYWORDS_RE = re.compile(
    r"(?:lý\s*do|giải\s*trình|giải\s*thích|bỏ\s*qua|không\s*dùng|không\s*áp\s+dụng|miễn\s*trừ)",
    re.IGNORECASE,
)


def normalize_node_id(node_id: str) -> str:
    """Chuẩn hóa node ID để so sánh không phân biệt hoa thường và tiền tố namespace."""
    nid = node_id.strip().lower()
    if ":" in nid:
        return nid.split(":", 1)[1]
    return nid


def parse_frontmatter(content: str) -> Tuple[Dict[str, Any], str]:
    """
    Tách YAML Frontmatter và phần thân Markdown.
    Hỗ trợ cả YAML inline list `[a, b]` và multiline list.
    """
    meta: Dict[str, Any] = {}
    body = content

    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            raw_fm = parts[1]
            body = parts[2]
            lines = raw_fm.splitlines()
            current_list_key: Optional[str] = None

            for line in lines:
                line_stripped = line.strip()
                if not line_stripped or line_stripped.startswith("#"):
                    continue

                if line.startswith("  - ") or line.startswith("    - ") or (current_list_key and line_stripped.startswith("- ")):
                    val = line_stripped.lstrip("- ").strip().strip('"').strip("'")
                    if current_list_key:
                        meta.setdefault(current_list_key, []).append(val)
                    continue

                current_list_key = None
                if ":" in line_stripped:
                    k, v = line_stripped.split(":", 1)
                    k = k.strip().lower()
                    v = v.strip().strip('"').strip("'")

                    if not v:
                        current_list_key = k
                        meta[k] = []
                    elif k in ("skills", "skill"):
                        v_clean = v.strip("[]")
                        skills = [s.strip().strip('"').strip("'") for s in v_clean.split(",") if s.strip()]
                        meta["skills"] = skills
                    else:
                        meta[k] = v

    return meta, body


def extract_declared_skills(content: str) -> List[str]:
    """Trích xuất toàn bộ danh sách skill được tuyên bố trong note."""
    meta, body = parse_frontmatter(content)
    declared: List[str] = []

    fm_skills = meta.get("skills", [])
    if isinstance(fm_skills, list):
        declared.extend(fm_skills)
    elif isinstance(fm_skills, str) and fm_skills:
        declared.append(fm_skills)

    m_body = re.findall(
        r"(?:skill\s+(?:đã\s+chọn|áp\s+dụng)|kỹ\s+năng\s+(?:sử\s+dụng|áp\s+dụng))\s*[:=]\s*[`'\"]?([a-zA-Z0-9_\-]+)[`'\"]?",
        body,
        re.IGNORECASE,
    )
    for s in m_body:
        s_clean = s.strip()
        if s_clean and s_clean.lower() not in [x.lower() for x in declared]:
            declared.append(s_clean)

    return declared


def parse_card_block(card_text: str) -> Tuple[List[str], List[str]]:
    """
    Trích xuất danh sách node tri thức và skill từ khối
    '## Gói tri thức và skill (tự sinh)' trong Task Card.
    """
    m_block = re.search(
        r"##\s*Gói\s+tri\s+thức\s+và\s+skill\s*\(tự\s+sinh\)(.*?)(?=^##\s+|\Z)",
        card_text,
        re.DOTALL | re.MULTILINE | re.IGNORECASE,
    )
    if not m_block:
        return [], []

    block_text = m_block.group(1).strip()
    if "không có tri thức hoặc kỹ năng" in block_text.lower():
        return [], []

    required_nodes: List[str] = []
    required_skills: List[str] = []

    m_know = re.search(
        r"[-*]\s*Tri\s+thức\s*:(.*?)(?=[-*\s]+Kỹ\s+năng\s*:|\Z)",
        block_text,
        re.DOTALL | re.IGNORECASE,
    )
    if m_know:
        know_text = m_know.group(1)
        for line in know_text.splitlines():
            line = line.strip()
            if not line or not (line.startswith("-") or line.startswith("*")):
                continue
            m_id = re.search(r"`([^`]+)`", line)
            if m_id:
                val = m_id.group(1).strip()
                if val and val.lower() != "không có":
                    required_nodes.append(val)

    m_skill = re.search(
        r"[-*]\s*Kỹ\s+năng\s*:(.*?)(?=[-*\s]+Tri\s+thức\s*:|\Z)",
        block_text,
        re.DOTALL | re.IGNORECASE,
    )
    if m_skill:
        skill_text = m_skill.group(1)
        for line in skill_text.splitlines():
            line = line.strip()
            if not line or not (line.startswith("-") or line.startswith("*")):
                continue
            m_id = re.search(r"`([^`]+)`", line)
            if m_id:
                val = m_id.group(1).strip()
                if val and val.lower() != "không có":
                    required_skills.append(val)

    return required_nodes, required_skills


def load_usage_log(log_path: Path) -> Set[str]:
    """Đọc file nhật ký tra cứu/đẩy tri thức và thu thập các ID node đã tra."""
    logged_nodes: Set[str] = set()
    if not log_path.is_file():
        return logged_nodes

    try:
        lines = log_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
            except Exception:
                continue

            for field in ("hits", "related", "nodes", "pushed_nodes"):
                val = data.get(field)
                if isinstance(val, list):
                    for item in val:
                        if isinstance(item, str):
                            logged_nodes.add(item.strip())
                            logged_nodes.add(item.strip().lower())
                            logged_nodes.add(normalize_node_id(item))
            if "node_id" in data and isinstance(data["node_id"], str):
                logged_nodes.add(data["node_id"].strip())
                logged_nodes.add(data["node_id"].strip().lower())
                logged_nodes.add(normalize_node_id(data["node_id"]))
    except Exception:
        pass

    return logged_nodes


def check_skill_explanation(body: str, skill_name: str) -> Tuple[bool, str]:
    """Kiểm tra xem note có giải trình lý do không áp dụng skill hay không."""
    s_norm = skill_name.strip().lower()

    lines = body.splitlines()
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        if EXPLANATION_KEYWORDS_RE.search(line_clean) and s_norm in line_clean.lower():
            reason = line_clean
            if len(reason) >= 15 and not PLACEHOLDER_RE.search(reason):
                return True, reason

    m_sec = re.search(
        r"##\s*(?:giải\s*trình|lý\s*do\s*không\s*dùng|bỏ\s*qua\s*kỹ\s*năng|skill\s*omission)(.*?)(?=^##\s+|\Z)",
        body,
        re.DOTALL | re.IGNORECASE | re.MULTILINE,
    )
    if m_sec:
        sec_text = m_sec.group(1).strip()
        if s_norm in sec_text.lower() and len(sec_text) >= 20 and not PLACEHOLDER_RE.search(sec_text):
            return True, sec_text

    return False, ""


def find_proof_text(body: str) -> str:
    """Trích xuất khối nội dung bằng chứng áp dụng kỹ năng/tri thức."""
    m = re.search(
        r"##\s*(?:bằng\s*chứng\s*áp\s*dụng\s*(?:kỹ\s*năng|tri\s*thức)?|skill\s*(?:proof|adherence|evidence)|checklist\s*đã\s*tuân\s*thủ)(.*?)(?=^##\s+|\Z)",
        body,
        re.DOTALL | re.IGNORECASE | re.MULTILINE,
    )
    if m:
        return m.group(1).strip()
    return ""


def audit_adherence(
    handoff_text: str,
    required_nodes: List[str],
    required_skills: List[str],
    logged_nodes: Set[str],
    project_root: Optional[Path] = None,
) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Hàm lõi kiểm chứng tính thực chứng của việc áp dụng tri thức & kỹ năng.
    Trả về (is_valid, errors, details).
    """
    errors: List[str] = []
    details: Dict[str, Any] = {
        "required_nodes": required_nodes,
        "required_skills": required_skills,
        "checked_nodes_ok": [],
        "checked_skills_ok": [],
        "omitted_skills_explained": [],
    }

    _, body = parse_frontmatter(handoff_text)
    declared_skills = extract_declared_skills(handoff_text)
    proof_text = find_proof_text(body)

    # BƯỚC 1: KIỂM CHỨNG TRI THỨC
    for node in required_nodes:
        node_clean = node.strip()
        norm_id = normalize_node_id(node_clean)

        is_logged = (node_clean in logged_nodes) or (norm_id in logged_nodes)
        if not is_logged:
            errors.append(
                f"Thiếu tra cứu tri thức: Nút '{node_clean}' nằm trong danh sách yêu cầu nhưng không có dấu vết trong nhật ký sử dụng (.local/knowledge-usage.jsonl)."
            )
        else:
            details["checked_nodes_ok"].append(node_clean)
            if (norm_id not in body.lower()) and (node_clean.lower() not in body.lower()):
                errors.append(
                    f"Thiếu bằng chứng áp dụng tri thức: Nút '{node_clean}' đã được tra cứu nhưng không được trích dẫn hoặc nêu bài học/quy tắc áp dụng trong Handoff Note."
                )

    # BƯỚC 2: KIỂM CHỨNG KỸ NĂNG KHUYẾN NGHỊ / YÊU CẦU
    declared_lower = {s.lower(): s for s in declared_skills}

    for req_s in required_skills:
        req_norm = req_s.strip().lower()
        if req_norm not in declared_lower:
            has_exp, reason = check_skill_explanation(body, req_s)
            if has_exp:
                details["omitted_skills_explained"].append({"skill": req_s, "reason": reason})
            else:
                errors.append(
                    f"Skill khuyến nghị '{req_s}' không được áp dụng và không có giải trình lý do trong Handoff Note."
                )

    # BƯỚC 3: KIỂM CHỨNG BẰNG CHỨNG THỰC CHẤT CỦA SKILL ĐÃ CHỌN
    if declared_skills:
        if not proof_text or len(proof_text) < 15:
            errors.append(
                f"Khai báo áp dụng skills {declared_skills} nhưng thiếu mục '## Bằng chứng áp dụng kỹ năng' (hoặc '## Checklist đã tuân thủ') hoặc nội dung quá sơ sài."
            )
        else:
            if PLACEHOLDER_RE.search(proof_text):
                errors.append("Mục bằng chứng áp dụng kỹ năng chứa từ khóa né tránh / placeholder (TODO/FIXME/chưa test).")

            file_matches = FILE_LINE_RE.findall(proof_text)
            if not file_matches:
                errors.append(
                    "Bằng chứng kỹ năng thiếu trích dẫn file và dòng code cụ thể đã áp dụng quy tắc (ví dụ: `OrderController.java#L35` hoặc `001-init.sql:12`)."
                )
            elif project_root and project_root.is_dir():
                for cited_file in file_matches:
                    fpath = project_root / cited_file
                    if not fpath.is_file() and not cited_file.startswith("http"):
                        pass

            for sk in declared_skills:
                sk_clean = sk.strip()
                if sk_clean.lower() not in proof_text.lower() and sk_clean.lower() not in body.lower():
                    errors.append(f"Không tìm thấy bằng chứng giải trình cụ thể cho skill '{sk_clean}'.")
                else:
                    details["checked_skills_ok"].append(sk_clean)

    is_valid = len(errors) == 0
    return is_valid, errors, details


def _call_hook_module(mod: Any, task_desc: str, root: Optional[Path]) -> Optional[Tuple[List[str], List[str]]]:
    """
    Gọi hàm công khai ổn định của knowledge-hook (`resolve_task_requirements`).
    Chỉ fallback sang `suggest` khi gặp hook bản cũ chưa có `resolve_task_requirements`.
    """
    if hasattr(mod, "resolve_task_requirements"):
        nodes, skills = mod.resolve_task_requirements(task_desc, root=root)
        return list(nodes), list(skills)

    if hasattr(mod, "suggest"):
        try:
            res = mod.suggest(task_desc, root=root, bypass_dedup=True)
        except TypeError:
            try:
                res = mod.suggest(task_desc, root=root)
            except TypeError:
                res = mod.suggest(task_desc)

        if isinstance(res, dict):
            nodes = [n["id"] for n in res.get("nodes", []) if isinstance(n, dict) and "id" in n]
            skills = [s["name"] for s in res.get("skills", []) if isinstance(s, dict) and "name" in s]
            return nodes, skills
        if isinstance(res, (list, tuple)):
            nodes = [item[0] for item in res if isinstance(item, (list, tuple)) and item]
            return nodes, []

    return None


def resolve_requirements_from_task(
    task_desc: str,
    root: Optional[Path] = None,
    hook_module: Optional[Any] = None,
) -> Tuple[List[str], List[str]]:
    """
    Xác định tri thức và kỹ năng cần thiết dựa trên mô tả task.
    Ưu tiên gọi hàm công khai `resolve_task_requirements` của `knowledge-hook.py`.
    """
    if hook_module is not None:
        try:
            out = _call_hook_module(hook_module, task_desc, root)
            if out is not None:
                return out
        except Exception:
            pass

    search_paths: List[Path] = []
    if root:
        search_paths.append(root / "scripts" / "knowledge-hook.py")

    for env_name in ("AGENT_BASE_DIR", "AGENT_BASE_ROOT"):
        env_val = os.environ.get(env_name)
        if env_val:
            search_paths.append(Path(env_val).expanduser().resolve() / "scripts" / "knowledge-hook.py")

    search_paths.append(Path(__file__).resolve().parent / "knowledge-hook.py")
    search_paths.append(Path.cwd() / "scripts" / "knowledge-hook.py")
    search_paths.append(Path.home() / "Documents" / "agent-base" / "scripts" / "knowledge-hook.py")

    for hook_path in search_paths:
        if hook_path.is_file():
            try:
                spec = importlib.util.spec_from_file_location("knowledge_hook", str(hook_path))
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                out = _call_hook_module(mod, task_desc, root)
                if out is not None:
                    return out
            except Exception:
                pass

    # Fallback heuristic nhẹ nếu chạy độc lập
    nodes: List[str] = []
    skills: List[str] = []
    t_lower = task_desc.lower()

    if any(k in t_lower for k in ("liquibase", "changeset", "migration", "database schema")):
        skills.append("liquibase-gdt")
        nodes.append("Design:chuan-sql-va-loi")

    if any(k in t_lower for k in ("jpa", "hibernate", "n+1", "entity")):
        skills.append("jpa-patterns")

    if any(k in t_lower for k in ("sơ đồ", "drawio", "ve-so-do", "diagram", "so do")):
        skills.append("diagram-design")
        nodes.append("quy-trinh-ve-so-do-bang-json")

    return nodes, skills


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ap-dung-gate: Cổng kiểm chứng thực tế việc nạp tri thức và áp dụng kỹ năng (Anti-Hallucination & Evidence Gate)"
    )
    parser.add_argument("--card", default=None, help="Đường dẫn file Task Card (chứa khối '## Gói tri thức và skill (tự sinh)')")
    parser.add_argument("--task", default=None, help="Mô tả nhiệm vụ (dùng để tính toán nếu không dùng --card)")
    parser.add_argument("--handoff", "--note", dest="handoff", required=True, help="Đường dẫn file Handoff Note cần kiểm tra")
    parser.add_argument("--usage-log", default=None, help="Đường dẫn file nhật ký sử dụng tri thức (.local/knowledge-usage.jsonl)")
    parser.add_argument("--root", default=None, help="Thư mục gốc của dự án")
    parser.add_argument("--warn-only", action="store_true", help="Chế độ chỉ cảnh báo: in lỗi nhưng luôn thoát mã 0")

    args = parser.parse_args()

    project_root = Path(args.root).resolve() if args.root else Path.cwd().resolve()

    handoff_path = Path(args.handoff)
    if not handoff_path.is_file():
        if (project_root / handoff_path).is_file():
            handoff_path = project_root / handoff_path
        else:
            sys.stderr.write(f"❌ Lỗi: File Handoff Note không tồn tại: {args.handoff}\n")
            return 2

    try:
        handoff_text = handoff_path.read_text(encoding="utf-8")
    except Exception as exc:
        sys.stderr.write(f"❌ Lỗi: Không thể đọc file Handoff Note: {exc}\n")
        return 2

    required_nodes: List[str] = []
    required_skills: List[str] = []

    if args.card:
        card_path = Path(args.card)
        if not card_path.is_file() and (project_root / card_path).is_file():
            card_path = project_root / card_path

        if not card_path.is_file():
            sys.stderr.write(f"❌ Lỗi: File Task Card không tồn tại: {args.card}\n")
            return 2

        card_text = card_path.read_text(encoding="utf-8")
        required_nodes, required_skills = parse_card_block(card_text)

        if not required_nodes and not required_skills:
            task_desc = args.task if args.task else card_text[:2500]
            required_nodes, required_skills = resolve_requirements_from_task(task_desc, root=project_root)
    elif args.task:
        required_nodes, required_skills = resolve_requirements_from_task(args.task, root=project_root)
    else:
        sys.stderr.write("❌ Lỗi: Cần cung cấp ít nhất một trong hai tham số: --card <file> hoặc --task '<mô tả>'.\n")
        return 2

    usage_log_path = None
    if args.usage_log:
        usage_log_path = Path(args.usage_log)
    else:
        candidates: List[Path] = []
        state_dir_env = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
        if state_dir_env:
            sdir = Path(state_dir_env).expanduser().resolve()
            candidates.extend([sdir / "knowledge-usage.jsonl", sdir / "knowledge-push.jsonl"])
        candidates.extend([
            project_root / ".local" / "knowledge-usage.jsonl",
            project_root / ".local" / "knowledge-push.jsonl",
            Path.cwd() / ".local" / "knowledge-usage.jsonl",
            Path.home() / "Documents" / "agent-base" / ".local" / "knowledge-usage.jsonl",
        ])
        for c in candidates:
            if c.is_file():
                usage_log_path = c
                break

    logged_nodes = load_usage_log(usage_log_path) if usage_log_path else set()

    ok, errors, details = audit_adherence(
        handoff_text=handoff_text,
        required_nodes=required_nodes,
        required_skills=required_skills,
        logged_nodes=logged_nodes,
        project_root=project_root,
    )

    print("=" * 65)
    print("📋 CỔNG KIỂM CHỨNG ÁP DỤNG TRI THỨC VÀ KỸ NĂNG (AP-DUNG-GATE)")
    print("=" * 65)
    print(f"• Handoff Note   : {handoff_path}")
    if args.card:
        print(f"• Task Card      : {args.card}")
    if args.task:
        print(f"• Task Desc      : {args.task}")
    print(f"• Tri thức cần tra: {required_nodes if required_nodes else '(không bắt buộc)'}")
    print(f"• Skill yêu cầu  : {required_skills if required_skills else '(không bắt buộc)'}")
    print(f"• Nhật ký tra cứu: {usage_log_path if usage_log_path and usage_log_path.is_file() else '(chưa có hoặc không tìm thấy)'}")
    print("-" * 65)

    if ok:
        print("✅ KẾT QUẢ: ĐẠT (PASS) - Đầy đủ bằng chứng thực tế áp dụng tri thức & kỹ năng.")
        if details.get("checked_nodes_ok"):
            print(f"  - Tri thức đã xác minh tra cứu & áp dụng: {details['checked_nodes_ok']}")
        if details.get("checked_skills_ok"):
            print(f"  - Kỹ năng đã có bằng chứng dòng code: {details['checked_skills_ok']}")
        if details.get("omitted_skills_explained"):
            print("  - Kỹ năng được miễn trừ có giải trình hợp lệ:")
            for item in details["omitted_skills_explained"]:
                print(f"    + [{item['skill']}]: {item['reason']}")
        return 0
    else:
        if args.warn_only:
            print("⚠️ CẢNH BÁO (WARN-ONLY): Phát hiện thiếu bằng chứng nhưng bỏ qua theo cờ --warn-only:")
            for err in errors:
                print(f"  - {err}")
            return 0
        else:
            print("❌ KẾT QUẢ: KHÔNG ĐẠT (FAIL) - Vi phạm yêu cầu áp dụng tri thức và kỹ năng:")
            for err in errors:
                print(f"  - {err}")
            return 1


if __name__ == "__main__":
    sys.exit(main())
