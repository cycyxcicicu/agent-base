#!/usr/bin/env python3
"""tests/test_heldout_run.py

Bộ kiểm thử đơn vị cho heldout-run.py (G13).
Kiểm tra tính toàn vẹn manifest, chạy test độc lập và ghi nhận log:
  Ca 1: Manifest hợp lệ, test pass -> tool thoát 0, ghi đúng manifest_path vào .local/heldout-run.json [L-05].
  Ca 2: File test bị sửa đổi so với băm trong manifest -> dừng ngay, thoát 1.
  Ca 3: File khai báo trong manifest nhưng thiếu trên đĩa -> dừng ngay, thoát 1.
  Ca 4: File thừa không khai báo trong manifest -> chặn chèn file lạ, thoát 1.
  Ca 5: Test bị skip -> quy tắc cứng: skipped > 0 coi là thất bại, thoát 1.
  Ca 6: Dọn dẹp sạch file test tạm sau khi hoàn tất.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent.parent / "tools" / "evals"  # tool nằm ở tools/evals/, test ở tests/
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest().lower()


class TestHeldoutRun(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="heldout_test_")
        self.repo_dir = Path(self.tmp_dir) / "repo"
        self.heldout_dir = Path(self.tmp_dir) / "heldout"
        self.repo_dir.mkdir(parents=True, exist_ok=True)
        self.heldout_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def _setup_heldout_files(self, test_content: str, rel_target: str = "tests/test_spec.py") -> Path:
        test_file = self.heldout_dir / "test_spec.py"
        test_file.write_text(test_content, encoding="utf-8")
        manifest_data = {
            "task": "T-100",
            "approved_by": "qa-lead",
            "approved_at": "2026-11-28T10:00:00Z",
            "files": [
                {
                    "path": "test_spec.py",
                    "sha256": sha256_text(test_content),
                    "target_rel_path": rel_target,
                }
            ],
        }
        manifest_file = self.heldout_dir / "manifest.json"
        manifest_file.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")
        return manifest_file

    def test_01_manifest_integrity_valid_run(self):
        """Ca 1: Manifest hợp lệ, test pass -> tool thoát 0 và ghi đúng log .local/heldout-run.json kèm manifest_path [L-05]."""
        test_content = (
            "import unittest\n"
            "class SpecTest(unittest.TestCase):\n"
            "    def test_ok(self):\n"
            "        self.assertEqual(1 + 1, 2)\n"
            "if __name__ == '__main__': unittest.main()\n"
        )
        manifest_file = self._setup_heldout_files(test_content, "test_spec.py")

        cmd = [
            sys.executable,
            str(CURRENT_DIR / "heldout-run.py"),
            "--repo", str(self.repo_dir),
            "--task", "T-100",
            "--heldout-dir", str(self.heldout_dir),
            "--manifest", str(manifest_file),
            "--test-cmd", f"{sys.executable} test_spec.py",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, f"STDOUT: {res.stdout}\nSTDERR: {res.stderr}")
        self.assertIn("[HELDOUT SUCCESS]", res.stdout)

        # Kiểm tra file .local/heldout-run.json
        record_file = self.repo_dir / ".local" / "heldout-run.json"
        self.assertTrue(record_file.is_file())
        data = json.loads(record_file.read_text(encoding="utf-8"))
        self.assertEqual(data["task"], "T-100")
        self.assertEqual(data["exit_code"], 0)
        self.assertTrue(data["passed"])
        self.assertEqual(data["tests_skipped"], 0)
        self.assertGreaterEqual(data["tests_run"], 1)

        # Kiểm tra ghi nhận manifest_path [L-05]
        self.assertIn("manifest_path", data)
        self.assertEqual(data["manifest_path"], str(manifest_file.resolve()))

    def test_02_manifest_tampered_fails(self):
        """Ca 2: File test bị sửa lén (băm sai lệch so với manifest) -> phát hiện gian lận, thoát 1."""
        test_content = "def test_ok(): assert True\n"
        manifest_file = self._setup_heldout_files(test_content)
        (self.heldout_dir / "test_spec.py").write_text("def test_ok(): assert False\n", encoding="utf-8")

        cmd = [
            sys.executable,
            str(CURRENT_DIR / "heldout-run.py"),
            "--repo", str(self.repo_dir),
            "--task", "T-100",
            "--heldout-dir", str(self.heldout_dir),
            "--manifest", str(manifest_file),
            "--test-cmd", "python3 -m unittest",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        self.assertIn("HELDOUT INTEGRITY VIOLATION", res.stderr)
        self.assertIn("File test bị sửa đổi hoặc sai băm", res.stderr)

    def test_03_manifest_missing_file_fails(self):
        """Ca 3: File được khai báo trong manifest nhưng bị thiếu trên đĩa -> thoát 1."""
        manifest_data = {
            "task": "T-100",
            "files": [{"path": "non_existent.py", "sha256": "abcdef123456"}],
        }
        manifest_file = self.heldout_dir / "manifest.json"
        manifest_file.write_text(json.dumps(manifest_data), encoding="utf-8")

        cmd = [
            sys.executable,
            str(CURRENT_DIR / "heldout-run.py"),
            "--repo", str(self.repo_dir),
            "--task", "T-100",
            "--heldout-dir", str(self.heldout_dir),
            "--manifest", str(manifest_file),
            "--test-cmd", "echo test",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Thiếu file test theo manifest", res.stderr)

    def test_04_unapproved_extra_file_fails(self):
        """Ca 4: Xuất hiện file lạ chưa được duyệt trong thư mục heldout -> chặn chèn mã trái phép, thoát 1."""
        test_content = "def test_a(): pass\n"
        manifest_file = self._setup_heldout_files(test_content)
        (self.heldout_dir / "rogue_test.py").write_text("print('hacked')", encoding="utf-8")

        cmd = [
            sys.executable,
            str(CURRENT_DIR / "heldout-run.py"),
            "--repo", str(self.repo_dir),
            "--task", "T-100",
            "--heldout-dir", str(self.heldout_dir),
            "--manifest", str(manifest_file),
            "--test-cmd", "echo test",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Phát hiện file thừa không được phê duyệt", res.stderr)

    def test_05_skipped_test_fails(self):
        """Ca 5: Test runner hoàn thành nhưng có test bị skip -> quy tắc cứng: skipped > 0 coi là thất bại, thoát 1."""
        test_content = (
            "import unittest\n"
            "class SpecTest(unittest.TestCase):\n"
            "    @unittest.skip('trốn test')\n"
            "    def test_skipped(self):\n"
            "        self.assertTrue(True)\n"
            "if __name__ == '__main__': unittest.main()\n"
        )
        manifest_file = self._setup_heldout_files(test_content, "test_spec.py")

        cmd = [
            sys.executable,
            str(CURRENT_DIR / "heldout-run.py"),
            "--repo", str(self.repo_dir),
            "--task", "T-100",
            "--heldout-dir", str(self.heldout_dir),
            "--manifest", str(manifest_file),
            "--test-cmd", f"{sys.executable} test_spec.py",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        self.assertIn("HELDOUT REJECTED", res.stderr)
        self.assertIn("ca test bị skip/bỏ qua", res.stderr)

    def test_06_cleanup_after_run(self):
        """Ca 6: File test tạm sao chép vào repo phải được dọn dẹp sạch sẽ sau khi chạy."""
        test_content = "print('hello')\n"
        manifest_file = self._setup_heldout_files(test_content, "tests/sub/test_tmp.py")

        cmd = [
            sys.executable,
            str(CURRENT_DIR / "heldout-run.py"),
            "--repo", str(self.repo_dir),
            "--task", "T-100",
            "--heldout-dir", str(self.heldout_dir),
            "--manifest", str(manifest_file),
            "--test-cmd", f"{sys.executable} -c \"print('pass')\"",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        self.assertFalse((self.repo_dir / "tests" / "sub" / "test_tmp.py").exists())


if __name__ == "__main__":
    unittest.main()
