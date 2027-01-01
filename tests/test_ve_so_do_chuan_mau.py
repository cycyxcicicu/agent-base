"""Chuẩn theo mẫu công ty: đen trắng, không tiêu đề trên hình, icon đúng hãng, ký hiệu tuần tự."""
import copy
import importlib.util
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


def arch(**them):
    base = {"type": "architecture",
            "nodes": [{"id": "a", "label": "Kho", "icon": "aws:s3", "col": 0, "row": 0},
                      {"id": "b", "label": "Dịch vụ", "shape": "component", "col": 2, "row": 0, "badge": "1"}],
            "edges": [{"from": "b", "to": "a", "label": "ghi"}]}
    base.update(them)
    return base


class TestMacDinhGon(unittest.TestCase):
    def test_khong_ve_tieu_de_va_ghi_chu(self):
        for kind in ("flow", "usecase", "erd", "sequence", "package"):
            doc, loi, _ = run(v.MAU[kind])
            values = [c.get("value") for c in cells(doc)]
            self.assertNotIn(v.MAU[kind]["title"], values, kind)
            self.assertNotIn(v.MAU[kind].get("note", "\0"), values, kind)

    def test_show_title_thi_ve(self):
        doc, _, _ = run(dict(v.MAU["flow"], show_title=True))
        self.assertIn(v.MAU["flow"]["title"], [c.get("value") for c in cells(doc)])

    def test_luu_do_va_lan_boi_mac_dinh_den_trang(self):
        mau_cam = ("#7c3aed", "#ea580c", "#dc2626", "#16a34a", "#2563eb", "#ede9fe", "#fee2e2", "#fff7ed", "#dbeafe")
        for kind in ("flow", "swimlane"):
            doc, _, _ = run(v.MAU[kind])
            style = " ".join(c.get("style", "") for c in cells(doc))
            self.assertEqual([m for m in mau_cam if m in style], [], kind)

    def test_plain_false_giu_mau(self):
        doc, _, _ = run(dict(v.MAU["flow"], plain=False))
        self.assertIn("#7c3aed", " ".join(c.get("style", "") for c in cells(doc)))


class TestArchitecture(unittest.TestCase):
    def test_icon_dung_thu_vien_cua_hang(self):
        doc, loi, _ = run(arch())
        self.assertEqual(loi, [])
        styles = {c.get("id"): c.get("style", "") for c in cells(doc)}
        self.assertIn("resIcon=mxgraph.aws4.s3", styles["node_a"])
        self.assertIn("shape=component", styles["node_b"])
        self.assertIn("1", [c.get("value") for c in cells(doc)])

    def test_icon_la_thi_bao_loi(self):
        spec = arch()
        spec["nodes"][0]["icon"] = "aws:khong_co"
        doc, loi, _ = run(spec)
        self.assertIsNone(doc)
        self.assertIn("aws:khong_co", loi[0])

    def test_tron_hai_hang_dam_may_thi_canh_bao(self):
        spec = arch()
        spec["nodes"][1] = {"id": "b", "label": "Cache", "icon": "azure:redis", "col": 2, "row": 0}
        _, loi, cb = run(spec)
        self.assertEqual(loi, [])
        self.assertTrue(any("aws" in c and "azure" in c for c in cb), cb)

    def test_loi_dau_vao(self):
        for spec in (arch(edges=[{"from": "a", "to": "x"}]),
                     arch(groups=[{"label": "G", "members": ["x"]}]),
                     arch(nodes=[{"id": "a", "label": "1", "col": 0, "row": 0}, {"id": "a", "label": "2", "col": 1, "row": 0}], edges=[])):
            doc, loi, _ = run(spec)
            self.assertIsNone(doc)
            self.assertTrue(loi)

    def test_duong_cat_qua_nut_thi_canh_bao(self):
        spec = arch()
        spec["nodes"].append({"id": "giua", "label": "Chắn", "col": 1, "row": 0})
        _, _, cb = run(spec)
        self.assertTrue(any("giua" in c for c in cb), cb)

    def test_khung_nhom_va_tat_ca_icon_co_style(self):
        doc, loi, _ = run(arch(groups=[{"label": "Đội AI", "members": ["a", "b"]}]))
        self.assertEqual(loi, [])
        self.assertIn("Đội AI", [c.get("value") for c in cells(doc)])
        for ten, ic in v.icons().items():
            self.assertTrue(ic["style"], ten)
            self.assertIn(":", ten)


class TestKyHieu(unittest.TestCase):
    def test_tuan_tu_co_dau_duong_doi_va_khung_loop(self):
        spec = {"type": "sequence",
                "participants": [{"id": "u", "name": "User", "kind": "actor"}, {"id": "a", "name": "Api", "kind": "control"}],
                "messages": [{"from": "u", "to": "a", "label": "gửi"}, {"from": "a", "to": "u", "kind": "return", "label": "ok"}],
                "frames": [{"label": "LOOP: mỗi link", "from": 1, "to": 2}]}
        doc, loi, _ = run(spec)
        self.assertEqual(loi, [])
        style = " ".join(c.get("style", "") for c in cells(doc))
        self.assertIn("shape=umlActor", style)
        self.assertIn("shape=umlControl", style)
        self.assertIn("shape=umlFrame", style)

    def test_khung_sai_so_thong_diep_thi_loi(self):
        spec = dict(v.MAU["sequence"], frames=[{"label": "LOOP", "from": 3, "to": 99}])
        doc, loi, _ = run(spec)
        self.assertIsNone(doc)

    def test_implements_net_dut(self):
        doc, _, _ = run(v.MAU["class"])
        impl = [c for c in cells(doc) if c.get("value") == "implements"][0]
        self.assertIn("dashed=1", impl.get("style"))

    def test_cham_giao_dien_noi_vao_hop(self):
        spec = copy.deepcopy(v.MAU["component"])
        doc, _, _ = v.RUNNERS["component"](spec)
        hop = {f"cmp_{c['id']}": (c["_x"], c["_x"] + c["_w"]) for c in spec["components"]}
        xs = {c.get("id"): int(c.find("mxGeometry").get("x")) + 2 for c in cells(doc)
              if c.get("vertex") == "1" and c.find("mxGeometry").get("width") == "4"}
        stick = [c for c in cells(doc) if c.get("id", "").startswith("stick_ord")][0]
        self.assertIn(xs[stick.get("source")], hop["cmp_ord"])


class TestDatTen(unittest.TestCase):
    """Mục 4.14: việc làm ghi động từ, trạng thái ghi tình trạng, quyết định là câu hỏi."""

    def soat(self, kind, **them):
        return v.check_names(kind, dict(them))

    def test_quyet_dinh_phai_la_cau_hoi(self):
        self.assertTrue(self.soat("activity", nodes=[{"id": "d", "kind": "dec", "label": "Còn hàng"}]))
        self.assertFalse(self.soat("activity", nodes=[{"id": "d", "kind": "dec", "label": "Còn hàng?"}]))

    def test_hanh_dong_va_use_case_khong_mo_dau_bang_danh_tu(self):
        self.assertTrue(self.soat("flow", nodes=[{"id": "p", "kind": "proc", "label": "Danh sách đơn"}]))
        self.assertTrue(self.soat("usecase", usecases=[{"id": "u", "label": "Màn hình lọc"}]))
        self.assertFalse(self.soat("usecase", usecases=[{"id": "u", "label": "Lọc đơn hàng"}]))

    def test_trang_thai_va_doi_tuong_khong_mo_dau_bang_dong_tu(self):
        self.assertTrue(self.soat("statemachine", states=[{"id": "s", "label": "Giao hàng"}]))
        self.assertFalse(self.soat("statemachine", states=[{"id": "s", "label": "Đang giao"}]))
        self.assertTrue(self.soat("sequence", participants=[{"id": "x", "name": "Xử lý đơn"}]))

    def test_thieu_nhan_va_loai_khong_soat(self):
        self.assertFalse(self.soat("activity", nodes=[{"id": "s", "kind": "start"}]))
        self.assertFalse(self.soat("erd", tables=[]))

    def test_mau_co_san_khong_bi_canh_bao(self):
        for kind, mau in v.MAU.items():
            self.assertEqual(v.check_names(kind, mau), [], kind)


if __name__ == "__main__":
    unittest.main()
