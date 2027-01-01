import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "ve-bpmn.py"


class TestVeBpmn(unittest.TestCase):
    def test_mau_outputs_valid_json(self) -> None:
        res = subprocess.run([sys.executable, str(SCRIPT), "--mau"], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertIn("pools", data)
        self.assertIn("flows", data)
        self.assertIn("message_flows", data)

    def test_build_full_outputs_from_mau(self) -> None:
        mau = subprocess.run([sys.executable, str(SCRIPT), "--mau"], capture_output=True, text=True, check=True)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            spec = tmp_dir / "quy-trinh.spec.json"
            spec.write_text(mau.stdout, encoding="utf-8")

            res = subprocess.run(
                [sys.executable, str(SCRIPT), str(spec)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("KIỂM: đạt", res.stdout)
            for ext in (".bpmn", ".drawio", ".svg", ".review.html"):
                self.assertTrue((tmp_dir / f"quy-trinh{ext}").is_file(), f"Missing {ext}")

            res_no_drawio = subprocess.run(
                [sys.executable, str(SCRIPT), str(spec), "--no-drawio"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_no_drawio.returncode, 0, res_no_drawio.stderr)

    def test_invalid_spec_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "bad.spec.json"
            spec.write_text('{"process_name": "Bad", "pools": []}', encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(SCRIPT), str(spec), "--check-only"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res.returncode, 0)


if __name__ == "__main__":
    unittest.main()
