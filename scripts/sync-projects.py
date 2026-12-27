#!/usr/bin/env python3
"""Đồng bộ .claude/rules/ từ hub agent-base sang các dự án con đã khai báo .agentbase/project.json."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))

from agent_core.core.project_config import load_project_config  # noqa: E402


def _discover_project_roots(hub_root: Path) -> list[Path]:
    """Thu thập danh sách dự án ngoài hub có .agentbase/project.json hoặc nằm trong projects.local.json."""
    found: list[Path] = []
    seen: set[Path] = set()

    def _add(cand: Path) -> None:
        try:
            res = cand.resolve()
        except Exception:
            return
        if res == hub_root.resolve() or not res.is_dir() or res in seen:
            return
        if (res / ".agentbase" / "project.json").is_file():
            seen.add(res)
            found.append(res)

    plocal = hub_root / "projects.local.json"
    if plocal.is_file():
        try:
            data = json.loads(plocal.read_text(encoding="utf-8"))
            for item in data.get("projects") or []:
                if isinstance(item, dict) and item.get("path"):
                    _add(Path(str(item["path"])))
        except Exception:
            pass

    for sibling in sorted(hub_root.parent.iterdir()):
        if sibling.is_dir():
            _add(sibling)
    return found


def _collect_rule_sources(hub_root: Path, cfg: dict) -> list[Path]:
    """Tổng hợp danh sách file rule nguồn theo hub + stacks + profiles của dự án."""
    sources: list[Path] = []
    seen_names: set[str] = set()

    def _append_dir(rule_dir: Path) -> None:
        if not rule_dir.is_dir():
            return
        for f in sorted(rule_dir.glob("*.md")):
            if f.name not in seen_names:
                seen_names.add(f.name)
                sources.append(f)

    _append_dir(hub_root / ".claude" / "rules")
    for st in cfg.get("stacks") or []:
        _append_dir(hub_root / "stacks" / str(st) / "rules")
    for pf in cfg.get("profiles") or []:
        _append_dir(hub_root / "profiles" / str(pf) / "rules")
    return sources


def sync_one_project(project_root: Path, hub_root: Path, dry_run: bool = False) -> dict:
    """Đồng bộ .claude/rules/ cho 1 dự án con (giữ nguyên settings.local.json và .env*)."""
    cfg = load_project_config(project_root, hub_root)
    sources = _collect_rule_sources(hub_root, cfg)
    rules_dst = project_root / ".claude" / "rules"
    updated: list[str] = []
    unchanged: list[str] = []

    if not dry_run:
        rules_dst.mkdir(parents=True, exist_ok=True)
    for src in sources:
        dst = rules_dst / src.name
        src_bytes = src.read_bytes()
        if dst.is_file() and dst.read_bytes() == src_bytes:
            unchanged.append(src.name)
            continue
        if not dry_run:
            if dst.is_file():
                shutil.copy2(dst, dst.with_suffix(dst.suffix + ".bak"))
            shutil.copy2(src, dst)
        updated.append(src.name)

    excl = project_root / ".git" / "info" / "exclude"
    if not dry_run and excl.parent.is_dir():
        lines = excl.read_text(encoding="utf-8").splitlines() if excl.is_file() else []
        changed_excl = False
        for entry in (".agentbase/", ".claude/rules/"):
            if entry not in lines:
                lines.append(entry)
                changed_excl = True
        if changed_excl:
            excl.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    return {"project": project_root.name, "updated": updated, "unchanged": unchanged}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đồng bộ .claude/rules/ sang các dự án con đã cấu hình .agentbase/project.json.")
    ap.add_argument("--dry-run", action="store_true", help="Chỉ báo cáo dự kiến thay đổi, không ghi file.")
    ap.add_argument("--root", type=str, default=None, help="Chỉ đồng bộ 1 dự án cụ thể.")
    args = ap.parse_args(argv)

    if args.root:
        cand = Path(args.root).resolve()
        if cand == HUB_ROOT.resolve() or not (cand / ".agentbase" / "project.json").is_file():
            print(f"LỖI: --root không hợp lệ hoặc thiếu .agentbase/project.json: {cand}", file=sys.stderr)
            return 1
        targets = [cand]
    else:
        targets = _discover_project_roots(HUB_ROOT)
    if not targets:
        print("Không tìm thấy dự án con nào có .agentbase/project.json.")
        return 0
    for proj in targets:
        res = sync_one_project(proj, HUB_ROOT, dry_run=args.dry_run)
        mode = "[DRY-RUN] " if args.dry_run else ""
        print(f"{mode}{res['project']}: updated={res['updated']} (unchanged={len(res['unchanged'])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
