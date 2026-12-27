#!/usr/bin/env python3
"""
test_ma_tran_quyen.py
Kiểm thử ma trận vai × thao tác (không cần Claude Code), cùng bộ sinh `sinh-quyen.py`,
hook `ep-quyen-theo-vai.py` (cả `--warn-only` và `--enforce`) và `chon-vai.py`.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G21_DIR = ROOT / "scripts"  # script ở scripts/, test ở tests/
if str(G21_DIR) not in sys.path:
    sys.path.insert(0, str(G21_DIR))

sinh_quyen = __import__("sinh-quyen")
ep_quyen = __import__("ep-quyen-theo-vai")
chon_vai = __import__("chon-vai")

CONFIG_PATH = ROOT / "agents" / "quyen-theo-vai.json"


class TestMaTranQuyen(unittest.TestCase):
    """Ma trận kiểm thử vai × thao tác theo quyen-theo-vai.json."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.policy = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        cls.root = Path("/tmp/fake-repo")

    def _eval(self, role: str, tool: str, value: str) -> bool:
        tool_input = {"file_path": value} if tool in ("Edit", "Write") else {"command": value}
        allowed, _ = ep_quyen.evaluate_tool_call(tool, tool_input, role, self.policy, self.root)
        return allowed

    def test_ma_tran_6_vai_va_mac_dinh(self) -> None:
        # (vai, công cụ, đối số, kỳ vọng_cho_phép)
        matrix = [
            # dev: ghi được mã nguồn, inbox, tests, nhưng cấm AGENTS.md và .env
            ("dev", "Edit", "src/main/java/App.java", True),
            ("dev", "Write", "docs/notes/inbox/note.md", True),
            ("dev", "Edit", "AGENTS.md", False),
            ("dev", "Write", ".env.local", False),
            ("dev", "Bash", "mvn test -Dtest=FooTest", True),
            ("dev", "Bash", "git status", True),
            ("dev", "Bash", "git push --force origin feat", False),
            ("dev", "Bash", "git push origin main", False),
            ("dev", "Bash", "rm -rf /", False),
            # reviewer: chỉ ghi tasks/** và docs/notes/inbox/**, bash readonly + whitelist
            ("reviewer", "Edit", "src/main/java/App.java", False),
            ("reviewer", "Write", "docs/notes/inbox/review.md", True),
            ("reviewer", "Edit", "tasks/T-01.md", True),
            ("reviewer", "Bash", "git status", True),
            ("reviewer", "Bash", "python scripts/merge-gate.py --check", True),
            ("reviewer", "Bash", "mvn test -Dtest=FooTest", False),
            ("reviewer", "Bash", "git push origin main", False),
            ("reviewer", "Bash", "rm -rf /", False),
            # qa: ghi tests/**, docs/qa/**, inbox/**, tasks/**; cấm src/**; bash full (trừ deny)
            ("qa", "Edit", "src/main/java/App.java", False),
            ("qa", "Write", "tests/test_auth.py", True),
            ("qa", "Write", "docs/notes/inbox/qa.md", True),
            ("qa", "Bash", "mvn test -Dtest=FooTest", True),
            ("qa", "Bash", "git push origin main", False),
            ("qa", "Bash", "rm -rf /", False),
            # ba: ghi docs/requirements/**, docs/diagrams/**, inbox/**; cấm src/ và docs/source/
            ("ba", "Edit", "src/main/java/App.java", False),
            ("ba", "Write", "docs/source/spec.pdf", False),
            ("ba", "Write", "docs/requirements/R-001.md", True),
            ("ba", "Write", "docs/notes/inbox/ba.md", True),
            ("ba", "Bash", "python scripts/convert-docs.py a.docx", True),
            ("ba", "Bash", "mvn test -Dtest=FooTest", False),
            ("ba", "Bash", "rm -rf /", False),
            # dba: ghi db/**, migrations/**, docs/db/**, inbox/**; cấm src/**
            ("dba", "Edit", "src/main/java/App.java", False),
            ("dba", "Write", "db/migrations/V2__idx.sql", True),
            ("dba", "Write", "docs/notes/inbox/dba.md", True),
            ("dba", "Bash", "mvn test -Dtest=FooTest", True),
            ("dba", "Bash", "DROP TABLE users;", False),
            ("dba", "Bash", "rm -rf /", False),
            # runner: cấm mọi Edit/Write; Bash chỉ chạy danh sách test/build/lint và cấm --fix
            ("runner", "Edit", "src/main/java/App.java", False),
            ("runner", "Write", "docs/notes/inbox/run.md", False),
            ("runner", "Bash", "mvn test -Dtest=FooTest", True),
            ("runner", "Bash", "./mvnw test -Dtest=FooTest", True),
            ("runner", "Bash", "npm run lint -- --fix", False),
            ("runner", "Bash", "git push origin main", False),
            ("runner", "Bash", "rm -rf /", False),
            # không có vai (.local/role vắng) -> readonly
            ("readonly", "Edit", "src/main/java/App.java", False),
            ("readonly", "Write", "docs/notes/inbox/note.md", False),
            ("readonly", "Bash", "git status", True),
            ("readonly", "Bash", "mvn test -Dtest=FooTest", False),
            ("readonly", "Bash", "rm -rf /", False),
        ]

        for role, tool, target, expected in matrix:
            with self.subTest(role=role, tool=tool, target=target):
                actual = self._eval(role, tool, target)
                self.assertEqual(actual, expected, f"Sai kỳ vọng cho ({role}, {tool}, {target})")


class TestHookCliAndGenerator(unittest.TestCase):
    """Kiểm thử CLI hook PreToolUse, bộ sinh và chọn vai."""

    def test_hook_warn_only_vs_enforce(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / ".local").mkdir()
            (tmp_path / ".local" / "role").write_text("reviewer\n", encoding="utf-8")

            payload = json.dumps({
                "tool_name": "Edit",
                "tool_input": {"file_path": str(tmp_path / "src" / "app.py")},
            })

            # Mặc định --warn-only: exit 0, stdout rỗng, stderr có WARN-ONLY
            res_warn = subprocess.run(
                [sys.executable, str(G21_DIR / "ep-quyen-theo-vai.py"), "--config", str(CONFIG_PATH), "--root", str(tmp_path)],
                input=payload,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_warn.returncode, 0)
            self.assertEqual(res_warn.stdout.strip(), "")
            self.assertIn("WARN-ONLY", res_warn.stderr)

            # Chế độ --enforce: trả về JSON permissionDecision = deny
            res_enf = subprocess.run(
                [sys.executable, str(G21_DIR / "ep-quyen-theo-vai.py"), "--config", str(CONFIG_PATH), "--root", str(tmp_path), "--enforce"],
                input=payload,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_enf.returncode, 0)
            out_json = json.loads(res_enf.stdout)
            hook_out = out_json["hookSpecificOutput"]
            self.assertEqual(hook_out["hookEventName"], "PreToolUse")
            self.assertEqual(hook_out["permissionDecision"], "deny")
            self.assertIn("reviewer", hook_out["permissionDecisionReason"])

    def test_agent_type_thang_vai_cua_phien_chinh(self) -> None:
        """Phiên chính ở vai dev, nhưng subagent reviewer gọi Edit ngoài tasks/ thì vẫn bị xử theo reviewer."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / ".local").mkdir()
            (tmp_path / ".local" / "role").write_text("dev\n", encoding="utf-8")

            def goi(duong_dan: str, enforce: bool) -> subprocess.CompletedProcess:
                payload = json.dumps({
                    "tool_name": "Edit",
                    "agent_type": "reviewer",
                    "tool_input": {"file_path": str(tmp_path / duong_dan)},
                })
                lenh = [sys.executable, str(G21_DIR / "ep-quyen-theo-vai.py"), "--config", str(CONFIG_PATH), "--root", str(tmp_path)]
                if enforce:
                    lenh.append("--enforce")
                return subprocess.run(lenh, input=payload, text=True, capture_output=True, check=False)

            ngoai_pham_vi = goi("src/app.py", enforce=True)
            self.assertEqual(json.loads(ngoai_pham_vi.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
            trong_pham_vi = goi("tasks/T-01.md", enforce=True)
            self.assertEqual(trong_pham_vi.stdout.strip(), "")

    def test_hook_missing_role_defaults_to_readonly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            payload = json.dumps({
                "tool_name": "Write",
                "tool_input": {"file_path": str(tmp_path / "docs" / "notes" / "inbox" / "a.md")},
            })
            res = subprocess.run(
                [sys.executable, str(G21_DIR / "ep-quyen-theo-vai.py"), "--config", str(CONFIG_PATH), "--root", str(tmp_path), "--enforce"],
                input=payload,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0)
            out_json = json.loads(res.stdout)
            self.assertEqual(out_json["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertIn("readonly", out_json["hookSpecificOutput"]["permissionDecisionReason"])

    def test_sinh_quyen_output_and_compare(self) -> None:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            written = sinh_quyen.generate_all(cfg, out_dir)
            self.assertIn("settings", written)
            self.assertIn("hook_policy", written)
            runner_fm = (out_dir / "agents" / "runner.frontmatter.md").read_text(encoding="utf-8")
            self.assertIn("tools: Read, Glob, Bash", runner_fm)
            self.assertIn("disallowedTools: Grep, Edit, Write, WebFetch, WebSearch", runner_fm)

            # Kiểm tra --so-sanh với settings giả lập có PowerShell và Grep
            fake_old = Path(tmp) / "old-settings.json"
            fake_old.write_text(json.dumps({
                "permissions": {
                    "allow": ["Bash(git status)", "PowerShell(git status)"],
                    "deny": ["Grep", "Bash(rm -rf *)", "PowerShell(rm -rf *)"],
                    "ask": ["Bash(git push *)", "PowerShell(git push *)"],
                }
            }), encoding="utf-8")
            rep = sinh_quyen.compare_with_existing(cfg, fake_old)
            self.assertEqual(rep["powershell_duplicates_removed"]["total"], 3)
            self.assertTrue(any("Grep" in c for c in rep["conflicts"]))

    def test_chon_vai_manual_card_and_uncertain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            role_file = tmp_path / ".local" / "role"

            # Chọn tay
            res_manual = subprocess.run(
                [sys.executable, str(G21_DIR / "chon-vai.py"), "dev", "--config", str(CONFIG_PATH), "--role-file", str(role_file)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_manual.returncode, 0)
            self.assertEqual(role_file.read_text(encoding="utf-8").strip(), "dev")

            # Đọc từ card có role: qa
            card = tmp_path / "T-99.md"
            card.write_text("---\nid: T-99\nrole: qa\n---\n# Test\n", encoding="utf-8")
            res_card = subprocess.run(
                [sys.executable, str(G21_DIR / "chon-vai.py"), "--card", str(card), "--config", str(CONFIG_PATH), "--role-file", str(role_file)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_card.returncode, 0)
            self.assertEqual(role_file.read_text(encoding="utf-8").strip(), "qa")

            # Mô tả mơ hồ (trùng nhiều vai hoặc không rõ) -> không ghi đè, thoát mã 2 và hỏi người dùng
            res_ambig = subprocess.run(
                [sys.executable, str(G21_DIR / "chon-vai.py"), "--mo-ta", "làm việc với hệ thống", "--config", str(CONFIG_PATH), "--role-file", str(role_file)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res_ambig.returncode, 2)
            self.assertIn("KHÔNG CHẮC", res_ambig.stderr)

    def test_downstream_dev_allows_project_local_script_but_blocks_hub_script(self) -> None:
        """Ở dự án con, dev được sửa/tạo script riêng của dự án nhưng vẫn bị chặn sửa script hub đồng bộ sang."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / ".local").mkdir(parents=True)
            (tmp_path / ".local" / "role").write_text("dev\n", encoding="utf-8")
            (tmp_path / ".agent-base.json").write_text(
                json.dumps({"files": {"scripts/verify-gate.py": "abc123"}}),
                encoding="utf-8",
            )
            ok_local = subprocess.run(
                [sys.executable, str(G21_DIR / "ep-quyen-theo-vai.py"), "--config", str(CONFIG_PATH), "--root", str(tmp_path), "--enforce"],
                input=json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(tmp_path / "scripts" / "local-helper.py")}}),
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(ok_local.returncode, 0)
            self.assertEqual(ok_local.stdout.strip(), "")

            deny_hub = subprocess.run(
                [sys.executable, str(G21_DIR / "ep-quyen-theo-vai.py"), "--config", str(CONFIG_PATH), "--root", str(tmp_path), "--enforce"],
                input=json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(tmp_path / "scripts" / "verify-gate.py")}}),
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(deny_hub.returncode, 0)
            out_hub = json.loads(deny_hub.stdout)
            self.assertEqual(out_hub["hookSpecificOutput"]["permissionDecision"], "deny")

            deny_case = subprocess.run(
                [sys.executable, str(G21_DIR / "ep-quyen-theo-vai.py"), "--config", str(CONFIG_PATH), "--root", str(tmp_path), "--enforce"],
                input=json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(tmp_path / "scripts" / "Verify-Gate.py")}}),
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(deny_case.returncode, 0)
            self.assertEqual(json.loads(deny_case.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")


if __name__ == "__main__":
    unittest.main(verbosity=2)
