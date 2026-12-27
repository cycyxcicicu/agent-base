#!/usr/bin/env python3
"""tests/test_role_enforcement_and_zones.py

Kiểm thử tích hợp cơ chế phân quyền theo vai, vùng tri thức (file + MCP XERJ/Graphify),
khóa gói tri thức trước khi sửa mã nguồn, và cấu hình adapter Claude Code / Antigravity.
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
QUYEN_CFG = ROOT / "agents" / "quyen-theo-vai.json"
VUNG_CFG = ROOT / "agents" / "vung-tri-thuc.json"


def _run_hook(script_name: str, payload: dict, extra_args: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPTS / script_name), *extra_args]
    return subprocess.run(
        cmd,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        env=env,
        cwd=ROOT,
        check=False,
    )


class TestRoleEnforcementAndZones(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.state_dir = self.tmp_dir / ".local"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.env = dict(os.environ, AGENT_BASE_STATE_DIR=str(self.state_dir))
        # Hook lọc nhật ký theo mã phiên; không để mã phiên thật của máy lọt vào test.
        self.env.pop("CLAUDE_CODE_SESSION_ID", None)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_lead_blocked_editing_src_and_allowed_editing_tasks(self) -> None:
        deny_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Edit", "tool_input": {"file_path": "src/foo.py"}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--default-role", "lead", "--enforce"],
            env=self.env,
        )
        self.assertEqual(deny_res.returncode, 0, deny_res.stderr)
        out = json.loads(deny_res.stdout)
        hook_out = out["hookSpecificOutput"]
        self.assertEqual(hook_out["hookEventName"], "PreToolUse")
        self.assertEqual(hook_out["permissionDecision"], "deny")
        self.assertIn("lead", hook_out["permissionDecisionReason"])
        self.assertIn("dev", hook_out["permissionDecisionReason"])

        allow_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Write", "tool_input": {"file_path": "tasks/T-1.md"}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--default-role", "lead", "--enforce"],
            env=self.env,
        )
        self.assertEqual(allow_res.returncode, 0)
        self.assertEqual(allow_res.stdout.strip(), "")

    def test_reviewer_blocked_src_and_allowed_safe_pipe_bash(self) -> None:
        deny_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Edit", "agent_type": "reviewer", "tool_input": {"file_path": "agent_core/cli.py"}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        out = json.loads(deny_res.stdout)
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")

        ok_bash = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Bash", "agent_type": "reviewer", "tool_input": {"command": 'git status | grep "modified"'}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(ok_bash.returncode, 0)
        self.assertEqual(ok_bash.stdout.strip(), "")

    def test_dev_worktree_and_secret_exemptions(self) -> None:
        wt_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Edit", "agent_type": "dev", "tool_input": {"file_path": "../worktrees/T-01/src/App.java"}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(wt_res.returncode, 0)
        self.assertEqual(wt_res.stdout.strip(), "")

        agents_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Write", "agent_type": "dev", "tool_input": {"file_path": "AGENTS.md"}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(agents_res.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

        env_secret_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Write", "agent_type": "dev", "tool_input": {"file_path": ".env.local"}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(env_secret_res.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

        sec_example = _run_hook(
            "security-hook.py",
            {"tool_name": "Write", "cwd": str(self.tmp_dir), "tool_input": {"file_path": ".env.example"}},
            [],
            env=self.env,
        )
        self.assertEqual(sec_example.returncode, 0)

        sec_local = _run_hook(
            "security-hook.py",
            {"tool_name": "Write", "cwd": str(self.tmp_dir), "tool_input": {"file_path": ".env.local"}},
            [],
            env=self.env,
        )
        self.assertEqual(sec_local.returncode, 2)

    def test_subagent_start_and_stop_events(self) -> None:
        start_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"agent_type": "dev", "agent_id": "sub-1", "session_id": "sess-1"},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--event", "SubagentStart"],
            env=self.env,
        )
        self.assertEqual(start_res.returncode, 0)
        start_json = json.loads(start_res.stdout)
        self.assertEqual(start_json["hookSpecificOutput"]["hookEventName"], "SubagentStart")
        self.assertIn("Role Envelope: dev", start_json["hookSpecificOutput"]["additionalContext"])

        stop_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"agent_type": "dev", "agent_id": "sub-1", "session_id": "sess-1"},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--event", "SubagentStop"],
            env=self.env,
        )
        self.assertEqual(stop_res.returncode, 0)
        self.assertTrue((self.state_dir / "subagent-sessions.jsonl").is_file())

    def test_kiem_vung_tri_thuc_blocks_out_of_zone_file_and_mcp(self) -> None:
        srs_read = _run_hook(
            "kiem-vung-tri-thuc.py",
            {"tool_name": "Read", "agent_type": "dev", "tool_input": {"file_path": "agents/knowledge/srs/uc-01.md"}},
            ["--config", str(QUYEN_CFG), "--vung", str(VUNG_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        srs_json = json.loads(srs_read.stdout)["hookSpecificOutput"]
        self.assertEqual(srs_json["permissionDecision"], "deny")
        self.assertIn("hoi-vai.py", srs_json["permissionDecisionReason"])
        self.assertIn("SendMessage", srs_json["permissionDecisionReason"])

        xerj_call = _run_hook(
            "kiem-vung-tri-thuc.py",
            {
                "tool_name": "mcp__xerj__xerj_search",
                "agent_type": "dev",
                "tool_input": {"query": "payment flow", "index": "agentbase-srs"},
            },
            ["--config", str(QUYEN_CFG), "--vung", str(VUNG_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        xerj_json = json.loads(xerj_call.stdout)["hookSpecificOutput"]
        self.assertEqual(xerj_json["permissionDecision"], "deny")
        self.assertIn("hoi-vai.py", xerj_json["permissionDecisionReason"])

        graphify_call = _run_hook(
            "kiem-vung-tri-thuc.py",
            {
                "tool_name": "mcp__graphify__query_graph",
                "agent_type": "dev",
                "tool_input": {"path": "agents/knowledge/cso-security-framework.md"},
            },
            ["--config", str(QUYEN_CFG), "--vung", str(VUNG_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(graphify_call.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_kiem_vung_allows_shared_zone_and_non_knowledge_paths(self) -> None:
        shared_res = _run_hook(
            "kiem-vung-tri-thuc.py",
            {"tool_name": "Read", "agent_type": "dev", "tool_input": {"file_path": "agents/knowledge/glossary.md"}},
            ["--config", str(QUYEN_CFG), "--vung", str(VUNG_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(shared_res.stdout.strip(), "")

        code_res = _run_hook(
            "kiem-vung-tri-thuc.py",
            {"tool_name": "Read", "agent_type": "dev", "tool_input": {"file_path": "src/main/java/OrderService.java"}},
            ["--config", str(QUYEN_CFG), "--vung", str(VUNG_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(code_res.stdout.strip(), "")

    def test_chan_khi_chua_doc_goi_enforce_and_fast_path_exemptions(self) -> None:
        card = self.tmp_dir / "tasks" / "T-42.md"
        card.parent.mkdir(parents=True)
        card.write_text(
            "---\nid: T-42\nstatus: doing\n---\n\n## Gói tri thức và skill (tự sinh)\n- Kỹ năng:\n  - `tdd`\n- Tri thức:\n  - `Design:clean-architecture`\n",
            encoding="utf-8",
        )
        (self.state_dir / "current-task").write_text(str(card) + "\n", encoding="utf-8")

        blocked = _run_hook(
            "chan-khi-chua-doc-goi.py",
            {"tool_name": "Edit", "tool_input": {"file_path": "src/service.py"}},
            ["--root", str(self.tmp_dir), "--card", str(card), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(blocked.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

        # Fast-Path exemptions: test file and non-code file always allowed even without usage log
        test_ok = _run_hook(
            "chan-khi-chua-doc-goi.py",
            {"tool_name": "Write", "tool_input": {"file_path": "tests/test_service.py"}},
            ["--root", str(self.tmp_dir), "--card", str(card), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(test_ok.stdout)["hookSpecificOutput"]["permissionDecision"], "allow")

        doc_ok = _run_hook(
            "chan-khi-chua-doc-goi.py",
            {"tool_name": "Edit", "tool_input": {"file_path": "docs/notes/inbox/note.md"}},
            ["--root", str(self.tmp_dir), "--card", str(card), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(doc_ok.stdout)["hookSpecificOutput"]["permissionDecision"], "allow")

        # After recording knowledge usage, Edit on src/service.py is allowed
        (self.state_dir / "knowledge-usage.jsonl").write_text(
            json.dumps({"source": "post_read", "hits": ["Design:clean-architecture"], "skills": ["tdd"]}) + "\n",
            encoding="utf-8",
        )
        allowed = _run_hook(
            "chan-khi-chua-doc-goi.py",
            {"tool_name": "Edit", "tool_input": {"file_path": "src/service.py"}},
            ["--root", str(self.tmp_dir), "--card", str(card), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(allowed.stdout)["hookSpecificOutput"]["permissionDecision"], "allow")

    def test_claude_settings_and_agents_wiring_and_knowledge_hook_output(self) -> None:
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        hooks = settings["hooks"]
        pre_cmds = [h["command"] for entry in hooks["PreToolUse"] for h in entry.get("hooks", [])]
        self.assertTrue(any("ep-quyen-theo-vai.py" in c and "--default-role dev" in c and "--enforce" in c for c in pre_cmds))
        self.assertTrue(any("chan-khi-chua-doc-goi.py" in c and "--enforce" in c for c in pre_cmds))
        self.assertTrue(any("kiem-vung-tri-thuc.py" in c and "--warn-only" in c for c in pre_cmds))
        self.assertIn("SubagentStart", hooks)
        self.assertIn("SubagentStop", hooks)

        reviewer_md = (ROOT / ".claude" / "agents" / "reviewer.md").read_text(encoding="utf-8")
        self.assertIn("disallowedTools:", reviewer_md)
        self.assertIn("--enforce", reviewer_md)
        self.assertIn("PostToolUse", hooks)
        self.assertNotIn("Bash(git commit:*)", settings["permissions"]["deny"])
        self.assertNotIn("Bash(git push:*)", settings["permissions"]["deny"])
        self.assertNotIn("Bash(git add:*)", settings["permissions"]["deny"])

        dev_md = (ROOT / ".claude" / "agents" / "dev.md").read_text(encoding="utf-8")
        dev_tools = next(line for line in dev_md.splitlines() if line.startswith("tools:"))
        self.assertNotIn("Grep", dev_tools)

    def test_dev_allowed_in_agent_base_hub_but_blocked_downstream_scripts(self) -> None:
        hub_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Edit", "agent_type": "dev", "tool_input": {"file_path": str(ROOT / "scripts" / "sync-adapters.py")}},
            ["--config", str(QUYEN_CFG), "--root", str(ROOT), "--enforce"],
            env=self.env,
        )
        self.assertEqual(hub_res.stdout.strip(), "")

        downstream_hub_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Edit", "agent_type": "dev", "tool_input": {"file_path": str(self.tmp_dir / "scripts" / "verify-gate.py")}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(json.loads(downstream_hub_res.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

        downstream_local_res = _run_hook(
            "ep-quyen-theo-vai.py",
            {"tool_name": "Edit", "agent_type": "dev", "tool_input": {"file_path": str(self.tmp_dir / "scripts" / "helper.py")}},
            ["--config", str(QUYEN_CFG), "--root", str(self.tmp_dir), "--enforce"],
            env=self.env,
        )
        self.assertEqual(downstream_local_res.stdout.strip(), "")

        casual = _run_hook("knowledge-hook.py", {"prompt": "chào buổi sáng"}, ["--root", str(ROOT)], env=self.env)
        self.assertEqual(casual.returncode, 0)
        self.assertEqual(casual.stdout.strip(), "")

        tech = _run_hook(
            "knowledge-hook.py",
            {"prompt": "Tối ưu SQL query và index Liquibase cho Spring Boot"},
            ["--root", str(ROOT)],
            env=self.env,
        )
        self.assertEqual(tech.returncode, 0)
        tech_out = json.loads(tech.stdout)["hookSpecificOutput"]
        self.assertEqual(tech_out["hookEventName"], "UserPromptSubmit")
        self.assertTrue(len(tech_out["additionalContext"]) > 20)


if __name__ == "__main__":
    unittest.main()
