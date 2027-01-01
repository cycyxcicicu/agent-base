import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "scripts" / "chan-doc-file-goc.py"


def _run(path: str, **extra) -> str:
    payload = {"tool_name": "Read", "tool_input": {"file_path": path, **extra}}
    res = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    return res.stdout.strip()


class TestChanDocFileGoc(unittest.TestCase):
    def test_office_and_pdf_are_blocked_with_convert_command(self) -> None:
        for path in ("/a/b/spec.docx", "/a/b/so lieu.XLSX", "/a/b/slide.pptx", "/a/b/srs.pdf", "/a/b/cu.doc"):
            out = json.loads(_run(path))["hookSpecificOutput"]
            self.assertEqual(out["permissionDecision"], "deny", path)
            self.assertIn("convert-docs.py", out["permissionDecisionReason"])
            self.assertIn(path, out["permissionDecisionReason"])

    def test_text_images_and_page_check_pass(self) -> None:
        for path in ("/a/spec.md", "/a/anh.png", "/a/data.csv", "/a/App.java"):
            self.assertEqual(_run(path), "", path)
        self.assertEqual(_run("/a/srs.pdf", pages="3-4"), "")

    def test_bad_input_does_not_block(self) -> None:
        res = subprocess.run([sys.executable, str(HOOK)], input="khong phai json", capture_output=True, text=True)
        self.assertEqual((res.returncode, res.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
