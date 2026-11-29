"""hard-check: repo con đọc luật cứng ở gốc workspace, và ưu tiên bản của chính repo nếu có."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "hard-check.py"
spec = importlib.util.spec_from_file_location("hard_check", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class RulesUpwardsTest(unittest.TestCase):
    def setUp(self):
        self.ws = Path(tempfile.mkdtemp())
        (self.ws / "doc").mkdir()
        (self.ws / "doc" / "HARD-RULES.json").write_text('{"rules": []}', encoding="utf-8")
        self.repo = self.ws / "business" / "svc"
        self.repo.mkdir(parents=True)

    def test_repo_con_tim_thay_luat_o_goc(self):
        self.assertEqual(tool.find_rules_upwards(self.repo), self.ws / "doc" / "HARD-RULES.json")

    def test_luat_cua_chinh_repo_duoc_uu_tien(self):
        (self.repo / "docs").mkdir()
        own = self.repo / "docs" / "HARD-RULES.json"
        own.write_text('{"rules": []}', encoding="utf-8")
        self.assertEqual(tool.find_rules_upwards(self.repo), own)

    def test_khong_co_luat_o_dau_ca(self):
        empty = Path(tempfile.mkdtemp())
        self.assertIsNone(tool.find_rules_upwards(empty / "a" / "b") if (empty / "a" / "b").exists() else tool.find_rules_upwards(empty))


if __name__ == "__main__":
    unittest.main()
