#!/usr/bin/env python3
"""scripts/model_theo_tang.py

Nguồn duy nhất cho ánh xạ model_tier -> (model, effort) của subagent Claude Code, đọc từ agents/model-theo-tang.json.
Dùng chung cho sync-adapters.py và sinh-quyen.py để hai nơi sinh frontmatter cho kết quả giống nhau.
Thiếu file / thiếu tầng -> trả `model: inherit` (không lỗi).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

TEP_BANG = Path("agents") / "model-theo-tang.json"
INHERIT = ["model: inherit"]
_AGY_TIER_MAP = {"strong": "pro", "standard": "flash", "fast": "flash_lite"}


def agy_model_tier(tier: str | None) -> str:
    """Ánh xạ tầng của vai sang model tier chuẩn trong frontmatter .agents/agents/*.md."""
    return _AGY_TIER_MAP.get(str(tier or "").strip(), "inherit")


def tai_bang(root: Path) -> dict:
    """Đọc bảng tầng; lỗi hoặc thiếu file -> {}."""
    try:
        data = json.loads((root / TEP_BANG).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def dong_model_effort(root: Path, tier: str | None) -> list[str]:
    """Hai dòng frontmatter `model:`/`effort:` theo tầng, hoặc `model: inherit`."""
    muc = tai_bang(root).get("claude", {}).get(str(tier or ""))
    if not isinstance(muc, dict) or not muc.get("model") or not muc.get("effort"):
        return list(INHERIT)
    return [f"model: {muc['model']}", f"effort: {muc['effort']}"]


def tier_cua_vai(root: Path, vai: str) -> str | None:
    """Đọc model_tier trong frontmatter agents/roles/<vai>.md."""
    try:
        head = (root / "agents" / "roles" / f"{vai}.md").read_text(encoding="utf-8").split("\n---", 1)[0]
    except OSError:
        return None
    m = re.search(r"^model_tier:\s*(\S+)", head, re.MULTILINE)
    return m.group(1) if m else None
