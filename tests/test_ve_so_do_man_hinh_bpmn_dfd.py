"""Loại wireframe (mô tả màn hình và thao tác), bpmn, dfd và thanh kích hoạt của sơ đồ tuần tự."""
import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("ve_so_do", ROOT / "scripts" / "ve-so-do.py")
v = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v)


def run(spec):
    spec = copy.deepcopy(spec)
    return v.RUNNERS[spec["type"]](spec)


def cells(doc):
    return list(doc.root.iter("mxCell"))


def man_hinh(*elements, **them):
    base = {"type": "wireframe", "screen": {"code": "M01", "name": "Danh sách đơn", "path": "/orders", "role": "CSKH"},
            "elements": list(elements), "states": {"loading": "Khung xám", "empty": "Không có đơn", "error": "Báo lỗi, có nút thử lại"}}
    base.update(them)
    return base


NUT = {"kind": "button", "label": "Lọc", "row": 0, "col": 0, "action": "Lọc danh sách", "api": "GET /orders", "error": "Báo lỗi dưới nút"}


class TestWireframe(unittest.TestCase):
    def test_danh_so_thanh_phan_thao_tac_va_sinh_bang(self):
        o = {"kind": "input", "label": "Mã đơn", "row": 1, "col": 0, "rule": "Tối đa 20 ký tự"}
        spec = man_hinh({"kind": "title", "label": "Đơn hàng", "row": 0, "col": 0}, dict(NUT, row=2), o)
        doc, loi, cb = run(spec)
        self.assertEqual((loi, cb), ([], []))
        nhan = {c.get("value"): c for c in cells(doc)}
        so = {c.get("value"): int(c.find("mxGeometry").get("y")) for c in cells(doc) if c.get("id", "").startswith("badge_")}
        self.assertEqual(sorted(so), ["1", "2"])
        self.assertLess(so["1"], so["2"], "số 1 phải ở thành phần nằm trên")
        self.assertIn("Mã đơn", nhan)
        md = v.wireframe_md(spec)
        for chu in ("M01", "/orders", "Tối đa 20 ký tự", "Lọc danh sách", "GET /orders", "Không có đơn"):
            self.assertIn(chu, md)

    def test_nut_khong_noi_bam_thi_lam_gi_la_loi(self):
        doc, loi, _ = run(man_hinh({"kind": "button", "label": "Xóa", "row": 0, "col": 0}))
        self.assertIsNone(doc)
        self.assertIn("action", loi[0])

    def test_thieu_quy_tac_nhap_loi_api_va_trang_thai_thi_canh_bao(self):
        _, loi, cb = run(man_hinh({"kind": "input", "label": "Mã", "row": 0, "col": 0},
                                  {"kind": "button", "label": "Lưu", "row": 1, "col": 0, "action": "Lưu", "api": "POST /x"}, states={}))
        self.assertEqual(loi, [])
        for chu in ("rule", "error", "empty"):
            self.assertTrue(any(chu in c for c in cb), chu)

    def test_loai_la_va_thieu_vi_tri_thi_loi(self):
        self.assertIsNone(run(man_hinh({"kind": "slider", "label": "x", "row": 0, "col": 0}))[0])
        self.assertIsNone(run(man_hinh({"kind": "text", "label": "x"}))[0])

    def test_bang_da_sua_tay_khong_bi_ghi_de(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.md"
            self.assertTrue(v.write_generated(p, v.MD_MARK + "\ncũ\n"))
            self.assertTrue(v.write_generated(p, v.MD_MARK + "\nmới\n"))
            p.write_text("tôi viết tay\n", encoding="utf-8")
            self.assertFalse(v.write_generated(p, v.MD_MARK + "\nmới\n"))
            self.assertEqual(p.read_text(encoding="utf-8"), "tôi viết tay\n")


class TestBpmn(unittest.TestCase):
    def test_mau_ve_duoc_va_message_net_dut(self):
        doc, loi, cb = run(v.MAU["bpmn"])
        self.assertEqual((loi, cb), ([], []))
        self.assertTrue(any("dashed=1" in c.get("style", "") for c in cells(doc) if c.get("edge") == "1"))

    def loi_cua(self, sua):
        spec = copy.deepcopy(v.MAU["bpmn"])
        sua(spec)
        return "\n".join(run(spec)[1])

    def test_sequence_flow_khong_xuyen_pool(self):
        self.assertIn("pool", self.loi_cua(lambda s: [f.pop("kind") for f in s["flows"] if f.get("kind") == "msg"]))

    def test_message_flow_khong_o_trong_mot_pool(self):
        self.assertIn("message", self.loi_cua(lambda s: s["flows"][0].update(kind="msg")))

    def test_nhanh_xor_phai_co_nhan(self):
        self.assertIn("nhãn", self.loi_cua(lambda s: [f.pop("label", None) for f in s["flows"] if f["from"] == "x"]))


class TestDfd(unittest.TestCase):
    def test_mau_ve_duoc(self):
        doc, loi, cb = run(v.MAU["dfd"])
        self.assertEqual((loi, cb), ([], []))

    def test_tac_nhan_khong_noi_thang_kho(self):
        spec = copy.deepcopy(v.MAU["dfd"])
        spec["flows"].append({"from": "kh", "to": "don", "label": "đơn"})
        self.assertIn("tiến trình", "\n".join(run(spec)[1]))

    def test_dong_thieu_ten_du_lieu_va_tien_trinh_thieu_dau_ra(self):
        spec = copy.deepcopy(v.MAU["dfd"])
        spec["flows"] = [{"from": "kh", "to": "p1"}]
        loi = "\n".join(run(spec)[1])
        self.assertIn("tên dữ liệu", loi)
        self.assertIn("không có dữ liệu ra", loi)


class TestThanhKichHoat(unittest.TestCase):
    def thanh(self, spec):
        return [c for c in cells(run(spec)[0]) if c.get("id", "").startswith("act_")]

    def test_moi_loi_goi_co_tra_ve_thi_co_thanh(self):
        spec = v.MAU["sequence"]
        ms = spec["messages"]
        self.assertEqual(len(self.thanh(spec)), sum(1 for m in ms if m.get("kind") == "return"))

    def test_tat_duoc(self):
        self.assertEqual(self.thanh(dict(v.MAU["sequence"], activation=False)), [])


if __name__ == "__main__":
    unittest.main()
