#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/test_canh_bao_doc_ca_file.py

Bộ kiểm thử unittest tự chứa cho canh-bao-doc-ca-file.py.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "canh-bao-doc-ca-file.py"
spec = importlib.util.spec_from_file_location("canh_bao_doc_ca_file", str(SCRIPT_PATH))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

check_read_operation = mod.check_read_operation
LINE_THRESHOLD = mod.LINE_THRESHOLD


class TestCanhBaoDocCaFile(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        # Tạo thư mục agents/knowledge/
        self.kdir = self.root / "agents" / "knowledge"
        self.kdir.mkdir(parents=True, exist_ok=True)

        # 1. File ngắn (100 dòng <= 300)
        self.short_file = self.kdir / "short-knowledge.md"
        self.short_file.write_text("\n".join([f"Dòng {i}" for i in range(1, 101)]), encoding="utf-8")

        # 2. File dài (400 dòng > 300)
        self.long_file = self.kdir / "long-knowledge.md"
        self.long_file.write_text("\n".join([f"Dòng {i} tài liệu tri thức lớn." for i in range(1, 401)]), encoding="utf-8")

        # 3. File code dài ngoài agents/knowledge (400 dòng)
        self.src_dir = self.root / "src"
        self.src_dir.mkdir(parents=True, exist_ok=True)
        self.long_code = self.src_dir / "BigClass.java"
        self.long_code.write_text("\n".join([f"// Line {i}" for i in range(1, 401)]), encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_01_short_knowledge_file_no_warning(self):
        """Ca 1: File tri thức ngắn (<= 300 dòng) đọc bình thường, không cảnh báo."""
        res = check_read_operation(str(self.short_file), offset=None, limit=None, tool_name="Read")
        self.assertFalse(res["should_warn"])
        self.assertEqual(res["total_lines"], 100)

    def test_02_long_knowledge_with_limit_or_offset_no_warning(self):
        """Ca 2: File tri thức dài (> 300 dòng) nhưng có limit hoặc offset -> cho qua, không cảnh báo."""
        res_limit = check_read_operation(str(self.long_file), offset=None, limit=50, tool_name="Read")
        self.assertFalse(res_limit["should_warn"])

        res_offset = check_read_operation(str(self.long_file), offset=100, limit=None, tool_name="Read")
        self.assertFalse(res_offset["should_warn"])

        res_both = check_read_operation(str(self.long_file), offset=10, limit=50, tool_name="Read")
        self.assertFalse(res_both["should_warn"])

    def test_03_long_knowledge_full_read_triggers_warning(self):
        """Ca 3: File tri thức dài (> 300 dòng) đọc TOÀN BỘ (không offset/limit) -> kích hoạt cảnh báo."""
        res = check_read_operation(str(self.long_file), offset=None, limit=None, tool_name="Read")
        self.assertTrue(res["should_warn"])
        self.assertEqual(res["total_lines"], 400)
        self.assertIn("CẢNH BÁO NGÂN SÁCH CONTEXT", res["warning_message"])
        self.assertIn("knowledge.py section", res["warning_message"])
        self.assertIn("lay-doan.py", res["warning_message"])

    def test_04_non_knowledge_file_not_warned(self):
        """Ca 4: File mã nguồn hoặc file ngoài agents/knowledge dù > 300 dòng cũng không cảnh báo tri thức."""
        res = check_read_operation(str(self.long_code), offset=None, limit=None, tool_name="Read")
        self.assertFalse(res["should_warn"])

    def test_05_non_read_tool_ignored(self):
        """Ca 5: Các công cụ khác (Write, Edit, Bash) không bị kiểm soát bởi hook Read."""
        res = check_read_operation(str(self.long_file), offset=None, limit=None, tool_name="Write")
        self.assertFalse(res["should_warn"])

    def test_06_non_existent_file_safely_handled(self):
        """Ca 6: File không tồn tại hoặc rỗng được xử lý an toàn không sập tiến trình."""
        missing = self.kdir / "khong-ton-tai.md"
        res = check_read_operation(str(missing), offset=None, limit=None, tool_name="Read")
        self.assertFalse(res["should_warn"])


if __name__ == "__main__":
    unittest.main()
