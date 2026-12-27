#!/usr/bin/env python3
"""Đo ước lượng độ dày context và cảnh báo chủ động (Hook Claude Code + CLI check)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

TAIL_BYTES = 262_144  # 256 KB
MAX_STATE_SESSIONS = 50
BUCKETS = (60, 70, 80, 90)


def get_thresholds() -> tuple[int, int, int]:
    max_tokens = int(os.environ.get("CONTEXT_WATCH_MAX_TOKENS", "200000"))
    warn_pct = int(os.environ.get("CONTEXT_WATCH_WARN_PCT", "60"))
    crit_pct = int(os.environ.get("CONTEXT_WATCH_CRIT_PCT", "80"))
    return max(max_tokens, 1), warn_pct, crit_pct


def extract_usage_tokens(obj: Any) -> int | None:
    if not isinstance(obj, dict):
        return None
    usage = None
    msg = obj.get("message")
    if isinstance(msg, dict) and isinstance(msg.get("usage"), dict):
        usage = msg["usage"]
    elif isinstance(obj.get("usage"), dict):
        usage = obj["usage"]

    if not isinstance(usage, dict) or "input_tokens" not in usage:
        return None

    return (
        int(usage.get("input_tokens") or 0)
        + int(usage.get("cache_read_input_tokens") or 0)
        + int(usage.get("cache_creation_input_tokens") or 0)
        + int(usage.get("output_tokens") or 0)
    )


def estimate_transcript_tokens(path: Path) -> tuple[int, str]:
    size = path.stat().st_size
    if size <= 0:
        return 0, "size"

    with path.open("rb") as fh:
        if size > TAIL_BYTES:
            fh.seek(-TAIL_BYTES, os.SEEK_END)
            raw = fh.read()
            # Bỏ dòng đầu tiên có thể bị cắt giữa chừng
            nl = raw.find(b"\n")
            if nl != -1:
                raw = raw[nl + 1 :]
        else:
            raw = fh.read()

    text = raw.decode("utf-8", errors="ignore")
    for line in reversed(text.splitlines()):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        tokens = extract_usage_tokens(obj)
        if tokens is not None:
            return tokens, "usage"

    return int(size / 4), "size"


def get_state_file() -> Path:
    raw = os.environ.get(
        "CONTEXT_WATCH_STATE_FILE", "~/.local/state/context-watch/state.json"
    )
    return Path(raw).expanduser().resolve()


def load_state(state_path: Path) -> dict[str, Any]:
    if not state_path.is_file():
        return {"sessions": {}}
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("sessions"), dict):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return {"sessions": {}}


def save_state(state_path: Path, data: dict[str, Any]) -> None:
    sessions = data.get("sessions", {})
    if len(sessions) > MAX_STATE_SESSIONS:
        ordered = sorted(
            sessions.items(),
            key=lambda kv: float(kv[1].get("last_warn_ts", 0.0)),
            reverse=True,
        )[:MAX_STATE_SESSIONS]
        data["sessions"] = dict(ordered)

    state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = state_path.with_suffix(".json.tmp")
    tmp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    os.replace(tmp_path, state_path)


def compute_bucket(pct: int, warn_pct: int) -> int:
    matched = [b for b in BUCKETS if pct >= b]
    if matched:
        return matched[-1]
    return warn_pct if pct >= warn_pct else 0


def run_hook() -> int:
    try:
        raw_input = sys.stdin.read().strip()
        if not raw_input:
            return 0
        payload = json.loads(raw_input)
        if not isinstance(payload, dict):
            return 0

        transcript_raw = payload.get("transcript_path")
        if not transcript_raw:
            return 0
        transcript_path = Path(str(transcript_raw)).expanduser()
        if not transcript_path.is_file():
            return 0

        session_id = str(payload.get("session_id") or transcript_path.stem)
        max_tokens, warn_pct, crit_pct = get_thresholds()
        tokens, _method = estimate_transcript_tokens(transcript_path)
        pct = round((tokens / max_tokens) * 100)
        if pct < warn_pct:
            return 0

        bucket = compute_bucket(pct, warn_pct)
        state_path = get_state_file()
        state = load_state(state_path)
        sess_entry = state["sessions"].get(
            session_id, {"last_bucket": 0, "last_warn_ts": 0.0, "turns_since_warn": 0}
        )

        last_bucket = int(sess_entry.get("last_bucket", 0))
        turns_since = int(sess_entry.get("turns_since_warn", 0)) + 1

        should_warn = (bucket > last_bucket) or (pct >= crit_pct and turns_since >= 3)
        if not should_warn:
            sess_entry["turns_since_warn"] = turns_since
            state["sessions"][session_id] = sess_entry
            save_state(state_path, state)
            return 0

        sess_entry["last_bucket"] = max(last_bucket, bucket)
        sess_entry["last_warn_ts"] = time.time()
        sess_entry["turns_since_warn"] = 0
        state["sessions"][session_id] = sess_entry
        save_state(state_path, state)

        k = round(tokens / 1000)
        max_k = round(max_tokens / 1000)
        if pct >= crit_pct:
            msg = (
                f"🚨 [Context Watch ~{pct}% | ~{k}k/{max_k}k tokens] "
                'Context rất dày — khuyến nghị gõ /compact NGAY hoặc nhắn "note" '
                "để sang phiên mới tránh tốn nhiều token."
            )
        else:
            msg = (
                f"⚠️ [Context Watch ~{pct}% | ~{k}k/{max_k}k tokens] "
                'Context khá dày — nên gõ /compact hoặc nhắn "note" '
                "để gói ngữ cảnh sang phiên mới tiết kiệm token."
            )

        print(json.dumps({"systemMessage": msg}, ensure_ascii=False), flush=True)
        return 0
    except Exception:
        return 0


def find_latest_file(pattern: str) -> Path | None:
    home = Path.home()
    candidates = list(home.glob(pattern))
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)


def format_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.1f}MB"
    if num_bytes >= 1024:
        return f"{num_bytes / 1024:.1f}KB"
    return f"{num_bytes}B"


def session_label(agent: str, path: Path) -> str:
    if agent == "Antigravity":
        # .../.gemini/antigravity-cli/brain/<conv-id>/.system_generated/logs/transcript.jsonl
        try:
            return path.parents[2].name[:12]
        except IndexError:
            return path.stem[:12]
    return path.stem[:16]


def run_check() -> int:
    max_tokens, warn_pct, crit_pct = get_thresholds()
    sources = [
        ("Antigravity", ".gemini/antigravity-cli/brain/*/.system_generated/logs/transcript.jsonl"),
        ("Claude Code", ".claude/projects/*/*.jsonl"),
        ("Codex", ".codex/sessions/*/*/*/*.jsonl"),
    ]

    header = f"{'AGENT':<13} {'SESSION':<18} {'SIZE':<9} {'EST_TOKENS':<13} {'PCT':<6} {'LEVEL'}"
    print(header)
    print("-" * len(header))

    for agent, pattern in sources:
        latest = find_latest_file(pattern)
        if not latest:
            print(f"{agent:<13} {'(chưa có)':<18} {'-':<9} {'-':<13} {'-':<6} -")
            continue

        size = latest.stat().st_size
        tokens, method = estimate_transcript_tokens(latest)
        pct = round((tokens / max_tokens) * 100)
        if pct >= crit_pct:
            level = "ĐỎ"
        elif pct >= warn_pct:
            level = "VÀNG"
        else:
            level = "OK"

        tok_str = f"~{tokens // 1000}k ({method})"
        print(
            f"{agent:<13} {session_label(agent, latest):<18} {format_size(size):<9} {tok_str:<13} {f'{pct}%':<6} {level}"
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Kiểm tra & cảnh báo độ dày context cho Claude Code, Antigravity và Codex."
    )
    parser.add_argument(
        "--hook",
        action="store_true",
        help="Chạy ở chế độ Claude Code Stop hook (đọc JSON từ stdin).",
    )
    parser.add_argument(
        "action",
        nargs="?",
        default="check",
        choices=["check"],
        help="Hành động CLI (mặc định: check).",
    )
    args = parser.parse_args()
    if args.hook:
        return run_hook()
    return run_check()


if __name__ == "__main__":
    sys.exit(main())
