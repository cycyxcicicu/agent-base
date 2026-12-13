#!/usr/bin/env python3
"""tests/test_kiem_giao_viec_agy.py

Kiểm chứng ánh xạ model AGY theo tầng (model_theo_tang.agy_model_tier)
và hook giám sát giao việc/hỏi giữa các vai cho Antigravity (kiem-giao-viec-agy.py).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import model_theo_tang as mtt  # noqa: E402

HOOK = ROOT / "scripts" / "kiem-giao-viec-agy.py"
CFG = ROOT / "agents" / "quyen-theo-vai.json"


class TestAgyModelTier(unittest.TestCase):
    def test_agy_model_tier_mapping(self) -> None:
        self.assertEqual(mtt.agy_model_tier("strong"), "pro")
        self.assertEqual(mtt.agy_model_tier("standard"), "flash")
        self.assertEqual(mtt.agy_model_tier("fast"), "flash_lite")
        self.assertEqual(mtt.agy_model_tier(None), "inherit")
        self.assertEqual(mtt.agy_model_tier(""), "inherit")
        self.assertEqual(mtt.agy_model_tier("unknown"), "inherit")


class TestKiemGiaoViecAgy(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.state = self.tmp / ".local"
        self.state.mkdir(parents=True)
        self.env = {k: v for k, v in os.environ.items() if k != "AGENT_BASE_STATE_DIR"}
        self.env["AGENT_BASE_STATE_DIR"] = str(self.state)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(self, payload: str | dict, role: str = "lead", enforce: bool = False) -> tuple[int, str, str]:
        cmd = [sys.executable, str(HOOK), "--config", str(CFG), "--root", str(self.tmp), "--role", role]
        if enforce:
            cmd.append("--enforce")
        raw = payload if isinstance(payload, str) else json.dumps(payload)
        res = subprocess.run(cmd, input=raw, text=True, capture_output=True, env=self.env, check=False)
        return res.returncode, res.stdout, res.stderr

    def test_lead_invoke_dev_allowed_and_logged_without_prompt(self) -> None:
        payload = {
            "conversationId": "conv-lead-1",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "invoke_subagent",
                "args": {"TypeName": "dev", "Role": "Backend Dev", "Prompt": "SECRET_PROMPT_TEXT"},
            },
        }
        code, out, err = self._run(payload, role="lead", enforce=True)
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out), {"decision": "allow"})
        log_file = self.state / "giao-viec.jsonl"
        self.assertTrue(log_file.is_file())
        log_text = log_file.read_text(encoding="utf-8")
        self.assertIn('"dich": "dev"', log_text)
        self.assertNotIn("SECRET_PROMPT_TEXT", log_text)

    def test_dev_invoke_reviewer_warns_then_denies_with_enforce(self) -> None:
        payload = {
            "conversationId": "conv-dev-1",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "invoke_subagent",
                "args": {"TypeName": "reviewer", "Role": "Code Reviewer", "Prompt": "Review this"},
            },
        }
        code, out, err = self._run(payload, role="dev", enforce=False)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "allow")
        self.assertIn("reviewer", err)

        code, out, _ = self._run(payload, role="dev", enforce=True)
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["decision"], "deny")
        self.assertIn("reviewer", data["reason"])

    def test_forbidden_model_fable_denied_even_without_enforce(self) -> None:
        for bad_model in ("fable", "claude-fable"):
            payload = {
                "conversationId": "conv-lead-2",
                "hookEventName": "PreToolUse",
                "toolCall": {
                    "name": "invoke_subagent",
                    "args": {"TypeName": "dev", "Role": "Dev", "Prompt": "Do it", "Model": bad_model},
                },
            }
            code, out, _ = self._run(payload, role="lead", enforce=False)
            self.assertEqual(code, 0)
            data = json.loads(out)
            self.assertEqual(data["decision"], "deny", bad_model)
            self.assertIn("model-bi-cam", data["reason"])

    def test_send_message_turn_limit_for_non_lead(self) -> None:
        payload = {
            "conversationId": "conv-dev-2",
            "hookEventName": "PreToolUse",
            "toolCall": {
                "name": "send_message",
                "args": {"Recipient": "qa", "Message": "Check please"},
            },
        }
        for _ in range(2):
            code, out, _ = self._run(payload, role="dev", enforce=True)
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["decision"], "allow")

        code, out, err = self._run(payload, role="dev", enforce=False)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "allow")
        self.assertIn("lượt", err)

        code, out, _ = self._run(payload, role="dev", enforce=True)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "deny")

    def test_other_tool_allowed_silently_and_bad_json_handled(self) -> None:
        other = {
            "conversationId": "conv-1",
            "hookEventName": "PreToolUse",
            "toolCall": {"name": "read_file", "args": {"Path": "README.md"}},
        }
        code, out, err = self._run(other, role="dev", enforce=True)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), {"decision": "allow"})
        self.assertEqual(err, "")

        code, out, err = self._run("{bad", role="dev", enforce=False)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "allow")
        self.assertTrue(err.strip())

        code, out, _ = self._run("{bad", role="dev", enforce=True)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "deny")


if __name__ == "__main__":
    unittest.main()
