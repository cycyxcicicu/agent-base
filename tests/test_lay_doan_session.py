"""Mã phiên lay-doan.py ghi vào nhật ký phải khớp mã phiên mà cổng tri thức dùng để lọc."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_SESSION_VARS = ("ANTIGRAVITY_CONVERSATION_ID", "CLAUDE_CODE_SESSION_ID", "CLAUDE_SESSION_ID", "AGENT_BASE_SESSION_ID")


class TestLayDoanSession(unittest.TestCase):
    def _recorded_session(self, **session_env: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "demo" / "SKILL.md"
            skill.parent.mkdir()
            skill.write_text("dong 1\n", encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if k not in _SESSION_VARS}
            env.update(session_env, AGENT_BASE_STATE_DIR=str(Path(tmp) / ".local"))
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lay-doan.py"), f"{skill}:1-1", "--root", tmp],
                env=env, capture_output=True, text=True, check=True,
            )
            log = (Path(tmp) / ".local" / "knowledge-usage.jsonl").read_text(encoding="utf-8")
            return json.loads(log.splitlines()[-1])["session_id"]

    def test_antigravity_conversation_wins_over_inherited_claude_session(self):
        got = self._recorded_session(ANTIGRAVITY_CONVERSATION_ID="agy-1", CLAUDE_CODE_SESSION_ID="claude-1")
        self.assertEqual(got, "agy-1")

    def test_claude_session_used_outside_antigravity(self):
        self.assertEqual(self._recorded_session(CLAUDE_CODE_SESSION_ID="claude-1"), "claude-1")


if __name__ == "__main__":
    unittest.main()
