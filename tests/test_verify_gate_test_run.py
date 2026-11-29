"""Cổng tự chạy test và ghi kết quả thật, không dựa vào lời agent báo."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verify-gate.py"
spec = importlib.util.spec_from_file_location("verify_gate", SCRIPT)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class TestRunRecordTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def record(self):
        return json.loads((self.root / ".local" / "verify-test-run.json").read_text(encoding="utf-8"))

    def test_lenh_dat_ghi_ma_thoat_0_va_bam_dau_ra(self):
        rc = gate.run_tests_and_record(self.root, f"{sys.executable} -c \"print('3 tests OK')\"")
        self.assertEqual(rc, 0)
        data = self.record()
        self.assertEqual(data["exit_code"], 0)
        self.assertEqual(len(data["output_sha256"]), 64)
        self.assertIn("3 tests OK", data["output_tail"])

    def test_lenh_do_tra_ma_khac_0_va_van_ghi(self):
        rc = gate.run_tests_and_record(self.root, f"{sys.executable} -c \"import sys; print('FAILED'); sys.exit(3)\"")
        self.assertEqual(rc, 3)
        self.assertEqual(self.record()["exit_code"], 3)


if __name__ == "__main__":
    unittest.main()
