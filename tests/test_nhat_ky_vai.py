"""Hook quyền và hook vùng phải GHI nhật ký vi phạm, kể cả ở chế độ chỉ cảnh báo (stderr không ai đọc)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
CHINH_SACH = ROOT / "agents" / "quyen-theo-vai.json"
VUNG = ROOT / "agents" / "vung-tri-thuc.json"


class NhatKyViPhamTest(unittest.TestCase):
    def chay(self, hook: str, payload: dict, *them: str) -> tuple[subprocess.CompletedProcess, list]:
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, AGENT_BASE_STATE_DIR=str(Path(tmp) / "state"))
            lenh = [sys.executable, str(SCRIPTS / hook), "--root", tmp, "--config", str(CHINH_SACH), *them]
            if hook == "kiem-vung-tri-thuc.py":
                lenh += ["--vung", str(VUNG)]
            kq = subprocess.run(lenh, input=json.dumps(payload), text=True, capture_output=True, env=env, cwd=tmp)
            tep = Path(tmp) / "state" / "vi-pham-vai.jsonl"
            dong = [json.loads(d) for d in tep.read_text(encoding="utf-8").splitlines()] if tep.is_file() else []
            return kq, dong

    def test_vung_canh_bao_va_chan_deu_ghi(self) -> None:
        payload = {"tool_name": "Read", "agent_type": "runner",
                   "tool_input": {"file_path": "agents/knowledge/ky-thuat/chuan-sql-va-loi.md"}}
        kq, dong = self.chay("kiem-vung-tri-thuc.py", payload)
        self.assertEqual(kq.stdout.strip(), "")
        self.assertEqual([(d["nguon"], d["vai"], d["quyet_dinh"]) for d in dong], [("vung", "runner", "canh-bao")])
        kq, dong = self.chay("kiem-vung-tri-thuc.py", payload, "--enforce")
        self.assertIn("deny", kq.stdout)
        self.assertEqual(dong[0]["quyet_dinh"], "chan")

    def test_quyen_canh_bao_ghi(self) -> None:
        payload = {"tool_name": "Edit", "agent_type": "runner", "tool_input": {"file_path": "tasks/T-01.md"}}
        _, dong = self.chay("ep-quyen-theo-vai.py", payload)
        self.assertEqual([(d["nguon"], d["vai"], d["quyet_dinh"]) for d in dong], [("quyen", "runner", "canh-bao")])

    def test_khong_vi_pham_thi_khong_ghi(self) -> None:
        payload = {"tool_name": "Read", "agent_type": "dev",
                   "tool_input": {"file_path": "agents/knowledge/ky-thuat/chuan-sql-va-loi.md"}}
        _, dong = self.chay("kiem-vung-tri-thuc.py", payload)
        self.assertEqual(dong, [])


if __name__ == "__main__":
    unittest.main()
