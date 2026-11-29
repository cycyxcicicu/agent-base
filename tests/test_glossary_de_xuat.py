#!/usr/bin/env python3
"""
test_glossary_de_xuat.py

Unit test kiểm chứng bộ quy tắc thuật ngữ đề xuất trong GLOSSARY-DE-XUAT.json
kết hợp với kịch bản kiểm tra của scripts/glossary-check.py:
1. Bắt 'Golden Thread' khi dùng như tầng 1 của kịch bản kiểm thử.
2. Không báo nhầm khi nằm trong khối trích dẫn hoặc dòng lịch sử (có glossary-ignore hợp lệ).
3. Không báo nhầm trong các thư mục loại trừ (archive, references, standards).
4. Bắt đúng các thuật ngữ cũ cần tránh: Business flow, Happy path, Happy case, WBS, GATE 0, GATE 1, Release Train.
5. Kiểm tra tài liệu chuẩn đạt PASS 100%.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# Định vị đường dẫn tương đối từ vị trí file test
CURRENT_DIR = Path(__file__).resolve().parent
GLOSSARY_DE_XUAT_PATH = CURRENT_DIR.parent / "agents" / "GLOSSARY-DE-XUAT.json"


def find_glossary_script(start_dir: Path) -> Path:
    """Tìm scripts/glossary-check.py theo đường dẫn tương đối ngược lên cây thư mục."""
    curr = start_dir
    for _ in range(10):
        # Kiểm tra trong agent-base lân cận
        candidate_sibling = curr.parent / "agent-base" / "scripts" / "glossary-check.py"
        if candidate_sibling.is_file():
            return candidate_sibling
        candidate_direct = curr / "scripts" / "glossary-check.py"
        if candidate_direct.is_file():
            return candidate_direct
        if curr.parent == curr:
            break
        curr = curr.parent
    raise FileNotFoundError("Không tìm thấy scripts/glossary-check.py qua đường dẫn tương đối.")


SCRIPT_PATH = find_glossary_script(CURRENT_DIR)


class TestGlossaryDeXuat(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="test-g15-glossary-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

        # Sao chép GLOSSARY-DE-XUAT.json vào thư mục cấu hình chuẩn
        glossary_target = self.root / "doc" / "architecture" / "GLOSSARY.json"
        glossary_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(GLOSSARY_DE_XUAT_PATH, glossary_target)

    def _write_file(self, rel_path: str, content: str) -> Path:
        p = self.root / rel_path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return p

    def _run_checker(self, *args: str) -> tuple[int, str]:
        cmd = [sys.executable, str(SCRIPT_PATH), "--root", str(self.root), *args]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        return res.returncode, res.stdout + res.stderr

    def test_catch_golden_thread_as_tier_1(self):
        """Chứng minh: bắt 'Golden Thread' khi dùng như tầng 1 trong kịch bản kiểm thử."""
        doc_content = (
            "# Kịch bản kiểm thử phân hệ hóa đơn\n\n"
            "## 1. Phân tầng kiểm thử\n"
            "- Cấp 1: Golden Thread (HP-00) kiểm thử luồng xuyên suốt toàn trình từ đầu đến cuối.\n"
            "- Cấp 2: Happy Path E2E cho từng màn hình.\n"
            "- Cấp 3: Happy case chức năng.\n"
        )
        self._write_file("doc/features/UC-01/test-cases.md", doc_content)

        code, out = self._run_checker()
        self.assertEqual(code, 1, f"Kỳ vọng mã thoát 1 nhưng nhận {code}. Chi tiết output:\n{out}")
        self.assertIn("[term-golden-thread]", out)
        self.assertIn("Golden Thread", out)
        self.assertIn("Business flow", out)
        self.assertIn("doc/features/UC-01/test-cases.md:4", out)

    def test_ignore_golden_thread_in_history_quote_same_line(self):
        """Chứng minh: không báo nhầm khi Golden Thread nằm trong dòng trích dẫn lịch sử có comment ignore."""
        doc_content = (
            "# Lịch sử và đối chiếu thuật ngữ\n\n"
            "> Trích dẫn tài liệu lịch sử R5: 'Cấp 1 là Golden Thread' <!-- glossary-ignore: term-golden-thread trích dẫn lịch sử tài liệu cũ R5 -->\n"
            "Quy chuẩn hiện hành: Luồng xuyên suốt toàn trình gọi là Business flow.\n"
        )
        self._write_file("doc/features/UC-01/history.md", doc_content)

        code, out = self._run_checker()
        self.assertEqual(code, 0, f"Kỳ vọng mã thoát 0 nhưng nhận {code}. Chi tiết output:\n{out}")
        self.assertIn("1 bỏ qua có lý do", out)
        self.assertIn("PASS", out)

    def test_ignore_golden_thread_in_history_quote_prev_line(self):
        """Chứng minh: không báo nhầm khi dòng comment ignore nằm ngay trước dòng trích dẫn lịch sử."""
        doc_content = (
            "# Ghi chú đối chiếu tài liệu\n\n"
            "<!-- glossary-ignore: term-golden-thread đối chiếu ghi chú lịch sử -->\n"
            "Trong các biên bản cũ, khái niệm luồng toàn trình từng được gọi là Golden Thread.\n"
            "Từ ngày 28/11/2026 thống nhất đổi thành Business flow.\n"
        )
        self._write_file("doc/features/UC-01/note.md", doc_content)

        code, out = self._run_checker()
        self.assertEqual(code, 0, f"Kỳ vọng mã thoát 0 nhưng nhận {code}. Chi tiết output:\n{out}")
        self.assertIn("1 bỏ qua có lý do", out)
        self.assertIn("PASS", out)

    def test_ignore_golden_thread_in_excluded_path(self):
        """Chứng minh: không quét các thư mục loại trừ như doc/references hoặc archive."""
        ref_content = (
            "# Tài liệu tham khảo bên thứ ba\n"
            "Quy trình kiểm thử mẫu đề xuất tầng 1 là Golden Thread.\n"
        )
        self._write_file("doc/references/tai-lieu-ngoai.md", ref_content)

        code, out = self._run_checker()
        self.assertEqual(code, 0, f"Kỳ vọng thư mục doc/references được bỏ qua. Output:\n{out}")
        self.assertIn("0 lỗi", out)
        self.assertIn("PASS", out)

    def test_catch_business_flow_forbidden_terms(self):
        """Chứng minh: bắt đúng các cách gọi cũ cần tránh của Business flow."""
        content = (
            "# Đặc tả quy trình\n"
            "Sơ đồ quy trình thanh toán bao gồm các bước từ khởi tạo đến đối soát.\n"
            "Cần rà soát toàn bộ Luồng nghiệp vụ của phân hệ.\n"
        )
        self._write_file("doc/features/UC-02/process.md", content)

        code, out = self._run_checker()
        self.assertEqual(code, 1, out)
        self.assertIn("[term-business-flow]", out)
        self.assertIn("Sơ đồ quy trình", out)
        self.assertIn("Luồng nghiệp vụ", out)

    def test_catch_happy_path_and_happy_case_forbidden_terms(self):
        """Chứng minh: bắt đúng các cách gọi cũ cần tránh của Happy path và Happy case."""
        content = (
            "# Kịch bản kiểm thử\n"
            "1. Thực thi Luồng chính trước khi thử nghiệm các nhánh phụ.\n"
            "2. Viết Ca kiểm thử luồng chính cho thao tác tạo đơn hàng.\n"
            "3. Bổ sung Smoke test case và Positive test case.\n"
        )
        self._write_file("doc/features/UC-03/cases.md", content)

        code, out = self._run_checker()
        self.assertEqual(code, 1, out)
        self.assertIn("[term-happy-path]", out)
        self.assertIn("Luồng chính", out)
        self.assertIn("[term-happy-case]", out)
        self.assertIn("Ca kiểm thử luồng chính", out)

    def test_catch_wbs_and_gate_terms(self):
        """Chứng minh: bắt đúng cách gọi WBS 4 tầng, Cổng 0, Cổng 1, Đoàn tàu phát hành."""
        content = (
            "# Kế hoạch thực hiện\n"
            "- Áp dụng cấu trúc WBS 4 tầng để phân rã nhiệm vụ.\n"
            "- Kiểm tra điều kiện Cổng 0 trước khi bắt đầu Sprint.\n"
            "- Duyệt WBS tại Cổng 1 để bàn giao kỹ thuật.\n"
            "- Phát hành phiên bản theo Đoàn tàu phát hành tuần.\n"
        )
        self._write_file("tasks/sprint-plan.md", content)

        code, out = self._run_checker()
        self.assertEqual(code, 1, out)
        self.assertIn("[term-wbs-structure]", out)
        self.assertIn("[term-gate-0]", out)
        self.assertIn("[term-gate-1]", out)
        self.assertIn("[term-release-train]", out)

    def test_fully_compliant_file_passes(self):
        """Chứng minh: tài liệu sử dụng 100% thuật ngữ chuẩn đạt kết quả PASS tuyệt đối."""
        content = (
            "# Tài liệu thiết kế chuẩn\n\n"
            "## 1. Tiến trình Business flow\n"
            "Hệ thống mô tả Business flow toàn diện cho chức năng xuất hóa đơn.\n"
            "Xác định Happy path duy nhất không gặp sự cố khi dữ liệu hợp lệ.\n"
            "Cụ thể hóa Happy path thành Happy case có 4 thành phần rõ ràng.\n\n"
            "## 2. Kế hoạch và Cổng kiểm soát\n"
            "Phân rã công việc theo chuẩn WBS 6 tầng.\n"
            "Kiểm tra trạng thái phê duyệt tại GATE 0 trong RTM.xlsx.\n"
            "Phê duyệt kiến trúc và phân rã kỹ thuật tại GATE 1.\n"
            "Điều phối triển khai sản phẩm theo nhịp điệu Release Train.\n"
        )
        self._write_file("doc/features/UC-04/compliant.md", content)

        code, out = self._run_checker()
        self.assertEqual(code, 0, f"Tài liệu chuẩn phải đạt PASS nhưng thất bại. Output:\n{out}")
        self.assertIn("0 lỗi", out)
        self.assertIn("PASS", out)


if __name__ == "__main__":
    unittest.main()
