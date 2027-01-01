#!/usr/bin/env python3
"""
scripts/convert-docs.py
Turnkey document & image ingestion pipeline for Business Analyst (BA) in agent-base.
Converts PDF, DOCX, XLSX, PPTX, HTML, TXT, and Images into clean Markdown.
Supports LLM Vision OCR (via 9Router or OpenAI-compatible endpoint) for reading images.

Usage:
  python scripts/convert-docs.py --file docs/source/spec.docx
  python scripts/convert-docs.py --all
  python scripts/convert-docs.py --file docs/source/mockup.png --enable-ocr
  python scripts/convert-docs.py --file /duong/dan/spec.docx --out-dir /noi/xuat
"""

import os
import sys
import argparse
import base64
import json
import re
import zipfile
from pathlib import Path
from datetime import datetime

try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

# Check optional libraries for advanced conversion and notify developer
def check_optional_dependencies():
    missing = []
    try:
        import markitdown
    except ImportError:
        missing.append("markitdown")
    try:
        import openai
    except ImportError:
        missing.append("openai")

    if missing:
        print(f"[convert-docs] Thông báo: Chưa cài đặt các thư viện tùy chọn: {', '.join(missing)}")
        print(f"[convert-docs] Để bật đầy đủ LLM Vision OCR / chuyển đổi tài liệu nâng cao, chạy lệnh:")
        print(f"               pip install {' '.join(missing)}")
        print(f"[convert-docs] Tiếp tục chạy với bộ chuyển đổi chuẩn (fallback converter)...\n")

check_optional_dependencies()

try:
    from markitdown import MarkItDown
    HAS_MARKITDOWN = True
except ImportError:
    HAS_MARKITDOWN = False

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False


def get_llm_client(base_url=None, api_key=None):
    if not HAS_OPENAI:
        return None
    url = base_url or os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:20128/v1")
    key = api_key or os.environ.get("OPENAI_API_KEY", "9router-key")
    try:
        return OpenAI(base_url=url, api_key=key, timeout=60.0, max_retries=3)
    except Exception:
        return None


def describe_image_with_llm(image_path: Path, client: OpenAI, model: str = "gpt-4o") -> str:
    """Read an image and extract text, diagram structure, and data tables using LLM Vision."""
    mime = "image/png"
    if image_path.suffix.lower() in [".jpg", ".jpeg"]:
        mime = "image/jpeg"
    elif image_path.suffix.lower() == ".webp":
        mime = "image/webp"

    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")

    prompt = (
        "Analyze this image in detail for a Business Analyst / Software Engineer. "
        "1. Transcribe all visible text, labels, and numbers accurately into Markdown.\n"
        "2. If this is a diagram, flowchart, or UI mockup: describe the layout, steps, inputs, buttons, and state transitions.\n"
        "3. If this is a table: transcribe it into a Markdown table format.\n"
        "Output clean Markdown."
    )

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime};base64,{b64}"}
                        }
                    ]
                }
            ],
            max_tokens=2500
        )
        content = response.choices[0].message.content or ""
        return f"\n*[Image OCR & Visual Analysis: {image_path.name}]*\n\n{content}\n\n*[End Image Analysis]*\n"
    except Exception as e:
        return f"\n*[Image Analysis Failed for {image_path.name}: {e}]*\n"


TEXT_EXTS = {".txt", ".md", ".csv", ".json", ".html", ".htm", ".xml", ".yml", ".yaml"}
VECTOR_PATHS = 20  # từ chừng này nét vẽ thì coi trang có sơ đồ
DATA_URI_IMAGE = re.compile(r"!\[([^\]]*)\]\(data:image/([\w.+-]+);base64,([A-Za-z0-9+/=\s]+)\)")


def unique_name(source: Path, output_dir: Path) -> str:
    """Tên file xuất; không đè bản chuyển của một tệp gốc khác trùng tên."""
    ext = source.suffix.lower().lstrip(".")
    name, n = source.stem, 1
    while (output_dir / f"{name}.md").exists():
        report = output_dir / f"{name}.report.md"
        if report.exists() and f"`{source}`" in report.read_text(encoding="utf-8"):
            break
        n += 1
        name = f"{source.stem}-{ext}" if n == 2 else f"{source.stem}-{ext}-{n}"
    return name


def save_image(data: bytes, ext: str, output_dir: Path, name: str, index) -> str:
    """Lưu một ảnh cạnh file .md, trả về đường dẫn tương đối để chèn link."""
    folder = re.sub(r"[^\w.-]+", "_", name) + "_images"
    (output_dir / folder).mkdir(parents=True, exist_ok=True)
    ext = {"jpeg": "jpg", "svg+xml": "svg", "x-emf": "emf", "x-wmf": "wmf"}.get(ext, ext)
    rel = f"{folder}/img-{index}.{ext}"
    (output_dir / rel).write_bytes(data)
    return rel


def externalize_data_uris(markdown: str, output_dir: Path, name: str) -> str:
    """Đổi ảnh nhúng base64 (DOCX, PPTX, HTML) thành file riêng để .md không phình."""
    count = 0

    def replace(match: re.Match) -> str:
        nonlocal count
        count += 1
        data = base64.b64decode(match.group(3))
        return f"![{match.group(1)}]({save_image(data, match.group(2), output_dir, name, count)})"

    return DATA_URI_IMAGE.sub(replace, markdown)


def extract_pdf_images(pdf: Path, output_dir: Path, name: str, warnings: list) -> str:
    """Trích ảnh trong PDF, liệt kê theo trang ở cuối file (MarkItDown chỉ lấy chữ)."""
    try:
        import pymupdf
    except ImportError:
        warnings.append("Thiếu pymupdf: ảnh trong PDF chưa được trích.")
        return ""
    links, seen = [], set()
    with pymupdf.open(str(pdf)) as doc:
        for number, page in enumerate(doc, 1):
            for image in page.get_images(full=True):
                if image[0] in seen:
                    continue
                seen.add(image[0])
                info = doc.extract_image(image[0])
                rel = save_image(info["image"], info["ext"], output_dir, name, len(seen))
                links.append(f"![Trang {number}]({rel})")
            if len(page.get_drawings()) >= VECTOR_PATHS or not page.get_text().strip():
                png = page.get_pixmap(dpi=110).tobytes("png")
                rel = save_image(png, "png", output_dir, name, f"trang-{number}")
                links.append(f"![Toàn trang {number}]({rel})")
    if not links:
        return ""
    return "\n\n## Ảnh trích từ PDF\n\n" + "\n\n".join(links) + "\n"


def extract_office_images(source: Path, output_dir: Path, name: str, warnings: list) -> str:
    """Ảnh trong DOCX/XLSX/PPTX mà MarkItDown bỏ sót, và cảnh báo phần không chuyển được."""
    if not zipfile.is_zipfile(source):
        return ""
    folder = output_dir / (re.sub(r"[^\w.-]+", "_", name) + "_images")
    saved = {f.read_bytes() for f in folder.glob("*")} if folder.is_dir() else set()
    links, index = [], 0

    def add(data: bytes, ext: str, label: str) -> None:
        nonlocal index
        if data in saved:
            return
        saved.add(data)
        index += 1
        links.append(f"![{label}]({save_image(data, ext, output_dir, name, f'kem-{index}')})")

    if source.suffix.lower() == ".xlsx":
        try:
            from openpyxl import load_workbook
            from openpyxl.utils import get_column_letter

            for sheet in load_workbook(source).worksheets:
                for image in sheet._images:
                    start = image.anchor._from
                    cell = f"{get_column_letter(start.col + 1)}{start.row + 1}"
                    add(image._data(), image.format or "png", f"Sheet {sheet.title}, ô {cell}")
        except Exception as e:
            warnings.append(f"Không lấy được vị trí ảnh trong Excel: {e}")

    with zipfile.ZipFile(source) as archive:
        names = archive.namelist()
        for item in names:
            if "/media/" in item:
                add(archive.read(item), Path(item).suffix.lstrip(".").lower() or "bin", Path(item).name)
        if any("/charts/chart" in n for n in names):
            warnings.append("File có biểu đồ: không dựng lại được thành ảnh, xuất bản gốc ra PDF rồi chuyển thêm để xem.")
        if any("/diagrams/" in n for n in names) or (
            "word/document.xml" in names and b"<wps:wsp" in archive.read("word/document.xml")
        ):
            warnings.append("File có SmartArt hoặc hình vẽ (shape): không chuyển được, xuất bản gốc ra PDF rồi chuyển thêm.")
        if any(n.endswith("comments.xml") or "/comments/" in n for n in names):
            warnings.append("File có ghi chú (comment): không có trong bản .md, mở bản gốc để xem.")
    if not links:
        return ""
    return "\n\n## Ảnh kèm trong file\n\n" + "\n\n".join(links) + "\n"


def convert_single_file(file_path: Path, output_dir: Path, enable_ocr: bool = False, model: str = "gpt-4o", base_url: str = None) -> dict:
    file_path = file_path.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    base_name = unique_name(file_path, output_dir)
    ext = file_path.suffix.lower()
    
    out_md = output_dir / f"{base_name}.md"
    out_report = output_dir / f"{base_name}.report.md"
    
    report = {
        "source_file": str(file_path),
        "source_name": file_path.name,
        "extension": ext,
        "file_size_bytes": file_path.stat().st_size,
        "converted_at": datetime.now().isoformat(),
        "method": "unknown",
        "ocr_enabled": enable_ocr,
        "warnings": []
    }

    markdown_text = ""
    client = get_llm_client(base_url) if enable_ocr else None

    # Handle standalone image formats
    if ext in [".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"]:
        report["method"] = "llm_vision" if (client and enable_ocr) else "image_metadata"
        if client and enable_ocr:
            ocr_text = describe_image_with_llm(file_path, client, model=model)
            markdown_text = f"# Phân Tích Hình Ảnh: {file_path.name}\n\n" + ocr_text
        else:
            markdown_text = (
                f"# Hình Ảnh Gốc: {file_path.name}\n\n"
                f"- **Tệp gốc**: `{file_path}`\n"
                f"- **Kích thước**: {file_path.stat().st_size} bytes\n"
                f"- **Ghi chú**: Chưa bật OCR hoặc không có kết nối Vision LLM. BA cần mở trực tiếp bản gốc để đối chiếu.\n"
            )
            report["warnings"].append("Image processed without LLM Vision OCR.")

    # Handle document formats
    elif HAS_MARKITDOWN:
        report["method"] = "markitdown"
        try:
            md_engine = MarkItDown(
                enable_plugins=enable_ocr,
                llm_client=client if enable_ocr else None,
                llm_model=model if enable_ocr else None
            )
            res = md_engine.convert(str(file_path), keep_data_uris=True)
            # Support both text_content and markdown attribute across markitdown versions
            markdown_text = getattr(res, "text_content", None) or getattr(res, "markdown", str(res))
            markdown_text = externalize_data_uris(markdown_text, output_dir, base_name)
            if ext == ".pdf":
                markdown_text += extract_pdf_images(file_path, output_dir, base_name, report["warnings"])
            elif ext in (".docx", ".xlsx", ".pptx"):
                markdown_text += extract_office_images(file_path, output_dir, base_name, report["warnings"])
            elif ext == ".xls":
                report["warnings"].append("Excel đời cũ (.xls): ảnh không trích được, lưu lại thành .xlsx.")
        except Exception as e:
            if ext not in TEXT_EXTS:
                raise RuntimeError(f"MarkItDown không chuyển được {file_path.name}: {e}") from e
            report["warnings"].append(f"MarkItDown failed: {e}. Falling back to plain text extraction.")
            report["method"] = "fallback"
            try:
                with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                    markdown_text = f.read()
            except Exception as read_err:
                markdown_text = f"Lỗi đọc tệp: {read_err}"
    else:
        # Fallback if markitdown is not yet installed (chỉ tệp dạng chữ, tránh ghi ra ký tự rác)
        if ext not in TEXT_EXTS:
            raise RuntimeError(f"Cần MarkItDown để chuyển {file_path.name}: python3 -m pip install 'markitdown[all]'")
        report["method"] = "plain_fallback"
        report["warnings"].append("MarkItDown not installed. Run 'pip install markitdown' for high-fidelity conversion.")
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                markdown_text = f.read()
        except Exception as read_err:
            markdown_text = f"# {file_path.name}\n\nKhông thể giải mã tệp dạng nhị phân ({ext}) khi chưa cài MarkItDown.\nLỗi: {read_err}"

    # Write Markdown output
    out_md.write_text(markdown_text, encoding="utf-8")

    # Generate Conversion Report
    report_content = f"""# Báo Cáo Chuyển Đổi Tài Liệu: {file_path.name}

- **Tệp gốc**: `{file_path}`
- **Thời gian chuyển đổi**: `{report['converted_at']}`
- **Dung lượng gốc**: `{report['file_size_bytes']} bytes`
- **Phương thức xử lý**: `{report['method']}`
- **Bật LLM Vision OCR**: `{'Có' if enable_ocr else 'Không'}`
- **Tệp xuất**: [`{out_md.name}`](file://{out_md.as_posix()})

## Ghi chú đối chiếu & Cảnh báo (Audit Checklist)
"""
    if report["warnings"]:
        for w in report["warnings"]:
            report_content += f"- ⚠️ **Cảnh báo**: {w}\n"
    else:
        report_content += "- ✅ Chuyển đổi thành công, không phát hiện lỗi nghiêm trọng.\n"

    report_content += """
## Các bước tiếp theo cho Business Analyst (BA):
1. Mở song song bản gốc trong `docs/source/` và bản `docs/converted/`.
2. Kiểm tra các ô gộp, công thức tính toán và số liệu bảng biểu.
3. Rút các dòng yêu cầu `R-xxx` đưa vào `docs/requirements/requirements.md`.
4. Liệt kê các điểm mơ hồ hoặc mâu thuẫn vào mục "Không chắc" để Lead/Người dùng duyệt.
"""

    out_report.write_text(report_content, encoding="utf-8")
    report["output"] = str(out_md)
    return report


def main():
    parser = argparse.ArgumentParser(description="Convert documents and images to Markdown for Business Analyst.")
    parser.add_argument("--file", type=str, help="Specific file in docs/source/ to convert.")
    parser.add_argument("--all", action="store_true", help="Convert all files in docs/source/.")
    parser.add_argument("--enable-ocr", action="store_true", help="Enable LLM Vision OCR for images/scanned docs.")
    parser.add_argument("--model", type=str, default="gpt-4o", help="Vision LLM model (default: gpt-4o).")
    parser.add_argument("--base-url", type=str, default=None, help="OpenAI-compatible base URL (default: 9Router).")
    parser.add_argument("--out-dir", type=str, default=None, help="Thư mục xuất (mặc định docs/converted).")
    args = parser.parse_args()

    root_dir = Path(__file__).resolve().parent.parent
    source_dir = root_dir / "docs" / "source"
    converted_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else root_dir / "docs" / "converted"

    source_dir.mkdir(parents=True, exist_ok=True)
    converted_dir.mkdir(parents=True, exist_ok=True)

    targets = []
    if args.file:
        p = Path(args.file)
        if not p.is_absolute():
            p = (root_dir / p).resolve()
        if p.exists():
            targets.append(p)
        else:
            print(f"Error: File not found: {p}")
            sys.exit(1)
    elif args.all:
        for item in source_dir.iterdir():
            if item.is_file() and not item.name.startswith("."):
                targets.append(item)
        if not targets:
            print(f"No files found in {source_dir}. Place documents or images into docs/source/ first.")
            sys.exit(0)
    else:
        print("Specify --file <path> or --all. Use --help for options.")
        sys.exit(1)

    print(f"Converting {len(targets)} file(s)... (OCR={'Enabled' if args.enable_ocr else 'Disabled'})")
    failed = 0
    for t in targets:
        print(f"-> Processing: {t.name}")
        try:
            rep = convert_single_file(t, converted_dir, enable_ocr=args.enable_ocr, model=args.model, base_url=args.base_url)
        except RuntimeError as e:
            failed += 1
            print(f"   LỖI: {e}")
            continue
        print(f"   Done: {rep['output']} [Method: {rep['method']}]")

    if failed:
        sys.exit(f"\n{failed} tệp chuyển đổi lỗi.")
    print("\nAll conversions completed successfully.")


if __name__ == "__main__":
    main()
