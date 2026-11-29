"""Kiểm thử tách lớp Profile (Core vs gdt) và chống trùng lặp PROJECT-NOTES / harvest-chat."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_mod(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, str(ROOT / rel_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestProfileBootstrap(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.target = Path(self._tmp.name) / "demo-project"
        self.target.mkdir()
        subprocess.run(["git", "init", "-b", "main"], cwd=self.target, check=True, stdout=subprocess.DEVNULL)

    def test_bootstrap_default_excludes_gdt_profile_skills(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "bootstrap-project.py"), "--target", str(self.target), "--mode", "hidden"],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("copy", proc.stdout)
        skills = {d.name for d in (self.target / ".agents" / "skills").iterdir() if d.is_dir()}
        self.assertGreaterEqual(len(skills), 43)
        self.assertIn("codebase-design", skills)
        for gdt in ("accounting-service-gdt", "dien-dat-lai-gdt", "liquibase-gdt", "testlink-happycase-gdt", "ve-so-do-gdt"):
            self.assertNotIn(gdt, skills)
        meta = json.loads((self.target / ".agent-base.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["profiles"], [])

    def test_bootstrap_with_gdt_profile_includes_gdt_skills(self):
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "bootstrap-project.py"),
                "--target", str(self.target),
                "--mode", "hidden",
                "--profile", "gdt",
            ],
            capture_output=True, text=True, check=True,
        )
        skills = {d.name for d in (self.target / ".agents" / "skills").iterdir() if d.is_dir()}
        self.assertGreaterEqual(len(skills), 48)
        for gdt in ("accounting-service-gdt", "dien-dat-lai-gdt", "liquibase-gdt", "testlink-happycase-gdt", "ve-so-do-gdt"):
            self.assertIn(gdt, skills)
        meta = json.loads((self.target / ".agent-base.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["profiles"], ["gdt"])
        exclude_text = (self.target / ".git" / "info" / "exclude").read_text(encoding="utf-8")
        self.assertIn("liquibase-gdt/SKILL.md", exclude_text)


class TestNotesDedupAndHarvester(unittest.TestCase):
    def test_harness_reflect_skips_duplicates_and_escapes_pipes(self):
        reflect = _load_mod("harness_reflect", "scripts/harness-reflect.py")
        with tempfile.TemporaryDirectory() as tmp:
            notes_file = Path(tmp) / "PROJECT-NOTES.md"
            notes_file.write_text(
                "# Sổ tay\n\n"
                "## Lưu ý và bẫy đã gặp\n\n| ID | Ngày | Nguồn | Phạm vi | Lưu ý |\n|---|---|---|---|---|\n\n"
                "## Quyết định quan trọng\n\n| ID | Ngày | Quyết định | ADR |\n|---|---|---|---|\n\n"
                "## Quy ước phát hiện thêm\n\n",
                encoding="utf-8",
            )
            notes = [{
                "filename": "T-1-dev.md",
                "task": "T-1",
                "agent": "dev",
                "date": "2026-11-29",
                "traps": ["Bẫy dùng grep thô | sai chuẩn"],
                "lessons": ["Luôn chạy check-skills trước khi commit"],
                "decisions": ["Tách profile sang profiles/"],
                "conventions": ["Rà git diff trước khi báo xong"],
            }]
            added_first = reflect.update_project_notes(notes_file, notes, dry_run=False)
            added_second = reflect.update_project_notes(notes_file, notes, dry_run=False)
            self.assertEqual(added_first, 4)
            self.assertEqual(added_second, 0)
            body = notes_file.read_text(encoding="utf-8")
            self.assertIn("Bẫy dùng grep thô / sai chuẩn", body)
            self.assertEqual(body.count("Tách profile sang profiles/"), 1)

    def test_harvest_chat_has_no_hardcoded_gdt_boilerplate(self):
        harvest = _load_mod("harvest_chat", "scripts/harvest-chat.py")
        cats = {
            "workflow": [
                {"source": "Antigravity", "time": "2026-11-29 10:00", "text": "Kiểm tra lại cổng verify-gate trước khi tạo MR"},
                {"source": "Antigravity", "time": "2026-11-29 10:01", "text": "Kiểm tra lại cổng verify-gate trước khi tạo MR"},
            ],
            "tech_arch": [],
            "domain": [],
            "environment": [],
        }
        doc = harvest.build_knowledge_document(cats, 2)
        self.assertNotIn("ws-library", doc)
        self.assertNotIn("Waybill", doc)
        self.assertEqual(doc.count("Kiểm tra lại cổng verify-gate trước khi tạo MR"), 1)


class TestDynamicProfileSuffix(unittest.TestCase):
    def test_skill_router_reads_suffix_from_profile_json(self):
        router = _load_mod("skill_router", "scripts/skill-router.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p_dir = root / "profiles" / "acme"
            p_dir.mkdir(parents=True)
            (p_dir / "profile.json").write_text(json.dumps({"name": "acme", "skill_suffix": "-acme"}), encoding="utf-8")
            self.assertEqual(router.load_project_skill_suffixes(root), ("-acme",))


if __name__ == "__main__":
    unittest.main()
