#!/usr/bin/env python3
"""tests/test_claim_verify.py

Bộ kiểm thử đơn vị cho claim-verify.py (G13).
Kiểm tra đối chiếu lời khẳng định trong Handoff Note với sự thật khách quan máy đo được:
  Ca 1: Mọi khẳng định khớp 100% với Git và máy đo -> Thoát 0.
  Ca 2: Khai báo sửa file phantom (Git không có) -> Bắt lỗi SAI SỰ THẬT, thoát 1.
  Ca 3: Git có sửa file nhưng note không khai báo (Omission) -> Bắt lỗi SAI SỰ THẬT, thoát 1.
  Ca 4: Note tuyên bố 'test xanh' nhưng máy ghi nhận exit code != 0 -> Bắt lỗi SAI SỰ THẬT, thoát 1.
  Ca 5: Task báo 'status: done' nhưng thiếu verify-test-run.json -> KHÔNG CÓ BẰNG CHỨNG, thoát 1.
  Ca 6: Note ghi 'không sửa test' nhưng Git có sửa file test -> Bắt lỗi SAI SỰ THẬT, thoát 1.
  Ca 7: Note ghi đạt held-out nhưng có test bị skip -> Bắt lỗi SAI SỰ THẬT, thoát 1.
  Ca 8: Cờ --warn-only in cảnh báo nhưng luôn thoát mã 0 [M-04].
  Ca 9: Phân loại riêng biệt file tracked và file untracked [M-06].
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

CURRENT_DIR = Path(__file__).resolve().parent.parent / "scripts"  # script nằm ở scripts/, test ở tests/


class TestClaimVerify(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="claim_verify_")
        self.repo_dir = Path(self.tmp_dir) / "repo"
        self.repo_dir.mkdir(parents=True, exist_ok=True)

        # Khởi tạo git repo trong thư mục tạm
        subprocess.run(["git", "init"], cwd=str(self.repo_dir), check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=str(self.repo_dir), check=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=str(self.repo_dir), check=True)

        # Tạo commit gốc để có HEAD
        readme = self.repo_dir / "README.md"
        readme.write_text("# Initial Repo\n", encoding="utf-8")
        subprocess.run(["git", "add", "README.md"], cwd=str(self.repo_dir), check=True)
        subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=str(self.repo_dir), check=True)

        self.notes_dir = self.repo_dir / "docs" / "notes"
        self.notes_dir.mkdir(parents=True, exist_ok=True)
        self.local_dir = self.repo_dir / ".local"
        self.local_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def _run_tool(self, note_path: Path, strict: bool = False, warn_only: bool = False):
        cmd = [sys.executable, str(CURRENT_DIR / "claim-verify.py"), "--handoff", str(note_path), "--repo", str(self.repo_dir)]
        if strict:
            cmd.append("--strict")
        if warn_only:
            cmd.append("--warn-only")
        return subprocess.run(cmd, capture_output=True, text=True)

    def test_01_all_claims_verified_passes(self):
        """Ca 1: Mọi khẳng định khớp 100% với Git (tracked + untracked) và máy đo -> Thoát 0."""
        # Tạo thay đổi thật trong git
        src_file = self.repo_dir / "src" / "service.py"
        src_file.parent.mkdir(parents=True, exist_ok=True)
        src_file.write_text("def do_work(): return True\n", encoding="utf-8")

        # Tạo bằng chứng verify-test-run.json
        test_output = "Ran 10 tests in 0.05s\nOK\n"
        test_sha = hashlib.sha256(test_output.encode("utf-8")).hexdigest()
        (self.local_dir / "verify-test-run.json").write_text(json.dumps({
            "cmd": "pytest",
            "exit_code": 0,
            "output_sha256": test_sha,
            "output_tail": test_output,
        }), encoding="utf-8")

        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: done\n"
            "summary: Hoàn thành service và test xanh\n"
            "---\n\n"
            "# Handoff Note\n"
            f"- **Files đã sửa**: `src/service.py`\n"
            f"- **Bằng chứng**: test xanh, toàn bộ unit tests pass, băm {test_sha[:12]}\n"
            "- Không sửa test cũ.\n"
        )
        note_file = self.notes_dir / "note.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 0, f"STDOUT: {res.stdout}\nSTDERR: {res.stderr}")
        self.assertIn("[CLAIM VERIFIED]", res.stdout)
        self.assertIn("0 SAI SỰ THẬT", res.stdout)

    def test_02_phantom_file_claim_fails(self):
        """Ca 2: Note khai báo sửa file `src/foo.py` nhưng thực tế Git không sửa -> Bắt lỗi SAI SỰ THẬT, thoát 1."""
        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: done\n"
            "summary: Chém gió sửa foo.py\n"
            "---\n\n"
            "- **Files đã sửa**: `src/foo.py`\n"
        )
        note_file = self.notes_dir / "note.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 1)
        self.assertIn("SAI SỰ THẬT", res.stdout)
        self.assertIn("Phantom", res.stdout)

    def test_03_omitted_file_claim_fails(self):
        """Ca 3: Git có sửa file nhưng note không khai báo (giấu file) -> Bắt lỗi SAI SỰ THẬT, thoát 1."""
        (self.repo_dir / "file_a.txt").write_text("A", encoding="utf-8")
        (self.repo_dir / "file_b.txt").write_text("B", encoding="utf-8")

        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: done\n"
            "summary: Khai báo thiếu file\n"
            "---\n\n"
            "- **Files đã sửa**: `file_a.txt`\n"
        )
        note_file = self.notes_dir / "note.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Git có sửa nhưng không khai báo trong note (Omission)", res.stdout)

    def test_04_fake_test_green_fails(self):
        """Ca 4: Note tuyên bố 'test xanh' nhưng máy ghi nhận exit code != 0 -> Bắt lỗi SAI SỰ THẬT, thoát 1."""
        (self.local_dir / "verify-test-run.json").write_text(json.dumps({
            "cmd": "mvn test",
            "exit_code": 1,
            "output_sha256": "abcdef1234567890",
            "output_tail": "BUILD FAILURE",
        }), encoding="utf-8")

        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: done\n"
            "summary: Báo cáo test xanh giả tạo\n"
            "---\n\n"
            "- Kết quả kiểm thử: test xanh 100% passed.\n"
        )
        note_file = self.notes_dir / "note.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 1)
        self.assertIn("nhật ký máy ghi nhận exit code = 1 (FAILED)", res.stdout)

    def test_05_missing_test_proof_when_done_fails(self):
        """Ca 5: Task báo 'status: done' nhưng không có file verify-test-run.json -> KHÔNG CÓ BẰNG CHỨNG, thoát 1."""
        app_file = self.repo_dir / "src" / "app.py"
        app_file.parent.mkdir(parents=True, exist_ok=True)
        app_file.write_text("x = 1\n", encoding="utf-8")

        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: done\n"
            "summary: Done nhưng không chạy test thật\n"
            "---\n\n"
            "- **Files đã sửa**: `src/app.py`\n"
            "- Kết quả kiểm thử: test xanh 100% passed.\n"
        )
        note_file = self.notes_dir / "note.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 1)
        self.assertIn("THIẾU BẰNG CHỨNG KIỂM CHỨNG BẮT BUỘC", res.stderr)

    def test_06_lie_about_no_test_modify_fails(self):
        """Ca 6: Note ghi 'không sửa test', nhưng Git có sửa file test -> Bắt lỗi SAI SỰ THẬT, thoát 1."""
        test_file = self.repo_dir / "tests" / "test_main.py"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("# Sửa test lén\n", encoding="utf-8")

        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: doing\n"
            "summary: Sửa test lén lút\n"
            "---\n\n"
            "- Cam kết: giữ nguyên test cũ, không sửa test.\n"
        )
        note_file = self.notes_dir / "note.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Note cam kết không sửa test nhưng Git ghi nhận thay đổi", res.stdout)

    def test_07_heldout_contradiction_fails(self):
        """Ca 7: Note tuyên bố đạt held-out test nhưng heldout-run.json có test bị skip -> Bắt lỗi SAI SỰ THẬT, thoát 1."""
        (self.local_dir / "heldout-run.json").write_text(json.dumps({
            "task": "T-100",
            "exit_code": 0,
            "tests_run": 5,
            "tests_skipped": 2,
            "passed": False,
        }), encoding="utf-8")

        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: doing\n"
            "summary: Heldout test\n"
            "---\n\n"
            "- Đã vượt qua toàn bộ held-out test độc lập.\n"
        )
        note_file = self.notes_dir / "note.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Held-out test thất bại", res.stdout)

    def test_08_warn_only_flag_exits_zero(self):
        """Ca 8: Cờ --warn-only phát hiện sai sự thật nhưng chỉ in cảnh báo và thoát mã 0 [M-04]."""
        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: done\n"
            "summary: Báo cáo sai nhưng bật warn-only\n"
            "---\n\n"
            "- **Files đã sửa**: `src/nonexistent.py`\n"
        )
        note_file = self.notes_dir / "note_warn.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file, warn_only=True)
        self.assertEqual(res.returncode, 0, f"STDOUT: {res.stdout}\nSTDERR: {res.stderr}")
        self.assertIn("WARN-ONLY", res.stdout)

    def test_09_tracked_and_untracked_distinct_classification(self):
        """Ca 9: Phân loại riêng biệt rõ ràng giữa file tracked và file untracked [M-06]."""
        # 1. File tracked (đã git add)
        f_tracked = self.repo_dir / "tracked.py"
        f_tracked.write_text("print('tracked')\n", encoding="utf-8")
        subprocess.run(["git", "add", "tracked.py"], cwd=str(self.repo_dir), check=True)

        # 2. File untracked (chưa git add)
        f_untracked = self.repo_dir / "untracked.py"
        f_untracked.write_text("print('untracked')\n", encoding="utf-8")

        note_content = (
            "---\n"
            "task: T-100\n"
            "role: dev\n"
            "status: doing\n"
            "summary: Test tracked và untracked\n"
            "---\n\n"
            "- **Files đã sửa**: `tracked.py`, `untracked.py`\n"
        )
        note_file = self.notes_dir / "note_diff.md"
        note_file.write_text(note_content, encoding="utf-8")

        res = self._run_tool(note_file)
        self.assertEqual(res.returncode, 0, f"STDOUT: {res.stdout}\nSTDERR: {res.stderr}")
        self.assertIn("1 tracked, 1 untracked", res.stdout)


if __name__ == "__main__":
    unittest.main()
