import importlib.util
import json
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_learning_mode():
    script_path = ROOT / "scripts" / "learning-mode.py"
    spec = importlib.util.spec_from_file_location("learning_mode", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestLearningMode(unittest.TestCase):
    def test_set_local_on_off_and_git_exclude(self) -> None:
        lm = _load_learning_mode()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = tmp_path / "repo"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init"], check=True, capture_output=True)
            fake_home = tmp_path / "home"
            fake_home.mkdir()

            lm.set_local(repo, True, home=fake_home)

            flag = lm.local_flag_path(repo)
            self.assertTrue(flag.exists())
            data = json.loads(flag.read_text(encoding="utf-8"))
            self.assertTrue(data["enabled"])
            self.assertEqual(data["mode"], "4C/ID + Active Recall")
            self.assertEqual(data["version"], 2)
            self.assertTrue(lm.read_local_enabled(repo))

            exclude = repo / ".git" / "info" / "exclude"
            self.assertIn(".local/", exclude.read_text(encoding="utf-8").splitlines())
            self.assertTrue(lm.notebook_path(fake_home).exists())

            lm.set_local(repo, False, home=fake_home)
            self.assertFalse(flag.exists())
            self.assertFalse(lm.read_local_enabled(repo))

    def test_set_global_on_upgrades_marked_and_unmarked_legacy_blocks(self) -> None:
        lm = _load_learning_mode()
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            gemini_md = fake_home / ".gemini" / "GEMINI.md"
            claude_md = fake_home / ".claude" / "CLAUDE.md"
            codex_md = fake_home / ".codex" / "AGENTS.md"
            gemini_md.parent.mkdir(parents=True, exist_ok=True)
            claude_md.parent.mkdir(parents=True, exist_ok=True)
            codex_md.parent.mkdir(parents=True, exist_ok=True)

            gemini_md.write_text("# Gemini Global\n\n- Keep rule.\n", encoding="utf-8")
            claude_md.write_text(
                "# CLAUDE Header\n\nKeep me intact.\n\n---\n\n"
                "<!-- FACT_LEARNING_START -->\n"
                "# Vừa Làm Vừa Học Chuẩn F.A.C.T + 1\nOld marked body.\n"
                "<!-- FACT_LEARNING_END -->\n",
                encoding="utf-8",
            )
            codex_md.write_text(
                "# CODEX Header\n\nKeep codex intact.\n\n---\n\n"
                "# Vừa Làm Vừa Học Chuẩn F.A.C.T + 1\nOld unmarked body.\n",
                encoding="utf-8",
            )

            lm.set_global(True, home=fake_home)

            gemini_rule = fake_home / ".gemini" / "config" / "rules" / "vua-lam-vua-hoc.md"
            self.assertTrue(gemini_rule.exists())
            gemini_txt = gemini_rule.read_text(encoding="utf-8")
            self.assertIn(lm.RULE_TITLE, gemini_txt)
            self.assertIn("4C/ID", gemini_txt)

            gemini_md_txt = gemini_md.read_text(encoding="utf-8")
            self.assertIn("# Gemini Global", gemini_md_txt)
            self.assertIn("- Keep rule.", gemini_md_txt)
            self.assertNotIn(lm.START_MARKER, gemini_md_txt)
            self.assertNotIn(lm.END_MARKER, gemini_md_txt)
            self.assertNotIn(lm.RULE_TITLE, gemini_md_txt)

            claude_txt = claude_md.read_text(encoding="utf-8")
            self.assertIn("# CLAUDE Header", claude_txt)
            self.assertIn("Keep me intact.", claude_txt)
            self.assertNotIn("Old marked body.", claude_txt)
            self.assertNotIn("FACT_LEARNING_START", claude_txt)
            self.assertNotIn("FACT_LEARNING_END", claude_txt)
            self.assertEqual(claude_txt.count(lm.START_MARKER), 1)
            self.assertEqual(claude_txt.count(lm.END_MARKER), 1)
            self.assertEqual(claude_txt.count(lm.RULE_TITLE), 1)

            codex_txt = codex_md.read_text(encoding="utf-8")
            self.assertIn("# CODEX Header", codex_txt)
            self.assertIn("Keep codex intact.", codex_txt)
            self.assertNotIn("Old unmarked body.", codex_txt)
            self.assertEqual(codex_txt.count(lm.START_MARKER), 1)
            self.assertEqual(codex_txt.count(lm.RULE_TITLE), 1)

            self.assertEqual(
                lm.global_states(home=fake_home),
                {"gemini": True, "gemini_md": False, "claude": True, "codex": True},
            )

    def test_set_global_off_removes_rule_and_dangling_separator(self) -> None:
        lm = _load_learning_mode()
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            gemini_md = fake_home / ".gemini" / "GEMINI.md"
            claude_md = fake_home / ".claude" / "CLAUDE.md"
            codex_md = fake_home / ".codex" / "AGENTS.md"
            gemini_md.parent.mkdir(parents=True, exist_ok=True)
            claude_md.parent.mkdir(parents=True, exist_ok=True)
            codex_md.parent.mkdir(parents=True, exist_ok=True)

            gemini_md.write_text("# My Gemini Config\n\n- Rule G\n", encoding="utf-8")
            claude_md.write_text("# My Claude Config\n\n- Rule A\n", encoding="utf-8")
            codex_md.write_text("# My Codex Config\n\n- Rule B\n", encoding="utf-8")

            lm.set_global(True, home=fake_home)
            lm.set_global(False, home=fake_home)

            gemini_rule = fake_home / ".gemini" / "config" / "rules" / "vua-lam-vua-hoc.md"
            self.assertFalse(gemini_rule.exists())
            self.assertEqual(gemini_md.read_text(encoding="utf-8"), "# My Gemini Config\n\n- Rule G\n")
            self.assertEqual(claude_md.read_text(encoding="utf-8"), "# My Claude Config\n\n- Rule A\n")
            self.assertEqual(codex_md.read_text(encoding="utf-8"), "# My Codex Config\n\n- Rule B\n")
            self.assertEqual(
                lm.global_states(home=fake_home),
                {"gemini": False, "gemini_md": False, "claude": False, "codex": False},
            )

    def test_ensure_notebook_create_upgrade_empty_and_preserve_real_cards(self) -> None:
        lm = _load_learning_mode()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            home_new = tmp_path / "home_new"
            nb_new = lm.ensure_notebook(home=home_new)
            self.assertTrue(nb_new.exists())
            self.assertIn(
                "# Nhật Ký Học Tập Phản Xạ (4C/ID + Active Recall)",
                nb_new.read_text(encoding="utf-8"),
            )

            home_legacy_empty = tmp_path / "home_legacy_empty"
            nb_empty = lm.notebook_path(home_legacy_empty)
            nb_empty.parent.mkdir(parents=True, exist_ok=True)
            nb_empty.write_text(
                "# Nhật Ký Học Tập Thực Chiến (`F.A.C.T + 1`)\n\n"
                "<!-- Mẫu thẻ:\n### [YYYY-MM-DD] Tên khái niệm\n-->\n",
                encoding="utf-8",
            )
            lm.ensure_notebook(home=home_legacy_empty)
            self.assertIn(
                "# Nhật Ký Học Tập Phản Xạ (4C/ID + Active Recall)",
                nb_empty.read_text(encoding="utf-8"),
            )

            home_feynman_empty = tmp_path / "home_feynman_empty"
            nb_feynman = lm.notebook_path(home_feynman_empty)
            nb_feynman.parent.mkdir(parents=True, exist_ok=True)
            nb_feynman.write_text(
                "# Nhật Ký Học Tập Thực Chiến (Feynman + Retrieval Practice + Spaced Repetition)\n\n"
                "<!-- Mẫu thẻ:\n### [YYYY-MM-DD] Tên khái niệm\n-->\n",
                encoding="utf-8",
            )
            lm.ensure_notebook(home=home_feynman_empty)
            self.assertIn(
                "# Nhật Ký Học Tập Phản Xạ (4C/ID + Active Recall)",
                nb_feynman.read_text(encoding="utf-8"),
            )

            home_with_cards = tmp_path / "home_with_cards"
            nb_cards = lm.notebook_path(home_with_cards)
            nb_cards.parent.mkdir(parents=True, exist_ok=True)
            existing_content = (
                "# Nhật Ký Học Tập Thực Chiến (`F.A.C.T + 1`)\n\n"
                "### [2026-11-30] Surrogate Key vs Natural Key (DB · agent-base)\n"
                "- **Cấp nhớ:** L1 | **Hạn ôn:** 2026-12-01 (+1 ngày)\n"
                "- **Bản chất (1 câu):** Khóa ID bất biến.\n"
            )
            nb_cards.write_text(existing_content, encoding="utf-8")
            lm.ensure_notebook(home=home_with_cards)
            self.assertEqual(nb_cards.read_text(encoding="utf-8"), existing_content)

    def test_list_due_cards_ignores_template_comment_and_filters_by_date(self) -> None:
        lm = _load_learning_mode()
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            nb = lm.notebook_path(fake_home)
            nb.parent.mkdir(parents=True, exist_ok=True)
            nb.write_text(
                lm.NOTEBOOK_TEMPLATE
                + "\n### [2026-11-25] Optimistic Locking (Fix bug · order)\n"
                + "- **Cấp nhớ:** L2 | **Hạn ôn:** 2026-11-30 (+3 ngày)\n"
                + "- **Khi thấy (Trigger):** Update đồng thời cùng bản ghi.\n"
                + "\n### [2026-11-20] Idempotency Key (API · payment)\n"
                + "- **Cấp nhớ:** L1 | **Hạn ôn:** 2026-11-28 (+1 ngày)\n"
                + "- **Khi thấy (Trigger):** Retry tạo đơn thanh toán.\n"
                + "\n### [2026-11-30] Future Card (Design · cache)\n"
                + "- **Cấp nhớ:** L1 | **Hạn ôn:** 2026-12-05 (+1 ngày)\n",
                encoding="utf-8",
            )

            due = lm.list_due_cards(today=date(2026, 11, 30), home=fake_home)
            self.assertEqual(
                [c["title"] for c in due],
                [
                    "Idempotency Key (API · payment)",
                    "Optimistic Locking (Fix bug · order)",
                ],
            )
            self.assertEqual(due[0]["level"], "L1")
            self.assertEqual(due[0]["due_date"], "2026-11-28")
            self.assertEqual(due[1]["level"], "L2")
            self.assertEqual(due[1]["due_date"], "2026-11-30")


if __name__ == "__main__":
    unittest.main()
