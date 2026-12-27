#!/usr/bin/env python3
"""scripts/session-map.py

Hook SessionStart nạp bản đồ ngữ cảnh đầu phiên cho AI Agent (Claude Code / Antigravity).
Tách rõ `hub_root` (agent-base) và `project_root` (dự án đang làm việc), dưới 1.500 tokens:
- Vai hiện tại (.local/role) kèm `skills_bat_buoc`, `writing_audience`, `vung_doc` từ hub.
- Tài liệu dự án hiện tại (PROJECT.md, DOC-INDEX.json, ban-do-tai-lieu.md, PROJECT-NOTES.md) + Cite-or-Abstain.
- Đường tra cứu tri thức JIT, bảng skill theo loại việc và quy tắc cứng tóm tắt.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple

try:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HUB_ROOT = Path(__file__).resolve().parent.parent
MAX_OUTPUT_CHARS = 9500
MAX_TOKEN_BUDGET = 1500

TASK_TYPE_MAPPING = (
    ("Sửa lỗi nhỏ / Fast-Path (1 chức năng Leaf)",("Miễn trừ skill thừa",), "Bóc anchor -> sửa -> test xanh < 5 phút"),
    ("Thiết kế & Triển khai REST API", ("api-design", "springboot-patterns"), "Resource naming, status codes, DTO, pagination"),
    ("DB & Liquibase Migration", ("database-migrations", "postgres-patterns"), "Author ducnvh, expand-contract, N+1 query"),
    ("Vẽ sơ đồ kiến trúc & luồng dữ liệu", ("ve-so-do-gdt", "archify"), "Viết <tên>.spec.json -> python3 ve-so-do.py"),
    ("Frontend & Giao diện", ("ui-ux-pro-max", "fixing-accessibility"), "Chống slop, WCAG a11y, kiểm CDP/browser"),
    ("Kiểm thử TDD / ATDD", ("springboot-tdd", "e2e-testing", "test-value"), "Red -> Green -> Refactor, kiểm tra thực chất"),
    ("Code Review & Bảo mật", ("open-code-review", "cso"), "Độc lập ngữ cảnh, bỏ nits, rà trunk & OWASP"),
    ("Tài liệu cho người đọc", ("in-your-own-words", "humanizer"), "Cite-or-Abstain, văn tự nhiên, đúng Diátaxis"),
)


def estimate_tokens(text: str) -> int:
    """Ước lượng bảo thủ token tiếng Việt/tiếng Anh: max(bytes/3, words*1.3)."""
    if not text:
        return 0
    b_len = len(text.encode("utf-8"))
    w_len = len(text.split())
    return max(math.ceil(b_len / 3), math.ceil(w_len * 1.3))


def resolve_project_root(cli_root: Optional[str] = None, hook_cwd: Optional[str] = None) -> Path:
    """Xác định thư mục gốc làm việc của dự án hiện tại."""
    for cand in (cli_root, hook_cwd, os.environ.get("CLAUDE_PROJECT_DIR"), os.environ.get("AGENT_BASE_DIR")):
        if cand:
            p = Path(cand).expanduser().resolve()
            if p.is_dir():
                return p
    return Path.cwd().resolve()


def read_current_role(root_dir: Path) -> Tuple[str, bool]:
    """Đọc vai trò hiện tại từ .local/role (hoặc thư mục cha). Trả về (role_name, is_set)."""
    candidates = [root_dir / ".local" / "role", root_dir.parent / ".local" / "role"]
    env_state = os.environ.get("AGENT_BASE_STATE_DIR", "").strip()
    if env_state:
        candidates.insert(0, Path(env_state).expanduser().resolve() / "role")
    for role_file in candidates:
        if not role_file.is_file():
            continue
        try:
            lines = role_file.read_text(encoding="utf-8").strip().splitlines()
        except Exception:
            continue
        if lines and lines[0].strip():
            return lines[0].strip(), True
    return "chưa chọn vai", False


def _load_role_profile(role: str, is_role_set: bool) -> str:
    """Đọc skills_bat_buoc, writing_audience, vung_doc của vai từ hub_root/agents/quyen-theo-vai.json."""
    if not is_role_set:
        return ""
    cfg_path = HUB_ROOT / "agents" / "quyen-theo-vai.json"
    if not cfg_path.is_file():
        return ""
    try:
        roles = json.loads(cfg_path.read_text(encoding="utf-8")).get("roles", {})
    except Exception:
        return ""
    rcfg = roles.get(role)
    if not isinstance(rcfg, dict):
        return ""
    req_skills = ", ".join(f"`{s}`" for s in (rcfg.get("skills_bat_buoc") or [])[:5]) or "*(chưa khai)*"
    audience = rcfg.get("writing_audience") or "mixed"
    zones = ", ".join(rcfg.get("vung_doc") or [])
    zone_txt = zones if len(zones) <= 90 else zones[:87] + "..."
    return f"> **Hồ sơ vai:** Audience=`{audience}` | Skills bắt buộc: {req_skills} | Vùng đọc: `{zone_txt or '*'}`"


def _detect_project_docs_section(project_root: Path) -> str:
    """Phát hiện tài liệu dự án hiện tại trên project_root và chèn quy tắc Cite-or-Abstain."""
    doc_candidates = (
        ("PROJECT.md", "PROJECT.md"),
        ("DOC-INDEX", "doc/DOC-INDEX.json"),
        ("DOC-INDEX", "docs/DOC-INDEX.json"),
        ("Bản đồ tài liệu", "doc/ban-do-tai-lieu.md"),
        ("Bản đồ tài liệu", "docs/ban-do-tai-lieu.md"),
        ("Sổ tay dự án", "doc/notes/PROJECT-NOTES.md"),
        ("Sổ tay dự án", "docs/PROJECT-NOTES.md"),
    )
    found: List[str] = []
    seen_labels = set()
    for label, rel in doc_candidates:
        if label not in seen_labels and (project_root / rel).is_file():
            found.append(f"`{rel}`")
            seen_labels.add(label)
    docs_line = ", ".join(found) if found else "*(chưa có DOC-INDEX/PROJECT.md tại thư mục gốc)*"
    return (
        "## Tài liệu dự án hiện tại\n"
        f"- **Tài liệu phát hiện (`{project_root.name}`):** {docs_line}\n"
        "- **Tra cứu Active Source:** `python3 scripts/tim-tai-lieu.py -q \"<từ khóa>\"` | `python3 scripts/doc-preflight.py --root . --uc <UC>`\n"
        "- **Luật `Cite-or-Abstain`:** Mọi khẳng định nghiệp vụ phải trích `file:dòng` từ tài liệu Active; thiếu nguồn thì dừng hỏi."
    )


def discover_available_skills(root_dir: Path) -> List[str]:
    """Quét danh sách các skill có sẵn trong kho dự án, hub và ~/.agents/skills."""
    dirs = [
        root_dir / ".agents" / "skills",
        root_dir / "skills",
        Path.home() / ".agents" / "skills",
        HUB_ROOT / ".agents" / "skills",
    ]
    found = set()
    for d in dirs:
        if not d.is_dir():
            continue
        for item in d.iterdir():
            if item.is_dir() and not item.name.startswith(".") and (item / "SKILL.md").is_file():
                found.add(item.name)
    return sorted(found)


def build_skills_by_task_type_table(available_skills: List[str]) -> str:
    """Tạo bảng tra cứu kỹ năng bắt buộc theo loại việc."""
    avail_set = set(available_skills)
    lines = ["| Loại việc | Kỹ năng bắt buộc / Khuyến nghị | Trọng tâm |", "|---|---|---|"]
    for task_type, skills, focus in TASK_TYPE_MAPPING:
        tags = [f"`{s}`" if (s in avail_set or s.startswith("Miễn trừ")) else f"`{s}`*" for s in skills]
        lines.append(f"| **{task_type}** | {', '.join(tags)} | {focus} |")
    return "\n".join(lines)


def generate_session_map(root_dir: Path) -> str:
    """Sinh nội dung bản đồ ngữ cảnh đầu phiên (gọn dưới 1.500 tokens)."""
    role, is_role_set = read_current_role(root_dir)
    effective_role = role if is_role_set else "dev"
    available_skills = discover_available_skills(root_dir)
    skills_table = build_skills_by_task_type_table(available_skills)
    role_status = f"`{role}`" if is_role_set else "`dev` *(mặc định làm thẳng — chưa đặt `.local/role`)*"
    profile_line = _load_role_profile(effective_role, True)
    project_docs_block = _detect_project_docs_section(root_dir)
    q_role = effective_role
    parts = [
        "# 🗺️ BẢN ĐỒ ĐIỀU PHỐI ĐẦU PHIÊN (SESSION MAP)",
        f"> **Vai trò hiện tại:** {role_status} | **Hub:** `{HUB_ROOT.name}` | **Ngân sách:** ≤ 1.500 tokens",
    ]
    if profile_line:
        parts.append(profile_line)
    if effective_role == "lead":
        parts.append(
            "> **Cơ chế Lead (bắt buộc):** Chỉ điều phối, KHÔNG tự gọi `Edit`/`Write` ngoài `tasks/**`. "
            "Khi cần sửa code/tài liệu, **tự động giao ngay** qua `Agent(subagent_type='<vai>', ...)` (Claude) "
            "hoặc `invoke_subagent(TypeName='<vai>', ...)` (Antigravity); KHÔNG dừng hỏi người dùng và KHÔNG gợi ý `chon-vai.py`."
        )
    parts.extend([
        project_docs_block,
        "## 1. Đường Lấy Tri Thức & Tra Cứu Chuẩn\n"
        f"- Tri thức JIT: `python3 scripts/knowledge.py query -q \"<từ khóa>\" --role {q_role}` | `knowledge.py section -f <file.md> -s \"<mục>\"`\n"
        "- Đọc đoạn: `python3 scripts/lay-doan.py <đường-dẫn:dòng-đầu-dòng-cuối>`\n"
        "- XERJ AST: `prefix=\"gdt\"` (dự án gdt), `prefix=\"agentbase\"` (hub); text UI: `python3 scripts/safe-search.py -q \"<chuỗi>\" -d <dir>`",
        f"## 2. Kỹ Năng Theo Loại Việc\n{skills_table}",
        "## 3. Quy Tắc Cứng Tóm Tắt\n"
        "- ⚡ **Fast-Path Tự Động**: Fix bug / sửa cục bộ 1 chức năng Leaf -> miễn card/doc, sửa & test xanh < 5 phút.\n"
        "- 🛡️ **Bảo Mật Bắt Buộc**: Cấm đọc/ghi/commit `.env*`, token, khoá, mật khẩu.\n"
        "- 🚫 **Khóa Lệnh Nguy Hiểm**: Cấm `git push` nhánh chung; cấm `grep`/`find`/`cat` (dùng `read_file`/`safe-search`/`xerj`).\n"
        "- 📐 **Sơ Đồ Bắt Buộc JSON-First**: `<tên>.spec.json` -> `python3 scripts/ve-so-do.py <spec>`.\n"
        "- 🧪 **Bằng Chứng Thật**: Chạy test & `verify-gate.py` trước khi báo xong.",
    ])
    return "\n\n".join(parts).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Hook SessionStart sinh bản đồ đầu phiên dưới 1.500 token.")
    parser.add_argument("--root", type=str, default=None, help="Thư mục gốc làm việc.")
    parser.add_argument("--plain", action="store_true", help="Xuất dạng text thuần thay vì JSON hook.")
    parser.add_argument("--engine", default="auto", choices=("auto", "claude", "antigravity"), help="Định dạng đầu ra.")
    args = parser.parse_args()

    hook_input: Dict[str, Any] = {}
    if not sys.stdin.isatty():
        try:
            raw_in = sys.stdin.read()
            hook_input = json.loads(raw_in) if raw_in.strip() else {}
        except Exception:
            hook_input = {}

    ws_paths = hook_input.get("workspacePaths") if isinstance(hook_input.get("workspacePaths"), list) else []
    hook_cwd = hook_input.get("cwd") or (ws_paths[0] if ws_paths else None)
    root_dir = resolve_project_root(args.root, hook_cwd)

    session_map_text = generate_session_map(root_dir)
    if len(session_map_text) > MAX_OUTPUT_CHARS:
        session_map_text = session_map_text[:MAX_OUTPUT_CHARS] + "\n\n...(Rút gọn theo ngân sách)."

    if args.plain:
        print(session_map_text)
        return 0
    is_agy = (args.engine == "antigravity") or (args.engine == "auto" and ("conversationId" in hook_input or "workspacePaths" in hook_input))
    if is_agy:
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": session_map_text}}]}, ensure_ascii=False))
        return 0
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": session_map_text}}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
