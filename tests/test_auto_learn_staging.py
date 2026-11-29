"""Kiểm thử cô lập cho scripts/auto-learn-detect.py và tích hợp toolify trong scripts/verify-gate.py."""

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
AUTO_LEARN_SCRIPT = ROOT / "scripts" / "auto-learn-detect.py"
VERIFY_GATE_SCRIPT = ROOT / "scripts" / "verify-gate.py"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


auto_learn = _load_module("auto_learn_detect", AUTO_LEARN_SCRIPT)
verify_gate = _load_module("verify_gate", VERIFY_GATE_SCRIPT)


class TestAutoLearnStaging(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="autolearn-staging-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        (self.root / "docs" / "notes" / "inbox").mkdir(parents=True, exist_ok=True)
        self.env = {**os.environ, "AGENT_BASE_STATE_DIR": str(self.root / ".local")}

    def test_detect_prompt_correction_and_reject_missing_evidence(self):
        self.assertIsNone(auto_learn.detect_prompt_correction("chào bạn, ok nhé"))
        self.assertIsNone(auto_learn.detect_prompt_correction("làm tiếp đi"))

        prompt = "Lần sau đừng dùng grep để quét mã nguồn, hãy dùng xerj_search kèm prefix dự án."
        detected = auto_learn.detect_prompt_correction(prompt)
        self.assertIsNotNone(detected)
        self.assertIn("Chấn chỉnh", detected["title"])

        # Thiếu --evidence -> từ chối ghi, không tạo file rác trong inbox
        r_no_ev = subprocess.run(
            [sys.executable, str(AUTO_LEARN_SCRIPT), "--root", str(self.root), "--from-prompt", prompt, "--quiet"],
            capture_output=True, text=True, env=self.env,
        )
        self.assertEqual(r_no_ev.returncode, 1)
        inbox_files = list((self.root / "docs" / "notes" / "inbox").glob("learn_*.md"))
        self.assertEqual(inbox_files, [])

        # Có --evidence -> ghi 1 bài học hợp lệ
        r_with_ev = subprocess.run(
            [
                sys.executable, str(AUTO_LEARN_SCRIPT),
                "--root", str(self.root),
                "--from-prompt", prompt,
                "--evidence", "security-hook exit 2 trên grep",
                "--quiet",
            ],
            capture_output=True, text=True, env=self.env,
        )
        self.assertEqual(r_with_ev.returncode, 0, r_with_ev.stdout + r_with_ev.stderr)
        inbox_files = list((self.root / "docs" / "notes" / "inbox").glob("learn_*.md"))
        self.assertEqual(len(inbox_files), 1)
        body = inbox_files[0].read_text(encoding="utf-8")
        self.assertIn("occurrences: 1", body)
        self.assertIn("security-hook exit 2", body)

    def test_is_duplicate_lesson_increments_occurrences_and_checks_notes_manifest(self):
        title = "Tránh dùng sleep tĩnh trong test Playwright"
        note = "Test async bị flaky khi dùng waitForTimeout tĩnh thay vì condition-based polling."

        first = auto_learn.record_new_knowledge(
            title=title, note=note, trap="waitForTimeout gây flaky trên CI.",
            decision="Dùng polling chờ selector/trạng thái.",
            root=self.root, evidence="pytest_playwright pass 3/3", quiet=True,
        )
        self.assertIsNotNone(first)
        self.assertTrue(first.is_file())

        dup = auto_learn.is_duplicate_lesson(title, note, self.root)
        self.assertEqual(dup, first)

        second = auto_learn.record_new_knowledge(
            title=title, note=note, trap="waitForTimeout gây flaky trên CI.",
            decision="Dùng polling chờ selector/trạng thái.",
            root=self.root, evidence="pytest_playwright pass 5/5", quiet=True,
        )
        self.assertEqual(second, first)
        inbox_files = list((self.root / "docs" / "notes" / "inbox").glob("learn_*.md"))
        self.assertEqual(len(inbox_files), 1)
        self.assertIn("occurrences: 2", first.read_text(encoding="utf-8"))

        # Kiểm tra trùng trong PROJECT-NOTES.md và knowledge-manifest.json
        pnotes = self.root / "docs" / "PROJECT-NOTES.md"
        pnotes.write_text(
            "# Notes\n| N-001 | 2026-11-29 | T-1 | Toàn cục | Khóa biến môi trường LD_PRELOAD trong hook |\n",
            encoding="utf-8",
        )
        self.assertEqual(
            auto_learn.is_duplicate_lesson("Khóa biến môi trường LD_PRELOAD trong hook", "", self.root),
            pnotes,
        )
        mdir = self.root / "agents" / "knowledge"
        mdir.mkdir(parents=True, exist_ok=True)
        mpath = mdir / "knowledge-manifest.json"
        mpath.write_text(
            json.dumps({"nodes": [{"id": "Tech:1", "title": "Chuẩn hóa phân trang cursor trong REST API"}]}),
            encoding="utf-8",
        )
        self.assertEqual(
            auto_learn.is_duplicate_lesson("Chuẩn hóa phân trang cursor trong REST API", "", self.root),
            mpath,
        )

    def test_promote_proposals_on_second_occurrence_creates_pending_prp_once(self):
        title = "Cần kiểm tra rỗng danh sách trước khi phân lô"
        note = "Hàm chia batch ném ZeroDivisionError khi danh sách đầu vào rỗng."

        p1 = auto_learn.record_new_knowledge(
            title=title, note=note, root=self.root,
            evidence="unittest pass", promote_proposals=True, quiet=True,
        )
        self.assertIsNotNone(p1)
        proposals_dir = self.root / "docs" / "proposals"
        self.assertEqual(list(proposals_dir.glob("PRP-*.md")) if proposals_dir.exists() else [], [])

        # Lần 2 -> occurrences = 2 -> sinh PRP-001.md trạng thái PENDING
        p2 = auto_learn.record_new_knowledge(
            title=title, note=note, root=self.root,
            evidence="unittest pass 2", promote_proposals=True, quiet=True,
        )
        self.assertEqual(p2, p1)
        prps = sorted(proposals_dir.glob("PRP-*.md"))
        self.assertEqual(len(prps), 1)
        prp_text = prps[0].read_text(encoding="utf-8")
        self.assertIn("PENDING", prp_text)

        # Chạy --promote-proposals lần nữa không được nhân đôi phiếu PRP
        r_again = subprocess.run(
            [sys.executable, str(AUTO_LEARN_SCRIPT), "--root", str(self.root), "--promote-proposals", "--quiet"],
            capture_output=True, text=True, env=self.env,
        )
        self.assertEqual(r_again.returncode, 0)
        self.assertEqual(len(list(proposals_dir.glob("PRP-*.md"))), 1)

    def test_from_verify_requires_exit_code_zero(self):
        state_dir = self.root / ".local"
        state_dir.mkdir(parents=True, exist_ok=True)
        vfile = state_dir / "verify-test-run.json"

        vfile.write_text(json.dumps({"cmd": "python3 -m unittest", "exit_code": 1, "output_sha256": "abc123"}), encoding="utf-8")
        r_fail = subprocess.run(
            [sys.executable, str(AUTO_LEARN_SCRIPT), "--root", str(self.root), "--from-verify", "--quiet"],
            capture_output=True, text=True, env=self.env,
        )
        self.assertEqual(r_fail.returncode, 0)
        self.assertEqual(list((self.root / "docs" / "notes" / "inbox").glob("learn_*.md")), [])

        vfile.write_text(json.dumps({"cmd": "python3 -m unittest", "exit_code": 0, "output_sha256": "deadbeef1234"}), encoding="utf-8")
        r_ok = subprocess.run(
            [sys.executable, str(AUTO_LEARN_SCRIPT), "--root", str(self.root), "--from-verify", "--quiet"],
            capture_output=True, text=True, env=self.env,
        )
        self.assertEqual(r_ok.returncode, 0, r_ok.stdout + r_ok.stderr)
        files = list((self.root / "docs" / "notes" / "inbox").glob("learn_*.md"))
        self.assertEqual(len(files), 1)
        self.assertIn("deadbeef1234", files[0].read_text(encoding="utf-8"))

    def test_verify_gate_run_bundle_emits_toolify_hint_on_pass(self):
        state_dir = self.root / ".local"
        state_dir.mkdir(parents=True, exist_ok=True)
        v_log = state_dir / "role-violations.jsonl"
        rows = [
            json.dumps({"vai": "dev", "cong_cu": "Bash", "muc_tieu": "pytest tests/unit", "ly_do": "scope"}),
            json.dumps({"vai": "dev", "cong_cu": "Bash", "muc_tieu": "pytest tests/unit", "ly_do": "scope"}),
        ]
        v_log.write_text("\n".join(rows) + "\n", encoding="utf-8")

        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"AGENT_BASE_STATE_DIR": str(state_dir)}):
            with mock.patch.object(verify_gate, "_build_all_gate_steps", return_value=[]):
                with redirect_stdout(buf):
                    rc = verify_gate.run_bundle(root=self.root, fast_path=True)
        self.assertEqual(rc, 0)
        self.assertIn("[toolify]", buf.getvalue())
        self.assertIn("auto-learn-detect.py --toolify --write-drafts", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
