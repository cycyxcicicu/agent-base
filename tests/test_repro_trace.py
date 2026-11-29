#!/usr/bin/env python3
"""tests/test_repro_trace.py

Kiểm thử đơn vị cho scripts/repro-trace.py:
- Tự động phát hiện runtime (fallback / Node Playwright / Python Playwright).
- Phân tích sự kiện CDP & Playwright trace.zip (console_errors, page_errors, failed_requests, failing_step).
- Tái hiện lỗi thật qua local HTTP server 500 -> xuất build/repro/<bug-id>/summary.json và khối Markdown.
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parent.parent
REPRO_SCRIPT = ROOT / "scripts" / "repro-trace.py"


def _load_repro_module():
    spec = importlib.util.spec_from_file_location("repro_trace_mod", REPRO_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


repro_mod = _load_repro_module()


class _Status500Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        code = 500 if self.path.startswith("/fail") else 200
        body = b'{"error":"internal error"}' if code == 500 else b"<html><body>OK</body></html>"
        self.send_response(code)
        self.send_header("Content-Type", "application/json" if code == 500 else "text/html")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


class TestReproTrace(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_detect_runtime_fallback_and_node_and_python(self) -> None:
        with mock.patch("importlib.util.find_spec", return_value=None):
            fallback = repro_mod.detect_playwright_runtime(self.tmp_dir)
            self.assertEqual(fallback["runtime"], "cdp-fallback")
            self.assertFalse(fallback["python_playwright"])
            self.assertFalse(fallback["node_playwright"])

            node_dir = self.tmp_dir / "node_modules" / "@playwright" / "test"
            node_dir.mkdir(parents=True)
            node_det = repro_mod.detect_playwright_runtime(self.tmp_dir)
            self.assertEqual(node_det["runtime"], "node-playwright")
            self.assertTrue(node_det["node_playwright"])

            py_bin = self.tmp_dir / ".venv" / "bin" / "python"
            py_bin.parent.mkdir(parents=True)
            py_bin.write_text("#!/bin/sh\n", encoding="utf-8")
            pw_pkg = self.tmp_dir / ".venv" / "lib" / "python3.11" / "site-packages" / "playwright"
            pw_pkg.mkdir(parents=True)
            py_det = repro_mod.detect_playwright_runtime(self.tmp_dir)
            self.assertEqual(py_det["runtime"], "python-playwright")
            self.assertTrue(py_det["python_playwright"])

    def test_parse_cdp_events_filters_and_extracts_errors(self) -> None:
        events = [
            {"method": "Runtime.consoleAPICalled", "params": {"type": "log", "args": [{"value": "hello"}]}},
            {
                "method": "Runtime.consoleAPICalled",
                "params": {"type": "error", "args": [{"value": "Uncaught TypeError: x is null"}], "url": "http://localhost/app.js"},
            },
            {
                "method": "Runtime.exceptionThrown",
                "params": {"exceptionDetails": {"text": "ReferenceError: foo is not defined", "url": "http://localhost/main.js"}},
            },
            {"method": "Network.responseReceived", "params": {"response": {"url": "http://localhost/ok", "status": 200}}},
            {
                "method": "Network.responseReceived",
                "params": {"response": {"url": "http://localhost/api/orders", "status": 502, "statusText": "Bad Gateway"}},
            },
            {"type": "step", "action": "click", "selector": "#submit-btn", "error": {"message": "Timeout 5000ms exceeded"}},
        ]
        parsed = repro_mod.parse_cdp_events(events)
        self.assertEqual(len(parsed["console_errors"]), 1)
        self.assertIn("TypeError", parsed["console_errors"][0]["message"])
        self.assertEqual(len(parsed["page_errors"]), 1)
        self.assertIn("ReferenceError", parsed["page_errors"][0]["message"])
        self.assertEqual(len(parsed["failed_requests"]), 1)
        self.assertEqual(parsed["failed_requests"][0]["status"], 502)
        self.assertEqual(parsed["failing_step"]["action"], "click")
        self.assertEqual(parsed["failing_step"]["selector"], "#submit-btn")

    def test_parse_playwright_trace_zip(self) -> None:
        trace_zip = self.tmp_dir / "trace.zip"
        trace_lines = [
            json.dumps({"type": "console", "messageType": "error", "text": "Console boom"}),
            json.dumps({"type": "error", "message": "Page boom"}),
            json.dumps({"type": "before", "apiName": "locator.click", "selector": "button.save", "error": "Element detached"}),
        ]
        net_lines = [
            json.dumps({"type": "resource-snapshot", "snapshot": {"request": {"method": "POST", "url": "/api/save"}, "response": {"status": 500}}}),
        ]
        with zipfile.ZipFile(trace_zip, "w") as zf:
            zf.writestr("trace.trace", "\n".join(trace_lines))
            zf.writestr("0.network", "\n".join(net_lines))

        parsed = repro_mod.parse_playwright_trace_zip(trace_zip)
        self.assertEqual(parsed["console_errors"][0]["message"], "Console boom")
        self.assertEqual(parsed["page_errors"][0]["message"], "Page boom")
        self.assertEqual(parsed["failed_requests"][0]["status"], 500)
        self.assertEqual(parsed["failed_requests"][0]["method"], "POST")
        self.assertEqual(parsed["failing_step"]["action"], "locator.click")

    def test_cli_http_500_probe_generates_summary_and_markdown(self) -> None:
        server = HTTPServer(("127.0.0.1", 0), _Status500Handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPRO_SCRIPT),
                    "--bug-id",
                    "BUG-500",
                    "--root",
                    str(self.tmp_dir),
                    "--url",
                    f"http://127.0.0.1:{port}/fail",
                    "--runtime",
                    "fallback",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            summary_path = self.tmp_dir / "build" / "repro" / "BUG-500" / "summary.json"
            self.assertTrue(summary_path.is_file())
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["bug_id"], "BUG-500")
            self.assertEqual(summary["runtime"], "cdp-fallback")
            self.assertEqual(summary["status"], "reproduced")
            self.assertEqual(summary["failed_requests"][0]["status"], 500)
            self.assertIn("TÁI HIỆN ĐƯỢC", proc.stdout)
            self.assertIn("BUG-500", proc.stdout)
        finally:
            server.shutdown()
            server.server_close()

    def test_cli_events_and_artifacts_paths_in_summary(self) -> None:
        out_dir = self.tmp_dir / "build" / "repro" / "BUG-77"
        out_dir.mkdir(parents=True)
        (out_dir / "screenshot.png").write_bytes(b"PNG")
        (out_dir / "video.webm").write_bytes(b"WEBM")
        (out_dir / "trace.zip").write_bytes(b"ZIP")
        events_file = self.tmp_dir / "cdp.json"
        events_file.write_text(
            json.dumps([
                {"type": "console", "level": "error", "text": "Fatal console error"},
                {"type": "requestfailed", "url": "http://localhost/api", "errorText": "net::ERR_FAILED"},
            ]),
            encoding="utf-8",
        )
        proc = subprocess.run(
            [
                sys.executable,
                str(REPRO_SCRIPT),
                "--bug-id",
                "BUG-77",
                "--root",
                str(self.tmp_dir),
                "--events",
                str(events_file),
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        summary = json.loads(proc.stdout)
        self.assertEqual(summary["status"], "reproduced")
        self.assertEqual(summary["screenshot_path"], "build/repro/BUG-77/screenshot.png")
        self.assertEqual(summary["video_path"], "build/repro/BUG-77/video.webm")
        self.assertEqual(summary["trace_path"], "build/repro/BUG-77/trace.zip")
        self.assertEqual(len(summary["console_errors"]), 1)
        self.assertEqual(len(summary["failed_requests"]), 1)


class TestToolificationAnalyzer(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp())
        spec = importlib.util.spec_from_file_location(
            "harness_reflect_toolify_mod",
            ROOT / "scripts" / "harness-reflect.py",
        )
        self.harness_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.harness_mod)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_detect_toolification_from_role_violations_jsonl(self) -> None:
        vfile = self.tmp_dir / "role-violations.jsonl"
        entries = [
            {"vai": "dev", "cong_cu": "Read", "muc_tieu": "agents/knowledge/srs/uc01.md", "ly_do": "Ngoài vùng"},
            {"role": "dev", "tool": "Read", "target": "agents/knowledge/srs/uc02.md", "reason": "Out of zone"},
            {"role": "qa", "tool": "Bash", "target": "mvn test -Dtest=OrderTest", "reason": "Blocked"},
            {"role": "qa", "tool": "Bash", "target": "mvn test -Dtest=UserTest", "reason": "Blocked"},
            {"role": "ba", "tool": "Edit", "target": "src/main/App.java", "reason": "Single occurrence"},
        ]
        vfile.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")

        candidates = self.harness_mod.detect_toolification_candidates(
            violations_path=vfile,
            inbox_dir=self.tmp_dir / "empty_inbox",
            min_occurrences=2,
        )
        self.assertEqual(len(candidates), 2)
        patterns = {c["pattern"]: c for c in candidates}
        self.assertIn("dev:Read -> agents/knowledge/srs/*", patterns)
        self.assertEqual(patterns["dev:Read -> agents/knowledge/srs/*"]["suggested_tool"], "scripts/hoi-vai.py")
        self.assertIn("qa:Bash -> mvn test", patterns)
        self.assertTrue(patterns["qa:Bash -> mvn test"]["suggested_tool"].startswith("scripts/"))

    def test_detect_toolification_from_inbox_notes(self) -> None:
        inbox = self.tmp_dir / "inbox"
        inbox.mkdir()
        (inbox / "T-01-dev.md").write_text(
            "# Handoff\n- Task: T-01 | Agent: dev | Ngày: 2026-11-29\n## Bẫy\n- Chạy tay lệnh đồng bộ schema liquibase trước khi test\n",
            encoding="utf-8",
        )
        (inbox / "T-02-qa.md").write_text(
            "# Handoff\n- Task: T-02 | Agent: qa | Ngày: 2026-11-29\n## Bài học\n- Phải chạy tay lệnh đồng bộ schema liquibase trước khi test\n",
            encoding="utf-8",
        )
        (inbox / "T-03-ba.md").write_text(
            "# Handoff\n- Task: T-03 | Agent: ba | Ngày: 2026-11-29\n## Lưu ý\n- Kiểm tra glossary thuật ngữ thanh toán\n",
            encoding="utf-8",
        )

        candidates = self.harness_mod.detect_toolification_candidates(
            violations_path=self.tmp_dir / "missing.jsonl",
            inbox_dir=inbox,
            min_occurrences=2,
        )
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]["source"], "inbox-notes")
        self.assertEqual(candidates[0]["count"], 2)
        self.assertEqual(candidates[0]["roles"], ["dev", "qa"])
        self.assertIn("scripts/", candidates[0]["suggested_tool"])

    def test_cli_harness_reflect_toolify_flag(self) -> None:
        vfile = self.tmp_dir / "role-violations.jsonl"
        vfile.write_text(
            "\n".join([
                json.dumps({"role": "lead", "tool": "Edit", "target": "src/a.py"}),
                json.dumps({"role": "lead", "tool": "Edit", "target": "src/b.py"}),
            ]) + "\n",
            encoding="utf-8",
        )
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "harness-reflect.py"),
                "--toolify",
                "--violations-log",
                str(vfile),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("TOOLIFICATION ANALYZER", proc.stdout)
        self.assertIn("scripts/", proc.stdout)


if __name__ == "__main__":
    unittest.main()
