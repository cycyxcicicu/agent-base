"""Kiểm thử scripts/verify-gate.py (trusted Stop hook + 3-in-1 bundle)."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "verify-gate.py"


def _load_verify_gate():
    spec = importlib.util.spec_from_file_location("verify_gate", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestVerifyGate(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="verifygate-")
        self.addCleanup(self._tmp.cleanup)
        self.ws = Path(self._tmp.name) / "proj"
        self.ws.mkdir()
        self.trust_file = Path(self._tmp.name) / "trust.tsv"

    def test_untrusted_command_fails_open_and_trusted_command_blocks_with_exit_2_on_failure(self):
        claude = self.ws / "CLAUDE.md"
        claude.write_text("# Demo\n<!-- agentbase:verify: python3 -c 'import sys; sys.exit(1)' -->\n", encoding="utf-8")

        # Chưa trust -> Stop hook trả 0 (không tự chạy lệnh chưa duyệt)
        r_untrusted = subprocess.run(
            [sys.executable, str(SCRIPT), "hook", "--root", str(self.ws), "--trust-file", str(self.trust_file)],
            input=json.dumps({"cwd": str(self.ws)}),
            capture_output=True,
            text=True,
        )
        self.assertEqual(r_untrusted.returncode, 0)

        # Trust lệnh thất bại -> Stop hook chặn exit 2
        r_trust = subprocess.run(
            [sys.executable, str(SCRIPT), "--trust", "--root", str(self.ws), "--trust-file", str(self.trust_file)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r_trust.returncode, 0, r_trust.stdout + r_trust.stderr)

        r_fail = subprocess.run(
            [sys.executable, str(SCRIPT), "hook", "--root", str(self.ws), "--trust-file", str(self.trust_file)],
            input=json.dumps({"cwd": str(self.ws)}),
            capture_output=True,
            text=True,
        )
        self.assertEqual(r_fail.returncode, 2)
        self.assertIn("thất bại", r_fail.stderr)

        # Đổi lệnh sang thành công mà chưa trust lại -> tự vô hiệu trust cũ (trả 0), sau đó trust lại -> PASS 0
        claude.write_text("# Demo\n<!-- agentbase:verify: python3 --version -->\n", encoding="utf-8")
        subprocess.run(
            [sys.executable, str(SCRIPT), "--trust", "--root", str(self.ws), "--trust-file", str(self.trust_file)],
            check=True,
            capture_output=True,
            text=True,
        )
        r_ok = subprocess.run(
            [sys.executable, str(SCRIPT), "hook", "--root", str(self.ws), "--trust-file", str(self.trust_file)],
            input=json.dumps({"cwd": str(self.ws)}),
            capture_output=True,
            text=True,
        )
        self.assertEqual(r_ok.returncode, 0)

    def test_conditional_checks_skip_regular_code_and_catch_skill_or_bpmn(self):
        vg = _load_verify_gate()
        # 1. Code thường -> không sinh thêm step skill và trả 0 cho bpmn
        self.assertEqual(vg._build_conditional_skill_steps(ROOT, ["src/App.java"]), [])
        self.assertEqual(vg._check_changed_bpmn_files(ROOT, ["src/App.java"]), 0)

        # 2. Chạm .agents/skills/bpmn-assistant/SKILL.md -> sinh đúng 1 step check-skills
        skill_steps = vg._build_conditional_skill_steps(ROOT, [".agents/skills/bpmn-assistant/SKILL.md"])
        self.assertEqual(len(skill_steps), 1)
        self.assertEqual(skill_steps[0][0], "check-skills:bpmn-assistant")

        # 3. Kiểm BPMN hợp lệ (PASS=0) vs BPMN thiếu endEvent (FAIL=1)
        ve_bpmn = ROOT / "scripts" / "ve-bpmn.py"
        mau = subprocess.run([sys.executable, str(ve_bpmn), "--mau"], capture_output=True, text=True, check=True)
        spec = self.ws / "ok.spec.json"
        spec.write_text(mau.stdout, encoding="utf-8")
        subprocess.run([sys.executable, str(ve_bpmn), str(spec), "--no-drawio"], capture_output=True, text=True, check=True)
        self.assertEqual(vg._check_changed_bpmn_files(self.ws, ["ok.bpmn"]), 0)

        bad_bpmn = self.ws / "bad.bpmn"
        bad_bpmn.write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL" targetNamespace="http://bpmn.io/schema/bpmn">'
            '<process id="p1" isExecutable="false"><startEvent id="s1" name="Start"/></process>'
            '</definitions>',
            encoding="utf-8",
        )
        self.assertEqual(vg._check_changed_bpmn_files(self.ws, ["bad.bpmn"]), 1)


if __name__ == "__main__":
    unittest.main()

