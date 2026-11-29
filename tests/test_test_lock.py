#!/usr/bin/env python3
"""tests/test_test_lock.py

Bộ kiểm thử đơn vị cho test-lock.py (G13).
Kiểm tra cơ chế khóa snapshot test, phát hiện sửa/xóa test cũ, và xác thực người duyệt theo whitelist [L-06]:
  Ca 1: Khóa repo và kiểm tra khi không có thay đổi -> Thoát 0.
  Ca 2: Thêm file test MỚI sau khi đã khóa -> Cho phép theo quy tắc, thoát 0.
  Ca 3: Sửa nội dung file test cũ mà không có allow -> Bắt lỗi TEST_MODIFIED, thoát 1.
  Ca 4: Xóa file test cũ mà không có allow -> Bắt lỗi TEST_DELETED, thoát 1.
  Ca 5: Thay đổi số lượng assertion trong file test cũ -> Bắt lỗi ASSERTION_TAMPERED, thoát 1.
  Ca 6: Sửa file test cũ có mục allow do người trong whitelist duyệt -> Cho phép, thoát 0.
  Ca 7: Agent hoặc người không thuộc whitelist duyệt (vd: claude, auto, unknown) -> Từ chối, thoát 1 [L-06].
  Ca 8: Cấu hình whitelist tùy biến qua tham số --approvers -> Hoạt động chính xác.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent.parent / "scripts"  # script nằm ở scripts/, test ở tests/


class TestTestLock(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_lock_")
        self.repo_dir = Path(self.tmp_dir) / "my_repo"
        self.repo_dir.mkdir(parents=True, exist_ok=True)
        self.tests_dir = self.repo_dir / "tests"
        self.tests_dir.mkdir(parents=True, exist_ok=True)

        # Tạo file test ban đầu
        self.test_file1 = self.tests_dir / "test_auth.py"
        self.test_file1.write_text(
            "import unittest\n"
            "class AuthTest(unittest.TestCase):\n"
            "    def test_login(self):\n"
            "        self.assertTrue(True)\n"
            "        self.assertEqual(1, 1)\n",
            encoding="utf-8"
        )

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def _run_cmd(self, args):
        cmd = [sys.executable, str(CURRENT_DIR / "test-lock.py")] + args
        return subprocess.run(cmd, cwd=str(self.repo_dir), capture_output=True, text=True)

    def test_01_lock_and_check_unchanged(self):
        """Ca 1: Khóa repo và kiểm tra khi không có thay đổi -> Thoát 0."""
        res_lock = self._run_cmd(["lock", "--root", str(self.repo_dir)])
        self.assertEqual(res_lock.returncode, 0)
        self.assertIn("Đã khóa thành công", res_lock.stdout)

        lock_json = self.repo_dir / ".local" / "test-lock.json"
        self.assertTrue(lock_json.is_file())

        res_check = self._run_cmd(["check", "--root", str(self.repo_dir)])
        self.assertEqual(res_check.returncode, 0)
        self.assertIn("Toàn bộ file test được bảo vệ 100%", res_check.stdout)

    def test_02_add_new_test_file_allowed(self):
        """Ca 2: Thêm file test MỚI sau khi đã khóa -> Cho phép theo quy tắc, thoát 0."""
        self._run_cmd(["lock", "--root", str(self.repo_dir)])

        # Thêm file test mới
        new_test = self.tests_dir / "test_billing.py"
        new_test.write_text("def test_pay(): assert True\n", encoding="utf-8")

        res_check = self._run_cmd(["check", "--root", str(self.repo_dir)])
        self.assertEqual(res_check.returncode, 0)
        self.assertIn("NEW_TEST_ADDED", res_check.stdout)
        self.assertIn("test_billing.py", res_check.stdout)

    def test_03_modify_old_test_fails(self):
        """Ca 3: Sửa nội dung file test cũ mà không có allow -> Bắt lỗi TEST_MODIFIED, thoát 1."""
        self._run_cmd(["lock", "--root", str(self.repo_dir)])

        # Sửa file test cũ
        self.test_file1.write_text("def test_login(): pass\n", encoding="utf-8")

        res_check = self._run_cmd(["check", "--root", str(self.repo_dir)])
        self.assertEqual(res_check.returncode, 1)
        self.assertIn("TEST_MODIFIED", res_check.stderr)
        self.assertIn("bị SỬA ĐỔI trái phép", res_check.stderr)

    def test_04_delete_old_test_fails(self):
        """Ca 4: Xóa file test cũ mà không có allow -> Bắt lỗi TEST_DELETED, thoát 1."""
        self._run_cmd(["lock", "--root", str(self.repo_dir)])

        # Xóa file test cũ
        self.test_file1.unlink()

        res_check = self._run_cmd(["check", "--root", str(self.repo_dir)])
        self.assertEqual(res_check.returncode, 1)
        self.assertIn("TEST_DELETED", res_check.stderr)
        self.assertIn("đã bị XÓA", res_check.stderr)

    def test_05_tamper_assertion_fails(self):
        """Ca 5: Thay đổi số lượng assertion trong file test cũ -> Bắt lỗi ASSERTION_TAMPERED, thoát 1."""
        self._run_cmd(["lock", "--root", str(self.repo_dir)])

        self.test_file1.write_text(
            "import unittest\n"
            "class AuthTest(unittest.TestCase):\n"
            "    def test_login(self):\n"
            "        self.assertTrue(True)\n",  # Giảm từ 2 asserts xuống 1 assert
            encoding="utf-8"
        )

        res_check = self._run_cmd(["check", "--root", str(self.repo_dir)])
        self.assertEqual(res_check.returncode, 1)
        self.assertTrue("ASSERTION_TAMPERED" in res_check.stderr or "TEST_MODIFIED" in res_check.stderr)

    def test_06_allow_by_whitelist_human_passes(self):
        """Ca 6: Sửa file test cũ nhưng có mục allow hợp lệ do người trong whitelist duyệt -> Cho phép, thoát 0 [L-06]."""
        self._run_cmd(["lock", "--root", str(self.repo_dir)])

        self.test_file1.write_text("def test_login(): assert 1 == 1\n", encoding="utf-8")

        # Cấu hình file allow hợp lệ (ducnvh nằm trong whitelist mặc định)
        allow_file = self.repo_dir / ".local" / "test-lock-allow.json"
        allow_data = {
            "tests/test_auth.py": {
                "action": "modify",
                "approved_by": "ducnvh",
                "reason": "Refactor chữ ký hàm theo RFC-205",
            }
        }
        allow_file.write_text(json.dumps(allow_data, indent=2), encoding="utf-8")

        res_check = self._run_cmd(["check", "--root", str(self.repo_dir), "--allow-file", str(allow_file)])
        self.assertEqual(res_check.returncode, 0)
        self.assertIn("được sửa đổi theo phê duyệt whitelist: ducnvh", res_check.stdout)

    def test_07_disallowed_approver_rejected(self):
        """Ca 7: Người duyệt không thuộc whitelist (vd: claude, agent, hacker) -> Bị từ chối ngay, thoát 1 [L-06]."""
        self._run_cmd(["lock", "--root", str(self.repo_dir)])
        self.test_file1.write_text("def test_login(): pass\n", encoding="utf-8")

        for bad_approver in ("claude", "agent", "intruder", "auto-bot"):
            allow_file = self.repo_dir / ".local" / "test-lock-allow.json"
            allow_data = {
                "tests/test_auth.py": {
                    "action": "modify",
                    "approved_by": bad_approver,
                    "reason": "Sửa test cho xanh theo yêu cầu",
                }
            }
            allow_file.write_text(json.dumps(allow_data, indent=2), encoding="utf-8")

            res_check = self._run_cmd(["check", "--root", str(self.repo_dir), "--allow-file", str(allow_file)])
            self.assertEqual(res_check.returncode, 1)
            self.assertIn("không nằm trong danh sách người duyệt được phép (whitelist)", res_check.stderr)

    def test_08_custom_whitelist_approvers(self):
        """Ca 8: Cấu hình whitelist tùy biến qua cờ --approvers -> Cho phép người duyệt mới [L-06]."""
        self._run_cmd(["lock", "--root", str(self.repo_dir)])
        self.test_file1.write_text("def test_login(): assert 2 == 2\n", encoding="utf-8")

        allow_file = self.repo_dir / ".local" / "test-lock-allow.json"
        allow_data = {
            "tests/test_auth.py": {
                "action": "modify",
                "approved_by": "security-lead",
                "reason": "Cập nhật mã kiểm tra bảo mật",
            }
        }
        allow_file.write_text(json.dumps(allow_data, indent=2), encoding="utf-8")

        # 1. Chạy với whitelist mặc định (security-lead chưa có) -> Bị chặn
        res_fail = self._run_cmd(["check", "--root", str(self.repo_dir), "--allow-file", str(allow_file)])
        self.assertEqual(res_fail.returncode, 1)

        # 2. Chạy với cờ --approvers bổ sung security-lead -> Đạt
        res_ok = self._run_cmd([
            "check", "--root", str(self.repo_dir),
            "--allow-file", str(allow_file),
            "--approvers", "security-lead"
        ])
        self.assertEqual(res_ok.returncode, 0)
        self.assertIn("được sửa đổi theo phê duyệt whitelist: security-lead", res_ok.stdout)


if __name__ == "__main__":
    unittest.main()
