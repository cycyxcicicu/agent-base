#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/test_lay_doan.py

Bộ kiểm thử unittest tự chứa cho lay-doan.py và knowledge_pointer.py.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

POINTER_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "knowledge_pointer.py"
spec_p = importlib.util.spec_from_file_location("knowledge_pointer", str(POINTER_SCRIPT))
mod_p = importlib.util.module_from_spec(spec_p)
spec_p.loader.exec_module(mod_p)

parse_pointer = mod_p.parse_pointer
extract_heading_pointers = mod_p.extract_heading_pointers
outline_with_pointers = mod_p.outline_with_pointers

LAY_DOAN_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "lay-doan.py"
spec_l = importlib.util.spec_from_file_location("lay_doan", str(LAY_DOAN_SCRIPT))
mod_l = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(mod_l)

read_line_range = mod_l.read_line_range


class TestLayDoan(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        # Tạo file mẫu có 50 dòng
        self.sample_file = self.root / "sample.md"
        lines = []
        for i in range(1, 51):
            if i == 5:
                lines.append(f"## Mục 1 (Dòng {i})")
            elif i == 20:
                lines.append(f"## Mục 2 (Dòng {i})")
            elif i == 35:
                lines.append(f"### Mục con 2.1 (Dòng {i})")
            else:
                lines.append(f"Nội dung dòng thứ {i} của tài liệu tri thức.")
        self.sample_file.write_text("\n".join(lines), encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_01_parse_pointer_variants(self):
        """Ca 1: Phân tích đúng các biến thể con trỏ: path:start-end, path#Lstart-Lend, path:start."""
        p, s, e = parse_pointer("docs/file.md:10-25")
        self.assertEqual(p, "docs/file.md")
        self.assertEqual(s, 10)
        self.assertEqual(e, 25)

        p, s, e = parse_pointer("docs/file.md#L15-L30")
        self.assertEqual(p, "docs/file.md")
        self.assertEqual(s, 15)
        self.assertEqual(e, 30)

        p, s, e = parse_pointer("docs/file.md:40")
        self.assertEqual(p, "docs/file.md")
        self.assertEqual(s, 40)
        self.assertEqual(e, 40)

        p, s, e = parse_pointer("docs/file.md")
        self.assertEqual(p, "docs/file.md")
        self.assertIsNone(s)
        self.assertIsNone(e)

    def test_02_read_exact_line_range(self):
        """Ca 2: Đọc đúng dải dòng theo 1-based indexing."""
        res = read_line_range(self.sample_file, start_line=10, end_line=15)
        self.assertEqual(res["start_line"], 10)
        self.assertEqual(res["end_line"], 15)
        self.assertEqual(len(res["extracted_lines"]), 6)
        self.assertIn("Nội dung dòng thứ 10", res["extracted_lines"][0])
        self.assertIn("Nội dung dòng thứ 15", res["extracted_lines"][-1])

    def test_03_boundary_cases_clamping(self):
        """Ca 3: Tự động nắn dải dòng biên (start < 1 nắn về 1, end > total_lines nắn về dòng cuối)."""
        res = read_line_range(self.sample_file, start_line=0, end_line=999)
        self.assertEqual(res["start_line"], 1)
        self.assertEqual(res["end_line"], 50)
        self.assertEqual(res["total_lines"], 50)
        self.assertEqual(len(res["extracted_lines"]), 50)

    def test_04_inverted_range_raises_value_error(self):
        """Ca 4: Bắt lỗi khi dòng bắt đầu lớn hơn dòng kết thúc."""
        with self.assertRaises(ValueError):
            read_line_range(self.sample_file, start_line=30, end_line=10)

    def test_05_missing_file_raises_not_found(self):
        """Ca 5: Bắt lỗi khi tệp tin không tồn tại."""
        missing = self.root / "khong-ton-tai.md"
        with self.assertRaises(FileNotFoundError):
            read_line_range(missing, start_line=1, end_line=10)

    def test_06_extract_heading_pointers(self):
        """Ca 6: Trích xuất chính xác dải dòng cho từng heading."""
        content = self.sample_file.read_text(encoding="utf-8")
        headings = extract_heading_pointers(content, rel_path="sample.md")

        self.assertEqual(len(headings), 3)
        self.assertEqual(headings[0]["title"], "Mục 1 (Dòng 5)")
        self.assertEqual(headings[0]["start_line"], 5)
        self.assertEqual(headings[0]["end_line"], 19)
        self.assertEqual(headings[0]["pointer"], "sample.md:5-19")

        self.assertEqual(headings[1]["title"], "Mục 2 (Dòng 20)")
        self.assertEqual(headings[1]["start_line"], 20)
        self.assertEqual(headings[1]["end_line"], 34)
        self.assertEqual(headings[1]["pointer"], "sample.md:20-34")


if __name__ == "__main__":
    unittest.main()
