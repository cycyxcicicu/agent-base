"""Kiểm bộ chọn skill: việc của dự án phải ra đúng skill dự án, việc lạ không được ra skill sai."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("skill_router", str(ROOT / "scripts" / "skill-router.py"))
router = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(router)


class SkillRouterDuAnTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = router.discover_all_skills()

    def top(self, task):
        found = router.route_skills(task, self.skills, top_k=1, min_score=router.MIN_SCORE)
        return found[0][1]["name"] if found else None

    def test_liquibase(self):
        self.assertEqual(self.top("viết changeset liquibase thêm cột"), "liquibase-gdt")

    def test_testlink_happy_case(self):
        self.assertEqual(self.top("viết test case happy case testlink"), "testlink-happycase-gdt")

    def test_ve_so_do(self):
        self.assertEqual(self.top("vẽ sơ đồ activity cho UC bằng drawio"), "ve-so-do-gdt")

    def test_accounting_service(self):
        self.assertEqual(self.top("sửa job nền đẩy đơn Pancake trong accounting-service"), "accounting-service-gdt")

    def test_cau_thuong_khong_keo_skill_du_an(self):
        # Đã gặp 29/11/2026: "lỗi" mở rộng thành "mantis" cộng từ chung "file" kéo nhầm skill TestLink.
        for task in ("sửa lỗi chính tả trong file này", "xin chào bạn nhé hôm nay", "chạy lệnh git status giúp tôi"):
            found = router.route_skills(task, self.skills, top_k=3, min_score=router.MIN_SCORE)
            self.assertFalse([s["name"] for _, s in found if s["name"].endswith("-gdt")], task)

    def test_viec_la_khong_ra_skill_sai(self):
        self.assertIsNone(self.top("nấu cơm cho bữa tối"))

    def test_diem_thap_bi_loai(self):
        for score, _ in router.route_skills("viết changeset liquibase thêm cột", self.skills, top_k=5, min_score=router.MIN_SCORE):
            self.assertGreaterEqual(score, router.MIN_SCORE)


if __name__ == "__main__":
    unittest.main()
