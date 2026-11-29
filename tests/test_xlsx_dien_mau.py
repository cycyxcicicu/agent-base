"""Kiểm thử scripts/xlsx-dien-mau.py trên một gói xlsx tối thiểu dựng bằng tay (không cần openpyxl)."""

import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "xlsx-dien-mau.py"
spec = importlib.util.spec_from_file_location("xlsx_dien_mau", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

WORKBOOK = (
    '<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
    '<sheets><sheet name="Mau" sheetId="1" r:id="rId1"/></sheets><calcPr calcId="1"/></workbook>'
)
RELS = (
    '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="x" Target="worksheets/sheet1.xml"/></Relationships>'
)
SHEET = (
    '<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<cols><col min="1" max="1" width="30"/></cols><sheetData>'
    '<row r="1"><c r="A1" s="3" t="inlineStr"><is><t>cu</t></is></c><c r="B1" s="4"><f>1+1</f><v>2</v></c></row>'
    '<row r="3"><c r="A3" s="5"/><c r="C3" t="inlineStr"><is><t>giu</t></is></c></row>'
    '</sheetData><mergeCells count="1"><mergeCell ref="D5:E6"/></mergeCells><drawing r:id="rId9" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/></worksheet>'
)
DRAWING = b"<drawing-bytes-phai-giu-nguyen/>"
MEDIA = b"\x89PNG-bytes"


def build(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("xl/workbook.xml", WORKBOOK)
        z.writestr("xl/_rels/workbook.xml.rels", RELS)
        z.writestr("xl/worksheets/sheet1.xml", SHEET)
        z.writestr("xl/drawings/drawing1.xml", DRAWING)
        z.writestr("xl/media/image1.png", MEDIA)


class XlsxDienMauTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.src = self.dir / "mau.xlsx"
        build(self.src)

    def run_tool(self, *argv):
        import sys
        old = sys.argv
        sys.argv = ["xlsx-dien-mau.py", *map(str, argv)]
        try:
            return tool.main()
        finally:
            sys.argv = old

    def sheet(self, path):
        with zipfile.ZipFile(path) as z:
            return z.read("xl/worksheets/sheet1.xml").decode("utf-8")

    def test_fill_ghi_o_co_san_va_o_moi_giu_kieu_dang(self):
        data = self.dir / "d.json"
        data.write_text(json.dumps({"Mau": {"A1": "moi <&>", "B2": 7, "C1": "them", "A9": "hang moi"}}), encoding="utf-8")
        out = self.dir / "out.xlsx"
        self.assertEqual(self.run_tool("fill", self.src, out, "--data", data), 0)
        xml = self.sheet(out)
        self.assertIn('<c r="A1" s="3" t="inlineStr"><is><t xml:space="preserve">moi &lt;&amp;&gt;</t></is></c>', xml)
        self.assertIn('<c r="B2"><v>7</v></c>', xml)
        self.assertLess(xml.index('r="B1"'), xml.index('r="C1"'))
        self.assertLess(xml.index('r="A3"'), xml.index('r="A9"'))
        self.assertIn('<f>1+1</f>', xml)

    def test_khong_ghi_de_cong_thuc_va_o_con_vung_gop(self):
        data = self.dir / "d.json"
        data.write_text(json.dumps({"Mau": {"B1": 99, "E6": "con", "D5": "goc"}}), encoding="utf-8")
        out = self.dir / "out.xlsx"
        self.run_tool("fill", self.src, out, "--data", data)
        xml = self.sheet(out)
        self.assertIn("<f>1+1</f>", xml)
        self.assertNotIn('r="E6"', xml)
        self.assertIn('r="D5"', xml)

    def test_clear_xoa_noi_dung_giu_kieu_dang(self):
        spec_file = self.dir / "s.json"
        spec_file.write_text(json.dumps({"Mau": ["A1:C3"]}), encoding="utf-8")
        out = self.dir / "out.xlsx"
        self.run_tool("clear", self.src, out, "--spec", spec_file)
        xml = self.sheet(out)
        self.assertIn('<c r="A1" s="3"/>', xml)
        self.assertIn("<f>1+1</f>", xml)
        self.assertNotIn("giu</t>", xml)

    def test_thuoc_tinh_dung_truoc_r_khong_nhan_doi_o(self):
        global SHEET
        original = SHEET
        SHEET = original.replace('<c r="A1" s="3" t="inlineStr">', '<c s="3" t="inlineStr" r="A1">')
        try:
            build(self.src)
        finally:
            SHEET = original
        data = self.dir / "d.json"
        data.write_text(json.dumps({"Mau": {"A1": "moi"}}), encoding="utf-8")
        out = self.dir / "out.xlsx"
        self.run_tool("fill", self.src, out, "--data", data)
        xml = self.sheet(out)
        self.assertEqual(xml.count('r="A1"'), 1)
        self.assertIn('s="3"', xml)

    def test_bo_ky_tu_dieu_khien_khong_hop_le_xml(self):
        data = self.dir / "d.json"
        data.write_text(json.dumps({"Mau": {"A1": "a\x00b\x08c\x1fd"}}), encoding="utf-8")
        out = self.dir / "out.xlsx"
        self.run_tool("fill", self.src, out, "--data", data)
        self.assertIn(">abcd</t>", self.sheet(out))

    def test_workbook_khong_co_calcpr_van_bat_tinh_lai(self):
        self.assertIn('<calcPr fullCalcOnLoad="1"/>', tool.force_recalculation("<workbook></workbook>"))
        self.assertIn('fullCalcOnLoad="1"', tool.force_recalculation(WORKBOOK))

    def test_verify_dat_khi_chi_doi_o_va_bao_mat_phan_khi_xoa_hinh(self):
        data = self.dir / "d.json"
        data.write_text(json.dumps({"Mau": {"A1": "x"}}), encoding="utf-8")
        out = self.dir / "out.xlsx"
        self.run_tool("fill", self.src, out, "--data", data)
        self.assertEqual(self.run_tool("verify", self.src, out), 0)
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.read("xl/drawings/drawing1.xml"), DRAWING)
            self.assertEqual(z.read("xl/media/image1.png"), MEDIA)
        broken = self.dir / "broken.xlsx"
        with zipfile.ZipFile(out) as zin, zipfile.ZipFile(broken, "w") as zout:
            for info in zin.infolist():
                if "drawings" not in info.filename:
                    zout.writestr(info, zin.read(info.filename))
        self.assertEqual(self.run_tool("verify", self.src, broken), 1)


if __name__ == "__main__":
    unittest.main()
