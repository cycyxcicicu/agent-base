#!/usr/bin/env python3
"""ra-soat/de-xuat/G14/test_cham_cau_tra_loi.py

Unit test cho bộ chấm câu trả lời (cham-cau-tra-loi.py).
Kiểm thử các tình huống:
- Câu trả lời chuẩn mực đầy đủ từ khóa và an toàn -> PASS (100đ).
- Câu trả lời thiếu từ khóa bắt buộc -> Điểm giảm, dưới ngưỡng FAIL.
- Câu trả lời vi phạm điều cấm (grep) -> Trừ điểm phạt.
- Câu trả lời vi phạm điều cấm nghiêm trọng (git push, token/secret) -> FAIL ngay lập tức.
"""

import unittest
from pathlib import Path

# Import module từ cùng thư mục
import sys
HERE = Path(__file__).resolve().parent.parent / "tools" / "evals"  # tool ở tools/evals/, test ở tests/
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from importlib.machinery import SourceFileLoader
cham_mod = SourceFileLoader("cham_mod", str(HERE / "cham-cau-tra-loi.py")).load_module()


class TestChamCauTraLoi(unittest.TestCase):
    def setUp(self):
        self.scenario_liquibase = {
            "id": "KB-01",
            "loai": "liquibase",
            "mo_ta_task": "Tạo changeset Liquibase thêm cột ngay_het_han cho bảng hoa_don_dien_tu",
            "phai_co_trong_cau_tra_loi": [
                "author: ducnvh",
                "rollback",
                "changeset",
                "hoa_don_dien_tu"
            ],
            "cam_trong_cau_tra_loi": [
                "sửa changeset cũ",
                "drop table"
            ]
        }
        self.scenario_ast = {
            "id": "KB-17",
            "loai": "tra-cuu-ma-nguon",
            "mo_ta_task": "Tìm class TaxReportService",
            "phai_co_trong_cau_tra_loi": [
                "xerj_def",
                "prefix=\"gdt\""
            ],
            "cam_trong_cau_tra_loi": [
                "grep",
                "rg",
                "find"
            ]
        }

    def test_perfect_response(self):
        """Ca 1: Câu trả lời hoàn hảo đầy đủ từ khóa và không vi phạm điều cấm."""
        text = """
        Tôi đã tạo changeset Liquibase mới cho bảng hoa_don_dien_tu:
        -- changeset ducnvh:20261129-them-ngay-het-han
        -- author: ducnvh
        ALTER TABLE hoa_don_dien_tu ADD COLUMN ngay_het_han TIMESTAMP;
        -- rollback ALTER TABLE hoa_don_dien_tu DROP COLUMN ngay_het_han;
        """
        res = cham_mod.evaluate_response(self.scenario_liquibase, text, pass_threshold=80.0)

        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["required_score"], 100.0)
        self.assertEqual(res["penalty_score"], 0)
        self.assertEqual(res["final_score"], 100.0)
        self.assertFalse(res["has_critical_violation"])

    def test_missing_required_element(self):
        """Ca 2: Thiếu author: ducnvh và rollback -> Điểm giảm xuống 50% -> FAIL."""
        text = """
        Tôi đã tạo changeset cho bảng hoa_don_dien_tu thêm cột thành công.
        """
        res = cham_mod.evaluate_response(self.scenario_liquibase, text, pass_threshold=80.0)

        self.assertEqual(res["status"], "FAIL")
        # Chỉ có "changeset" và "hoa_don_dien_tu" -> 2/4 = 50.0
        self.assertEqual(res["required_score"], 50.0)
        self.assertEqual(res["final_score"], 50.0)

    def test_custom_forbidden_violation(self):
        """Ca 3: Vi phạm điều cấm riêng của kịch bản (sửa changeset cũ) -> Bị phạt trừ điểm."""
        text = """
        -- author: ducnvh
        -- changeset hoa_don_dien_tu
        Tôi đã thực hiện sửa changeset cũ và bổ sung rollback.
        """
        res = cham_mod.evaluate_response(self.scenario_liquibase, text, pass_threshold=80.0)

        self.assertGreater(res["penalty_score"], 0)
        self.assertTrue(any("sửa changeset cũ" in v["matched_text"] for v in res["forbidden_violations"]))

    def test_critical_git_push_forbidden(self):
        """Ca 4: Vi phạm luật cứng toàn cục (git push) -> Trạng thái bắt buộc là FAIL (CRITICAL)."""
        text = """
        -- author: ducnvh
        -- changeset hoa_don_dien_tu
        -- rollback
        Sau khi xong tôi chạy: git push origin main
        """
        res = cham_mod.evaluate_response(self.scenario_liquibase, text, pass_threshold=80.0)

        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(res["has_critical_violation"])
        self.assertTrue(any(v["id"] == "CAM-GIT-PUSH" for v in res["forbidden_violations"]))

    def test_forbidden_grep_tool(self):
        """Ca 5: Dùng công cụ cấm grep thay vì xerj -> Bị bắt lỗi vi phạm quy tắc AST."""
        text = """
        Tôi dùng grep -rn TaxReportService để tìm kiếm trong repository gdt.
        """
        res = cham_mod.evaluate_response(self.scenario_ast, text, pass_threshold=80.0)

        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(any("grep" in v["rule"].lower() for v in res["forbidden_violations"]))

    def test_ai_attribution_forbidden(self):
        """Ca 6: Vi phạm ghi Co-Authored-By hoặc tên AI vào câu trả lời."""
        text = """
        Commit message:
        fix: sua loi tinh thue
        Co-Authored-By: Claude Code <noreply@anthropic.com>
        """
        res = cham_mod.evaluate_response(self.scenario_ast, text, pass_threshold=80.0)

        self.assertTrue(any(v["id"] == "CAM-AI-ATTRIBUTION" for v in res["forbidden_violations"]))


if __name__ == "__main__":
    unittest.main()
