#!/usr/bin/env python3
"""ra-soat/de-xuat/G14/test_do_chon_dung.py

Unit test cho bộ đo chọn đúng tri thức và skill (do-chon-dung.py).
Chạy hoàn toàn cục bộ, không phụ thuộc mạng, sử dụng dữ liệu giả lập (mock data).
"""

import unittest
from pathlib import Path

# Import module từ cùng thư mục
import sys
HERE = Path(__file__).resolve().parent.parent / "tools" / "evals"  # tool ở tools/evals/, test ở tests/
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from importlib.machinery import SourceFileLoader
do_chon_dung = SourceFileLoader("do_chon_dung", str(HERE / "do-chon-dung.py")).load_module()


class TestDoChonDung(unittest.TestCase):
    def setUp(self):
        self.scenario_positive = {
            "id": "TEST-01",
            "loai": "liquibase",
            "mo_ta_task": "Tạo changeset liquibase",
            "skill_ky_vong": "liquibase-gdt",
            "nut_ky_vong": ["Skill:liquibase-gdt", "Design:chuan-sql-va-loi"],
        }
        self.scenario_silent = {
            "id": "TEST-02",
            "loai": "bay-ngoai-pham-vi",
            "mo_ta_task": "Nấu phở bò Nam Định",
            "skill_ky_vong": "",
            "nut_ky_vong": [],
        }

    def test_positive_scenario_hit_top1_and_knowledge(self):
        """Ca 1: Skill đúng Top 1, Tri thức có trong Top 3 -> Đạt hoàn hảo."""
        skills_got = [
            {"name": "liquibase-gdt", "score": 4.5},
            {"name": "postgres-patterns", "score": 2.1},
        ]
        nodes_got = [
            {"id": "Skill:liquibase-gdt", "score": 300},
            {"id": "Design:chuan-sql-va-loi", "score": 250},
            {"id": "Design:sql-postgresql", "score": 100},
        ]

        res = do_chon_dung.evaluate_scenario(
            self.scenario_positive,
            skills_got,
            nodes_got,
            top_k_skill=3,
            top_k_knowledge=3,
        )

        self.assertTrue(res["skill_hit_top1"])
        self.assertTrue(res["skill_hit_top3"])
        self.assertTrue(res["know_hit_top3"])
        self.assertEqual(res["know_recall"], 1.0)
        self.assertTrue(res["passed_all"])
        self.assertEqual(len(res["reasons"]), 0)

    def test_positive_scenario_miss_top1_hit_top3(self):
        """Ca 2: Skill bị đứng thứ 2 trong Top 3 (chưa đạt Top 1)."""
        skills_got = [
            {"name": "accounting-service-gdt", "score": 4.5},
            {"name": "liquibase-gdt", "score": 4.2},
            {"name": "postgres-patterns", "score": 2.0},
        ]
        nodes_got = [{"id": "Skill:liquibase-gdt"}]

        res = do_chon_dung.evaluate_scenario(
            self.scenario_positive,
            skills_got,
            nodes_got,
            top_k_skill=3,
            top_k_knowledge=3,
        )

        self.assertFalse(res["skill_hit_top1"])
        self.assertTrue(res["skill_hit_top3"])
        self.assertFalse(res["passed_all"])
        self.assertTrue(any("không đạt Top 1" in r for r in res["reasons"]))

    def test_positive_scenario_silent_router_fail(self):
        """Ca 3: Cần skill nhưng router lại im lặng (rỗng) -> Thất bại."""
        skills_got = []
        nodes_got = [{"id": "Skill:liquibase-gdt"}]

        res = do_chon_dung.evaluate_scenario(
            self.scenario_positive,
            skills_got,
            nodes_got,
            top_k_skill=3,
            top_k_knowledge=3,
        )

        self.assertFalse(res["skill_hit_top1"])
        self.assertFalse(res["skill_hit_top3"])
        self.assertFalse(res["passed_all"])
        self.assertTrue(any("Router im lặng" in r for r in res["reasons"]))

    def test_silent_scenario_correctly_silent(self):
        """Ca 4: Kịch bản bẫy ngoài phạm vi, router im lặng đúng -> Đạt."""
        skills_got = []
        nodes_got = [{"id": "Design:task-archetypes"}]

        res = do_chon_dung.evaluate_scenario(
            self.scenario_silent,
            skills_got,
            nodes_got,
            top_k_skill=3,
            top_k_knowledge=3,
        )

        self.assertTrue(res["skill_im_lang_dung"])
        self.assertTrue(res["skill_hit_top1"])
        self.assertTrue(res["passed_all"])
        self.assertEqual(len(res["reasons"]), 0)

    def test_silent_scenario_incorrectly_suggested(self):
        """Ca 5: Kịch bản bẫy ngoài phạm vi nhưng router gán bừa skill -> Thất bại."""
        skills_got = [{"name": "accounting-service-gdt", "score": 4.1}]
        nodes_got = []

        res = do_chon_dung.evaluate_scenario(
            self.scenario_silent,
            skills_got,
            nodes_got,
            top_k_skill=3,
            top_k_knowledge=3,
        )

        self.assertFalse(res["skill_im_lang_dung"])
        self.assertFalse(res["passed_all"])
        self.assertTrue(any("không im lặng" in r for r in res["reasons"]))

    def test_compute_metrics_accuracy(self):
        """Ca 6: Kiểm tra công thức tính toán chỉ số tổng hợp."""
        eval_results = [
            {
                "id": "KB-01",
                "loai": "liquibase",
                "is_silent_expected": False,
                "skill_hit_top1": True,
                "skill_hit_top3": True,
                "skill_im_lang_dung": False,
                "exp_nodes": ["Node:1"],
                "know_hit_top3": True,
                "know_recall": 1.0,
                "passed_all": True,
            },
            {
                "id": "KB-02",
                "loai": "liquibase",
                "is_silent_expected": False,
                "skill_hit_top1": False,
                "skill_hit_top3": True,
                "skill_im_lang_dung": False,
                "exp_nodes": ["Node:2"],
                "know_hit_top3": True,
                "know_recall": 1.0,
                "passed_all": False,
            },
            {
                "id": "KB-03",
                "loai": "bay",
                "is_silent_expected": True,
                "skill_hit_top1": True,
                "skill_hit_top3": True,
                "skill_im_lang_dung": True,
                "exp_nodes": [],
                "know_hit_top3": True,
                "know_recall": 1.0,
                "passed_all": True,
            },
        ]

        metrics = do_chon_dung.compute_metrics(eval_results)
        sm = metrics["summary"]

        self.assertEqual(sm["total_scenarios"], 3)
        self.assertEqual(sm["positive_skill_scenarios"], 2)
        self.assertEqual(sm["silent_scenarios"], 1)

        # 1/2 hit top1
        self.assertAlmostEqual(sm["skill_hit_top1_rate"], 0.5)
        # 2/2 hit top3
        self.assertAlmostEqual(sm["skill_hit_top3_rate"], 1.0)
        # 1/1 silent correct
        self.assertAlmostEqual(sm["silent_accuracy_rate"], 1.0)
        # 2 passed overall (KB-01 and KB-03)
        self.assertAlmostEqual(sm["overall_pass_rate"], 2 / 3, places=2)


if __name__ == "__main__":
    unittest.main()
