"""Bộ điều phối phải chèn vai chuyên trách theo nội dung việc cỡ "vừa" (trước đây luồng cố định, thiếu dba cho việc đổi DB)."""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("dieu_phoi", str(ROOT / "scripts" / "dieu-phoi.py"))
dieu_phoi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dieu_phoi)

VAI = json.loads((ROOT / "agents" / "quyen-theo-vai.json").read_text(encoding="utf-8"))["roles"]


class DieuPhoiVaiTest(unittest.TestCase):
    def luong(self, mo_ta: str) -> list:
        return dieu_phoi.chon_danh_sach_vai("vua", mo_ta, VAI)

    def test_doi_csdl_co_dba_dung_cho(self) -> None:
        luong = self.luong("Thêm cột ngày hết hạn vào bảng hóa đơn")
        self.assertIn("dba", luong)
        self.assertLess(luong.index("architect"), luong.index("dba"))
        self.assertLess(luong.index("dba"), luong.index("dev"))

    def test_phan_quyen_co_security_sau_reviewer(self) -> None:
        luong = self.luong("Thêm phân quyền xem báo cáo theo nhóm người dùng")
        self.assertIn("security", luong)
        self.assertLess(luong.index("reviewer"), luong.index("security"))

    def test_giao_dien_co_designer_truoc_architect(self) -> None:
        luong = self.luong("Đổi bố cục màn hình danh sách đơn hàng")
        self.assertLess(luong.index("designer"), luong.index("architect"))

    def test_viec_thuong_khong_them_vai_la(self) -> None:
        self.assertEqual(self.luong("Thêm endpoint tra cứu đơn theo mã vận đơn"), ["ba", "architect", "dev", "reviewer", "qa"])

    def test_tu_ngan_khong_khop_nham(self) -> None:
        # "ui" và "ai" phải đứng riêng; "hai", "bai", "tuoi" không được kích hoạt vai
        self.assertFalse(dieu_phoi._co_tu("hai bai tuoi", ("ui", "ai")))
        self.assertTrue(dieu_phoi._co_tu("sua ui man hinh", ("ui",)))


if __name__ == "__main__":
    unittest.main()
