"""Đọc cấu hình đa dự án từ <project_root>/.agentbase/project.json và profiles/<profile>/profile.json."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_SAFE_PROFILE_RE = re.compile(r"^[a-zA-Z0-9_-]+$")


def _read_json_dict(path: Path) -> dict[str, Any]:
    """Đọc file JSON dạng dict an toàn, trả về {} nếu thiếu hoặc lỗi."""
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def load_project_config(project_root: Path, hub_root: Path | None = None) -> dict[str, Any]:
    """Hợp nhất cấu hình dự án (.agentbase/project.json) với profile tương ứng (mặc định trung lập)."""
    cfg_path = project_root / ".agentbase" / "project.json"
    proj_cfg = _read_json_dict(cfg_path)
    has_cfg = cfg_path.is_file()

    raw_profiles = list(proj_cfg.get("profiles") or [])
    single_prof = str(proj_cfg.get("profile") or "").strip()
    if single_prof and single_prof not in raw_profiles:
        raw_profiles.insert(0, single_prof)
    profiles = [str(p).strip() for p in raw_profiles if _SAFE_PROFILE_RE.match(str(p).strip())]

    search_roots = [project_root]
    if hub_root is not None and hub_root not in search_roots:
        search_roots.append(hub_root)
    default_hub = Path(__file__).resolve().parent.parent.parent
    if default_hub not in search_roots:
        search_roots.append(default_hub)

    prof_author = ""
    prof_maven: list[str] = []
    prof_guards: dict[str, Any] = {}
    for pname in profiles:
        for root in search_roots:
            cand = root / "profiles" / pname / "profile.json"
            if cand.is_file():
                pcfg = _read_json_dict(cand)
                if pcfg.get("liquibase_author"):
                    prof_author = str(pcfg["liquibase_author"]).strip()
                prof_maven.extend(pcfg.get("maven_filter_repos") or [])
                prof_guards.update(pcfg.get("mcp_skill_guards") or {})
                break

    eff_author = str(proj_cfg["liquibase_author"]).strip() if "liquibase_author" in proj_cfg else prof_author
    eff_maven = list(proj_cfg["maven_filter_repos"]) if "maven_filter_repos" in proj_cfg else list(dict.fromkeys(prof_maven))
    eff_guards = dict(proj_cfg["mcp_skill_guards"]) if "mcp_skill_guards" in proj_cfg else prof_guards

    return {
        "has_project_config": has_cfg,
        "profile": profiles[0] if profiles else "",
        "profiles": profiles,
        "stacks": list(proj_cfg.get("stacks") or []),
        "prefix": str(proj_cfg.get("prefix") or "").strip(),
        "liquibase_author": eff_author,
        "maven_filter_repos": eff_maven,
        "mcp_skill_guards": eff_guards,
    }
