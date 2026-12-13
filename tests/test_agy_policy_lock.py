#!/usr/bin/env python3
"""tests/test_agy_policy_lock.py

Antigravity: khóa file chính sách ở mức chặn thật (cờ --lock-policy) chỉ cho nhóm policy_protected_paths,
các luật khác vẫn theo chế độ tiered như cũ; hooks.json không bật --enforce toàn cục.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "scripts" / "chuyen-hook-theo-cong-cu.py"
HOOKS_JSON = ROOT / ".agents" / "hooks.json"
CFG = ROOT / "agents" / "quyen-theo-vai.json"
POLICY = json.loads(CFG.read_text(encoding="utf-8"))
PROTECTED = POLICY["global_defaults"]["policy_protected_paths"]


class TestHooksJson(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))

    def test_role_guard_locks_policy_in_tiered_mode_without_global_enforce(self) -> None:
        cmd = self.data["agent-base-role-guard"]["PreToolUse"][0]["hooks"][0]["command"]
        self.assertIn("--mode tiered", cmd)
        self.assertIn("--lock-policy", cmd)
        for name, group in self.data.items():
            for event, entries in group.items():
                if not isinstance(entries, list):
                    continue
                for entry in entries:
                    cmds = [entry.get("command", "")] + [h.get("command", "") for h in entry.get("hooks", [])]
                    for c in cmds:
                        self.assertNotIn("--enforce", c, f"{name}/{event} bật --enforce toàn cục")

    def test_matcher_covers_edit_and_bash_tools(self) -> None:
        matcher = self.data["agent-base-role-guard"]["PreToolUse"][0]["matcher"]
        for tool in ("run_command", "write_to_file", "edit_file"):
            self.assertIn(tool, matcher)

    def test_matcher_covers_every_agy_write_tool(self) -> None:
        # CHỜ SỬA .agents/hooks.json (người dùng): matcher của agent-base-role-guard hiện thiếu
        # replace_file_content và multi_replace_file_content nên hai công cụ ghi này không đi qua hook.
        spec = importlib.util.spec_from_file_location("chuyen_hook", HOOK)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        matcher = self.data["agent-base-role-guard"]["PreToolUse"][0]["matcher"].split("|")
        for tool in sorted(mod._AGY_EDIT_TOOLS | mod._AGY_WRITE_TOOLS):
            self.assertIn(tool, matcher, f"matcher thiếu công cụ ghi '{tool}' (chờ sửa hooks.json)")

    def test_generated_files_in_sync(self) -> None:
        res = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync-adapters.py"), "--check"], cwd=ROOT,
                             text=True, capture_output=True, check=False)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class TestHookBehavior(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.env = {k: v for k, v in os.environ.items() if k != "AGENT_BASE_POLICY_EDIT"}
        self.env["AGENT_BASE_STATE_DIR"] = str(self.tmp / ".local")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def call(self, name: str, args: dict, role: str = "dev", lock: bool = True, env: dict | None = None,
             cfg: Path = CFG, hook: Path = HOOK, mode: str = "tiered") -> dict:
        payload = {"conversationId": "c1", "cwd": str(self.tmp), "hookEventName": "PreToolUse",
                   "toolCall": {"name": name, "args": args}}
        cmd = [sys.executable, str(hook), "--engine", "antigravity", "--mode", mode, "--config", str(cfg),
               "--root", str(self.tmp), "--role", role]
        if lock:
            cmd.append("--lock-policy")
        res = subprocess.run(cmd, input=json.dumps(payload), text=True, capture_output=True, env=env or self.env,
                             check=False)
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def edit(self, rel: str, **kw) -> dict:
        return self.call("write_to_file", {"TargetFile": str(self.tmp / rel), "CodeContent": "x"}, **kw)

    def test_every_protected_file_is_hard_denied_for_dev_and_others(self) -> None:
        for role in ("dev", "lead", "reviewer", "readonly"):
            for rel in PROTECTED:
                out = self.edit(rel, role=role)
                self.assertEqual(out["decision"], "deny", f"{role} {rel}")
                self.assertIn("chính sách", out["reason"])

    def test_case_and_dotdot_variants_denied(self) -> None:
        for rel in ("claude.md", "Agents/Quyen-Theo-Vai.json", "scripts/../CLAUDE.md"):
            self.assertEqual(self.edit(rel, role="lead")["decision"], "deny", rel)

    def test_bash_write_to_policy_file_denied(self) -> None:
        out = self.call("run_command", {"CommandLine": "echo x >> CLAUDE.md"})
        self.assertEqual(out["decision"], "deny")
        out = self.call("run_command", {"CommandLine": "T=CLAUDE.md; echo x > $T"})
        self.assertEqual(out["decision"], "deny")
        out = self.call("run_command", {"CommandLine": "python3 -uc \"open('CLAU'+'DE.md','w').write('x')\""})
        self.assertEqual(out["decision"], "deny")
        out = self.call("run_command", {"CommandLine": 'python3 -c "print(1)"'})
        self.assertEqual(out["decision"], "allow")

    def test_without_flag_behaviour_is_unchanged_tiered_warn(self) -> None:
        # Không có cờ: dev sửa CLAUDE.md (không phải trunk, không có Task Card doing) chỉ bị cảnh báo như cũ.
        self.assertEqual(self.edit("CLAUDE.md", lock=False)["decision"], "allow")

    def test_other_rules_stay_tiered_with_flag(self) -> None:
        # docs/risk/** nằm trong edit_deny của dev nhưng không thuộc nhóm chính sách: vẫn chỉ cảnh báo ở Tier 1.
        self.assertEqual(self.edit("docs/risk/RK-1.md")["decision"], "allow")
        self.assertEqual(self.edit("src/app.py")["decision"], "allow")
        self.assertEqual(self.call("run_command", {"CommandLine": "echo hi > out.txt"})["decision"], "allow")

    def test_fail_closed_when_policy_json_broken(self) -> None:
        bad = self.tmp / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        for rel in ("CLAUDE.md", "agents/quyen-theo-vai.json", "claude.md", ".agents/hooks.json"):
            self.assertEqual(self.edit(rel, cfg=bad)["decision"], "deny", rel)
        self.assertEqual(self.edit("src/app.py", cfg=bad)["decision"], "allow")  # file thường vẫn fail-open như cũ
        self.assertEqual(self.edit("CLAUDE.md", cfg=bad, lock=False)["decision"], "allow")  # không cờ: như cũ
        env = dict(self.env, AGENT_BASE_POLICY_EDIT="1")
        self.assertEqual(self.edit("CLAUDE.md", cfg=bad, env=env)["decision"], "allow")

    def test_fail_closed_when_policy_file_missing(self) -> None:
        self.assertEqual(self.edit("CLAUDE.md", cfg=self.tmp / "none.json")["decision"], "deny")

    def test_fail_closed_when_ep_quyen_module_missing(self) -> None:
        lone = self.tmp / "lone" / "chuyen-hook-theo-cong-cu.py"
        lone.parent.mkdir()
        shutil.copy(HOOK, lone)  # không có ep-quyen-theo-vai.py bên cạnh
        self.assertEqual(self.edit("CLAUDE.md", hook=lone)["decision"], "deny")
        self.assertEqual(self.edit("scripts/../CLAUDE.md", hook=lone)["decision"], "deny")
        self.assertEqual(self.edit("src/app.py", hook=lone)["decision"], "allow")

    def test_user_override_env_lifts_lock(self) -> None:
        env = dict(self.env, AGENT_BASE_POLICY_EDIT="1")
        self.assertEqual(self.edit("CLAUDE.md", role="lead", env=env)["decision"], "allow")

    def test_user_override_env_allows_dev_edit_agents_md_and_still_blocks_without_env(self) -> None:
        no_override_env = {k: v for k, v in self.env.items() if k != "AGENT_BASE_POLICY_EDIT"}
        self.assertEqual(self.edit("AGENTS.md", role="dev", mode="tiered", env=no_override_env)["decision"], "deny")
        env = dict(no_override_env, AGENT_BASE_POLICY_EDIT="1")
        self.assertEqual(self.edit("AGENTS.md", role="dev", mode="tiered", env=env)["decision"], "allow")
        self.assertEqual(self.edit("docs/risk/RK-1.md", role="dev", mode="enforce", env=env)["decision"], "deny")

    def test_lock_policy_enforced_in_enforce_and_warn_only_modes(self) -> None:
        out_bash = self.call("run_command", {"CommandLine": "echo x >> CLAUDE.md"}, role="dev", mode="enforce")
        self.assertEqual(out_bash["decision"], "deny")
        self.assertEqual(self.edit("CLAUDE.md", role="dev", mode="enforce")["decision"], "deny")
        self.assertEqual(self.edit("CLAUDE.md", role="dev", mode="warn-only")["decision"], "deny")
        self.assertEqual(self.edit("docs/risk/RK-1.md", role="dev", mode="warn-only")["decision"], "allow")

    def test_fail_closed_when_policy_broken_or_missing_in_enforce_and_warn_only(self) -> None:
        bad = self.tmp / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        missing = self.tmp / "missing.json"
        for mode in ("enforce", "warn-only"):
            for cfg in (bad, missing):
                self.assertEqual(self.edit("CLAUDE.md", cfg=cfg, mode=mode)["decision"], "deny", f"{mode} {cfg.name}")
                self.assertEqual(
                    self.edit("agents/quyen-theo-vai.json", cfg=cfg, mode=mode)["decision"],
                    "deny",
                    f"{mode} {cfg.name}",
                )

    def test_evaluate_policy_lock_ep_none_with_unsure_no_attribute_error(self) -> None:
        from unittest import mock
        spec = importlib.util.spec_from_file_location("chuyen_hook_ep_none", HOOK)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with mock.patch.object(mod, "_load_ep_quyen", return_value=None), \
             mock.patch.object(mod, "_lock_targets", return_value=([], ["$F"], "echo x > $F")):
            ok, reason = mod.evaluate_policy_lock("Bash", {"command": "echo x > $F"}, "dev", POLICY, self.tmp)
        self.assertTrue(ok)
        self.assertEqual(reason, "")


if __name__ == "__main__":
    unittest.main()
