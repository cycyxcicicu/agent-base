#!/usr/bin/env python3
"""tests/test_agy_hooks_config.py

Kiểm thử cấu hình .agents/hooks.json và định dạng stdin/stdout Antigravity
cho SessionStart, PreInvocation, PreToolUse và PostToolUse.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
HOOKS_JSON = ROOT / ".agents" / "hooks.json"


class TestAgyHooksConfig(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.state_dir = self.tmp_dir / ".local"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.env = dict(os.environ, AGENT_BASE_STATE_DIR=str(self.state_dir))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_hooks_json_schema_and_portable_commands(self) -> None:
        raw = HOOKS_JSON.read_text(encoding="utf-8")
        self.assertNotIn("/Users/", raw)
        data = json.loads(raw)
        expected_keys = {
            "agent-base-session",
            "agent-base-knowledge",
            "agent-base-role-guard",
            "agent-base-delegation-guard",
            "agent-base-read-budget",
            "agent-base-knowledge-gate",
            "agent-base-read-tracker",
            "agent-base-stop-verify",
        }
        self.assertEqual(set(data.keys()), expected_keys)
        for key in expected_keys:
            self.assertTrue(data[key]["enabled"], key)

        session_handlers = data["agent-base-session"]["SessionStart"]
        self.assertIsInstance(session_handlers, list)
        self.assertIn("command", session_handlers[0])

        pre_inv_handlers = data["agent-base-knowledge"]["PreInvocation"]
        self.assertIsInstance(pre_inv_handlers, list)
        self.assertIn("command", pre_inv_handlers[0])

        pre_tool = data["agent-base-role-guard"]["PreToolUse"][0]
        self.assertIn("run_command", pre_tool["matcher"])
        self.assertIn("edit_file", pre_tool["matcher"])
        self.assertIn("call_mcp_tool", pre_tool["matcher"])
        self.assertIn("--mode tiered", pre_tool["hooks"][0]["command"])
        self.assertIn("--default-role dev", pre_tool["hooks"][0]["command"])

        del_tool = data["agent-base-delegation-guard"]["PreToolUse"][0]
        self.assertEqual(del_tool["matcher"], "invoke_subagent|send_message")
        self.assertIn("kiem-giao-viec-agy.py", del_tool["hooks"][0]["command"])
        self.assertIn("--default-role lead", del_tool["hooks"][0]["command"])

        budget_tool = data["agent-base-read-budget"]["PreToolUse"][0]
        self.assertEqual(budget_tool["matcher"], "read_file|view_file")
        self.assertIn("canh-bao-doc-ca-file.py", budget_tool["hooks"][0]["command"])
        self.assertIn("--engine antigravity", budget_tool["hooks"][0]["command"])

        stop_hook = data["agent-base-stop-verify"]["Stop"][0]
        self.assertIn("verify-gate.py", stop_hook["hooks"][0]["command"])
        self.assertIn("--engine antigravity", stop_hook["hooks"][0]["command"])

        kg_pre_tool = data["agent-base-knowledge-gate"]["PreToolUse"][0]
        self.assertIn("edit_file", kg_pre_tool["matcher"])
        self.assertIn("replace_file_content", kg_pre_tool["matcher"])
        self.assertIn("--mode tiered", kg_pre_tool["hooks"][0]["command"])

        post_tool = data["agent-base-read-tracker"]["PostToolUse"][0]
        self.assertEqual(post_tool["matcher"], "read_file|view_file")
        self.assertIn("hooks", post_tool)

    def test_session_map_agy_inject_steps_output(self) -> None:
        payload = {
            "conversationId": "c1",
            "workspacePaths": [str(ROOT)],
            "cwd": str(ROOT),
            "hookEventName": "SessionStart",
        }
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "session-map.py")],
            input=json.dumps(payload),
            cwd=ROOT / ".agents",
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = json.loads(proc.stdout)
        msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertTrue(len(msg) > 50)

    def test_knowledge_hook_agy_pre_invocation_casual_and_technical(self) -> None:
        casual_payload = {
            "conversationId": "c-casual",
            "workspacePaths": [str(ROOT)],
            "cwd": str(ROOT),
            "lastUserInput": "chào buổi sáng",
            "hookEventName": "PreInvocation",
        }
        proc_casual = subprocess.run(
            [sys.executable, str(SCRIPTS / "knowledge-hook.py")],
            input=json.dumps(casual_payload),
            cwd=ROOT / ".agents",
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_casual.returncode, 0, proc_casual.stderr)
        self.assertEqual(json.loads(proc_casual.stdout), {"injectSteps": []})

        tech_payload = {
            "conversationId": "c-tech",
            "workspacePaths": [str(ROOT)],
            "cwd": str(ROOT),
            "lastUserInput": "Tối ưu SQL query và index Liquibase cho Spring Boot",
            "hookEventName": "PreInvocation",
        }
        proc_tech = subprocess.run(
            [sys.executable, str(SCRIPTS / "knowledge-hook.py")],
            input=json.dumps(tech_payload),
            cwd=ROOT / ".agents",
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_tech.returncode, 0, proc_tech.stderr)
        out_tech = json.loads(proc_tech.stdout)
        self.assertTrue(len(out_tech["injectSteps"]) == 1)
        self.assertTrue(len(out_tech["injectSteps"][0]["systemMessage"]["systemMessage"]) > 20)

    def test_chuyen_hook_agy_pre_tool_use_from_agents_dir(self) -> None:
        payload = {
            "conversationId": "c1",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "run_command", "args": {"CommandLine": "git status"}},
        }
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "chuyen-hook-theo-cong-cu.py"), "--engine", "antigravity", "--warn-only"],
            input=json.dumps(payload),
            cwd=ROOT / ".agents",
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), {"decision": "allow"})

    def test_chan_khi_chua_doc_goi_agy_post_tool_use_read_tracker(self) -> None:
        payload = {
            "conversationId": "c1",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "read_file", "args": {"Path": ".agents/skills/tdd/SKILL.md"}},
        }
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "chan-khi-chua-doc-goi.py"), "--event", "PostToolUse"],
            input=json.dumps(payload),
            cwd=ROOT / ".agents",
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), {})
        usage_file = self.state_dir / "knowledge-usage.jsonl"
        self.assertTrue(usage_file.is_file())
        self.assertIn('"tdd"', usage_file.read_text(encoding="utf-8"))

    def test_canh_bao_doc_ca_file_antigravity_engine(self) -> None:
        kb_dir = self.tmp_dir / "agents" / "knowledge"
        kb_dir.mkdir(parents=True)
        big_md = kb_dir / "big-guide.md"
        big_md.write_text("\n".join(f"Line {i}" for i in range(1, 350)), encoding="utf-8")

        warn_payload = {
            "conversationId": "c1",
            "toolCall": {"name": "read_file", "args": {"Path": str(big_md)}},
        }
        proc_warn = subprocess.run(
            [sys.executable, str(SCRIPTS / "canh-bao-doc-ca-file.py"), "--engine", "antigravity"],
            input=json.dumps(warn_payload),
            cwd=self.tmp_dir,
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_warn.returncode, 0, proc_warn.stderr)
        out_warn = json.loads(proc_warn.stdout)
        self.assertEqual(out_warn["decision"], "allow")
        self.assertIn("NGÂN SÁCH CONTEXT", out_warn.get("reason", ""))

        sliced_payload = {
            "conversationId": "c1",
            "toolCall": {
                "name": "read_file",
                "args": {"Path": str(big_md), "StartLine": 1, "EndLine": 80},
            },
        }
        proc_ok = subprocess.run(
            [sys.executable, str(SCRIPTS / "canh-bao-doc-ca-file.py"), "--engine", "antigravity"],
            input=json.dumps(sliced_payload),
            cwd=self.tmp_dir,
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_ok.returncode, 0, proc_ok.stderr)
        self.assertEqual(json.loads(proc_ok.stdout), {"decision": "allow"})

    def test_verify_gate_stop_hook_antigravity_engine(self) -> None:
        repo = self.tmp_dir / "repo"
        repo.mkdir()
        trust_file = self.tmp_dir / "trust.json"
        (repo / "CLAUDE.md").write_text(
            "<!-- agentbase:verify: python3 -c \"import sys; sys.exit(1)\" -->\n",
            encoding="utf-8",
        )
        # Chưa trust -> trả {}
        untrusted = subprocess.run(
            [sys.executable, str(SCRIPTS / "verify-gate.py"), "hook", "--engine", "antigravity", "--root", str(repo), "--trust-file", str(trust_file)],
            input=json.dumps({"cwd": str(repo), "terminationReason": "NO_TOOL_CALL", "continuationActive": False}),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(untrusted.returncode, 0, untrusted.stderr)
        self.assertEqual(json.loads(untrusted.stdout), {})

        # Đánh dấu trust
        trust_proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "verify-gate.py"), "--trust", "--root", str(repo), "--trust-file", str(trust_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(trust_proc.returncode, 0, trust_proc.stderr)

        # Lệnh verify fail -> Antigravity trả decision: continue
        fail_proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "verify-gate.py"), "hook", "--engine", "antigravity", "--root", str(repo), "--trust-file", str(trust_file)],
            input=json.dumps({"cwd": str(repo), "terminationReason": "NO_TOOL_CALL", "continuationActive": False}),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(fail_proc.returncode, 0, fail_proc.stderr)
        out_fail = json.loads(fail_proc.stdout)
        self.assertEqual(out_fail["decision"], "continue")
        self.assertIn("thất bại", out_fail["reason"])

        # continuationActive=True hoặc USER_CANCELED -> không lặp, trả {}
        for extra in ({"continuationActive": True}, {"terminationReason": "USER_CANCELED"}):
            payload = {"cwd": str(repo), "terminationReason": "NO_TOOL_CALL", "continuationActive": False}
            payload.update(extra)
            skip_proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "verify-gate.py"), "hook", "--engine", "antigravity", "--root", str(repo), "--trust-file", str(trust_file)],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(skip_proc.returncode, 0, skip_proc.stderr)
            self.assertEqual(json.loads(skip_proc.stdout), {})


if __name__ == "__main__":
    unittest.main()
