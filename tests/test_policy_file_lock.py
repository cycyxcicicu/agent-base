#!/usr/bin/env python3
"""tests/test_policy_file_lock.py

Chứng minh file chính sách/hook bị khóa cho mọi vai bởi hàm `_policy_protected_match`
(không phụ thuộc edit_deny của từng vai), và các vai khác không đổi quyền.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
POLICY = json.loads((ROOT / "agents" / "quyen-theo-vai.json").read_text(encoding="utf-8"))

_spec = importlib.util.spec_from_file_location("ep_quyen", ROOT / "scripts" / "ep-quyen-theo-vai.py")
ep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ep)

PROTECTED = [
    "agents/quyen-theo-vai.json",
    "agents/vung-tri-thuc.json",
    "CLAUDE.md",
    "CODEX.md",
    "GEMINI.md",
    "AGENTS.md",
    ".claude/settings.json",
    ".claude/settings.local.json",
    ".agents/hooks.json",
    "scripts/ep-quyen-theo-vai.py",
    "scripts/kiem-vung-tri-thuc.py",
    "scripts/chan-khi-chua-doc-goi.py",
    "scripts/security-hook.py",
    "scripts/bash_ghi_file.py",
    "scripts/nhat_ky_vai.py",
    "scripts/kiem-giao-viec.py",
]
OPTIONAL = {".claude/settings.local.json"}  # file cục bộ, có thể chưa tồn tại

# Vai giả có quyền ghi tuyệt đối và không có edit_deny: chỉ lớp khóa chính sách mới chặn được.
OPEN_ROLE = {
    "edit_allow": ["*"], "edit_deny": [], "bash_mode": "full", "bash_allow": ["*"], "bash_deny": [],
}


def _policy_open() -> dict:
    pol = copy.deepcopy(POLICY)
    pol["roles"]["open"] = copy.deepcopy(OPEN_ROLE)
    return pol


def _policy_dev_no_deny() -> dict:
    pol = copy.deepcopy(POLICY)
    pol["roles"]["dev"]["edit_deny"] = []
    return pol


def _clean_env() -> dict:
    return {k: v for k, v in os.environ.items() if k != "AGENT_BASE_POLICY_EDIT"}


def _call(tool: str, tool_input: dict, role: str, policy: dict = POLICY, env: dict | None = None):
    with mock.patch.dict(os.environ, _clean_env() if env is None else env, clear=True):
        return ep.evaluate_tool_call(tool, tool_input, role, policy, ROOT)


def _edit(role: str, rel: str, tool: str = "Edit", policy: dict = POLICY):
    return _call(tool, {"file_path": str(ROOT / rel)}, role, policy)


class TestPolicyFileLock(unittest.TestCase):
    def test_protected_files_exist(self) -> None:
        for rel in PROTECTED:
            if rel not in OPTIONAL:
                self.assertTrue((ROOT / rel).is_file(), rel)

    def test_dev_blocked_by_lock_even_without_edit_deny(self) -> None:
        pol = _policy_dev_no_deny()
        for rel in PROTECTED:
            for tool in ("Edit", "Write"):
                ok, reason = _edit("dev", rel, tool, pol)
                self.assertFalse(ok, f"dev vẫn sửa được {rel} qua {tool}")
                self.assertIn("chính sách", reason)

    def test_dev_edit_deny_lists_every_protected_file(self) -> None:
        deny = POLICY["roles"]["dev"]["edit_deny"]
        for rel in PROTECTED:
            self.assertIn(rel, deny)
        for rel in PROTECTED:
            self.assertIn(rel, POLICY["global_defaults"]["policy_protected_paths"])
            self.assertIn(rel, ep._DEFAULT_POLICY_PROTECTED)

    def test_open_role_blocked_on_every_protected_file(self) -> None:
        pol = _policy_open()
        for rel in PROTECTED:
            ok, reason = _edit("open", rel, "Write", pol)
            self.assertFalse(ok, rel)
            self.assertIn("chính sách", reason)

    def test_every_real_role_blocked(self) -> None:
        for role in POLICY["roles"]:
            for rel in PROTECTED:
                ok, _ = _edit(role, rel)
                self.assertFalse(ok, f"{role} sửa được {rel}")

    def test_case_insensitive_and_dotdot(self) -> None:
        pol = _policy_open()
        for rel in ("claude.md", "Agents/Quyen-Theo-Vai.json", "SCRIPTS/Security-Hook.py",
                    "scripts/../CLAUDE.md", "./scripts/x/../ep-quyen-theo-vai.py"):
            ok, _ = _call("Edit", {"file_path": rel}, "open", pol)
            self.assertFalse(ok, rel)
        self.assertEqual(ep._norm_path("scripts/../CLAUDE.md", ROOT)[0], "CLAUDE.md")

    def test_bash_known_target_blocked_for_open_role(self) -> None:
        pol = _policy_open()
        for cmd in ("echo x >> agents/quyen-theo-vai.json", "tee CLAUDE.md", "cp a.txt scripts/security-hook.py"):
            ok, _ = _call("Bash", {"command": cmd}, "open", pol)
            self.assertFalse(ok, cmd)

    def test_bash_unknown_target_mentioning_policy_file_blocked(self) -> None:
        pol = _policy_open()
        for cmd in ("T=CLAUDE.md; echo x > $T", "echo x > CLAUDE.*", "F=scripts/security-hook.py; sed -i s/a/b/ $F",
                    "echo x > agents/quyen-theo-vai.j*"):
            ok, _ = _call("Bash", {"command": cmd}, "open", pol)
            self.assertFalse(ok, cmd)
            ok, _ = _call("Bash", {"command": cmd}, "dev", pol)
            self.assertFalse(ok, f"dev: {cmd}")

    def test_bash_unknown_target_unrelated_still_allowed_for_open_role(self) -> None:
        ok, reason = _call("Bash", {"command": "T=out.txt; echo x > $T"}, "open", _policy_open())
        self.assertTrue(ok, reason)

    def test_override_env_allows_dev_policy_files_only(self) -> None:
        env = dict(_clean_env(), AGENT_BASE_POLICY_EDIT="1")
        for rel in PROTECTED:
            ok, reason = _call("Edit", {"file_path": str(ROOT / rel)}, "dev", env=env)
            self.assertTrue(ok, f"{rel}: {reason}")
        for rel in ("agents/roles/dev.md", "docs/risk/RK-1.md", ".env", ".githooks/pre-commit"):
            ok, _ = _call("Edit", {"file_path": str(ROOT / rel)}, "dev", env=env)
            self.assertFalse(ok, rel)

    def test_deny_message_mentions_real_override_path(self) -> None:
        ok, reason = _edit("dev", "CLAUDE.md")
        self.assertFalse(ok)
        self.assertIn("AGENT_BASE_POLICY_EDIT=1", reason)

    def test_policy_edit_roles_null_or_string_means_empty(self) -> None:
        for bad in (None, "dev", "open,dev", 5, {"dev": 1}):
            gd = dict(POLICY["global_defaults"], policy_edit_roles=bad)
            with mock.patch.dict(os.environ, _clean_env(), clear=True):
                self.assertEqual(ep._policy_protected_match("CLAUDE.md", "dev", gd), "CLAUDE.md", bad)
        gd = dict(POLICY["global_defaults"], policy_edit_roles=["dev"])
        with mock.patch.dict(os.environ, _clean_env(), clear=True):
            self.assertEqual(ep._policy_protected_match("CLAUDE.md", "dev", gd), "")

    def test_dev_still_edits_ordinary_files(self) -> None:
        for rel in ("scripts/knowledge.py", "tests/test_x.py", "tasks/T-10.md", "docs/notes/inbox/n.md"):
            ok, reason = _edit("dev", rel)
            self.assertTrue(ok, f"{rel}: {reason}")

    def test_reviewer_and_lead_unchanged(self) -> None:
        self.assertTrue(_edit("reviewer", "tasks/T-10.md")[0])
        self.assertFalse(_edit("reviewer", "src/a.py")[0])
        self.assertTrue(_edit("lead", "tasks/T-10.md")[0])
        self.assertFalse(_edit("lead", "src/a.py")[0])

    def test_inline_combined_flags_and_concat_blocked_for_dev_and_open(self) -> None:
        pol = _policy_open()
        bad_cmds = (
            'python3 -uc "open(\'CLAUDE.md\', \'w\').write(\'x\')"',
            'python3 -Bc "open(\'agents/quyen-theo-vai.json\', \'w\').write(\'x\')"',
            'node -pe "require(\'fs\').writeFileSync(\'CLAUDE.md\', \'x\')"',
            'python3 -c "open(\'CLAU\'+\'DE.md\',\'w\').write(\'x\')"',
            'python3 -uc "open(\'clau\' + \'de.md\', \'w\').write(\'x\')"',
            'python3 -c "a=\'CLAU\'; b=\'DE.md\'; open(a+b,\'w\').write(\'x\')"',
            'node -pe "require(\'fs\').writeFileSync(\'CLAU\'+\'DE.md\', \'x\')"',
        )
        for cmd in bad_cmds:
            self.assertFalse(_call("Bash", {"command": cmd}, "dev", pol)[0], f"dev lọt: {cmd}")
            self.assertFalse(_call("Bash", {"command": cmd}, "open", pol)[0], f"open lọt: {cmd}")

    def test_inline_safe_commands_not_false_positive_for_dev(self) -> None:
        safe_cmds = (
            'python3 -c "print(1)"',
            'python3 -uc "print(\'CLAUDE.md\')"',
            "python3 -m unittest tests.test_policy_file_lock",
            "python3 -m unittest -c tests.test_policy_file_lock",
        )
        for cmd in safe_cmds:
            ok, reason = _call("Bash", {"command": cmd}, "dev")
            self.assertTrue(ok, f"chặn nhầm '{cmd}': {reason}")


class TestEpQuyenFailClosedStartup(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.hook = ROOT / "scripts" / "ep-quyen-theo-vai.py"
        self.cfg = ROOT / "agents" / "quyen-theo-vai.json"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_hook(self, raw_stdin: str, cfg: Path, enforce: bool) -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(self.hook), "--config", str(cfg), "--root", str(self.tmp)]
        if enforce:
            cmd.append("--enforce")
        return subprocess.run(cmd, input=raw_stdin, text=True, capture_output=True, env=_clean_env(), check=False)

    def test_enforce_fail_closed_on_bad_stdin_and_missing_or_broken_config(self) -> None:
        bad_cfg = self.tmp / "bad.json"
        bad_cfg.write_text("{broken", encoding="utf-8")
        missing_cfg = self.tmp / "missing.json"
        valid_in = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": "CLAUDE.md"}})
        for stdin_txt, cfg in (("{broken", self.cfg), (valid_in, missing_cfg), (valid_in, bad_cfg)):
            res = self._run_hook(stdin_txt, cfg, enforce=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            out = json.loads(res.stdout)
            hso = out["hookSpecificOutput"]
            self.assertEqual(hso["permissionDecision"], "deny")
            self.assertTrue(hso["permissionDecisionReason"])

    def test_warn_only_keeps_warning_without_crash(self) -> None:
        bad_cfg = self.tmp / "bad.json"
        bad_cfg.write_text("{broken", encoding="utf-8")
        missing_cfg = self.tmp / "missing.json"
        valid_in = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": "CLAUDE.md"}})
        for stdin_txt, cfg in (("{broken", self.cfg), (valid_in, missing_cfg), (valid_in, bad_cfg)):
            res = self._run_hook(stdin_txt, cfg, enforce=False)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.strip(), "")
            self.assertTrue(res.stderr.strip())


if __name__ == "__main__":
    unittest.main()
