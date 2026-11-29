#!/usr/bin/env python3
"""scripts/xlsx-dien-mau.py

Xóa dữ liệu mẫu và điền dữ liệu dự án vào file .xlsx bằng cách sửa trực tiếp XML trong gói, KHÔNG tải rồi lưu lại
bằng thư viện bảng tính. Lý do (đã đo ngày 2026-11-28 trên `_SRS_FDD_AI-Agent-Copilot.xlsx`): `openpyxl` lưu lại làm mất
11/14 phần vẽ (sơ đồ, hộp chữ), bình luận và một số liên kết. Công cụ này chỉ thay các ô được chỉ định; mọi phần còn lại
(định dạng, ô gộp, dropdown, hình, sơ đồ, độ rộng cột) giữ nguyên từng byte.

Quy tắc an toàn:
- Không ghi đè ô công thức (có thẻ <f>) trừ khi có --force-formula.
- Không ghi vào ô con nằm trong vùng ô gộp (chỉ ghi ô góc trái trên).
- Luôn chạy `verify` sau khi sửa: báo phần bị mất/thêm và phần bị đổi.

Cách dùng:
  python3 scripts/xlsx-dien-mau.py inspect FILE
  python3 scripts/xlsx-dien-mau.py clear FILE OUT --spec spec.json    # {"Sheet": ["A4:K50", "B2"]}
  python3 scripts/xlsx-dien-mau.py fill  FILE OUT --data data.json    # {"Sheet": {"B3": "chữ", "C4": 12}}
  python3 scripts/xlsx-dien-mau.py verify FILE OUT

Mã thoát: 0 thành công; 1 verify phát hiện mất/thêm phần hoặc đổi cấu trúc; 2 lỗi tham số hoặc dữ liệu.
"""

import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
# Thuộc tính của ô có thể đứng trước `r` (Google Sheets, LibreOffice xuất `<c s="5" r="A1">`): `pre` giữ phần đứng trước.
CELL_RE = re.compile(r'<c(?P<pre>(?:\s[^>]*?)?)\sr="(?P<col>[A-Z]+)(?P<row>\d+)"(?P<attrs>[^>]*?)(?:/>|>(?P<body>.*?)</c>)', re.S)
CELL_START_RE = re.compile(r'<c(?:\s[^>]*?)?\sr="([A-Z]+)\d+"')
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
STRUCTURE_TAGS = ("<mergeCell ", "<dataValidation ", "<conditionalFormatting", "<drawing ", "<legacyDrawing", "<hyperlink ")


def col_index(col):
    number = 0
    for ch in col:
        number = number * 26 + ord(ch) - 64
    return number


def split_ref(ref):
    match = re.fullmatch(r"([A-Z]+)(\d+)", ref)
    if not match:
        raise ValueError(f"ô không hợp lệ: {ref}")
    return match.group(1), int(match.group(2))


def expand_range(spec):
    start, _, end = spec.partition(":")
    c1, r1 = split_ref(start)
    c2, r2 = split_ref(end or start)
    return c1, r1, c2, r2


def sheet_parts(zf):
    workbook = ET.fromstring(zf.read("xl/workbook.xml"))
    rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    targets = {r.get("Id"): r.get("Target") for r in rels}
    parts = {}
    for sheet in workbook.find(f"{{{NS_MAIN}}}sheets"):
        target = targets[sheet.get(f"{{{NS_REL}}}id")]
        parts[sheet.get("name")] = target.lstrip("/") if target.startswith("/") else "xl/" + target
    return parts


def merged_children(xml):
    blocked = {}
    for ref in re.findall(r'<mergeCell ref="([A-Z]+\d+:[A-Z]+\d+)"', xml):
        c1, r1, c2, r2 = expand_range(ref)
        for col in range(col_index(c1), col_index(c2) + 1):
            for row in range(r1, r2 + 1):
                if (col, row) != (col_index(c1), r1):
                    blocked[(col, row)] = ref
    return blocked


def make_cell(ref, style, value):
    s = f' s="{style}"' if style else ""
    if value is None or value == "":
        return f'<c r="{ref}"{s}/>'
    if isinstance(value, bool):
        return f'<c r="{ref}"{s} t="b"><v>{int(value)}</v></c>'
    if isinstance(value, (int, float)):
        return f'<c r="{ref}"{s}><v>{value}</v></c>'
    return f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{escape(CONTROL_CHARS_RE.sub("", str(value)))}</t></is></c>'


def style_of(attrs):
    match = re.search(r'\ss="(\d+)"', attrs or "")
    return match.group(1) if match else None


def cell_style(match):
    return style_of((match.group("pre") or "") + (match.group("attrs") or ""))


def insert_cell(xml, ref, cell):
    col, row = split_ref(ref)
    row_re = re.compile(rf'<row r="{row}"(?P<attrs>[^>]*?)(?:/>|>(?P<body>.*?)</row>)', re.S)
    found = row_re.search(xml)
    if found:
        attrs, body = found.group("attrs"), found.group("body") or ""
        position = len(body)
        for existing in CELL_START_RE.finditer(body):
            if col_index(existing.group(1)) > col_index(col):
                position = existing.start()
                break
        new_row = f'<row r="{row}"{attrs.rstrip("/")}>{body[:position]}{cell}{body[position:]}</row>'
        return xml[:found.start()] + new_row + xml[found.end():]
    new_row = f'<row r="{row}">{cell}</row>'
    for existing in re.finditer(r'<row r="(\d+)"', xml):
        if int(existing.group(1)) > row:
            return xml[:existing.start()] + new_row + xml[existing.start():]
    if "<sheetData/>" in xml:
        return xml.replace("<sheetData/>", f"<sheetData>{new_row}</sheetData>", 1)
    return xml.replace("</sheetData>", new_row + "</sheetData>", 1)


def apply_values(xml, values, force_formula):
    """Trả về (xml mới, danh sách ô bị bỏ qua kèm lý do)."""
    skipped, done = [], set()
    blocked = merged_children(xml)

    def replace(match):
        ref = match.group("col") + match.group("row")
        if ref not in values:
            return match.group(0)
        if (col_index(match.group("col")), int(match.group("row"))) in blocked:
            skipped.append((ref, "ô con trong vùng gộp " + blocked[(col_index(match.group("col")), int(match.group("row")))]))
            done.add(ref)
            return match.group(0)
        if "<f" in (match.group("body") or "") and not force_formula:
            skipped.append((ref, "ô công thức"))
            done.add(ref)
            return match.group(0)
        done.add(ref)
        return make_cell(ref, cell_style(match), values[ref])

    xml = CELL_RE.sub(replace, xml)
    for ref, value in values.items():
        if ref in done or value is None or value == "":
            continue
        col, row = split_ref(ref)
        if (col_index(col), row) in blocked:
            skipped.append((ref, "ô con trong vùng gộp " + blocked[(col_index(col), row)]))
            continue
        xml = insert_cell(xml, ref, make_cell(ref, None, value))
    return xml, skipped


def clear_ranges(xml, ranges, force_formula):
    boxes = [(col_index(c1), r1, col_index(c2), r2) for c1, r1, c2, r2 in (expand_range(r) for r in ranges)]
    skipped, cleared = [], [0]

    def replace(match):
        col, row = col_index(match.group("col")), int(match.group("row"))
        if not any(a <= col <= c and b <= row <= d for a, b, c, d in boxes):
            return match.group(0)
        if "<f" in (match.group("body") or "") and not force_formula:
            skipped.append((match.group("col") + match.group("row"), "ô công thức"))
            return match.group(0)
        if match.group("body") is None:
            return match.group(0)
        cleared[0] += 1
        return make_cell(match.group("col") + match.group("row"), cell_style(match), None)

    return CELL_RE.sub(replace, xml), skipped, cleared[0]


def force_recalculation(workbook_xml):
    if "fullCalcOnLoad" in workbook_xml:
        return workbook_xml
    if "<calcPr" in workbook_xml:
        return re.sub(r"<calcPr", '<calcPr fullCalcOnLoad="1"', workbook_xml, count=1)
    return workbook_xml.replace("</workbook>", '<calcPr fullCalcOnLoad="1"/></workbook>', 1)


def rewrite(src, out, edit):
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w") as zout:
        parts = sheet_parts(zin)
        changes = edit(zin, parts)
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename in changes:
                data = changes[info.filename].encode("utf-8")
            elif info.filename == "xl/workbook.xml" and changes:
                data = force_recalculation(data.decode("utf-8")).encode("utf-8")
            zout.writestr(info, data, compress_type=info.compress_type)


def do_fill(args):
    with open(args.data, encoding="utf-8") as handle:
        data = json.load(handle)
    report = []

    def edit(zin, parts):
        changes = {}
        for sheet, values in data.items():
            if sheet not in parts:
                raise SystemExit(f"Không có sheet '{sheet}'. Sheet hiện có: {list(parts)}")
            xml, skipped = apply_values(zin.read(parts[sheet]).decode("utf-8"), values, args.force_formula)
            changes[parts[sheet]] = xml
            report.append((sheet, len(values) - len(skipped), skipped))
        return changes

    rewrite(args.file, args.out, edit)
    for sheet, written, skipped in report:
        print(f"{sheet}: đã ghi {written} ô, bỏ qua {len(skipped)}")
        for ref, reason in skipped:
            print(f"  - {ref}: {reason}")
    return 0


def do_clear(args):
    with open(args.spec, encoding="utf-8") as handle:
        spec = json.load(handle)
    report = []

    def edit(zin, parts):
        changes = {}
        for sheet, ranges in spec.items():
            if sheet not in parts:
                raise SystemExit(f"Không có sheet '{sheet}'. Sheet hiện có: {list(parts)}")
            xml, skipped, cleared = clear_ranges(zin.read(parts[sheet]).decode("utf-8"), ranges, args.force_formula)
            changes[parts[sheet]] = xml
            report.append((sheet, cleared, skipped))
        return changes

    rewrite(args.file, args.out, edit)
    for sheet, cleared, skipped in report:
        print(f"{sheet}: đã xóa {cleared} ô, giữ lại {len(skipped)} ô công thức")
    return 0


def do_inspect(args):
    with zipfile.ZipFile(args.file) as zf:
        for name, part in sheet_parts(zf).items():
            xml = zf.read(part).decode("utf-8")
            cells = len(CELL_RE.findall(xml))
            counts = {tag.strip("< "): xml.count(tag) for tag in STRUCTURE_TAGS}
            formulas = xml.count("<f>") + xml.count("<f ")
            print(f"{name} [{part}] ô={cells} công thức={formulas} " + " ".join(f"{k}={v}" for k, v in counts.items() if v))
    return 0


def do_verify(args):
    with zipfile.ZipFile(args.file) as a, zipfile.ZipFile(args.out) as b:
        names_a, names_b = set(a.namelist()), set(b.namelist())
        lost, added = sorted(names_a - names_b), sorted(names_b - names_a)
        changed = [n for n in sorted(names_a & names_b) if a.read(n) != b.read(n)]
        structure = []
        for name in changed:
            if not name.startswith("xl/worksheets/sheet"):
                continue
            xa, xb = a.read(name).decode("utf-8"), b.read(name).decode("utf-8")
            for tag in STRUCTURE_TAGS:
                if xa.count(tag) != xb.count(tag):
                    structure.append(f"{name}: số thẻ {tag.strip('< ')} đổi {xa.count(tag)} -> {xb.count(tag)}")
            cols_a, cols_b = re.findall(r"<cols>.*?</cols>", xa, re.S), re.findall(r"<cols>.*?</cols>", xb, re.S)
            if cols_a != cols_b:
                structure.append(f"{name}: độ rộng cột đổi")
        print(f"Phần bị mất: {lost or 'không'}")
        print(f"Phần được thêm: {added or 'không'}")
        print(f"Phần bị đổi nội dung ({len(changed)}): {changed}")
        print(f"Đổi cấu trúc: {structure or 'không'}")
        ok = not lost and not added and not structure
        print("KẾT QUẢ: " + ("ĐẠT (chỉ đổi nội dung ô)" if ok else "KHÔNG ĐẠT"))
        return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect")
    inspect.add_argument("file")
    for name in ("clear", "fill"):
        cmd = sub.add_parser(name)
        cmd.add_argument("file")
        cmd.add_argument("out")
        cmd.add_argument("--spec" if name == "clear" else "--data", required=True)
        cmd.add_argument("--force-formula", action="store_true")
    verify = sub.add_parser("verify")
    verify.add_argument("file")
    verify.add_argument("out")
    args = parser.parse_args()
    try:
        return {"inspect": do_inspect, "clear": do_clear, "fill": do_fill, "verify": do_verify}[args.command](args)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
