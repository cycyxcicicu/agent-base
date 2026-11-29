#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/test_reindex_tri_thuc.py

Bộ kiểm thử unittest tự chứa cho reindex-tri-thuc.py.
Không phụ thuộc mạng hay Elasticsearch/XERJ thật.
"""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "reindex-tri-thuc.py"
spec = importlib.util.spec_from_file_location("reindex_tri_thuc", str(SCRIPT_PATH))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

check_index_staleness = mod.check_index_staleness
build_autoindex_command = mod.build_autoindex_command
execute_reindex = mod.execute_reindex
resolve_agent_base_dir = mod.resolve_agent_base_dir


class TestReindexTriThuc(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name).resolve()

        # Tạo cấu trúc thư mục agent-base giả lập
        self.kdir = self.root / "agents" / "knowledge"
        self.kdir.mkdir(parents=True, exist_ok=True)

        self.ref_time = datetime(2026, 11, 10, 0, 0, 0, tzinfo=timezone.utc)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_01_stale_detection_when_files_are_newer(self):
        """Ca 1: Phát hiện chỉ mục bị cũ khi có file tri thức mới hơn mốc tham chiếu."""
        new_file = self.kdir / "quy-trinh-moi.md"
        new_file.write_text("# Quy trình mới\nNội dung tri thức mới.", encoding="utf-8")

        res = check_index_staleness(self.root, target_prefix="agentbase", reference_time=self.ref_time)
        self.assertTrue(res["is_stale"])
        self.assertEqual(res["stale_files_count"], 1)
        self.assertEqual(res["total_knowledge_files"], 1)
        self.assertIn("quy-trinh-moi.md", res["sample_stale_files"][0])

    def test_02_not_stale_when_all_files_are_older(self):
        """Ca 2: Báo chỉ mục đồng bộ khi tất cả file đều cũ hơn mốc tham chiếu."""
        old_file = self.kdir / "tri-thuc-cu.md"
        old_file.write_text("# Tri thức cũ\nNội dung từ năm 2025.", encoding="utf-8")

        past_time = (self.ref_time - timedelta(days=30)).timestamp()
        os.utime(old_file, (past_time, past_time))

        res = check_index_staleness(self.root, target_prefix="agentbase", reference_time=self.ref_time)
        self.assertFalse(res["is_stale"])
        self.assertEqual(res["stale_files_count"], 0)
        self.assertEqual(res["total_knowledge_files"], 1)

    def test_03_build_autoindex_command_flags(self):
        """Ca 3: Kiểm tra sinh câu lệnh xerj autoindex chuẩn với các cờ prefix, dry-run, fresh, yes."""
        cmd_dry = build_autoindex_command(self.root, prefix="agentbase", dry_run=True)
        self.assertEqual(cmd_dry[:5], ["xerj", "autoindex", str(self.root), "--prefix", "agentbase"])
        self.assertIn("--dry-run", cmd_dry)

        cmd_full = build_autoindex_command(self.root, prefix="agentbase", dry_run=False, fresh=True, yes=True)
        self.assertIn("--fresh", cmd_full)
        self.assertIn("--yes", cmd_full)
        self.assertNotIn("--dry-run", cmd_full)

    def test_04_safe_mode_prevents_unauthorized_execution(self):
        """Ca 4: Chế độ an toàn mặc định ngăn chặn gọi lệnh ghi thật khi chưa có cờ execute_real."""
        cmd = build_autoindex_command(self.root, prefix="agentbase", dry_run=False)
        code, stdout, stderr = execute_reindex(cmd, dry_run=False, execute_real=False)

        self.assertEqual(code, 0)
        self.assertIn("CHƯA KIỂM CHỨNG", stdout)
        self.assertIn("--dry-run", stdout)

    def test_05_resolve_agent_base_dir_priority(self):
        """Ca 5: Kiểm tra thứ tự phân giải thư mục agent-base an toàn, không gắn cứng."""
        resolved = resolve_agent_base_dir(str(self.root))
        self.assertEqual(resolved, self.root)

        with tempfile.TemporaryDirectory() as env_dir:
            old_val = os.environ.get("AGENT_BASE_DIR")
            try:
                os.environ["AGENT_BASE_DIR"] = env_dir
                self.assertEqual(resolve_agent_base_dir(None), Path(env_dir).resolve())
            finally:
                if old_val is not None:
                    os.environ["AGENT_BASE_DIR"] = old_val
                else:
                    os.environ.pop("AGENT_BASE_DIR", None)


if __name__ == "__main__":
    unittest.main()
