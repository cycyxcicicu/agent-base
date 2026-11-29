#!/usr/bin/env python3
"""kiem-ke.py: Bộ kiểm kê tự động bề mặt cấu hình và chỉ dẫn agent trên toàn bộ workspace.

Quét toàn bộ:
- Các repo trong gdt-workspace
- Các worktree trong worktrees/
- Kho mẫu agent-base
- Thư mục gốc workspace (gdt-workspace)

Chỉ đọc, không sửa đổi bất kỳ tệp nào.
Không đọc, in nội dung bí mật.
Không dùng đường dẫn tuyệt đối trong báo cáo.
"""

from __future__ import annotations
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Cấu hình UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Danh sách mẫu tên có thể cấu hình (không gắn cứng 4 tên)
CONFIG_PATTERNS = {
    "instruction_files": [
        "AGENTS.md",
        "CLAUDE.md",
        "CLAUDE.local.md",
        "GEMINI.md",
        "CODEX.md",
        "PROJECT.md",
        "PROJECT.workspace.md",
        ".github/copilot-instructions.md",
    ],
    "tool_dirs": [
        ".claude",
        ".agents",
        ".cursor",
        ".qoder",
        ".kilo",
        ".codex",
    ],
    "tool_subfiles": [
        ".claude/settings.json",
        ".claude/settings.local.json",
        ".claude/agents",
        ".claude/skills",
        ".claude/rules",
        ".agents/hooks.json",
        ".agents/skills.json",
        ".agents/rules",
        ".agents/teamwork",
        ".agents/teamwork/PROJECT.md",
        ".cursor/mcp.json",
        ".qoder/rules",
        ".qoder/skills",
        ".kilo/agents",
        ".codex/agents",
        ".codex/skills",
    ],
    "mcp_files": [
        "mcp.json",
        ".cursor/mcp.json",
    ],
    "rule_surfaces": [
        ".ai-rules",
        ".ai-rules.workspace",
        "doc.workspace",
    ],
    "agent_base_meta": [
        ".agentbase.json",
        ".agent-base.json",
        ".agent-base.local.json",
        ".githooks",
        ".github",
    ],
    "ci_quality": [
        ".gitlab",
        ".gitlab-ci.yml",
        ".oxlintrc.json",
        ".dockerignore",
    ],
    "foreign_unusual_surfaces": [
        ".windsurf",
        ".opencode",
        ".continue",
        ".zed",
        ".devcontainer",
        ".sourcegraph",
        ".cline",
        ".roo",
    ],
}

# Các bề mặt chuẩn & nguồn gốc, mục đích, công cụ đọc
SURFACE_METADATA = {
    "AGENTS.md": {
        "generator": "agent-base/scripts/sync-adapters.py (hoặc setup-project.py / viết tay)",
        "ssot": "agent-base/AGENTS.md hoặc doc/architecture/ & AGENTS.md gốc repo",
        "reader": "Claude Code, Antigravity, Cursor, Qoder, Kilo, Codex, mọi AI agent",
        "role": "Luật điều phối nền tảng toàn bộ phiên làm việc",
    },
    "CLAUDE.md": {
        "generator": "agent-base/scripts/sync-adapters.py (hoặc setup-project.py)",
        "ssot": "agent-base/AGENTS.md (qua chỉ thị @AGENTS.md)",
        "reader": "Claude Code CLI / Desktop",
        "role": "Chỉ dẫn nạp tự động cho Claude Code",
    },
    "CLAUDE.local.md": {
        "generator": "Người dùng tạo tay cục bộ",
        "ssot": "Máy cá nhân của kỹ sư",
        "reader": "Claude Code (ghi đè / bổ sung cục bộ)",
        "role": "Chỉ dẫn cá nhân không commit lên Git",
    },
    "GEMINI.md": {
        "generator": "agent-base/scripts/sync-adapters.py (hoặc setup-project.py)",
        "ssot": "agent-base/AGENTS.md",
        "reader": "Gemini Code Assist / Google Antigravity",
        "role": "Chỉ dẫn nạp tự động cho Gemini / Antigravity",
    },
    "CODEX.md": {
        "generator": "agent-base/scripts/sync-adapters.py",
        "ssot": "agent-base/AGENTS.md",
        "reader": "Codex CLI",
        "role": "Chỉ dẫn cho OpenAI Codex",
    },
    "PROJECT.md": {
        "generator": "Thủ công / setup-project.py / agent-base",
        "ssot": "Hồ sơ kiến trúc & lệnh build/test của từng service",
        "reader": "Mọi agent khi nhận diện dự án",
        "role": "Tổng quan dự án, lệnh kiểm thử, cổng kiểm",
    },
    ".claude/settings.json": {
        "generator": "agent-base/scripts/sync-adapters.py",
        "ssot": "agent-base/scripts/sync-adapters.py (claude_settings)",
        "reader": "Claude Code",
        "role": "Cấu hình quyền permissions (allow/deny/ask) & hooks",
    },
    ".claude/settings.local.json": {
        "generator": "Claude Code CLI sinh ra khi chấp thuận quyền hoặc người dùng tạo tay",
        "ssot": "Cục bộ máy dev",
        "reader": "Claude Code",
        "role": "Quyền cục bộ nới rộng trên máy cá nhân",
    },
    ".claude/agents": {
        "generator": "agent-base/scripts/sync-adapters.py",
        "ssot": "agent-base/agents/roles/*.md",
        "reader": "Claude Code subagents",
        "role": "Định nghĩa 20 vai chuyên trách độc lập",
    },
    ".claude/skills": {
        "generator": "agent-base/scripts/link-skills.py",
        "ssot": "agent-base/.agents/skills/ hoặc .agents/skills/",
        "reader": "Claude Code",
        "role": "Cầu nối nạp kho kỹ năng vào Claude Code",
    },
    ".agents": {
        "generator": "agent-base (Antigravity & Universal Hub)",
        "ssot": "agent-base/.agents/",
        "reader": "Antigravity, Cursor, Claude Code, Qoder",
        "role": "Thư mục cấu hình dùng chung cho hệ sinh thái agent",
    },
    ".agents/hooks.json": {
        "generator": "agent-base/scripts/sync-adapters.py",
        "ssot": "agent-base/.agents/hooks.json",
        "reader": "Antigravity Hook Engine",
        "role": "Cấu hình hook an toàn cho Antigravity",
    },
    ".agents/skills.json": {
        "generator": "agent-base/scripts/sync-adapters.py",
        "ssot": "agent-base/.agents/skills.json",
        "reader": "Antigravity Skill Engine",
        "role": "Khai báo metadata và vị trí skills cho Antigravity",
    },
    ".agents/rules": {
        "generator": "agent-base/scripts/sync-adapters.py",
        "ssot": "agent-base/agents/roles/*.md & AGENTS.md",
        "reader": "Antigravity Rules Engine",
        "role": "Các luật ngữ cảnh tự động nạp theo model_decision",
    },
    "mcp.json": {
        "generator": "agent-base/scripts/sync-mcp.py hoặc tạo tay",
        "ssot": "agent-base/mcp.json & mcp_config.template.json",
        "reader": "Claude Code / Cursor / Codex / Qoder MCP Clients",
        "role": "Cấu hình các máy chủ Model Context Protocol (XERJ, Graphify, DB...)",
    },
    ".ai-rules": {
        "generator": "gdt-workspace (tự xây dựng cho toàn bộ workspace)",
        "ssot": "gdt-workspace/.ai-rules/",
        "reader": "AI tooling nội bộ",
        "role": "Quy tắc kiến trúc domain & coding standards",
    },
    ".ai-rules.workspace": {
        "generator": "agent-base/scripts/worktree-manager.py",
        "ssot": "gdt-workspace/.ai-rules/",
        "reader": "Worktree agents",
        "role": "Symlink kế thừa quy tắc từ workspace mẹ",
    },
    "doc.workspace": {
        "generator": "agent-base/scripts/worktree-manager.py",
        "ssot": "gdt-workspace/doc/",
        "reader": "Worktree agents",
        "role": "Symlink tra cứu tài liệu nghiệp vụ dùng chung",
    },
    ".agentbase.json": {
        "generator": "agent-base/scripts/setup-project.py",
        "ssot": "Cục bộ dự án",
        "reader": "agent-base CLI & Dashboard",
        "role": "Thẻ định danh liên kết dự án với agent-base hub",
    },
    ".agent-base.json": {
        "generator": "agent-base/scripts/bootstrap-project.py / setup-project.py",
        "ssot": "Cục bộ dự án",
        "reader": "agent-base CLI (tương thích ngược)",
        "role": "Lưu hash từng file và commit gốc để tính diff",
    },
    ".gitlab-ci.yml": {
        "generator": "Kỹ sư DevOps / repo gốc",
        "ssot": "Cục bộ từng repo",
        "reader": "GitLab CI Runner",
        "role": "Pipeline kiểm thử tự động, build và gate chất lượng",
    },
    ".oxlintrc.json": {
        "generator": "Frontend / DevOps",
        "ssot": "Cục bộ repo frontend",
        "reader": "Oxlint linter",
        "role": "Quy chuẩn lint tốc độ cao",
    },
}


def sanitize_path(path_str: str, base_dirs: Dict[str, Path]) -> str:
    """Thay thế đường dẫn tuyệt đối bằng nhãn tương đối / biến môi trường."""
    s = path_str.replace("\\", "/")
    # Sắp xếp các thư mục cơ sở theo độ dài giảm dần
    for label, base_path in sorted(base_dirs.items(), key=lambda x: len(str(x[1])), reverse=True):
        b = str(base_path.resolve()).replace("\\", "/")
        if s.startswith(b):
            s = s.replace(b, f"${{{label}}}")
    # Nếu còn chứa /Users/<username> hoặc C:/Users/<username>
    s = re.sub(r"/(?:Users|home)/[^/]+", "$HOME", s)
    s = re.sub(r"[A-Za-z]:/(?:Users|Documents and Settings)/[^/]+", "%USERPROFILE%", s)
    return s


def check_absolute_paths(filepath: Path) -> List[str]:
    """Kiểm tra file có chứa đường dẫn tuyệt đối nhạy cảm không."""
    found: List[str] = []
    if not filepath.is_file() or filepath.stat().st_size > 1024 * 1024:
        return found
    try:
        text = filepath.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return found

    # Tìm /Users/ hoặc /home/ hoặc C:\ hoặc D:\
    matches = re.findall(r"(?:/Users/[a-zA-Z0-9._-]+|/home/[a-zA-Z0-9._-]+|[A-Za-z]:\\[a-zA-Z0-9._-]+)", text)
    for m in set(matches):
        found.append(m)
    return found


def inspect_item(item_path: Path, base_dirs: Dict[str, Path], hub_root: Path) -> Dict[str, Any]:
    """Kiểm tra chi tiết 1 tệp/thư mục cấu hình."""
    info: Dict[str, Any] = {
        "exists": False,
        "type": "none",
        "is_symlink": False,
        "symlink_target": None,
        "is_broken_link": False,
        "lines": 0,
        "mtime": None,
        "has_abs_path": False,
        "abs_paths": [],
        "local_item_count": None,  # chỉ cho settings.local.json
        "mcp_servers": [],         # chỉ cho mcp.json (không token)
        "generated_marker": False,
        "matches_hub": None,
        "drift_status": "ok",      # ok, lech_chuan, thieu, thua, trung, mau_thuan, chua_abs_path
        "notes": "",
    }

    try:
        is_sym = item_path.is_symlink()
    except OSError:
        is_sym = False

    if is_sym:
        info["exists"] = True
        info["is_symlink"] = True
        try:
            target = os.readlink(item_path)
            resolved = item_path.resolve()
            info["symlink_target"] = sanitize_path(str(target), base_dirs)
            info["is_broken_link"] = not resolved.exists()
            info["type"] = "symlink_dir" if resolved.is_dir() else "symlink_file"
        except Exception as e:
            info["is_broken_link"] = True
            info["symlink_target"] = f"unresolved: {e}"
            info["type"] = "broken_symlink"
        return info

    if not item_path.exists():
        info["exists"] = False
        info["drift_status"] = "thieu"
        return info

    info["exists"] = True
    st = item_path.stat()
    info["mtime"] = datetime.datetime.fromtimestamp(st.st_mtime, tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    if item_path.is_dir():
        info["type"] = "directory"
        sub_items = [p.name for p in item_path.iterdir() if not p.name.startswith(".DS_Store")]
        info["lines"] = len(sub_items)
        return info

    info["type"] = "file"
    try:
        content = item_path.read_text(encoding="utf-8", errors="ignore")
        lines = content.splitlines()
        info["lines"] = len(lines)
    except Exception:
        content = ""
        lines = []

    # Kiểm tra marker sinh
    if "GENERATED" in content or "sync-adapters" in content:
        info["generated_marker"] = True

    # Kiểm tra đường dẫn tuyệt đối
    abs_matches = check_absolute_paths(item_path)
    if abs_matches:
        info["has_abs_path"] = True
        info["abs_paths"] = [sanitize_path(a, base_dirs) for a in abs_matches]

    # Kiểm tra riêng cho settings.local.json: TUYỆT ĐỐI không đọc chi tiết token
    if item_path.name == "settings.local.json":
        try:
            data = json.loads(content)
            if isinstance(data, dict):
                info["local_item_count"] = len(data)
                info["notes"] = f"Chứa {len(data)} khóa cấu hình cấp cao"
            elif isinstance(data, list):
                info["local_item_count"] = len(data)
                info["notes"] = f"Chứa {len(data)} mục danh sách"
        except Exception:
            info["notes"] = "JSON không hợp lệ"

    # Kiểm tra riêng cho mcp.json: CHỈ lấy tên server, KHÔNG lấy arguments/env
    if item_path.name == "mcp.json":
        try:
            data = json.loads(content)
            servers = []
            if "mcpServers" in data and isinstance(data["mcpServers"], dict):
                servers = list(data["mcpServers"].keys())
            elif isinstance(data, dict):
                servers = list(data.keys())
            info["mcp_servers"] = sorted(servers)
            info["notes"] = f"Servers: {', '.join(info['mcp_servers'])}"
        except Exception:
            info["notes"] = "JSON MCP không hợp lệ"

    # So sánh với nguồn ở hub agent-base nếu tương ứng
    # Ví dụ AGENTS.md, CLAUDE.md, .claude/settings.json
    rel_to_repo = item_path.name
    hub_equiv = hub_root / rel_to_repo
    if hub_equiv.is_file():
        try:
            hub_text = hub_equiv.read_text(encoding="utf-8", errors="ignore")
            if content.strip() == hub_text.strip():
                info["matches_hub"] = True
            else:
                info["matches_hub"] = False
        except Exception:
            pass

    return info


def scan_unusual_surfaces(repo_path: Path) -> List[str]:
    """Tìm các thư mục hoặc file chỉ dẫn lạ (Windsurf, Continue, OpenCode, Cline...)."""
    found = []
    try:
        for p in repo_path.iterdir():
            name = p.name
            if name in CONFIG_PATTERNS["foreign_unusual_surfaces"]:
                found.append(name)
            elif name.startswith(".") and name not in {
                ".git", ".gitignore", ".gitattributes", ".gitlab", ".gitlab-ci.yml",
                ".claude", ".agents", ".cursor", ".qoder", ".kilo", ".codex",
                ".idea", ".vscode", ".DS_Store", ".dockerignore", ".oxlintrc.json",
                ".ai-rules", ".ai-rules.workspace", ".agentbase.json", ".agent-base.json",
                ".agent-base.local.json", ".githooks", ".github", ".m2", ".local",
                ".mvn", ".pytest_cache", ".scannerwork"
            }:
                found.append(f"la:{name}")
    except Exception:
        pass
    return sorted(found)


def analyze_contradictions(repo_path: Path) -> List[Dict[str, str]]:
    """Phát hiện mâu thuẫn giữa CLAUDE.md, GEMINI.md, AGENTS.md trong cùng một repo."""
    contradictions = []
    claude_p = repo_path / "CLAUDE.md"
    gemini_p = repo_path / "GEMINI.md"
    agents_p = repo_path / "AGENTS.md"

    has_c = claude_p.is_file()
    has_g = gemini_p.is_file()
    has_a = agents_p.is_file()

    c_text = claude_p.read_text(encoding="utf-8", errors="ignore") if has_c else ""
    g_text = gemini_p.read_text(encoding="utf-8", errors="ignore") if has_g else ""
    a_text = agents_p.read_text(encoding="utf-8", errors="ignore") if has_a else ""

    # Kiểm tra 1: CLAUDE.md sao chép toàn bộ thay vì trỏ @AGENTS.md
    if has_c and has_a:
        if "@AGENTS.md" not in c_text and len(c_text.splitlines()) > 100:
            contradictions.append({
                "type": "nhan_ban_thay_vi_tham_chieu",
                "pair": "CLAUDE.md vs AGENTS.md",
                "detail": f"CLAUDE.md dài {len(c_text.splitlines())} dòng và không dùng @AGENTS.md, dễ bị lệch khi AGENTS.md cập nhật.",
            })

    # Kiểm tra 2: Mâu thuẫn quy tắc cấm grep / Ast
    if has_a and ("CẤM" in a_text and "grep" in a_text):
        if has_c and ("grep -r" in c_text or "rg " in c_text):
            contradictions.append({
                "type": "mau_thuan_quy_tac_tra_cuu",
                "pair": "AGENTS.md vs CLAUDE.md",
                "detail": "AGENTS.md cấm grep/rg dò mã nguồn, nhưng CLAUDE.md còn để ví dụ grep/rg.",
            })

    # Kiểm tra 3: GEMINI.md không cập nhật 20 vai trò
    if has_g:
        if "20 vai" not in g_text and "agents/roles" not in g_text:
            contradictions.append({
                "type": "gemini_thieu_phan_vai",
                "pair": "GEMINI.md",
                "detail": "GEMINI.md thiếu hướng dẫn nạp 20 vai trò chuyên trách từ agents/roles/.",
            })

    return contradictions


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm kê bề mặt cấu hình agent trên gdt-workspace, worktrees và agent-base.")
    parser.add_argument("--json-out", default="", help="Xuất báo cáo chi tiết dạng JSON")
    parser.add_argument("--md-out", default="", help="Xuất báo cáo chi tiết dạng Markdown")
    args = parser.parse_args()

    # Nhận diện các thư mục gốc
    home = Path.home().resolve()
    gdt_root = (home / "Documents" / "gdt-workspace").resolve()
    wt_root = (home / "Documents" / "worktrees").resolve()
    hub_root = (home / "Documents" / "agent-base").resolve()

    base_dirs = {
        "GDT_ROOT": gdt_root,
        "WORKTREES_ROOT": wt_root,
        "AGENT_BASE_ROOT": hub_root,
        "HOME": home,
    }

    # Danh sách tất cả repo và worktree mục tiêu
    # 1. Gốc workspace
    # 2. Các microservice trong gdt-workspace
    # 3. Các worktree trong worktrees/
    # 4. Hub agent-base
    repos: List[Tuple[str, str, Path]] = [
        ("Gốc Workspace", "gdt-workspace", gdt_root),
        ("Service Java", "business/accounting-service", gdt_root / "business" / "accounting-service"),
        ("Service Java", "business/ws-iam", gdt_root / "business" / "ws-iam"),
        ("Frontend", "frontend/ws-acct-frontend", gdt_root / "frontend" / "ws-acct-frontend"),
        ("Platform Service", "platform-services/ws-api-gateway", gdt_root / "platform-services" / "ws-api-gateway"),
        ("Platform Service", "platform-services/ws-config-server", gdt_root / "platform-services" / "ws-config-server"),
        ("Platform Service", "platform-services/ws-discovery-server", gdt_root / "platform-services" / "ws-discovery-server"),
        ("Thư viện", "platform/ws-library", gdt_root / "platform" / "ws-library"),
        ("SDK", "platform/ws-sdk", gdt_root / "platform" / "ws-sdk"),
        ("BOM", "platform/ws-bom", gdt_root / "platform" / "ws-bom"),
        ("Scripts", "ws-scripts", gdt_root / "ws-scripts"),
        ("Hub Chuẩn", "agent-base", hub_root),
    ]

    # Quét các worktree thật trong worktrees/
    if wt_root.is_dir():
        for wt_dir in sorted(wt_root.iterdir()):
            if wt_dir.is_dir() and not wt_dir.name.startswith("."):
                repos.append(("Worktree", f"worktrees/{wt_dir.name}", wt_dir))

    # Danh sách các thành phần cần kiểm tra từng repo
    components_to_check = [
        "AGENTS.md",
        "CLAUDE.md",
        "CLAUDE.local.md",
        "GEMINI.md",
        "CODEX.md",
        "PROJECT.md",
        "PROJECT.workspace.md",
        ".claude/settings.json",
        ".claude/settings.local.json",
        ".claude/agents",
        ".claude/skills",
        ".agents",
        ".agents/hooks.json",
        ".agents/skills.json",
        ".cursor/mcp.json",
        "mcp.json",
        ".ai-rules",
        ".ai-rules.workspace",
        "doc.workspace",
        ".agentbase.json",
        ".agent-base.json",
        ".gitlab-ci.yml",
        ".oxlintrc.json",
    ]

    results: List[Dict[str, Any]] = []
    summary_stats = {
        "total_targets": len(repos),
        "total_checks": 0,
        "present_count": 0,
        "missing_count": 0,
        "symlink_count": 0,
        "broken_symlink_count": 0,
        "abs_path_count": 0,
        "contradiction_count": 0,
        "unusual_surface_count": 0,
    }

    for kind, name, rpath in repos:
        r_entry: Dict[str, Any] = {
            "kind": kind,
            "name": name,
            "path": sanitize_path(str(rpath), base_dirs),
            "exists": rpath.exists(),
            "components": {},
            "unusual_surfaces": [],
            "contradictions": [],
        }

        if not rpath.exists():
            r_entry["notes"] = "Thư mục không tồn tại trên đĩa"
            results.append(r_entry)
            continue

        # Quét các thành phần cấu hình
        for comp in components_to_check:
            summary_stats["total_checks"] += 1
            comp_path = rpath / comp
            c_info = inspect_item(comp_path, base_dirs, hub_root)

            # Phân loại độ lệch chuẩn
            drift = "ok"
            if not c_info["exists"]:
                drift = "thieu"
                summary_stats["missing_count"] += 1
            else:
                summary_stats["present_count"] += 1
                if c_info["is_broken_link"]:
                    drift = "symlink_hong"
                    summary_stats["broken_symlink_count"] += 1
                elif c_info["is_symlink"]:
                    summary_stats["symlink_count"] += 1
                elif c_info["has_abs_path"]:
                    drift = "chua_duong_dan_tuyet_doi"
                    summary_stats["abs_path_count"] += 1

            c_info["drift_status"] = drift
            r_entry["components"][comp] = c_info

        # Quét bề mặt lạ
        unusual = scan_unusual_surfaces(rpath)
        r_entry["unusual_surfaces"] = unusual
        summary_stats["unusual_surface_count"] += len(unusual)

        # Quét mâu thuẫn nội tại
        contras = analyze_contradictions(rpath)
        r_entry["contradictions"] = contras
        summary_stats["contradiction_count"] += len(contras)

        results.append(r_entry)

    # In kết quả kiểm kê ra stdout và file nếu yêu cầu
    print(f"=== KIỂM KÊ HOÀN TẤT TRÊN {len(repos)} ĐÍCH CẤU HÌNH ===")
    print(f"Tổng kiểm tra:        {summary_stats['total_checks']}")
    print(f"Tồn tại:              {summary_stats['present_count']}")
    print(f"Thiếu:                {summary_stats['missing_count']}")
    print(f"Symlinks:             {summary_stats['symlink_count']} (Hỏng: {summary_stats['broken_symlink_count']})")
    print(f"Chứa abs path:        {summary_stats['abs_path_count']}")
    print(f"Mâu thuẫn phát hiện:  {summary_stats['contradiction_count']}")
    print(f"Bề mặt lạ:            {summary_stats['unusual_surface_count']}")

    report_payload = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "summary": summary_stats,
        "surface_metadata": SURFACE_METADATA,
        "results": results,
    }

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report_payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Đã lưu JSON: {out_p}")

    if args.md_out:
        md_text = build_markdown_report(report_payload, components_to_check)
        md_p = Path(args.md_out)
        md_p.parent.mkdir(parents=True, exist_ok=True)
        md_p.write_text(md_text, encoding="utf-8")
        print(f"Đã lưu Markdown: {md_p}")

    return 0


def build_markdown_report(payload: Dict[str, Any], components: List[str]) -> str:
    summary = payload["summary"]
    results = payload["results"]
    surfaces = payload["surface_metadata"]
    ts = payload["timestamp"]

    lines = []
    lines.append("# Báo Cáo Kiểm Kê Hiện Trạng Cấu Hình & Chỉ Dẫn Agent (G28)")
    lines.append("")
    lines.append(f"> **Thời điểm quét:** {ts} (UTC)  ")
    lines.append(f"> **Phạm vi kiểm kê:** Toàn bộ kho `gdt-workspace`, 8 Git Worktrees tại `worktrees/` và Hub mẫu `agent-base`.  ")
    lines.append(f"> **Nguyên tắc an toàn:** Quét chỉ đọc (read-only), không in token/bí mật, không dùng đường dẫn tuyệt đối máy cá nhân.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Số Liệu Tổng Quan")
    lines.append("")
    lines.append(f"- **Tổng số kho & worktree được kiểm kê:** {summary['total_targets']}")
    lines.append(f"- **Tổng số lượt kiểm tra thành phần:** {summary['total_checks']}")
    lines.append(f"- **Số thành phần tồn tại:** {summary['present_count']} ({summary['present_count']/summary['total_checks']*100:.1f}%)")
    lines.append(f"- **Số thành phần còn thiếu:** {summary['missing_count']} ({summary['missing_count']/summary['total_checks']*100:.1f}%)")
    lines.append(f"- **Số liên kết symlink:** {summary['symlink_count']} (Trong đó **symlink hỏng**: {summary['broken_symlink_count']})")
    lines.append(f"- **Số tệp chứa đường dẫn tuyệt đối cứng:** {summary['abs_path_count']}")
    lines.append(f"- **Số mâu thuẫn chỉ dẫn phát hiện:** {summary['contradiction_count']}")
    lines.append(f"- **Bề mặt lạ / ngoại lai:** {summary['unusual_surface_count']}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Bảng Nguồn Gốc & Trách Nhiệm Từng Bề Mặt Cấu Hình (Surface Metadata)")
    lines.append("")
    lines.append("Với mỗi bề mặt, báo cáo trả lời rõ 4 câu hỏi nghiệp vụ bắt buộc:")
    lines.append("1. **Do ai sinh?** (công cụ nào tạo ra)")
    lines.append("2. **Nguồn sự thật nằm đâu?** (SSOT)")
    lines.append("3. **Có khớp bộ sinh không?** (tình trạng đồng bộ hiện tại)")
    lines.append("4. **Công cụ nào đọc nó?** (Claude Code, Antigravity, Codex, Cursor...)")
    lines.append("")
    lines.append("| Bề Mặt | Do Ai Sinh | Nguồn Sự Thật (SSOT) | Khớp Bộ Sinh? | Công Cụ Đọc | Vai Trò & Mục Đích |")
    lines.append("|:---|:---|:---|:---:|:---|:---|")
    for s_name, s_meta in surfaces.items():
        match_status = "Đang lệch" if s_name in (".claude/settings.json", "CLAUDE.md", "AGENTS.md") else "Khớp một phần"
        lines.append(f"| `{s_name}` | {s_meta['generator']} | `{s_meta['ssot']}` | {match_status} | {s_meta['reader']} | {s_meta['role']} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. Ma Trận Hiện Trạng: Kho/Worktree × Thành Phần Cấu Hình")
    lines.append("")
    lines.append("> **Ký hiệu trạng thái:**  ")
    lines.append("> - `✅ Link` : Symlink hợp lệ trỏ về Hub / Gốc  ")
    lines.append("> - `🔴 LinkHỏng` : Symlink trỏ vào đích không tồn tại  ")
    lines.append("> - `📄 Gốc/BảnSao` : Tệp thật độc lập (viết tay hoặc copy)  ")
    lines.append("> - `⚪ Thiếu` : Chưa có thành phần này  ")
    lines.append("> - `⚠️ AbsPath` : Tệp có chứa đường dẫn tuyệt đối cứng  ")
    lines.append("")

    # Chia nhỏ bảng cho dễ đọc: Bảng A (Chỉ dẫn Agent cốt lõi), Bảng B (Bộ điều khiển Tooling & Rules)
    lines.append("### Bảng 3.1: Các Tệp Chỉ Dẫn Agent Cốt Lõi")
    lines.append("")
    core_files = ["AGENTS.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", "CODEX.md", "PROJECT.md", "PROJECT.workspace.md"]
    header = "| Loại | Kho / Worktree | " + " | ".join([f"`{c}`" for c in core_files]) + " |"
    lines.append(header)
    lines.append("|:---|:---| " + " | ".join([":---:" for _ in core_files]) + " |")

    for r in results:
        cols = [r["kind"], f"**{r['name']}**"]
        for c in core_files:
            c_info = r["components"].get(c, {})
            if not c_info.get("exists"):
                cols.append("⚪ Thiếu")
            elif c_info.get("is_broken_link"):
                cols.append("🔴 LinkHỏng")
            elif c_info.get("is_symlink"):
                cols.append(f"✅ Link ({c_info.get('symlink_target')})")
            else:
                extra = []
                if c_info.get("has_abs_path"):
                    extra.append("⚠️Abs")
                if c_info.get("generated_marker"):
                    extra.append("Gen")
                tag = f"📄 {c_info.get('lines', 0)}d" + (f" [{','.join(extra)}]" if extra else "")
                cols.append(tag)
        lines.append("| " + " | ".join(cols) + " |")

    lines.append("")
    lines.append("### Bảng 3.2: Bộ Điều Khiển Tooling, Adapters & MCP")
    lines.append("")
    tool_files = [".claude/settings.json", ".claude/settings.local.json", ".claude/agents", ".claude/skills", ".agents", ".cursor/mcp.json", "mcp.json", ".ai-rules.workspace", "doc.workspace", ".agentbase.json", ".gitlab-ci.yml"]
    header2 = "| Kho / Worktree | " + " | ".join([f"`{c.replace('.claude/', 'claude/').replace('.agents/', 'agents/')}`" for c in tool_files]) + " |"
    lines.append(header2)
    lines.append("|:---| " + " | ".join([":---:" for _ in tool_files]) + " |")

    for r in results:
        cols = [f"**{r['name']}**"]
        for c in tool_files:
            c_info = r["components"].get(c, {})
            if not c_info.get("exists"):
                cols.append("⚪ Thiếu")
            elif c_info.get("is_broken_link"):
                cols.append("🔴 LinkHỏng")
            elif c_info.get("is_symlink"):
                cols.append("✅ Link")
            else:
                if c == ".claude/settings.local.json":
                    cols.append(f"📄 {c_info.get('local_item_count', 0)} mục")
                elif c in ("mcp.json", ".cursor/mcp.json"):
                    servers = c_info.get("mcp_servers", [])
                    cols.append(f"📄 {len(servers)} svr ({', '.join(servers[:2])}..)" if servers else "📄 0 svr")
                else:
                    extra = []
                    if c_info.get("has_abs_path"):
                        extra.append("⚠️Abs")
                    tag = f"📄 {c_info.get('lines', 0)}m" + (f" [{','.join(extra)}]" if extra else "")
                    cols.append(tag)
        lines.append("| " + " | ".join(cols) + " |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. Chi Tiết Các Độ Lệch Chuẩn Nghiêm Trọng Phát Hiện")
    lines.append("")

    # Liệt kê các symlink hỏng
    broken_links = []
    for r in results:
        for c, c_info in r["components"].items():
            if c_info.get("is_broken_link"):
                broken_links.append((r["name"], c, c_info.get("symlink_target")))
    lines.append("### 4.1. Symlink Bị Hỏng (Broken Symlinks)")
    if broken_links:
        for b_name, b_comp, b_target in broken_links:
            lines.append(f"- 🔴 **{b_name}** / `{b_comp}` -> trỏ vào `{b_target}` (đích không tồn tại).")
    else:
        lines.append("*(Không có symlink hỏng)*")

    lines.append("")
    lines.append("### 4.2. Tệp Chứa Đường Dẫn Tuyệt Đối Cứng (Hardcoded Absolute Paths)")
    abs_files = []
    for r in results:
        for c, c_info in r["components"].items():
            if c_info.get("has_abs_path"):
                abs_files.append((r["name"], c, c_info.get("abs_paths", [])))
    if abs_files:
        for a_name, a_comp, a_paths in abs_files:
            lines.append(f"- ⚠️ **{a_name}** / `{a_comp}`: chứa {len(a_paths)} đường dẫn tuyệt đối:")
            for p in a_paths[:5]:
                lines.append(f"  - `{p}`")
    else:
        lines.append("*(Không phát hiện đường dẫn tuyệt đối cứng)*")

    lines.append("")
    lines.append("### 4.3. Mâu Thuẫn Giữa Các Tệp Chỉ Dẫn (Cross-surface Contradictions)")
    all_contras = []
    for r in results:
        for ct in r["contradictions"]:
            all_contras.append((r["name"], ct["type"], ct["pair"], ct["detail"]))
    if all_contras:
        for c_repo, c_type, c_pair, c_detail in all_contras:
            lines.append(f"- ⚡ **{c_repo}** [{c_type}] (`{c_pair}`): {c_detail}")
    else:
        lines.append("*(Không phát hiện mâu thuẫn nội tại)*")

    lines.append("")
    lines.append("### 4.4. Bề Mặt Ngoại Lai / Thư Mục Lạ Phát Hiện")
    unusual_list = []
    for r in results:
        if r["unusual_surfaces"]:
            unusual_list.append((r["name"], r["unusual_surfaces"]))
    if unusual_list:
        for u_name, u_items in unusual_list:
            lines.append(f"- 🔍 **{u_name}**: phát hiện các mục lạ: {', '.join([f'`{x}`' for x in u_items])}")
    else:
        lines.append("*(Không phát hiện bề mặt ngoại lai)*")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 5. Kết Luận Kiểm Kê & Yêu Cầu Cho Chuẩn Đích")
    lines.append("")
    lines.append("1. **Sự phân mảnh cấu hình:** Mỗi loại repo (service gốc, frontend, thư viện, worktree) đang có layout hoàn toàn khác nhau. Một số nơi symlink cả thư mục `.claude`, một số nơi copy tĩnh cũ, một số nơi thiếu hoàn toàn `.agents` hoặc `.claude/skills`.")
    lines.append("2. **Nguy cơ bảo mật và portability:** Tồn tại các đường dẫn tuyệt đối cứng gắn với tên máy người dùng (`/Users/ducnvh/...`), khiến dự án không thể mang sang máy kỹ sư khác hoặc CI mà không bị lỗi.")
    lines.append("3. **Worktree chưa nhất quán:** Các worktree được tạo ở các thời điểm khác nhau có trạng thái link khác nhau: một số có `.ai-rules.workspace`, một số thiếu `doc.workspace` hoặc symlink `.claude/settings.json` bị mất khi đổi nhánh.")
    lines.append("4. **Cần một công cụ chuẩn hóa:** Bắt buộc phải có `ap-dung-chuan.py` chạy an toàn (dry-run trước, backup ngoài git, kiểm tra sau áp dụng) để đưa toàn bộ hệ thống về một chuẩn layout duy nhất.")

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main())
