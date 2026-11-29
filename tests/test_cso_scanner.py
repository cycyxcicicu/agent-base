"""
tests/test_cso_scanner.py
Unit tests for CSO Static Security Audit Engine.
"""

import unittest
from pathlib import Path
from agent_core.eval.cso_scanner import CsoScanner

class TestCsoScanner(unittest.TestCase):
    def setUp(self):
        self.scanner = CsoScanner()

    def test_detect_hardcoded_api_key(self):
        code = "API_KEY = 'sk-proj-1234567890abcdef1234567890'"
        findings = self.scanner.scan_file_content(code, "test_file.py")
        self.assertTrue(any(f.rule_id == "SECRET-01" for f in findings))
        self.assertEqual(findings[0].severity, "CRITICAL")

        # JSON / YAML format
        json_code = '{"api_key": "sk-proj-1234567890abcdef1234567890", "password": "supersecretpassword"}'
        findings_json = self.scanner.scan_file_content(json_code, "config.json")
        self.assertTrue(any(f.rule_id == "SECRET-01" for f in findings_json))
        self.assertTrue(any(f.rule_id == "SECRET-03" for f in findings_json))

    def test_detect_command_injection(self):
        code = "os.system(f'rm -rf {user_input}')"
        findings = self.scanner.scan_file_content(code, "test_file.py")
        self.assertTrue(any(f.rule_id == "INJ-01" for f in findings))
        self.assertEqual(findings[0].severity, "CRITICAL")

    def test_detect_sqli(self):
        code = "cursor.execute(f'SELECT * FROM users WHERE id = {user_id}')"
        findings = self.scanner.scan_file_content(code, "test_file.py")
        self.assertTrue(any(f.rule_id == "SQLI-01" for f in findings))
        self.assertEqual(findings[0].severity, "CRITICAL")

    def test_detect_path_traversal(self):
        code = "with open(f'/tmp/{user_filename}', 'r') as f:"
        findings = self.scanner.scan_file_content(code, "test_file.py")
        self.assertTrue(any(f.rule_id == "TRAVERSAL-01" for f in findings))
        self.assertEqual(findings[0].severity, "HIGH")

    def test_clean_code_passes_gate(self):
        clean_code = """
import os
import subprocess

def run_task(file_path):
    safe_env = os.environ.get('API_KEY')
    result = subprocess.run(['python', '--version'], capture_output=True, check=True)
    return result.returncode
"""
        findings = self.scanner.scan_file_content(clean_code, "clean.py")
        gate = self.scanner.evaluate_gate(findings)
        self.assertTrue(gate["passed"])
        self.assertEqual(gate["verdict"], "PASSED")
        self.assertEqual(len(findings), 0)

    def test_detect_multiline_shell_true(self):
        code = """
import subprocess
def run_cmd(user_arg):
    subprocess.run(
        ["echo", user_arg],
        capture_output=True,
        shell=True
    )
"""
        findings = self.scanner.scan_file_content(code, "test_proc.py")
        self.assertTrue(any(f.rule_id == "INJ-02" for f in findings))
        inj = next(f for f in findings if f.rule_id == "INJ-02")
        self.assertEqual(inj.severity, "CRITICAL")

    def test_detect_eval_and_popen(self):
        code = """
import os
val = eval("1 + 2")
pipe = os.popen("ls -la")
"""
        findings = self.scanner.scan_file_content(code, "danger.py")
        rules = {f.rule_id for f in findings}
        self.assertIn("INJ-03", rules)
        self.assertIn("INJ-05", rules)

    def test_detect_verify_false_and_md5(self):
        code = """
import requests
import hashlib
res = requests.get('https://example.com', verify=False)
h = hashlib.md5(b'test').hexdigest()
"""
        findings = self.scanner.scan_file_content(code, "net_crypto.py")
        rules = {f.rule_id for f in findings}
        self.assertIn("INSEC-01", rules)
        self.assertIn("CRYPTO-01", rules)

    def test_md5_usedforsecurity_false_not_flagged(self):
        code = """
import hashlib
h = hashlib.md5(b'test_data', usedforsecurity=False).hexdigest()
"""
        findings = self.scanner.scan_file_content(code, "safe_crypto.py")
        rules = {f.rule_id for f in findings}
        self.assertNotIn("CRYPTO-01", rules)

    def test_github_and_githooks_not_skipped(self):
        gh_workflow = Path("/repo/.github/workflows/check.yml")
        githook = Path("/repo/.githooks/pre-commit")
        git_internal = Path("/repo/.git/config")

        self.assertFalse(self.scanner.should_skip(gh_workflow))
        self.assertFalse(self.scanner.should_skip(githook))
        self.assertTrue(self.scanner.should_skip(git_internal))

    def test_allow_directive_suppresses_same_line(self):
        code = "subprocess.run(cmd, shell=True)  # cso: allow INJ-02 lệnh literal cố định"
        scanner = CsoScanner()
        findings = scanner.scan_file_content(code, "allowed.py")
        self.assertFalse(any(f.rule_id == "INJ-02" for f in findings))
        self.assertEqual(scanner.suppressed_count, 1)

    def test_allow_directive_on_previous_line(self):
        code = "# cso: allow INJ-02 lệnh literal cố định\nsubprocess.run(cmd, shell=True)"
        scanner = CsoScanner()
        findings = scanner.scan_file_content(code, "allowed.py")
        self.assertFalse(any(f.rule_id == "INJ-02" for f in findings))
        self.assertEqual(scanner.suppressed_count, 1)

    def test_allow_directive_wrong_rule_does_not_suppress(self):
        code = "subprocess.run(cmd, shell=True)  # cso: allow SQLI-01 lý do khác"
        scanner = CsoScanner()
        findings = scanner.scan_file_content(code, "allowed.py")
        self.assertTrue(any(f.rule_id == "INJ-02" for f in findings))
        self.assertEqual(scanner.suppressed_count, 0)

    def test_allow_directive_without_reason_does_not_suppress(self):
        code = "subprocess.run(cmd, shell=True)  # cso: allow INJ-02"
        scanner = CsoScanner()
        findings = scanner.scan_file_content(code, "allowed.py")
        self.assertTrue(any(f.rule_id == "INJ-02" for f in findings))
        self.assertEqual(scanner.suppressed_count, 0)

    def test_allow_directive_inside_string_does_not_suppress(self):
        code = 'subprocess.run(cmd, shell=True); note = "# cso: allow INJ-02 lý do"\n'
        scanner = CsoScanner()
        findings = scanner.scan_file_content(code, "allowed.py")
        self.assertTrue(any(f.rule_id == "INJ-02" for f in findings))
        self.assertEqual(scanner.suppressed_count, 0)

    def test_allow_directive_outside_python_is_not_honored(self):
        code = "subprocess.run(cmd, shell=True)  # cso: allow INJ-02 lý do\n"
        scanner = CsoScanner()
        findings = scanner.scan_file_content(code, "allowed.sh")
        self.assertTrue(any(f.rule_id == "INJ-02" for f in findings))
        self.assertEqual(scanner.suppressed_count, 0)

    def test_suppression_records_file_line_rule_and_reason(self):
        code = "subprocess.run(cmd, shell=True)  # cso: allow INJ-02 lệnh literal cố định"
        scanner = CsoScanner()
        scanner.scan_file_content(code, "scripts/demo.py")
        self.assertEqual(len(scanner.suppressed), 1)
        finding, reason = scanner.suppressed[0]
        self.assertEqual(finding.file_path, "scripts/demo.py")
        self.assertEqual(finding.line_number, 1)
        self.assertEqual(finding.rule_id, "INJ-02")
        self.assertEqual(reason, "lệnh literal cố định")

    def test_js_regexp_literal_exec_not_flagged(self):
        code = "const m = /<svg[^>]*>/i.exec(html);\n"
        findings = self.scanner.scan_file_content(code, "scripts/lib.mjs")
        self.assertFalse(any(f.rule_id == "INJ-04" for f in findings))

    def test_js_regexp_variable_exec_not_flagged(self):
        code = (
            "const tags = /<\\/?svg>/gi;\n"
            "const hit = tags.exec(html);\n"
            'const rx = new RegExp("a");\n'
            "const found = rx.exec(s);\n"
        )
        findings = self.scanner.scan_file_content(code, "scripts/parser.js")
        self.assertFalse(any(f.rule_id == "INJ-04" for f in findings))

    def test_js_child_process_exec_still_flagged(self):
        code = "child_process.exec(userCmd);\ncp.exec(userCmd);\n"
        findings = self.scanner.scan_file_content(code, "scripts/run.js")
        inj04 = [f for f in findings if f.rule_id == "INJ-04"]
        self.assertEqual(len(inj04), 2)
        self.assertTrue(all(f.severity == "CRITICAL" for f in inj04))

    def test_bare_js_and_python_exec_still_flagged(self):
        js_findings = self.scanner.scan_file_content("exec(userCmd);\n", "scripts/unsafe.ts")
        py_findings = self.scanner.scan_file_content("exec(user_code)\n", "scripts/unsafe.py")
        self.assertTrue(any(f.rule_id == "INJ-04" and f.severity == "CRITICAL" for f in js_findings))
        self.assertTrue(any(f.rule_id == "INJ-04" and f.severity == "CRITICAL" for f in py_findings))

if __name__ == "__main__":
    unittest.main()
