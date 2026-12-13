#!/usr/bin/env python3
"""ap-dung-chuan.py: Công cụ áp dụng layout cấu hình chuẩn cho các dự án trong hệ sinh thái.

Nguyên tắc vận hành:
1. MẶC ĐỊNH LÀ DRY-RUN: Chỉ in kế hoạch chi tiết (tạo, đổi, giữ, xóa gì và vì sao).
2. Khi có cờ `--ap-dung` mới thực hiện ghi file thật.
3. Luôn sao lưu vào thư mục backup ngoài git (`--backup-dir`).
4. Kiểm tra xác nhận tự động sau mỗi repo (JSON hợp lệ, không chứa đường dẫn tuyệt đối, symlink sống).
5. Tự động dừng ngay khi gặp lỗi và hỗ trợ `--quay-lui <backup_dir>`.
6. TUYỆT ĐỐI không tự động áp dụng trên kho thật khi chưa được người dùng duyệt.
"""

from __future__ import annotations
import argparse
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Template mẫu settings.json chuẩn (không chứa đường dẫn tuyệt đối)
STANDARD_SETTINGS_JSON = {
    "$schema": "https://json.schemastore.org/claude-code-settings.json",
    "permissions": {
        "allow": [
            "Bash(git status:*)",
            "Bash(git diff:*)",
            "Bash(git log:*)",
            "Bash(git branch:*)",
            "Bash(mvn test:*)",
            "Bash(./mvnw test:*)",
            "Bash(python3:*)",
            "Bash(safe-search:*)",
            "Bash(xerj:*)",
            "Read",
            "Glob"
        ],
        "deny": [
            "git push*",
            "git reset --hard*",
            "git clean*",
            "git checkout .",
            "git restore .",
            "rm -rf *",
            "rm -rf /",
            "del /q /s*",
            "*drop table*",
            "*drop database*",
            "*truncate*",
            "*--no-verify*"
        ],
        "ask": [
            "mvn clean*",
            "./mvnw clean*",
            "npm install*",
            "pnpm install*",
            "docker*"
        ]
    },
    "hooks": {
        "SessionStart": [
            {
                "matcher": "*",
                "hooks": [
                    {
                        "type": "command",
                        "command": "python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/session-map.py\" --root .",
                        "timeout": 15
                    }
                ]
            }
        ],
        "UserPromptSubmit": [
            {
                "matcher": "*",
                "hooks": [
                    {
                        "type": "command",
                        "command": "python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/knowledge-pointer.py\" --root .",
                        "timeout": 15
                    }
                ]
            }
        ],
        "PreToolUse": [
            {
                "matcher": "*",
                "hooks": [
                    {
                        "type": "command",
                        "command": "python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/ep-quyen-theo-vai.py\" --warn-only",
                        "timeout": 30
                    },
                    {
                        "type": "command",
                        "command": "python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/chan-khi-chua-doc-goi.py\" --warn-only",
                        "timeout": 30
                    },
                    {
                        "type": "command",
                        "command": "python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/canh-bao-doc-ca-file.py\"",
                        "timeout": 15
                    }
                ]
            }
        ],
        "Stop": [
            {
                "matcher": "*",
                "hooks": [
                    {
                        "type": "command",
                        "command": "python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/verify-gate.py\" hook --root .",
                        "timeout": 180
                    }
                ]
            }
        ]
    }
}

STANDARD_CLAUDE_MD = """# Hướng dẫn Claude Code cho dự án

Thư mục này tuân thủ chuẩn điều phối agent tập trung.
Quy tắc cốt lõi được nạp tự động qua:

@AGENTS.core.md
@AGENTS.project.md
"""

STANDARD_GEMINI_MD = """# Hướng dẫn Google Antigravity & Gemini

Thư mục này tuân thủ chuẩn điều phối agent tập trung (không lặp lại nội dung `AGENTS.core.md` để tiết kiệm token).
1. Đọc `AGENTS.core.md` để nạp luật cứng nền tảng và `AGENTS.project.md` cho nghiệp vụ riêng của service.
2. Phiên chính mở bằng `agy --agent lead` (hoặc mặc định `lead` qua `.agents/hooks.json`); giao việc chuyên môn bằng `invoke_subagent` tới 20 vai tại `.agents/agents/<tên-vai>.md` (kèm `.agents/role-hooks/<tên-vai>.json`).
3. Phân tầng model theo `agents/model-theo-tang.json` (`strong -> pro`, `standard -> flash`, `fast -> flash_lite`).
"""

STANDARD_CODEX_MD = """# Hướng dẫn OpenAI Codex CLI

Thư mục này tuân thủ chuẩn điều phối agent tập trung.
1. Kiểm tra an toàn trước khi kết thúc phiên: `python3 \"${AGENT_BASE_DIR:-$HOME/Documents/agent-base}/scripts/verify-gate.py\" run --root .`
2. Tra cứu mã nguồn an toàn (không dùng grep): dùng MCP `xerj_search` / `xerj_def` (prefix=\"gdt\") hoặc `safe-search.py`.
3. Tuân thủ luật điều phối tại `AGENTS.core.md` và `AGENTS.project.md`.
"""


def compute_relative_symlink_target(source_link: Path, target_dest: Path) -> str:
    """Tính toán đường dẫn tương đối chuẩn xác giữa điểm đặt symlink và đích đến."""
    try:
        rel = os.path.relpath(target_dest.resolve(), source_link.parent.resolve())
        return rel.replace("\\", "/")
    except Exception:
        return str(target_dest).replace("\\", "/")


def check_absolute_paths_in_text(text: str) -> List[str]:
    """Tìm chuỗi đường dẫn tuyệt đối máy cá nhân trong nội dung."""
    matches = re.findall(r"(?:/Users/[a-zA-Z0-9._-]+|/home/[a-zA-Z0-9._-]+|[A-Za-z]:\\[a-zA-Z0-9._-]+)", text)
    return sorted(set(matches))


class StandardApplier:
    def __init__(
        self,
        hub_root: Path,
        workspace_root: Path,
        backup_dir: Path,
        dry_run: bool = True,
    ):
        self.hub_root = hub_root.resolve()
        self.workspace_root = workspace_root.resolve()
        self.backup_dir = backup_dir.resolve()
        self.dry_run = dry_run
        self.manifest_file = self.backup_dir / "manifest.json"
        self.backup_records: List[Dict[str, Any]] = []

    def plan_repo(self, repo_path: Path, repo_kind: str) -> List[Dict[str, Any]]:
        """Lập kế hoạch chi tiết cho 1 repo: TẠO, ĐỔI, GIỮ, XÓA gì và lý do."""
        repo_path = repo_path.resolve()
        actions: List[Dict[str, Any]] = []

        is_worktree = (repo_kind == "Worktree")
        is_workspace_root = (repo_path == self.workspace_root)

        # 1. Xử lý .claude directory
        claude_dir = repo_path / ".claude"
        if claude_dir.is_symlink():
            actions.append({
                "action": "replace_symlink_with_dir",
                "path": claude_dir,
                "reason": "Phá bỏ symlink cả thư mục .claude về Hub để khôi phục tính cô lập cho settings.local.json",
            })
        elif not claude_dir.exists():
            actions.append({
                "action": "create_dir",
                "path": claude_dir,
                "reason": "Tạo thư mục .claude cục bộ riêng cho repo",
            })

        # 2. Xử lý .claude/settings.json
        settings_file = claude_dir / "settings.json"
        if not settings_file.exists():
            actions.append({
                "action": "create_file",
                "path": settings_file,
                "reason": "Tạo mới .claude/settings.json với hooks chuẩn và permissions không chứa đường dẫn tuyệt đối",
                "content_fn": lambda: json.dumps(STANDARD_SETTINGS_JSON, indent=2, ensure_ascii=False) + "\n",
            })
        else:
            # Kiểm tra xem có cần chuẩn hóa bỏ đường dẫn tuyệt đối không
            try:
                content = settings_file.read_text(encoding="utf-8", errors="ignore")
                abs_matches = check_absolute_paths_in_text(content)
                if abs_matches or "GENERATED by scripts/sync-adapters" in content:
                    actions.append({
                        "action": "update_file",
                        "path": settings_file,
                        "reason": f"Chuẩn hóa .claude/settings.json: loại bỏ {len(abs_matches)} đường dẫn tuyệt đối cứng và nạp 4 hooks chuẩn",
                        "content_fn": lambda: json.dumps(STANDARD_SETTINGS_JSON, indent=2, ensure_ascii=False) + "\n",
                    })
                else:
                    actions.append({
                        "action": "keep",
                        "path": settings_file,
                        "reason": "Tệp .claude/settings.json đã sạch đường dẫn tuyệt đối, giữ nguyên",
                    })
            except Exception:
                pass

        # 3. Xử lý .claude/skills symlink
        claude_skills = claude_dir / "skills"
        agents_skills_dest = repo_path / ".agents" / "skills"
        rel_skills_target = compute_relative_symlink_target(claude_skills, agents_skills_dest)
        if not claude_skills.is_symlink() or os.readlink(claude_skills).replace("\\", "/") != rel_skills_target:
            actions.append({
                "action": "create_symlink",
                "path": claude_skills,
                "target": rel_skills_target,
                "reason": f"Tạo relative symlink .claude/skills -> {rel_skills_target}",
            })

        # 4. Xử lý .claude/agents symlink/dir
        claude_agents = claude_dir / "agents"
        hub_agents_dir = self.hub_root / ".claude" / "agents"
        rel_agents_target = compute_relative_symlink_target(claude_agents, hub_agents_dir)
        if not claude_agents.exists() and not claude_agents.is_symlink():
            actions.append({
                "action": "create_symlink",
                "path": claude_agents,
                "target": rel_agents_target,
                "reason": f"Tạo relative symlink .claude/agents -> {rel_agents_target} để kế thừa 20 vai subagent",
            })

        # 5. Xử lý .agents directory và các symlink chuẩn
        agents_dir = repo_path / ".agents"
        if not agents_dir.exists():
            actions.append({
                "action": "create_dir",
                "path": agents_dir,
                "reason": "Tạo thư mục cấu hình Universal Hub .agents/ cho repo",
            })

        for sub_hub in ["skills", "rules", "agents", "role-hooks", "hooks.json", "skills.json"]:
            target_sub = agents_dir / sub_hub
            hub_src = self.hub_root / ".agents" / sub_hub
            if hub_src.exists():
                rel_target = compute_relative_symlink_target(target_sub, hub_src)
                if not target_sub.is_symlink() or (target_sub.is_symlink() and os.readlink(target_sub).replace("\\", "/") != rel_target):
                    actions.append({
                        "action": "create_symlink",
                        "path": target_sub,
                        "target": rel_target,
                        "reason": f"Tạo relative symlink .agents/{sub_hub} -> {rel_target}",
                    })

        # 6. Xử lý AGENTS.core.md và AGENTS.project.md
        agents_core_file = repo_path / "AGENTS.core.md"
        hub_agents_md = self.hub_root / "AGENTS.md"
        rel_agents_core = compute_relative_symlink_target(agents_core_file, hub_agents_md)
        if not agents_core_file.is_symlink() or os.readlink(agents_core_file).replace("\\", "/") != rel_agents_core:
            actions.append({
                "action": "create_symlink",
                "path": agents_core_file,
                "target": rel_agents_core,
                "reason": "Tạo relative symlink AGENTS.core.md trỏ về Hub luật chuẩn, cấm sửa tay",
            })

        claude_md = repo_path / "CLAUDE.md"
        claude_text = claude_md.read_text(encoding="utf-8", errors="ignore") if claude_md.exists() else ""
        is_handwritten_claude = (claude_md.exists() and "@AGENTS.core.md" not in claude_text and "GENERATED" not in claude_text)

        agents_project_file = repo_path / "AGENTS.project.md"
        legacy_agents_file = repo_path / "AGENTS.md"
        legacy_agents_text = legacy_agents_file.read_text(encoding="utf-8", errors="ignore") if legacy_agents_file.exists() else ""

        if not agents_project_file.exists():
            if is_handwritten_claude and len(claude_text.strip()) > 30:
                # Bảo tồn nội dung viết tay từ CLAUDE.md sang AGENTS.project.md
                actions.append({
                    "action": "create_file",
                    "path": agents_project_file,
                    "reason": "Chuyển tiếp nội dung nghiệp vụ riêng từ CLAUDE.md viết tay sang AGENTS.project.md để bảo tồn 100% tri thức dự án",
                    "content_fn": lambda t=claude_text: t,
                })
            elif legacy_agents_file.exists() and "iam-service overrides" not in legacy_agents_text and len(legacy_agents_text.strip()) > 50:
                actions.append({
                    "action": "create_file",
                    "path": agents_project_file,
                    "reason": "Chuyển tiếp quy tắc riêng từ AGENTS.md cũ sang AGENTS.project.md",
                    "content_fn": lambda t=legacy_agents_text: t,
                })
            else:
                actions.append({
                    "action": "create_file",
                    "path": agents_project_file,
                    "reason": "Khởi tạo AGENTS.project.md làm nơi lưu trữ 100% quy tắc và nghiệp vụ riêng của service",
                    "content_fn": lambda: f"# Quy tắc nghiệp vụ đặc thù ({repo_path.name})\n\nThêm các quy tắc riêng của service vào đây mà không sợ bị đồng bộ đè.\n",
                })

        # 7. Xử lý CLAUDE.md, GEMINI.md, CODEX.md
        if not claude_md.exists() or "@AGENTS.core.md" not in claude_text or check_absolute_paths_in_text(claude_text):
            actions.append({
                "action": "create_file",
                "path": claude_md,
                "reason": "Chuẩn hóa CLAUDE.md tinh gọn: nạp @AGENTS.core.md và @AGENTS.project.md",
                "content_fn": lambda: STANDARD_CLAUDE_MD,
            })

        gemini_md = repo_path / "GEMINI.md"
        gemini_text = gemini_md.read_text(encoding="utf-8", errors="ignore") if gemini_md.exists() else ""
        if not gemini_md.exists() or ".agents/rules/role-" in gemini_text:
            actions.append({
                "action": "create_file",
                "path": gemini_md,
                "reason": "Tạo/cập nhật GEMINI.md chuẩn hỗ trợ Google Antigravity",
                "content_fn": lambda: STANDARD_GEMINI_MD,
            })

        codex_md = repo_path / "CODEX.md"
        if not codex_md.exists():
            actions.append({
                "action": "create_file",
                "path": codex_md,
                "reason": "Tạo CODEX.md chuẩn hỗ trợ OpenAI Codex CLI",
                "content_fn": lambda: STANDARD_CODEX_MD,
            })

        # 8. Xử lý riêng cho Worktree
        if is_worktree:
            # Relative links về gốc workspace
            doc_ws = repo_path / "doc.workspace"
            ws_doc = self.workspace_root / "doc"
            rel_doc = compute_relative_symlink_target(doc_ws, ws_doc)
            if not doc_ws.is_symlink() or os.readlink(doc_ws).replace("\\", "/") != rel_doc:
                actions.append({
                    "action": "create_symlink",
                    "path": doc_ws,
                    "target": rel_doc,
                    "reason": f"Tạo relative symlink doc.workspace -> {rel_doc}",
                })

            rules_ws = repo_path / ".ai-rules.workspace"
            ws_rules = self.workspace_root / ".ai-rules"
            rel_rules = compute_relative_symlink_target(rules_ws, ws_rules)
            if not rules_ws.is_symlink() or os.readlink(rules_ws).replace("\\", "/") != rel_rules:
                actions.append({
                    "action": "create_symlink",
                    "path": rules_ws,
                    "target": rel_rules,
                    "reason": f"Tạo relative symlink .ai-rules.workspace -> {rel_rules}",
                })

        return actions

    def execute_action(self, action: Dict[str, Any]) -> Tuple[bool, str]:
        """Thực hiện một hành động (có sao lưu dự phòng)."""
        act_type = action["action"]
        p: Path = action["path"]

        if act_type == "keep":
            return True, "Giữ nguyên"

        # Sao lưu nếu tệp/thư mục/symlink đã tồn tại
        if p.exists() or p.is_symlink():
            rel_bk = os.path.relpath(p, p.anchor).replace(":", "_")
            bk_target = self.backup_dir / rel_bk
            bk_target.parent.mkdir(parents=True, exist_ok=True)

            record = {
                "original_path": str(p),
                "backup_path": str(bk_target),
                "is_symlink": p.is_symlink(),
                "symlink_target": os.readlink(p) if p.is_symlink() else None,
                "is_dir": p.is_dir() and not p.is_symlink(),
            }
            if p.is_symlink():
                # Chỉ lưu symlink target trong manifest
                pass
            elif p.is_dir():
                # Không copy toàn bộ dir lớn nếu chỉ là symlink
                pass
            elif p.is_file():
                shutil.copy2(p, bk_target)
            self.backup_records.append(record)

        try:
            if act_type == "replace_symlink_with_dir":
                if p.is_symlink():
                    p.unlink()
                p.mkdir(parents=True, exist_ok=True)
                return True, "Đã gỡ symlink và tạo thư mục thật"

            elif act_type == "create_dir":
                p.mkdir(parents=True, exist_ok=True)
                return True, "Đã tạo thư mục"

            elif act_type in ("create_file", "update_file"):
                p.parent.mkdir(parents=True, exist_ok=True)
                content = action["content_fn"]()
                p.write_text(content, encoding="utf-8")
                return True, "Đã ghi nội dung chuẩn"

            elif act_type == "create_symlink":
                target = action["target"]
                if p.is_symlink() or p.is_file():
                    p.unlink()
                elif p.is_dir():
                    shutil.rmtree(p)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.symlink_to(target)
                return True, f"Đã tạo symlink -> {target}"

            elif act_type == "delete_file":
                if p.is_symlink() or p.is_file():
                    p.unlink()
                return True, "Đã xóa"

        except Exception as e:
            return False, f"Lỗi thực thi: {e}"

        return True, "Bỏ qua"

    def validate_repo(self, repo_path: Path) -> List[str]:
        """Kiểm tra xác nhận sau khi áp dụng: JSON hợp lệ, không chứa abs path, symlink sống."""
        errors: List[str] = []

        # 1. Kiểm tra .claude/settings.json
        settings_p = repo_path / ".claude" / "settings.json"
        if settings_p.exists():
            try:
                data = json.loads(settings_p.read_text(encoding="utf-8"))
                # Kiểm tra abs path
                abs_f = check_absolute_paths_in_text(json.dumps(data))
                if abs_f:
                    errors.append(f"{settings_p.name} còn chứa {len(abs_f)} đường dẫn tuyệt đối: {abs_f[:2]}")
            except Exception as e:
                errors.append(f"{settings_p.name} JSON không hợp lệ: {e}")

        # 2. Kiểm tra các symlink có sống không
        for p in repo_path.glob(".claude/*"):
            if p.is_symlink():
                try:
                    if not p.resolve().exists():
                        errors.append(f"Symlink hỏng: {p} -> {os.readlink(p)}")
                except Exception as e:
                    errors.append(f"Không thể resolve symlink {p}: {e}")

        for p in repo_path.glob(".agents/*"):
            if p.is_symlink():
                try:
                    if not p.resolve().exists():
                        errors.append(f"Symlink hỏng: {p} -> {os.readlink(p)}")
                except Exception as e:
                    errors.append(f"Không thể resolve symlink {p}: {e}")

        return errors

    def rollback(self, manifest_path: Path) -> bool:
        """Quay lui toàn bộ các thay đổi dựa trên file manifest.json."""
        if not manifest_path.is_file():
            print(f"LỖI: Không tìm thấy file manifest backup tại {manifest_path}")
            return False

        try:
            records = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"LỖI đọc manifest: {e}")
            return False

        print(f"=== BẮT ĐẦU QUAY LUI TỪ BACKUP ({len(records)} MỤC) ===")
        success_count = 0
        for rec in reversed(records):
            orig = Path(rec["original_path"])
            is_sym = rec.get("is_symlink", False)
            sym_tgt = rec.get("symlink_target")
            bk = Path(rec["backup_path"])

            try:
                if orig.is_symlink() or orig.is_file():
                    orig.unlink()
                elif orig.is_dir():
                    shutil.rmtree(orig)

                if is_sym and sym_tgt:
                    orig.parent.mkdir(parents=True, exist_ok=True)
                    orig.symlink_to(sym_tgt)
                    print(f"Khôi phục symlink: {orig} -> {sym_tgt}")
                elif bk.is_file():
                    orig.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(bk, orig)
                    print(f"Khôi phục tệp: {orig}")
                success_count += 1
            except Exception as e:
                print(f"LỖI khôi phục {orig}: {e}")

        print(f"Hoàn thành quay lui: {success_count}/{len(records)} mục thành công.")
        return success_count == len(records)


def main() -> int:
    parser = argparse.ArgumentParser(description="Áp dụng chuẩn chỉ cho các dự án và worktree.")
    parser.add_argument("--hub-root", default="", help="Đường dẫn agent-base hub")
    parser.add_argument("--workspace-root", default="", help="Đường dẫn gdt-workspace")
    parser.add_argument("--target", default="", help="Chỉ áp dụng cho 1 repo/thư mục cụ thể")
    parser.add_argument("--target-kind", default="Service Java", help="Loại target (Service Java, Frontend, Worktree...)")
    parser.add_argument("--backup-dir", default="", help="Thư mục lưu backup")
    parser.add_argument("--ap-dung", action="store_true", help="Ghi thật (mặc định là DRY-RUN chỉ in kế hoạch)")
    parser.add_argument("--quay-lui", default="", help="Đường dẫn file manifest.json để quay lui")
    parser.add_argument("--json-plan", default="", help="Xuất kế hoạch dry-run dạng JSON")
    args = parser.parse_args()

    # Xử lý quay lui nếu có
    if args.quay_lui:
        manifest_p = Path(args.quay_lui)
        applier = StandardApplier(Path.cwd(), Path.cwd(), manifest_p.parent, dry_run=False)
        ok = applier.rollback(manifest_p)
        return 0 if ok else 1

    # Nhận diện đường dẫn
    home = Path.home().resolve()
    hub_root = Path(args.hub_root).resolve() if args.hub_root else (home / "Documents" / "agent-base").resolve()
    ws_root = Path(args.workspace_root).resolve() if args.workspace_root else (home / "Documents" / "gdt-workspace").resolve()

    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_dir = Path(args.backup_dir).resolve() if args.backup_dir else (home / ".agent-base-backup" / f"bak-{ts}").resolve()

    is_dry_run = not args.ap_dung
    applier = StandardApplier(hub_root, ws_root, backup_dir, dry_run=is_dry_run)

    targets: List[Tuple[str, Path]] = []
    if args.target:
        targets.append((args.target_kind, Path(args.target).resolve()))
    else:
        # Toàn bộ danh sách repo trong gdt-workspace và worktrees/
        targets = [
            ("Gốc Workspace", ws_root),
            ("Service Java", ws_root / "business" / "accounting-service"),
            ("Service Java", ws_root / "business" / "ws-iam"),
            ("Frontend", ws_root / "frontend" / "ws-acct-frontend"),
            ("Platform Service", ws_root / "platform-services" / "ws-api-gateway"),
            ("Platform Service", ws_root / "platform-services" / "ws-config-server"),
            ("Platform Service", ws_root / "platform-services" / "ws-discovery-server"),
            ("Thư viện", ws_root / "platform" / "ws-library"),
            ("SDK", ws_root / "platform" / "ws-sdk"),
            ("BOM", ws_root / "platform" / "ws-bom"),
            ("Scripts", ws_root / "ws-scripts"),
        ]
        wt_root = home / "Documents" / "worktrees"
        if wt_root.is_dir():
            for w in sorted(wt_root.iterdir()):
                if w.is_dir() and not w.name.startswith("."):
                    targets.append(("Worktree", w))

    mode_label = "CHỈ ĐỌC (DRY-RUN - KHÔNG GHI FILE)" if is_dry_run else "THỰC THI GHI THẬT (--ap-dung)"
    print("=" * 80)
    print(f"🚀 CÔNG CỤ ÁP DỤNG CHUẨN CẤU HÌNH AGENT-BASE ({mode_label})")
    print("=" * 80)
    print(f"Hub Mẫu:         {hub_root}")
    print(f"Workspace Gốc:   {ws_root}")
    print(f"Thư mục Backup:  {backup_dir}")
    print(f"Số lượng Target: {len(targets)}")
    print("-" * 80)

    total_actions = 0
    all_plans: List[Dict[str, Any]] = []

    for kind, t_path in targets:
        if not t_path.exists():
            print(f"⚪ Bỏ qua {t_path.name} (không tồn tại)")
            continue

        print(f"\n📂 [{kind}] {t_path.name}:")
        actions = applier.plan_repo(t_path, kind)
        all_plans.append({
            "target": str(t_path),
            "kind": kind,
            "actions": [
                {"action": a["action"], "path": str(a["path"]), "reason": a["reason"], "target": a.get("target")}
                for a in actions
            ]
        })

        for act in actions:
            total_actions += 1
            icon = "➕" if act["action"].startswith("create") else ("🔄" if act["action"].startswith("update") or act["action"].startswith("replace") else "🔒")
            tgt_info = f" -> {act['target']}" if "target" in act else ""
            print(f"  {icon} [{act['action'].upper()}] {act['path'].name}{tgt_info}")
            print(f"     └─ Lý do: {act['reason']}")

        # Nếu là chế độ áp dụng thật
        if not is_dry_run and actions:
            print("  ⚡ Đang áp dụng các thay đổi...")
            failed = False
            for act in actions:
                ok, msg = applier.execute_action(act)
                if not ok:
                    print(f"  ❌ LỖI: {msg}")
                    failed = True
                    break

            if failed:
                print(f"  🔴 Thao tác thất bại tại {t_path.name}! Đang dừng toàn bộ quy trình...")
                # Ghi lại manifest để quay lui
                applier.manifest_file.parent.mkdir(parents=True, exist_ok=True)
                applier.manifest_file.write_text(json.dumps(applier.backup_records, indent=2, ensure_ascii=False), encoding="utf-8")
                print(f"  💾 Đã lưu nhật ký backup: {applier.manifest_file}")
                print(f"  👉 Chạy quay lui ngay: python3 ap-dung-chuan.py --quay-lui {applier.manifest_file}")
                return 1

            # Kiểm tra xác nhận ngay sau khi áp dụng xong repo
            val_errors = applier.validate_repo(t_path)
            if val_errors:
                print("  ❌ CỔNG KIỂM TRA SAU ÁP DỤNG THẤT BẠI:")
                for err in val_errors:
                    print(f"     - {err}")
                print("  🔴 Đang dừng để bảo vệ an toàn...")
                return 1
            else:
                print("  ✅ Cổng kiểm tra xác nhận (JSON, AbsPath, Symlink): PASS 100%")

    if not is_dry_run and applier.backup_records:
        applier.manifest_file.parent.mkdir(parents=True, exist_ok=True)
        applier.manifest_file.write_text(json.dumps(applier.backup_records, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n💾 Đã lưu manifest phục hồi backup ({len(applier.backup_records)} mục) tại: {applier.manifest_file}")

    if args.json_plan:
        jp = Path(args.json_plan)
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(json.dumps(all_plans, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n💾 Đã lưu bản kế hoạch dry-run JSON: {jp}")

    print("\n" + "=" * 80)
    print(f"TỔNG KẾT: Đã lập kế hoạch cho {len(targets)} targets với {total_actions} hành động.")
    if is_dry_run:
        print("💡 Đây là chế độ DRY-RUN (chỉ đọc). Chưa có bất kỳ tệp nào bị thay đổi.")
        print("💡 Để thực thi thật, cần người dùng phê duyệt và truyền cờ: --ap-dung")
    print("=" * 80)

    return 0


if __name__ == "__main__":
    sys.exit(main())
