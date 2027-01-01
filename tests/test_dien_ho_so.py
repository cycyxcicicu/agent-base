import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    import openpyxl
except ImportError:  # pragma: no cover
    openpyxl = None

ROOT = Path(__file__).resolve().parent.parent


def load():
    spec = importlib.util.spec_from_file_location("dien_ho_so", ROOT / "scripts" / "dien-ho-so.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipIf(openpyxl is None, "cần openpyxl")
class DienHoSoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()
        cls.config = cls.tool.doc_cau_hinh()
        cls.template = ROOT / cls.config["mau"]

    def noi_dung(self):
        return copy.deepcopy(self.tool.NOI_DUNG_VI_DU)

    def loi(self, data):
        return "\n".join(self.tool.kiem(data, self.config)[0])

    def test_vi_du_hop_le(self):
        self.assertEqual(self.tool.kiem(self.noi_dung(), self.config)[0], [])

    def test_ma_viec_trung(self):
        data = self.noi_dung()
        data["viec"].append(dict(data["viec"][0]))
        self.assertIn("trùng", self.loi(data))

    def test_viec_phu_thuoc_chinh_no(self):
        data = self.noi_dung()
        data["viec"][0]["truoc"] = data["viec"][0]["ma"]
        self.assertIn("chính nó", self.loi(data))

    def test_phu_thuoc_vong(self):
        data = self.noi_dung()
        data["viec"][0]["truoc"] = data["viec"][1]["ma"]
        self.assertIn("vòng", self.loi(data))

    def test_ac_khong_co_test(self):
        data = self.noi_dung()
        data["test"] = [data["test"][1]]
        self.assertIn("chưa có test", self.loi(data))

    def test_ten_truong_go_sai(self):
        data = self.noi_dung()
        data["viec"][0]["gioo"] = 1
        self.assertIn("gioo", self.loi(data))

    def test_luong_chinh_qua_dai(self):
        data = self.noi_dung()
        data["use_case"]["luong_chinh"] = ["bước"] * 9
        self.assertIn("luồng chính", self.loi(data))

    def test_qua_nhieu_viec(self):
        data = self.noi_dung()
        data["viec"] += [dict(data["viec"][0], ma=f"X-{i}") for i in range(90)]
        self.assertIn("WBS", self.loi(data))

    def test_phien_ban_la(self):
        data = self.noi_dung()
        data["phien_ban"] = 99
        self.assertIn("phien_ban", self.loi(data))

    def test_dien_dung_o_va_khong_dung_vao_mau(self):
        before = hashlib.sha256(self.template.read_bytes()).hexdigest()
        data = self.noi_dung()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "ra.xlsx"
            self.tool.dien(data, out, self.config)
            book = openpyxl.load_workbook(out)
            wbs = book["WBS_Planning"]
            self.assertEqual(wbs["A13"].value, "US01")
            self.assertEqual(wbs["D13"].value, "=SUM(D14:D15)")
            self.assertEqual(wbs["A14"].value, data["viec"][0]["ma"])
            self.assertEqual(wbs["F15"].value, data["viec"][0]["ma"])
            self.assertIn("B15", wbs["H15"].value)
            for row in range(16, 60):
                self.assertIsNone(wbs[f"B{row}"].value, f"còn dữ liệu mẫu ở dòng {row}")
            self.assertEqual(wbs["D96"].value, "=SUM(D13)")
            self.assertIn("Tổng Thời gian", wbs["B96"].value)
            self.assertIn("Weekly Report", wbs["A101"].value)
            tc = book["TDD_TestCases"]
            self.assertEqual([tc[f"B{r}"].value for r in (2, 3, 4)], [t["ma"] for t in data["test"]])
            self.assertEqual(tc["G3"].value, "Not run")
            uc = book["Functions_Services_Detail_Desig"]
            self.assertEqual(uc["C6"].value, data["use_case"]["ten"])
            self.assertTrue(uc["M6"].value.startswith("=IF(P6"))
            self.assertNotIn("As an admin", " ".join(str(uc[f"C{r}"].value) for r in range(13, 24)))
            rtm = book["Function_RTM"]
            self.assertEqual(rtm["G7"].value, data["chuc_nang"])
            self.assertEqual(rtm["H61"].value, "NOTES:")
            for row in range(9, 61):
                self.assertIsNone(rtm[f"G{row}"].value, f"RTM còn dữ liệu mẫu ở dòng {row}")
            with zipfile.ZipFile(self.template) as a, zipfile.ZipFile(out) as b:
                lost = set(a.namelist()) - set(b.namelist())
                self.assertFalse(lost - {"xl/calcChain.xml"}, lost)
        self.assertEqual(hashlib.sha256(self.template.read_bytes()).hexdigest(), before)

    def test_khong_ghi_de_file_da_co(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "ra.xlsx"
            out.write_text("cũ")
            with self.assertRaises(self.tool.LoiDien):
                self.tool.dien(self.noi_dung(), out, self.config)
            self.assertEqual(out.read_text(), "cũ")
        with self.assertRaises(self.tool.LoiDien):
            self.tool.dien(self.noi_dung(), self.template, self.config, ghi_de=True)

    def test_mau_doi_tieu_de_thi_dung(self):
        config = json.loads(json.dumps(self.config))
        config["sheets"]["wbs"]["tieu_de"]["B11"] = "Cột đã đổi"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "ra.xlsx"
            with self.assertRaises(self.tool.LoiDien):
                self.tool.dien(self.noi_dung(), out, config)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
