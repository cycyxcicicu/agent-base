#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/session-map.py

Hook SessionStart nạp bản đồ ngữ cảnh đầu phiên cho AI Agent (Claude Code / Antigravity).
Tuân thủ đặc tả G20:
- Dung lượng dưới 1.500 token, dưới trần cứng 10.000 ký tự của hook.
- Hiển thị vai hiện tại (đọc từ .local/role, nếu không có thì "chưa chọn vai").
- Hướng dẫn cách tìm tri thức bằng lệnh cụ thể (knowledge.py, lay-doan.py, XERJ prefix gdt / agentbase).
- Bảng danh sách skill bắt buộc theo loại việc (đọc từ .agents/skills/ và phân loại việc chuẩn).
- Tóm tắt các quy tắc cứng ngắn gọn, súc tích.
- Định dạng xuất JSON chuẩn hook SessionStart: hookSpecificOutput.additionalContext.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional

try:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

MAX_OUTPUT_CHARS = 9500  # Dưới trần 10.000 ký tự của hook
MAX_TOKEN_BUDGET = 1500  # Ngân sách mục tiêu theo G20


def estimate_tokens(text: str) -> int:
    """Ước lượng bảo thủ token tiếng Việt/tiếng Anh: max(bytes/3, words*1.3)."""
    if not text:
        return 0
    b_len = len(text.encode("utf-8"))
    w_len = len(text.split())
    return max(math.ceil(b_len / 3), math.ceil(w_len * 1.3))


def resolve_project_root(cli_root: Optional[str] = None, hook_cwd: Optional[str] = None) -> Path:
    """Xác định thư mục gốc làm việc."""
    if cli_root:
        p = Path(cli_root).expanduser().resolve()
        if p.is_dir():
            return p

    if hook_cwd:
        p = Path(hook_cwd).expanduser().resolve()
        if p.is_dir():
            return p

    env_root = os.environ.get("AGENT_BASE_DIR") or os.environ.get("CLAUDE_PROJECT_DIR")
    if env_root:
        p = Path(env_root).expanduser().resolve()
        if p.is_dir():
            return p

    return Path.cwd().resolve()


def read_current_role(root_dir: Path) -> Tuple[str, bool]:
    """Đọc vai trò hiện tại từ .local/role. Trả về (role_name, is_set)."""
    role_file = root_dir / ".local" / "role"
    if not role_file.is_file():
        # Thử tìm ở thư mục cha nếu đang ở thư mục con
        role_file = root_dir.parent / ".local" / "role"

    if role_file.is_file():
        try:
            content = role_file.read_text(encoding="utf-8").strip()
            if content:
                # Lấy dòng đầu tiên nếu có nhiều dòng
                first_line = content.splitlines()[0].strip()
                return first_line, True
        except Exception:
            pass

    return "chưa chọn vai", False


def discover_available_skills(root_dir: Path) -> List[str]:
    """Quét danh sách các skill có sẵn trong kho dự án và ~/.agents/skills."""
    dirs_to_check = [
        root_dir / ".agents" / "skills",
        root_dir / "skills",
        Path.home() / ".agents" / "skills",
        Path.home() / "Documents" / "agent-base" / ".agents" / "skills",
    ]

    found_skills = set()
    for d in dirs_to_check:
        if d.is_dir():
            for item in d.iterdir():
                if item.is_dir() and not item.name.startswith("."):
                    if (item / "SKILL.md").is_file():
                        found_skills.add(item.name)

    return sorted(list(found_skills))


def build_skills_by_task_type_table(available_skills: List[str]) -> str:
    """Tạo bảng tra cứu kỹ năng bắt buộc theo loại việc."""
    avail_set = set(available_skills)

    # Bảng phân loại chuẩn theo G14 và quy trình dự án
    TASK_TYPE_MAPPING = [
        ("Sửa lỗi nhỏ / Fast-Path (≤ 2 file Leaf)", "Miễn trừ skill thừa", "Tự động kích hoạt: bóc anchor, sửa và test xanh < 5 phút"),
        ("Thiết kế & Triển khai REST API", "api-design, springboot-patterns", "Resource naming, status codes, DTO, pagination"),
        ("Cơ sở dữ liệu & Liquibase Migration", "database-migrations, mysql-patterns, jpa-patterns", "Author ducnvh, expand-contract, N+1 query, changeset mới"),
        ("Vẽ sơ đồ kiến trúc & luồng dữ liệu", "ve-so-do-gdt, archify", "Bắt buộc viết <tên>.spec.json trước -> python3 ve-so-do.py"),
        ("Frontend & Giao diện người dùng", "design-taste-frontend, fixing-accessibility", "Giao diện không mẫu slop, WCAG a11y, kiểm bằng CDP/browser"),
        ("Kiểm thử TDD / ATDD", "springboot-tdd, e2e-testing, tdd-workflow", "Viết test trước (Red -> Green -> Refactor), Testcontainers"),
        ("Rà soát mã nguồn & Code Review", "caveman-review, review-changes, open-code-review", "Độc lập ngữ cảnh, bỏ nits, tập trung trunk logic & side-effects"),
        ("Tái cấu trúc / Refactoring an toàn", "refactor-safely, codebase-design, simplify-codebase", "Deep module, bảo toàn 100% logic biên & hành vi cũ"),
    ]

    lines = [
        "| Loại việc | Kỹ năng bắt buộc / Khuyến nghị | Trọng tâm quy chuẩn |",
        "|---|---|---|",
    ]

    for task_type, skill_str, focus in TASK_TYPE_MAPPING:
        # Kiểm tra trạng thái tồn tại của skill
        skill_items = [s.strip() for s in skill_str.split(",")]
        checked_skills = []
        for s in skill_items:
            if s in avail_set or s.startswith("Miễn trừ"):
                checked_skills.append(f"`{s}`")
            else:
                checked_skills.append(f"`{s}` *(khuyến nghị)*")
        lines.append(f"| **{task_type}** | {', '.join(checked_skills)} | {focus} |")

    return "\n".join(lines)


def generate_session_map(root_dir: Path) -> str:
    """Sinh nội dung bản đồ ngữ cảnh đầu phiên."""
    role, is_role_set = read_current_role(root_dir)
    available_skills = discover_available_skills(root_dir)
    skills_table = build_skills_by_task_type_table(available_skills)

    role_status_str = f"`{role}`" if is_role_set else f"**{role}** *(Gợi ý: chạy `python3 scripts/knowledge.py role --set <vai>`)*"

    content = rf"""# 🗺️ BẢN ĐỒ ĐIỀU PHỐI ĐẦU PHIÊN (SESSION MAP)

> **Vai trò phiên hiện tại:** {role_status_str}  
> **Ngân sách tối đa:** ≤ 1.500 tokens (Thông tin định hướng JIT, không gây phình ngữ cảnh)

---

## 1. Đường Lấy Tri Thức & Tra Cứu Chuẩn (Một Đường Duy Nhất)
1. **Tra cứu tri thức JIT (Gợi ý Top nút & mục):**
   ```bash
   python3 scripts/knowledge.py query -q "<từ khóa>" --role {role if is_role_set else "dev"}
   ```
2. **Đọc đúng một mục cụ thể (Section):**
   ```bash
   python3 scripts/knowledge.py section -f <đường-dẫn-file.md> -s "<tiêu đề mục>"
   ```
3. **Đọc đúng dải dòng từ đĩa (Tránh đọc cả file lớn):**
   ```bash
   python3 scripts/lay-doan.py <đường-dẫn:dòng-đầu-dòng-cuối>
   # Ví dụ: python3 scripts/lay-doan.py agents/knowledge/quy-trinh/quy-trinh-13-buoc-tdd.md:45-80
   ```
4. **Tra cứu AST & Ký hiệu mã nguồn (XERJ MCP):**
   - Dự án `gdt-workspace` (mã nguồn, docs nghiệp vụ): `xerj_search` / `xerj_def` với **`prefix="gdt"`**.
   - Hệ tri thức `agent-base` (quy trình, protocols, patterns): `xerj_search` với **`prefix="agentbase"`**.
   - Tìm text nhãn UI / chuỗi i18n: `python3 scripts/safe-search.py -q "<chuỗi>" -d <thư-mục>`.

---

## 2. Danh Sách Kỹ Năng (Skills) Bắt Buộc Theo Loại Việc
{skills_table}

---

## 3. Quy Tắc Cứng Tóm Tắt (Hard Gates Summary)
- ⚡ **Fast-Path Tự Động**: Fix bug / Sửa $\le 2$ file Leaf $\rightarrow$ Miễn đọc card/doc; bóc mỏ neo $\rightarrow$ sửa code $\rightarrow$ test xanh $< 5$ phút.
- 🛡️ **Bảo Mật Bắt Buộc**: Tuyệt đối không đọc, in, hoặc commit file bí mật (`.env*`, token, khoá, mật khẩu).
- 🚫 **Khóa Lệnh Nguy Hiểm**: Cấm `git push`, cấm sửa nhánh chung; CẤM TUYỆT ĐỐI `grep`, `find`, `cat` (dùng `read_file`, `safe-search`, `xerj`).
- 📐 **Sơ Đồ Bắt Buộc JSON-First**: Bắt buộc viết `<tên>.spec.json` trước rồi chạy `python3 ~/Documents/agent-base/scripts/ve-so-do.py <spec>`. Cấm vẽ XML tay.
- 🧪 **Bằng Chứng Test Thật**: Luôn chạy test thực chất trước khi báo xong (`verify-repos.py` / `verify-gate.py`). Không ghi "test xanh" cảm tính.
"""

    return content.strip()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hook SessionStart sinh bản đồ đầu phiên dưới 1.500 token cho Agent."
    )
    parser.add_argument("--root", type=str, default=None, help="Thư mục gốc làm việc.")
    parser.add_argument("--plain", action="store_true", help="Xuất dạng text thuần thay vì JSON hook.")
    parser.add_argument("--engine", default="auto", choices=("auto", "claude", "antigravity"), help="Định dạng đầu ra hook.")

    args = parser.parse_args()

    # Đọc input hook từ stdin nếu có
    hook_input: Dict[str, Any] = {}
    if not sys.stdin.isatty():
        try:
            raw_in = sys.stdin.read()
            if raw_in.strip():
                hook_input = json.loads(raw_in)
        except Exception:
            pass

    ws_paths = hook_input.get("workspacePaths") if isinstance(hook_input.get("workspacePaths"), list) else []
    hook_cwd = hook_input.get("cwd") or (ws_paths[0] if ws_paths else None)
    root_dir = resolve_project_root(args.root, hook_cwd)

    session_map_text = generate_session_map(root_dir)

    # Cắt tỉa bảo vệ nếu vượt giới hạn 10.000 ký tự
    if len(session_map_text) > MAX_OUTPUT_CHARS:
        session_map_text = session_map_text[:MAX_OUTPUT_CHARS] + "\n\n...(Bản đồ đã được rút gọn để đảm bảo ngân sách)."

    if args.plain:
        print(session_map_text)
        return 0

    is_agy = (args.engine == "antigravity") or (
        args.engine == "auto" and ("conversationId" in hook_input or "workspacePaths" in hook_input)
    )
    if is_agy:
        agy_payload = {"injectSteps": [{"systemMessage": {"systemMessage": session_map_text}}]}
        print(json.dumps(agy_payload, ensure_ascii=False))
        return 0

    # Xuất định dạng JSON chuẩn Claude Code hook SessionStart
    output_payload = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": session_map_text,
        }
    }

    print(json.dumps(output_payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
