#!/usr/bin/env python3
"""
sinh-quyen.py
Đọc quyen-theo-vai.json và sinh ra thư mục đầu ra (không ghi đè file thật):
  (a) Khối frontmatter `tools` và `disallowedTools` cho từng subagent (.claude/agents/<vai>.md)
  (b) Phần `permissions` chung rút gọn cho .claude/settings.json (bỏ mẫu trùng lặp)
  (c) Dữ liệu chính sách cho hook PreToolUse (hook-policy.json + cấu hình hooks)

Chế độ --so-sanh: so sánh với .claude/settings.json hiện tại (số mẫu bỏ trùng, mẫu mâu thuẫn như Grep).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model_theo_tang import dong_model_effort, tier_cua_vai  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def _dedupe_keep_order(items: list[str]) -> list[str]:
    """Loại bỏ phần tử trùng lặp nhưng giữ nguyên thứ tự xuất hiện đầu tiên."""
    return list(dict.fromkeys(items))


def build_subagent_frontmatter(role_name: str, role_cfg: dict, root: Path = ROOT) -> str:
    """Sinh khối YAML frontmatter cho subagent Claude Code đúng tên trường trong tài liệu."""
    tools = _dedupe_keep_order(role_cfg.get("tools", []))
    disallowed = _dedupe_keep_order(role_cfg.get("disallowedTools", []))
    desc = str(role_cfg.get("description", "")).replace('"', '\\"')
    lines = [
        "---",
        f"name: {role_name}",
        f'description: "{desc}"',
        f"tools: {', '.join(tools)}",
    ]
    if disallowed:
        lines.append(f"disallowedTools: {', '.join(disallowed)}")
    lines.extend(dong_model_effort(root, tier_cua_vai(root, role_name)))
    lines.append("---")
    return "\n".join(lines) + "\n"


def build_shared_permissions(config: dict, include_powershell: bool = False) -> dict:
    """Sinh khối permissions chung rút gọn cho .claude/settings.json."""
    gd = config["global_defaults"]
    raw_allow = _dedupe_keep_order(gd.get("base_read_allow", []))
    raw_deny = _dedupe_keep_order(gd.get("base_bash_deny", []))
    raw_ask = _dedupe_keep_order(gd.get("base_bash_ask", []))
    secret_deny = _dedupe_keep_order(gd.get("secret_read_deny", []))

    allow_rules = [f"Bash({p})" for p in raw_allow]
    deny_rules = [f"Read({p})" for p in secret_deny] + [f"Bash({p})" for p in raw_deny]
    ask_rules = [f"Bash({p})" for p in raw_ask]

    if include_powershell:
        allow_rules += [f"PowerShell({p})" for p in raw_allow]
        deny_rules += [f"PowerShell({p})" for p in raw_deny]
        ask_rules += [f"PowerShell({p})" for p in raw_ask]

    # Lưu ý: không đưa "Grep" vào permissions.deny khi đã gỡ khỏi subagent tools/đưa vào disallowedTools,
    # trừ khi muốn chặn cả phiên chính. Ở đây giữ Grep trong disallowedTools của subagent để hết mâu thuẫn.
    return {
        "$schema": "https://json.schemastore.org/claude-code-settings.json",
        "permissions": {
            "additionalDirectories": gd.get("additional_directories", ["../worktrees"]),
            "allow": _dedupe_keep_order(allow_rules),
            "deny": _dedupe_keep_order(deny_rules),
            "ask": _dedupe_keep_order(ask_rules),
        },
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Edit|Write|Bash|PowerShell",
                    "hooks": [
                        {
                            "type": "command",
                            "command": 'python3 "${CLAUDE_PROJECT_DIR}/scripts/ep-quyen-theo-vai.py"',
                            "timeout": 10,
                        }
                    ],
                }
            ]
        },
    }


def build_hook_policy(config: dict) -> dict:
    """Sinh file dữ liệu rút gọn cho hook ep-quyen-theo-vai.py tra cứu nhanh."""
    gd = config["global_defaults"]
    return {
        "version": config.get("version", "1.0.0"),
        "unassigned_role": gd.get("unassigned_role", "readonly"),
        "base_read_allow": _dedupe_keep_order(gd.get("base_read_allow", [])),
        "base_bash_deny": _dedupe_keep_order(gd.get("base_bash_deny", [])),
        "roles": {
            name: {
                "edit_allow": cfg.get("edit_allow", []),
                "edit_deny": cfg.get("edit_deny", []),
                "bash_mode": cfg.get("bash_mode", "readonly"),
                "bash_allow": cfg.get("bash_allow", []),
                "bash_deny": cfg.get("bash_deny", []),
            }
            for name, cfg in config.get("roles", {}).items()
        },
    }


def generate_all(config: dict, out_dir: Path, include_powershell: bool = False) -> dict:
    """Ghi toàn bộ kết quả sinh ra thư mục đầu ra (không chạm file thật)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    agents_dir = out_dir / "agents"
    agents_dir.mkdir(parents=True, exist_ok=True)

    written: dict[str, Path] = {}
    for role_name, role_cfg in config.get("roles", {}).items():
        if role_cfg.get("mode") == "primary":
            continue
        p = agents_dir / f"{role_name}.frontmatter.md"
        p.write_text(build_subagent_frontmatter(role_name, role_cfg), encoding="utf-8")
        written[f"agent:{role_name}"] = p

    settings_data = build_shared_permissions(config, include_powershell=include_powershell)
    settings_path = out_dir / "settings.generated.json"
    settings_path.write_text(json.dumps(settings_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    written["settings"] = settings_path

    hook_policy = build_hook_policy(config)
    hook_path = out_dir / "hook-policy.json"
    hook_path.write_text(json.dumps(hook_policy, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    written["hook_policy"] = hook_path
    return written


def compare_with_existing(config: dict, existing_settings_path: Path, existing_agents_dir: Path | None = None) -> dict:
    """So sánh cấu hình rút gọn mới với .claude/settings.json hiện tại."""
    new_settings = build_shared_permissions(config, include_powershell=False)
    new_perms = new_settings["permissions"]

    old_data = json.loads(existing_settings_path.read_text(encoding="utf-8"))
    old_perms = old_data.get("permissions", {})
    old_allow = old_perms.get("allow", [])
    old_deny = old_perms.get("deny", [])
    old_ask = old_perms.get("ask", [])

    ps_allow = sum(1 for x in old_allow if x.startswith("PowerShell("))
    ps_deny = sum(1 for x in old_deny if x.startswith("PowerShell("))
    ps_ask = sum(1 for x in old_ask if x.startswith("PowerShell("))

    # Phát hiện mẫu trùng giữa Bash(...) và PowerShell(...) hoặc trùng nội dung chuẩn hóa
    old_all = old_allow + old_deny + old_ask
    new_all = new_perms["allow"] + new_perms["deny"] + new_perms["ask"]

    conflicts: list[str] = []
    if "Grep" in old_deny and existing_agents_dir and existing_agents_dir.is_dir():
        agents_with_grep = []
        for f in sorted(existing_agents_dir.glob("*.md")):
            txt = f.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"^tools:\s*(.+)$", txt, re.M)
            if m and "Grep" in [t.strip() for t in m.group(1).split(",")]:
                agents_with_grep.append(f.stem)
        if agents_with_grep:
            conflicts.append(
                f"Mâu thuẫn Grep: 'Grep' nằm trong permissions.deny của settings.json nhưng vẫn có trong `tools:` của {len(agents_with_grep)} subagent ({', '.join(agents_with_grep[:5])}...)."
            )
    elif "Grep" in old_deny:
        conflicts.append("Mâu thuẫn Grep: 'Grep' nằm trong permissions.deny nhưng các subagent vẫn khai báo Grep trong tools.")

    return {
        "old_counts": {"allow": len(old_allow), "deny": len(old_deny), "ask": len(old_ask), "total": len(old_all)},
        "new_counts": {
            "allow": len(new_perms["allow"]),
            "deny": len(new_perms["deny"]),
            "ask": len(new_perms["ask"]),
            "total": len(new_all),
        },
        "powershell_duplicates_removed": {"allow": ps_allow, "deny": ps_deny, "ask": ps_ask, "total": ps_allow + ps_deny + ps_ask},
        "total_rules_reduced": len(old_all) - len(new_all),
        "conflicts": conflicts,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Sinh cấu hình phân quyền theo vai và so sánh với .claude/settings.json.")
    ap.add_argument("--config", default="quyen-theo-vai.json", help="Đường dẫn file quyen-theo-vai.json")
    ap.add_argument("--out-dir", default="out", help="Thư mục đầu ra (không ghi đè file thật)")
    ap.add_argument("--include-powershell", action="store_true", help="Sinh thêm mẫu PowerShell(...) nếu cần hỗ trợ Windows")
    ap.add_argument("--so-sanh", metavar="SETTINGS_JSON", default="", help="So sánh với file .claude/settings.json hiện có")
    ap.add_argument("--agents-dir", default="", help="Thư mục .claude/agents hiện có để kiểm tra mâu thuẫn tools khi --so-sanh")
    args = ap.parse_args()

    cfg_path = Path(args.config)
    config = json.loads(cfg_path.read_text(encoding="utf-8"))
    written = generate_all(config, Path(args.out_dir), include_powershell=args.include_powershell)
    print(f"[OK] Đã sinh {len(written)} tệp vào thư mục: {args.out_dir}")

    if args.so_sanh:
        agents_p = Path(args.agents_dir) if args.agents_dir else None
        report = compare_with_existing(config, Path(args.so_sanh), agents_p)
        print("\n=== SO SÁNH VỚI CẤU HÌNH HIỆN TẠI ===")
        print(f"Hiện tại : allow={report['old_counts']['allow']}, deny={report['old_counts']['deny']}, ask={report['old_counts']['ask']} (tổng={report['old_counts']['total']})")
        print(f"Rút gọn  : allow={report['new_counts']['allow']}, deny={report['new_counts']['deny']}, ask={report['new_counts']['ask']} (tổng={report['new_counts']['total']})")
        print(f"Bỏ lặp PowerShell: {report['powershell_duplicates_removed']['total']} mẫu")
        print(f"Tổng số mẫu giảm : {report['total_rules_reduced']} mẫu")
        for c in report["conflicts"]:
            print(f"Xung đột : {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
