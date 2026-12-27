"""Unit tests cho agent_core.cli (bao gồm subcommand gate/know/sync và truyền nguyên mã thoát)."""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent_core import cli


class TestAgentCoreCliDispatch(unittest.TestCase):
    def test_gate_merge_forwards_leading_dash_flags_and_cwd(self):
        """parse_known_args phải truyền nguyên tham số bắt đầu bằng `--` mà không lỗi argparse."""
        completed = subprocess.CompletedProcess(args=[], returncode=0)
        with patch("agent_core.cli.subprocess.run", return_value=completed) as mock_run:
            with patch.object(sys, "argv", ["ab", "gate", "merge", "--branch", "feat/x", "--base", "develop"]):
                with self.assertRaises(SystemExit) as ctx:
                    cli.main()
        self.assertEqual(ctx.exception.code, 0)
        called_cmd = mock_run.call_args.args[0]
        self.assertEqual(called_cmd[0], sys.executable)
        self.assertTrue(called_cmd[1].endswith("scripts/merge-gate.py"))
        self.assertEqual(called_cmd[2:], ["--branch", "feat/x", "--base", "develop"])
        self.assertNotIn("cwd", mock_run.call_args.kwargs)

    def test_dispatch_propagates_nonzero_exit_code(self):
        """Mã thoát khác 0 từ script con (vd gate fail) phải truyền nguyên ra ngoài."""
        completed = subprocess.CompletedProcess(args=[], returncode=2)
        with patch("agent_core.cli.subprocess.run", return_value=completed):
            with patch.object(sys, "argv", ["ab", "sync", "adapters", "--check"]):
                with self.assertRaises(SystemExit) as ctx:
                    cli.main()
        self.assertEqual(ctx.exception.code, 2)

    def test_know_query_prepends_query_subcommand(self):
        """`know query ...` phải chèn `query` trước tham số chuyển tiếp tới scripts/knowledge.py."""
        completed = subprocess.CompletedProcess(args=[], returncode=0)
        with patch("agent_core.cli.subprocess.run", return_value=completed) as mock_run:
            with patch.object(sys, "argv", ["ab", "know", "query", "-q", "liquibase"]):
                with self.assertRaises(SystemExit) as ctx:
                    cli.main()
        self.assertEqual(ctx.exception.code, 0)
        called_cmd = mock_run.call_args.args[0]
        self.assertTrue(called_cmd[1].endswith("scripts/knowledge.py"))
        self.assertEqual(called_cmd[2:], ["query", "-q", "liquibase"])

    def test_gate_help_forwards_to_underlying_script(self):
        """`gate merge --help` phải truyền `--help` xuống merge-gate.py thay vì bị argparse chặn."""
        completed = subprocess.CompletedProcess(args=[], returncode=0)
        with patch("agent_core.cli.subprocess.run", return_value=completed) as mock_run:
            with patch.object(sys, "argv", ["ab", "gate", "merge", "--help"]):
                with self.assertRaises(SystemExit) as ctx:
                    cli.main()
        self.assertEqual(ctx.exception.code, 0)
        self.assertEqual(mock_run.call_args.args[0][2:], ["--help"])

    def test_missing_target_script_returns_1(self):
        """Nếu script đích không tồn tại phải trả về mã lỗi 1."""
        with patch.dict(cli._SCRIPT_DISPATCH, {("gate", "verify"): ("khong-ton-tai.py", [])}):
            rc = cli._dispatch_script("gate", "verify", [])
        self.assertEqual(rc, 1)

    def test_sync_projects_dispatches_to_sync_projects_script(self):
        """`ab sync projects --dry-run` phải chuyển tiếp đúng tới scripts/sync-projects.py."""
        completed = subprocess.CompletedProcess(args=[], returncode=0)
        with patch("agent_core.cli.subprocess.run", return_value=completed) as mock_run:
            with patch.object(sys, "argv", ["ab", "sync", "projects", "--dry-run"]):
                with self.assertRaises(SystemExit) as ctx:
                    cli.main()
        self.assertEqual(ctx.exception.code, 0)
        called_cmd = mock_run.call_args.args[0]
        self.assertTrue(called_cmd[1].endswith("scripts/sync-projects.py"))
        self.assertEqual(called_cmd[2:], ["--dry-run"])

    def test_unknown_flag_on_native_subcommand_fails(self):
        """Cờ gõ sai trên lệnh gốc (debt/scan/convert) phải báo lỗi thay vì bị nuốt bởi parse_known_args."""
        with patch.object(sys, "argv", ["ab", "debt", "--bogus-flag"]):
            with self.assertRaises(SystemExit) as ctx:
                cli.main()
        self.assertNotEqual(ctx.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
