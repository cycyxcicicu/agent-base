#!/usr/bin/env python3
"""tests/test_kiem_giao_viec.py

Hook PreToolUse (Agent|SendMessage) kiểm việc giao/hỏi giữa các vai theo `co_the_giao` / `co_the_hoi`.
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
SCRIPT = ROOT / "scripts" / "kiem-giao-viec.py"
CFG = ROOT / "agents" / "quyen-theo-vai.json"
POLICY = json.loads(CFG.read_text(encoding="utf-8"))

MATRIX = {"lead": ["*"], "dev": ["researcher", "runner", "reviewer", "security", "dev"],"architect": ["dba", "designer", "agy"], "reviewer": ["runner", "agy"], "qa": ["runner"]}


class _Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.state = self.tmp / "state"
        self.env = dict(os.environ, AGENT_BASE_STATE_DIR=str(self.state))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_hook(self, payload, *extra: str, cfg: Path = CFG, raw: str | None = None, default_role: str = "lead"):
        cmd = [sys.executable, str(SCRIPT), "--config", str(cfg), "--root", str(self.tmp),
               "--default-role", default_role, *extra]
        stdin = raw if raw is not None else json.dumps(payload)
        return subprocess.run(cmd, input=stdin, text=True, capture_output=True, env=self.env, check=False)

    def log(self) -> list[dict]:
        f = self.state / "giao-viec.jsonl"
        if not f.is_file():
            return []
        return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]


def agent(caller: str, target: str, **kw) -> dict:
    return {"hook_event_name": "PreToolUse", "tool_name": "Agent", "agent_type": caller,
            "tool_input": {"subagent_type": target, "prompt": "NOI-DUNG-BI-MAT-1", "description": "mo ta"}, **kw}


def send(caller: str, to: str, **kw) -> dict:
    return {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "agent_type": caller,
            "tool_input": {"to": to, "message": "NOI-DUNG-BI-MAT-2", "summary": "tom tat"}, **kw}


class TestMatrix(unittest.TestCase):
    def test_all_21_roles_have_co_the_giao_per_matrix(self) -> None:
        roles = POLICY["roles"]
        self.assertEqual(len(roles), 21)
        for name, cfg in roles.items():
            self.assertIsInstance(cfg.get("co_the_giao"), list, name)
            self.assertEqual(cfg["co_the_giao"], MATRIX.get(name, []), name)
            for t in cfg["co_the_giao"]:
                self.assertTrue(t == "*" or t in roles or t in POLICY["executors"], f"{name} -> {t}")

    def test_agy_la_executor_khong_phai_vai(self) -> None:
        self.assertNotIn("agy", POLICY["roles"])
        agy = POLICY["executors"]["agy"]
        self.assertEqual(agy["bash_allow"], ["python3 scripts/agy-giao.py *",
                                             "python3 ~/Documents/agent-base/scripts/agy-giao.py *",
                                             "python3 $HOME/Documents/agent-base/scripts/agy-giao.py *"])
        self.assertIn("*-c *", agy["bash_deny"])
        self.assertEqual(agy["edit_allow"], [])
        self.assertEqual(agy["web"], "deny")
        self.assertEqual(agy["co_the_giao"], [])


class TestAgy(_Base):
    def test_lead_architect_reviewer_giao_agy_duoc(self) -> None:
        for caller in ("lead", "architect", "reviewer"):
            res = self.run_hook(agent(caller, "agy"), "--enforce")
            self.assertEqual(res.returncode, 0, f"{caller}: {res.stderr}")
        rec = self.log()
        self.assertEqual([(r["vai_goi"], r["dich"], r["loai"], r["quyet_dinh"]) for r in rec],
                         [(c, "agy", "giao", "allow") for c in ("lead", "architect", "reviewer")])

    def test_dev_qa_khong_giao_agy_duoc(self) -> None:
        for caller in ("dev", "qa"):
            warn = self.run_hook(agent(caller, "agy"))
            self.assertEqual(warn.returncode, 0)
            self.assertIn("co_the_giao", warn.stderr)
            res = self.run_hook(agent(caller, "agy"), "--enforce")
            self.assertEqual(res.returncode, 2, caller)
            self.assertIn("co_the_giao", res.stderr)

    def test_model_fable_van_bi_chan_khi_giao_agy(self) -> None:
        p = agent("lead", "agy")
        p["tool_input"]["model"] = "fable"
        res = self.run_hook(p)
        self.assertEqual(res.returncode, 2)
        self.assertIn("model-bi-cam", res.stderr)

    def test_nhat_ky_giao_agy_khong_co_noi_dung(self) -> None:
        self.run_hook(agent("lead", "agy"), "--enforce")
        raw = (self.state / "giao-viec.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("NOI-DUNG-BI-MAT", raw)


class TestGiao(_Base):
    def test_allowed_assignments(self) -> None:
        for caller, target in (("lead", "dev"), ("lead", "dba"), ("architect", "dba"),
                               ("architect", "designer"), ("reviewer", "runner"), ("qa", "runner")):
            res = self.run_hook(agent(caller, target), "--enforce")
            self.assertEqual(res.returncode, 0, f"{caller}->{target}: {res.stderr}")
        self.assertTrue(all(r["quyet_dinh"] == "allow" and r["loai"] == "giao" for r in self.log()))

    def test_wrong_assignment_warn_then_enforce(self) -> None:
        for caller, target in (("dev", "qa"), ("architect", "dev"), ("reviewer", "dev"), ("qa", "dev")):
            res = self.run_hook(agent(caller, target))
            self.assertEqual(res.returncode, 0)
            self.assertIn("co_the_giao", res.stderr)
            res = self.run_hook(agent(caller, target), "--enforce")
            self.assertEqual(res.returncode, 2, f"{caller}->{target}")
            self.assertIn("co_the_giao", res.stderr)
        decisions = {r["quyet_dinh"] for r in self.log()}
        self.assertEqual(decisions, {"warn", "deny"})

    def test_non_role_target_allowed_and_logged(self) -> None:
        res = self.run_hook(agent("dev", "general-purpose"), "--enforce")
        self.assertEqual(res.returncode, 0)
        self.assertEqual(self.log()[0]["quyet_dinh"], "allow")

    def test_unknown_caller_role_denied_for_assignment(self) -> None:
        res = self.run_hook(agent("", "dev"), "--enforce", default_role="ghost")
        self.assertEqual(res.returncode, 2)


class TestHoi(_Base):
    def test_ask_within_and_outside_co_the_hoi(self) -> None:
        self.assertEqual(self.run_hook(send("dev", "qa"), "--enforce").returncode, 0)
        self.assertEqual(self.run_hook(send("dev", "lead"), "--enforce").returncode, 0)
        self.assertEqual(self.run_hook(send("dev", "main"), "--enforce").returncode, 0)
        res = self.run_hook(send("dev", "dba"), "--enforce")
        self.assertEqual(res.returncode, 2)
        self.assertIn("co_the_hoi", res.stderr)
        warn = self.run_hook(send("dev", "dba"))
        self.assertEqual(warn.returncode, 0)
        self.assertIn("co_the_hoi", warn.stderr)
        self.assertTrue(all(r["loai"] == "hoi" for r in self.log()))

    def test_non_role_recipient_allowed(self) -> None:
        self.assertEqual(self.run_hook(send("dev", "a1b2c3-agent-id"), "--enforce").returncode, 0)

    def test_round_limit_per_pair_in_session(self) -> None:
        for i in range(2):
            self.assertEqual(self.run_hook(send("dev", "qa", session_id="s1"), "--enforce").returncode, 0, i)
        res = self.run_hook(send("dev", "qa", session_id="s1"), "--enforce")
        self.assertEqual(res.returncode, 2)
        self.assertIn("lượt", res.stderr)
        self.assertEqual(self.run_hook(send("dev", "qa", session_id="s2"), "--enforce").returncode, 0)
        self.assertEqual(self.run_hook(send("dev", "lead", session_id="s1"), "--enforce").returncode, 0)

    def test_round_limit_warn_mode_only_warns(self) -> None:
        for _ in range(2):
            self.run_hook(send("dev", "qa", session_id="s1"))
        res = self.run_hook(send("dev", "qa", session_id="s1"))
        self.assertEqual(res.returncode, 0)
        self.assertIn("lượt", res.stderr)
        self.assertEqual(self.log()[-1]["quyet_dinh"], "warn")

    def test_round_limit_exempt_only_for_lead(self) -> None:
        # (a) lead (co_the_giao chứa "*") nhắn vai được giao bao nhiêu lượt cũng được.
        for i in range(4):
            res = self.run_hook(send("lead", "dev", session_id="s1"), "--enforce")
            self.assertEqual(res.returncode, 0, f"lead lượt {i + 1}")
        # (b) architect/reviewer/qa có quyền giao nhưng vẫn bị giới hạn 2 lượt cho cặp thuộc co_the_giao.
        for caller, target in (("architect", "dba"), ("reviewer", "runner"), ("qa", "runner")):
            for i in range(2):
                self.assertEqual(self.run_hook(send(caller, target, session_id="s1"), "--enforce").returncode, 0)
            res = self.run_hook(send(caller, target, session_id="s1"), "--enforce")
            self.assertEqual(res.returncode, 2, f"{caller}->{target} lượt 3")
            self.assertIn("lượt", res.stderr)

    def test_missing_session_id_shares_empty_counter_and_never_denies(self) -> None:
        # Hành vi hiện tại: session_id vắng dùng chung bộ đếm "" và chỉ cảnh báo/ghi log, kể cả khi --enforce.
        for _ in range(2):
            self.assertEqual(self.run_hook(send("dev", "qa"), "--enforce").returncode, 0)
        res = self.run_hook(send("dev", "qa"), "--enforce")
        self.assertEqual(res.returncode, 0, "enforce không được khóa vĩnh viễn khi thiếu session_id")
        self.assertIn("lượt", res.stderr)
        self.assertEqual(self.log()[-1]["quyet_dinh"], "warn")
        self.assertEqual(self.log()[-1]["session_id"], "")
        # Warn mode: cùng bộ đếm "", lượt 3 cảnh báo.
        res = self.run_hook(send("dev", "qa"))
        self.assertEqual(res.returncode, 0)
        self.assertIn("lượt", res.stderr)
        # Các vi phạm khác (ngoài co_the_hoi) vẫn bị chặn khi enforce dù thiếu session_id.
        self.assertEqual(self.run_hook(send("dev", "dba"), "--enforce").returncode, 2)

    def test_round_limit_is_per_task(self) -> None:
        for _ in range(2):
            p = send("dev", "qa", session_id="s1")
            p["tool_input"]["task"] = "T-1"
            self.run_hook(p, "--enforce")
        p = send("dev", "qa", session_id="s1")
        p["tool_input"]["task"] = "T-2"
        self.assertEqual(self.run_hook(p, "--enforce").returncode, 0)


class TestLogAndErrors(_Base):
    def test_log_has_metadata_and_no_message_content(self) -> None:
        p = send("dev", "qa", session_id="sess-9")
        self.run_hook(p, "--enforce")
        self.run_hook(agent("dev", "qa", session_id="sess-9"))
        raw = (self.state / "giao-viec.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("NOI-DUNG-BI-MAT", raw)
        self.assertNotIn("tom tat", raw)
        rec = json.loads(raw.splitlines()[0])
        for key in ("ts", "vai_goi", "dich", "loai", "quyet_dinh", "session_id"):
            self.assertIn(key, rec)
        self.assertEqual((rec["vai_goi"], rec["dich"], rec["session_id"]), ("dev", "qa", "sess-9"))

    def test_stderr_never_contains_message_content(self) -> None:
        res = self.run_hook(agent("dev", "qa"))
        self.assertNotIn("NOI-DUNG-BI-MAT", res.stderr)

    def test_bad_policy_json(self) -> None:
        bad = self.tmp / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        res = self.run_hook(agent("lead", "dev"), "--enforce", cfg=bad)
        self.assertEqual(res.returncode, 2)
        res = self.run_hook(agent("lead", "dev"), cfg=bad)
        self.assertEqual(res.returncode, 0)
        self.assertTrue(res.stderr.strip())
        self.assertEqual(self.log()[-1]["quyet_dinh"], "warn")

    def test_missing_policy_fail_closed_in_enforce(self) -> None:
        res = self.run_hook(agent("lead", "dev"), "--enforce", cfg=self.tmp / "none.json")
        self.assertEqual(res.returncode, 2)

    def test_other_tools_ignored(self) -> None:
        for tool in ("Bash", "Edit", "Read"):
            res = self.run_hook({"tool_name": tool, "agent_type": "dev", "tool_input": {"command": "ls"}}, "--enforce")
            self.assertEqual(res.returncode, 0)
        self.assertEqual(self.log(), [])

    def test_garbage_stdin(self) -> None:
        self.assertEqual(self.run_hook(None, raw="not json").returncode, 0)
        self.assertEqual(self.run_hook(None, "--enforce", raw="not json").returncode, 2)
        self.assertEqual(self.run_hook(None, "--enforce", raw="").returncode, 0)


if __name__ == "__main__":
    unittest.main()
