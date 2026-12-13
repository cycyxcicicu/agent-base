#!/usr/bin/env python3
"""tests/test_mentor_hoc_tap.py

Kiểm chứng skill `.agents/skills/mentor-hoc-tap/SKILL.md` và hook khóa phạm vi ghi
`scripts/chan-ghi-mentor.py` (chỉ cho ghi vào thư mục học tập, chặn sửa mã nguồn dự án).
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
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / ".agents" / "skills" / "mentor-hoc-tap"
HOOK = ROOT / "scripts" / "chan-ghi-mentor.py"


class TestMentorSkill(unittest.TestCase):
    def test_skill_exists_has_4_modes_and_passes_strict_check(self) -> None:
        skill_md = SKILL_DIR / "SKILL.md"
        self.assertTrue(skill_md.is_file(), "Thiếu .agents/skills/mentor-hoc-tap/SKILL.md")
        text = skill_md.read_text(encoding="utf-8")
        self.assertIn("name: mentor-hoc-tap", text)
        self.assertIn("description:", text)
        for phrase in (
            "4C/ID",
            "Active Recall",
            "Feynman",
            "Spaced Repetition",
            "Socrates",
            "Cấp nhớ:",
            "Hạn ôn:",
            "nhat-ky-hoc-tap.md",
        ):
            self.assertIn(phrase, text)
        self.assertNotIn("F.A.C.T", text)

        res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check-skills.py"), "--path", str(SKILL_DIR), "--strict"],
            cwd=ROOT, text=True, capture_output=True, check=False,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_skill_card_format_matches_learning_mode_due_parser(self) -> None:
        spec = importlib.util.spec_from_file_location("learning_mode", ROOT / "scripts" / "learning-mode.py")
        assert spec is not None and spec.loader is not None
        lm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lm)

        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp)
            nb = lm.ensure_notebook(home=fake_home)
            nb.write_text(
                nb.read_text(encoding="utf-8")
                + "\n### [2026-11-30] Idempotency Key (API · order)\n"
                + "- **Cấp nhớ:** L1 | **Hạn ôn:** 2026-12-01 (+1 ngày)\n"
                + "- **Khi thấy (Trigger):** Retry thanh toán.\n"
                + "- **Bản chất (1 câu):** Khóa chống xử lý trùng.\n"
                + "- **Cách làm chuẩn:** Lưu khóa idempotency duy nhất.\n"
                + "- **Bẫy hay dính:** Quên TTL hoặc check ngoài transaction.\n"
                + "- **File mẫu:** `src/order.py:10`\n",
                encoding="utf-8",
            )
            due = lm.list_due_cards(today=date(2026, 12, 1), home=fake_home)
            self.assertEqual(len(due), 1)
            self.assertEqual(due[0]["title"], "Idempotency Key (API · order)")
            self.assertEqual(due[0]["level"], "L1")
            self.assertEqual(due[0]["due_date"], "2026-12-01")


class TestChanGhiMentorHook(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.notes = self.tmp / "hoc-tap"
        self.notes.mkdir(parents=True)
        self.env = os.environ.copy()
        self.env["MENTOR_NOTES_DIR"] = str(self.notes)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_hook(self, raw_payload: str | dict) -> dict:
        raw = raw_payload if isinstance(raw_payload, str) else json.dumps(raw_payload)
        res = subprocess.run(
            [sys.executable, str(HOOK)],
            input=raw, text=True, capture_output=True, env=self.env, check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def test_allows_writes_inside_hoc_tap_dir_only(self) -> None:
        for tool, arg_key, target in (
            ("write_file", "Path", str(self.notes / "nhat-ky-hoc-tap.md")),
            ("edit_file", "Path", str(self.notes / "chu-de" / "spring.md")),
            ("write_to_file", "TargetFile", str(self.notes / "note.md")),
        ):
            out = self._run_hook({"toolCall": {"name": tool, "args": {arg_key: target}}})
            self.assertEqual(out["decision"], "allow", target)

    def test_denies_writes_to_project_or_traversal_or_missing_path(self) -> None:
        bad_targets = (
            str(self.notes / ".." / "evil.py"),
            str(ROOT / "src" / "app.py"),
            str(ROOT / "scripts" / "sync-adapters.py"),
            str(ROOT / "CLAUDE.md"),
            "src/app.py",
        )
        for target in bad_targets:
            out = self._run_hook({"toolCall": {"name": "edit_file", "args": {"Path": target}}})
            self.assertEqual(out["decision"], "deny", target)
            self.assertIn("hoc-tap", out["reason"])

        out_missing = self._run_hook({"toolCall": {"name": "write_file", "args": {}}})
        self.assertEqual(out_missing["decision"], "deny")

    def test_allows_read_and_fail_closes_bad_json(self) -> None:
        read_out = self._run_hook({"toolCall": {"name": "read_file", "args": {"Path": str(ROOT / "README.md")}}})
        self.assertEqual(read_out["decision"], "allow")

        bad_out = self._run_hook("{not json")
        self.assertEqual(bad_out["decision"], "deny")


if __name__ == "__main__":
    unittest.main()
