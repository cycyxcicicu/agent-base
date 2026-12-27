#!/usr/bin/env python3
"""Hỗ trợ lấy phụ đề YouTube qua trình duyệt đã đăng nhập (dùng bộ nhớ tạm làm cầu nối).

Dùng khi video ở chế độ riêng tư/không công khai (NotebookLM, Gemini web không đọc được
và API timedtext trả thân rỗng vì cần PO token).

Cách dùng:
  python3 scripts/youtube-transcript.py snippet
  python3 scripts/youtube-transcript.py luu <duong-dan-dich.md> [--link URL] [--tieu-de TIEU_DE]
"""

import argparse
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

MIN_TRANSCRIPT_LENGTH = 500

TIMESTAMP_RE = re.compile(r"^(\d{1,2}:\d{2}(?::\d{2})?)\s+(.*)$")
SPOKEN_DURATION_RE = re.compile(
    r"^(?:\d+\s*(?:tiếng|giờ|phút|giây)(?:\s*,\s*|\s+))+"
)

# Có `await` đứng đầu: công cụ chạy JavaScript của trình duyệt (REPL) chỉ trả kết quả khi biểu thức cuối được await;
# nếu không, nó trả `{}` dù đoạn mã vẫn chạy (đã gặp 29/11/2026).
JS_SNIPPET = r"""await (async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const cleanLine = (raw) => {
    const norm = (raw || "").replace(/\s+/g, " ").trim();
    const m = norm.match(/^(\d{1,2}:\d{2}(?::\d{2})?)\s+(.*)$/);
    if (!m) return norm;
    const body = m[2]
      .replace(/^(?:\d+\s*(?:tiếng|giờ|phút|giây)(?:\s*,\s*|\s+))+/, "")
      .trim();
    return `[${m[1]}] ${body}`;
  };

  if (!document.querySelector("transcript-segment-view-model")) {
    const expandBtn = document.querySelector("#description-inline-expander #expand");
    if (expandBtn) {
      expandBtn.click();
      await sleep(400);
    }
    const transcriptBtn = document.querySelector(
      "ytd-video-description-transcript-section-renderer button"
    );
    if (transcriptBtn) {
      transcriptBtn.click();
    }
    for (let i = 0; i < 25; i++) {
      if (document.querySelector("transcript-segment-view-model")) break;
      await sleep(200);
    }
  }

  const segments = Array.from(
    document.querySelectorAll("transcript-segment-view-model")
  );
  if (!segments.length) {
    return {
      error:
        "Không tìm thấy đoạn phụ đề (transcript-segment-view-model). Video có thể không có phụ đề hoặc chưa mở được khung Bản chép lời.",
    };
  }

  const lines = segments
    .map((el) => cleanLine(el.innerText || el.textContent || ""))
    .filter(Boolean);
  const text = lines.join("\n");

  let ta = document.getElementById("__yt_transcript_copy__");
  if (!ta) {
    ta = document.createElement("textarea");
    ta.id = "__yt_transcript_copy__";
    ta.style.cssText =
      "position:fixed;top:8px;left:8px;width:300px;height:120px;z-index:999999;";
    document.body.appendChild(ta);
  }
  ta.value = text;
  ta.focus();
  ta.select();

  const h1 = document.querySelector("h1.ytd-watch-metadata yt-formatted-string");
  const title = (
    (h1 && h1.textContent) ||
    document.title.replace(/\s*-\s*YouTube$/, "")
  ).trim();

  return {
    soDoan: lines.length,
    soKyTu: text.length,
    tieuDe: title,
  };
})()"""


def clean_segment_line(raw):
    """Làm sạch một đoạn phụ đề YouTube dạng '0:04 4 giây Nội dung' -> '[0:04] Nội dung'."""
    norm = re.sub(r"\s+", " ", raw or "").strip()
    if not norm:
        return ""
    match = TIMESTAMP_RE.match(norm)
    if not match:
        return norm
    ts, rest = match.group(1), match.group(2)
    body = SPOKEN_DURATION_RE.sub("", rest).strip()
    return f"[{ts}] {body}" if body else f"[{ts}]"


def clean_transcript_lines(lines):
    """Làm sạch danh sách dòng phụ đề thô, bỏ dòng rỗng."""
    cleaned = [clean_segment_line(line) for line in lines]
    return [line for line in cleaned if line]


def get_clipboard_command(platform=sys.platform, which=shutil.which):
    """Xác định lệnh đọc bộ nhớ tạm theo hệ điều hành."""
    if platform == "darwin":
        return ["pbpaste"]
    if platform.startswith("linux"):
        for cmd in (
            ["wl-paste"],
            ["xclip", "-o", "-selection", "clipboard"],
            ["xsel", "--clipboard", "--output"],
        ):
            if which(cmd[0]):
                return cmd
        raise RuntimeError(
            "Không tìm thấy công cụ đọc bộ nhớ tạm trên Linux (cần wl-paste, xclip hoặc xsel)"
        )
    if platform == "win32":
        return ["powershell", "-NoProfile", "-Command", "Get-Clipboard"]
    raise RuntimeError(f"Hệ điều hành chưa được hỗ trợ đọc bộ nhớ tạm: {platform}")


def read_clipboard(runner=subprocess.run, platform=sys.platform, which=shutil.which):
    """Đọc nội dung văn bản hiện có trong bộ nhớ tạm."""
    cmd = get_clipboard_command(platform=platform, which=which)
    result = runner(cmd, capture_output=True)
    if result.returncode != 0:
        err = (result.stderr or b"").decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"Lỗi đọc bộ nhớ tạm ({cmd[0]}): {err or result.returncode}")
    return result.stdout.decode("utf-8", errors="replace")


def save_transcript(dest, content, link="", title=""):
    """Kiểm tra độ dài tối thiểu và ghi file phụ đề kèm thông tin đầu trang."""
    body = (content or "").strip()
    if not body or len(body) < MIN_TRANSCRIPT_LENGTH:
        raise ValueError(
            f"Nội dung bộ nhớ tạm quá ngắn hoặc rỗng ({len(body)} ký tự, "
            f"yêu cầu tối thiểu {MIN_TRANSCRIPT_LENGTH} ký tự). Không ghi file."
        )

    heading = title.strip() if title and title.strip() else dest.stem
    source_line = link.strip() if link and link.strip() else "(không có)"
    header = (
        f"# {heading}\n\n"
        f"> Nguồn: {source_line}\n"
        f"> Ngày lấy: {date.today().isoformat()}\n"
        f"> Lưu ý: phụ đề tự động, có thể sai chính tả.\n\n"
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(f"{header}{body}\n", encoding="utf-8")
    return f"đã ghi {dest} ({len(body)} ký tự)"


def parse_args(argv=None):
    """Phân tích tham số dòng lệnh."""
    parser = argparse.ArgumentParser(
        description="Lấy phụ đề YouTube qua đoạn JS và bộ nhớ tạm."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser(
        "snippet",
        help="In đoạn JavaScript chạy trên trang video YouTube để gom phụ đề vào textarea.",
    )

    luu_parser = sub.add_parser(
        "luu",
        help="Đọc phụ đề từ bộ nhớ tạm và lưu ra file Markdown.",
    )
    luu_parser.add_argument("dest", help="Đường dẫn file .md đích")
    luu_parser.add_argument("--link", default="", help="URL video YouTube")
    luu_parser.add_argument("--tieu-de", default="", help="Tiêu đề video (tùy chọn)")
    return parser.parse_args(argv)


def main(argv=None, runner=subprocess.run, platform=sys.platform, which=shutil.which):
    """Điểm vào CLI."""
    args = parse_args(argv)
    if args.command == "snippet":
        print(JS_SNIPPET)
        return 0

    try:
        raw = read_clipboard(runner=runner, platform=platform, which=which)
        summary = save_transcript(
            Path(args.dest), raw, link=args.link, title=args.tieu_de
        )
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 1
    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
