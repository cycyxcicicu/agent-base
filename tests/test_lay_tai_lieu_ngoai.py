#!/usr/bin/env python3
"""Kiểm thử đơn vị (unittest) cho fetch-web-text, save-drive-result và youtube-transcript."""

import base64
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace


def load_module(filename, module_name):
    """Nạp module Python từ file có dấu gạch ngang cùng thư mục."""
    path = Path(__file__).resolve().parent.parent / "tools" / "media" / filename
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fetch_web = load_module("fetch-web-text.py", "fetch_web_text")
save_drive = load_module("save-drive-result.py", "save_drive_result")
yt_transcript = load_module("youtube-transcript.py", "youtube_transcript")


class TestFetchWebText(unittest.TestCase):
    """Kiểm thử fetch-web-text.py không cần mạng."""

    SAMPLE_HTML = (
        "<html><head><title>Tài liệu mẫu</title><style>body{}</style></head>"
        "<body>"
        "<nav><ul><li>Trang chủ</li><li>Giới thiệu</li></ul></nav>"
        "<header><div>Thanh đầu trang</div></header>"
        "<main><h1>Tiêu đề chính</h1>"
        "<p>" + ("Đây là nội dung tài liệu kỹ thuật rất chi tiết. " * 6) + "</p>"
        "</main>"
        "<footer>Bản quyền</footer>"
        "<script>console.log('ignore')</script>"
        "</body></html>"
    )

    def test_extract_strips_menu_by_default(self):
        text = fetch_web.extract_text(self.SAMPLE_HTML, keep_menu=False)
        self.assertIn("# Tiêu đề chính", text)
        self.assertIn("Đây là nội dung tài liệu", text)
        self.assertNotIn("Trang chủ", text)
        self.assertNotIn("Thanh đầu trang", text)
        self.assertNotIn("Bản quyền", text)
        self.assertNotIn("console.log", text)

    def test_extract_keeps_menu_with_flag(self):
        text = fetch_web.extract_text(self.SAMPLE_HTML, keep_menu=True)
        self.assertIn("Trang chủ", text)
        self.assertIn("Thanh đầu trang", text)
        self.assertNotIn("Bản quyền", text)
        self.assertNotIn("console.log", text)

    def test_main_writes_file_on_valid_html(self):
        def fake_runner(cmd, capture_output=True):
            return SimpleNamespace(
                returncode=0, stdout=self.SAMPLE_HTML.encode("utf-8"), stderr=b""
            )

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "out.txt"
            out = io.StringIO()
            with redirect_stdout(out):
                code = fetch_web.main(
                    ["https://example.com/doc", str(dest)], runner=fake_runner
                )
            self.assertEqual(code, 0)
            written = dest.read_text(encoding="utf-8")
            self.assertIn("Nguồn: https://example.com/doc", written)
            self.assertIn("Tiêu đề chính", written)

    def test_main_rejects_short_content(self):
        short_html = "<html><body><p>Ngắn quá</p></body></html>"

        def fake_runner(cmd, capture_output=True):
            return SimpleNamespace(
                returncode=0, stdout=short_html.encode("utf-8"), stderr=b""
            )

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "short.txt"
            err = io.StringIO()
            with redirect_stderr(err):
                code = fetch_web.main(
                    ["https://example.com/short", str(dest)], runner=fake_runner
                )
            self.assertNotEqual(code, 0)
            self.assertFalse(dest.exists())
            self.assertIn("quá ngắn", err.getvalue())

    def test_main_rejects_cloudflare_block(self):
        for marker in (
            "Attention Required! | Cloudflare",
            "Cloudflare Ray ID: 12345",
            "Sorry, you have been blocked",
        ):
            blocked_html = (
                f"<html><title>{marker}</title><body>"
                + ("Chi tiết lỗi truy cập trang web. " * 10)
                + "</body></html>"
            )

            def fake_runner(cmd, capture_output=True, payload=blocked_html):
                return SimpleNamespace(
                    returncode=0, stdout=payload.encode("utf-8"), stderr=b""
                )

            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "blocked.txt"
                err = io.StringIO()
                with redirect_stderr(err):
                    code = fetch_web.main(
                        ["https://example.com/blocked", str(dest)], runner=fake_runner
                    )
                self.assertNotEqual(code, 0)
                self.assertFalse(dest.exists())
                self.assertIn("báo chặn", err.getvalue())

    def test_main_retries_twice_on_network_error(self):
        calls = []

        def flaky_runner(cmd, capture_output=True):
            calls.append(cmd)
            if len(calls) < 3:
                return SimpleNamespace(returncode=28, stdout=b"", stderr=b"timeout")
            return SimpleNamespace(
                returncode=0, stdout=self.SAMPLE_HTML.encode("utf-8"), stderr=b""
            )

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "retry.txt"
            code = fetch_web.main(
                ["https://example.com/retry", str(dest)], runner=flaky_runner
            )
            self.assertEqual(code, 0)
            self.assertEqual(len(calls), 3)
            self.assertTrue(dest.exists())

    def test_main_fails_after_two_retries(self):
        calls = []

        def failing_runner(cmd, capture_output=True):
            calls.append(cmd)
            return SimpleNamespace(returncode=7, stdout=b"", stderr=b"connect error")

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "fail.txt"
            err = io.StringIO()
            with redirect_stderr(err):
                code = fetch_web.main(
                    ["https://example.com/fail", str(dest)], runner=failing_runner
                )
            self.assertNotEqual(code, 0)
            self.assertEqual(len(calls), 3)
            self.assertIn("3 lần thử", err.getvalue())


class TestSaveDriveResult(unittest.TestCase):
    """Kiểm thử save-drive-result.py với JSON mẫu."""

    def test_doc_mode_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "doc.json"
            dest = Path(tmp) / "out.md"
            src.write_text(
                json.dumps(
                    {
                        "title": "Đặc tả API",
                        "viewUrl": "https://drive.google.com/file/d/abc/view",
                        "fileContent": "Nội dung tài liệu dòng 1.\nDòng 2.",
                    }
                ),
                encoding="utf-8",
            )
            code = save_drive.main(["doc", str(src), str(dest)])
            self.assertEqual(code, 0)
            content = dest.read_text(encoding="utf-8")
            self.assertIn("# Đặc tả API", content)
            self.assertIn("> Nguồn: https://drive.google.com/file/d/abc/view", content)
            self.assertIn("Nội dung tài liệu dòng 1.", content)

    def test_tai_mode_valid_base64(self):
        raw_bytes = b"PK\x03\x04fake-xlsx-binary-content"
        encoded = base64.b64encode(raw_bytes).decode("ascii")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "tai.json"
            dest = Path(tmp) / "file.xlsx"
            src.write_text(
                json.dumps({"mimeType": "application/xlsx", "data": encoded}),
                encoding="utf-8",
            )
            code = save_drive.main(["tai", str(src), str(dest)])
            self.assertEqual(code, 0)
            self.assertEqual(dest.read_bytes(), raw_bytes)

    def test_invalid_json_returns_nonzero(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "bad.json"
            dest = Path(tmp) / "out.md"
            src.write_text("{not valid json", encoding="utf-8")
            err = io.StringIO()
            with redirect_stderr(err):
                code = save_drive.main(["doc", str(src), str(dest)])
            self.assertNotEqual(code, 0)
            self.assertIn("không phải JSON hợp lệ", err.getvalue())

    def test_doc_mode_missing_file_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "missing_field.json"
            dest = Path(tmp) / "out.md"
            src.write_text(json.dumps({"title": "Thiếu nội dung"}), encoding="utf-8")
            err = io.StringIO()
            with redirect_stderr(err):
                code = save_drive.main(["doc", str(src), str(dest)])
            self.assertNotEqual(code, 0)
            self.assertIn("fileContent", err.getvalue())

    def test_tai_mode_invalid_base64(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "bad_b64.json"
            dest = Path(tmp) / "out.bin"
            src.write_text(
                json.dumps({"content": "not!valid@base64#payload"}), encoding="utf-8"
            )
            err = io.StringIO()
            with redirect_stderr(err):
                code = save_drive.main(["tai", str(src), str(dest)])
            self.assertNotEqual(code, 0)
            self.assertIn("base64 không hợp lệ", err.getvalue())


class TestYouTubeTranscript(unittest.TestCase):
    """Kiểm thử youtube-transcript.py không cần trình duyệt."""

    def test_clean_segment_line_examples(self):
        self.assertEqual(
            yt_transcript.clean_segment_line("0:04 4 giây Em xin phép"),
            "[0:04] Em xin phép",
        )
        self.assertEqual(
            yt_transcript.clean_segment_line(
                "1:17:59 1 tiếng, 17 phút, 59 giây không cả nhà"
            ),
            "[1:17:59] không cả nhà",
        )
        self.assertEqual(
            yt_transcript.clean_segment_line("12:05\n12 phút, 5 giây\nNội dung  dài"),
            "[12:05] Nội dung dài",
        )
        self.assertEqual(
            yt_transcript.clean_segment_line("0:30 Không có nhãn thời lượng"),
            "[0:30] Không có nhãn thời lượng",
        )

    def test_snippet_output_contains_expected_selectors(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = yt_transcript.main(["snippet"])
        self.assertEqual(code, 0)
        js = out.getvalue()
        self.assertIn("#description-inline-expander #expand", js)
        self.assertIn("ytd-video-description-transcript-section-renderer", js)
        self.assertIn("transcript-segment-view-model", js)
        self.assertIn("textarea", js)
        self.assertIn("select()", js)

    def test_luu_rejects_empty_or_short_clipboard(self):
        for payload in ("", "   \n  ", "[0:01] Quá ngắn"):
            def fake_runner(cmd, capture_output=True, text=payload):
                return SimpleNamespace(
                    returncode=0, stdout=text.encode("utf-8"), stderr=b""
                )

            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp) / "yt.md"
                err = io.StringIO()
                with redirect_stderr(err):
                    code = yt_transcript.main(
                        ["luu", str(dest), "--link", "https://youtu.be/abc"],
                        runner=fake_runner,
                        platform="darwin",
                    )
                self.assertNotEqual(code, 0)
                self.assertFalse(dest.exists())
                self.assertIn("quá ngắn hoặc rỗng", err.getvalue())

    def test_luu_writes_valid_transcript_with_header(self):
        long_text = "\n".join(
            f"[0:{i:02d}] Đây là câu phụ đề số {i} trong buổi trao đổi kỹ thuật."
            for i in range(15)
        )
        self.assertGreaterEqual(len(long_text), 500)

        def fake_runner(cmd, capture_output=True):
            return SimpleNamespace(
                returncode=0, stdout=long_text.encode("utf-8"), stderr=b""
            )

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "transcript.md"
            code = yt_transcript.main(
                [
                    "luu",
                    str(dest),
                    "--link",
                    "https://www.youtube.com/watch?v=xyz",
                    "--tieu-de",
                    "Họp rà soát hệ thống",
                ],
                runner=fake_runner,
                platform="darwin",
            )
            self.assertEqual(code, 0)
            written = dest.read_text(encoding="utf-8")
            self.assertIn("# Họp rà soát hệ thống", written)
            self.assertIn("https://www.youtube.com/watch?v=xyz", written)
            self.assertIn("phụ đề tự động, có thể sai chính tả", written)
            self.assertIn("[0:00] Đây là câu phụ đề số 0", written)


if __name__ == "__main__":
    unittest.main()
