"""verify-repos: không chặn khi không có thay đổi, chỉ kiểm repo con có thay đổi."""

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verify-repos.py"
spec = importlib.util.spec_from_file_location("verify_repos", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", *args], check=True, capture_output=True)


class VerifyReposTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.repo = self.root / "business" / "svc"
        self.repo.mkdir(parents=True)
        git(self.repo, "init", "-q")
        (self.repo / "a.txt").write_text("x", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")

    def test_tim_thay_repo_con_khi_goc_khong_phai_repo(self):
        self.assertEqual([self.repo], list(tool.find_repos(self.root)))

    def test_repo_sach_khong_bi_kiem(self):
        self.assertFalse(tool.has_changes(self.repo))

    def test_repo_co_thay_doi_duoc_nhan_ra(self):
        (self.repo / "b.txt").write_text("y", encoding="utf-8")
        self.assertTrue(tool.has_changes(self.repo))

    def test_bo_qua_node_modules_va_worktrees(self):
        skipped = self.root / "node_modules" / "pkg"
        skipped.mkdir(parents=True)
        git(skipped, "init", "-q")
        self.assertEqual([self.repo], list(tool.find_repos(self.root)))


if __name__ == "__main__":
    unittest.main()
