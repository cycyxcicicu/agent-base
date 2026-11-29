#!/usr/bin/env python3
"""Tải một trang web công khai về dạng văn bản thuần để đọc và dẫn nguồn.

Chỉ dùng cho trang công khai, không cần đăng nhập. Mặc định bỏ script, style,
thanh điều hướng, chân trang; dùng --giu-menu để giữ lại phần điều hướng.

Cách dùng:
  python3 scripts/fetch-web-text.py <url> <file-dich.txt> [--giu-menu]
"""

import argparse
import re
import subprocess
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

BASE_SKIP_TAGS = {"script", "style", "noscript", "footer", "svg", "form", "iframe"}
MENU_TAGS = {"nav", "header"}
BLOCK_TAGS = {
    "p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6",
    "tr", "pre", "section", "article", "table", "blockquote",
}
BLOCK_MARKERS = (
    "Attention Required",
    "Cloudflare",
    "Sorry, you have been blocked",
)
MIN_CONTENT_LENGTH = 200
MAX_NETWORK_RETRIES = 2


class TextExtractor(HTMLParser):
    """Trích xuất văn bản thuần từ HTML, bỏ qua các thẻ nhiễu."""

    def __init__(self, keep_menu=False):
        super().__init__()
        self.parts = []
        self.skip_depth = 0
        self.skip_tags = BASE_SKIP_TAGS if keep_menu else (BASE_SKIP_TAGS | MENU_TAGS)

    def handle_starttag(self, tag, attrs):
        if tag in self.skip_tags:
            self.skip_depth += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")
            if tag in {"h1", "h2", "h3", "h4"}:
                self.parts.append("#" * int(tag[1]) + " ")
            if tag == "li":
                self.parts.append("- ")

    def handle_endtag(self, tag):
        if tag in self.skip_tags and self.skip_depth:
            self.skip_depth -= 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)


def extract_text(html, keep_menu=False):
    """Chuyển chuỗi HTML thành văn bản thuần đã chuẩn hóa khoảng trắng."""
    parser = TextExtractor(keep_menu=keep_menu)
    parser.feed(html)
    parser.close()
    text = re.sub(r"[ \t]+", " ", "".join(parser.parts))
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def detect_block_reason(text):
    """Kiểm tra dấu hiệu trang báo chặn; trả về thông báo lỗi hoặc None."""
    lowered = text.lower()
    matched = [m for m in BLOCK_MARKERS if m.lower() in lowered]
    if matched:
        return f"Trang web báo chặn truy cập (phát hiện: {', '.join(matched)})"
    if len(text) < MIN_CONTENT_LENGTH:
        return (
            f"Nội dung trích xuất quá ngắn ({len(text)} ký tự, "
            f"yêu cầu tối thiểu {MIN_CONTENT_LENGTH} ký tự)"
        )
    return None


def fetch_html(url, runner=subprocess.run, retries=MAX_NETWORK_RETRIES):
    """Tải HTML bằng curl, tự thử lại tối đa `retries` lần khi lỗi mạng.

    Dùng curl vì Python cài từ python.org trên macOS thường thiếu kho chứng chỉ SSL.
    """
    cmd = ["curl", "-sL", "-m", "30", "-A", "Mozilla/5.0", url]
    last_code = 0
    for attempt in range(retries + 1):
        result = runner(cmd, capture_output=True)
        last_code = result.returncode
        if last_code == 0 and result.stdout:
            return result.stdout.decode("utf-8", errors="replace")
    raise RuntimeError(
        f"LỖI tải {url} sau {retries + 1} lần thử: curl thoát {last_code}"
    )


def parse_args(argv=None):
    """Phân tích tham số dòng lệnh."""
    parser = argparse.ArgumentParser(
        description="Tải trang web công khai về văn bản thuần."
    )
    parser.add_argument("url", help="URL trang web công khai")
    parser.add_argument("dest", help="Đường dẫn file văn bản đích")
    parser.add_argument(
        "--giu-menu",
        action="store_true",
        help="Giữ lại nội dung trong thẻ nav và header",
    )
    return parser.parse_args(argv)


def main(argv=None, runner=subprocess.run):
    """Điểm vào CLI."""
    args = parse_args(argv)
    try:
        html = fetch_html(args.url, runner=runner)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    text = extract_text(html, keep_menu=args.giu_menu)
    reason = detect_block_reason(text)
    if reason:
        print(f"LỖI không lưu {args.url}: {reason}", file=sys.stderr)
        return 1

    dest = Path(args.dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(
        f"Nguồn: {args.url}\nNgày tải: {date.today().isoformat()}\n\n{text}\n",
        encoding="utf-8",
    )
    print(f"đã ghi {dest} ({len(text)} ký tự)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
