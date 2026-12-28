"""Test cho scripts/hoc-dem.py: lọc theo giờ từng tin, che bí mật, chỉ giữ đề xuất có câu gốc thật."""
import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("hoc_dem", ROOT / "scripts" / "hoc-dem.py")
hd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hd)


def ban_ghi(vai, noi_dung, gio, **them):
    return {"type": vai, "timestamp": gio, "message": {"role": vai, "content": noi_dung}, **them}


def luc(chuoi):
    return datetime.fromisoformat(chuoi).replace(tzinfo=timezone.utc)


class TestDocPhien(unittest.TestCase):
    def doc(self, ban_ghis, tu="2026-12-27T00:00:00", den="2026-12-28T00:00:00"):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.jsonl").write_text("\n".join(json.dumps(b) for b in ban_ghis) + "\nrác\n", encoding="utf-8")
            return hd.doc_tin(Path(d), luc(tu), luc(den))

    def test_loc_theo_gio_tung_tin_khong_theo_gio_file(self):
        tin = self.doc([ban_ghi("user", "tin hôm qua đây", "2026-12-26T23:00:00Z"),
                        ban_ghi("user", "tin hôm nay đây", "2026-12-27T01:00:00Z")])
        self.assertEqual([t["chu"] for t in tin], ["tin hôm nay đây"])

    def test_bo_ket_qua_cong_cu_tom_tat_va_nhac_he_thong(self):
        gio = "2026-12-27T01:00:00Z"
        tin = self.doc([
            ban_ghi("user", [{"type": "tool_result", "content": "PASSWORD=abc"}], gio),
            ban_ghi("user", "This session is being continued from a previous one", gio),
            ban_ghi("user", "<system-reminder>nhắc</system-reminder>", gio),
            ban_ghi("user", "<bash-input>export TOKEN=1</bash-input>", gio),
            ban_ghi("user", "tóm tắt", gio, isCompactSummary=True),
            ban_ghi("assistant", [{"type": "thinking", "thinking": "nghĩ"}, {"type": "text", "text": "đã sửa lỗi ở hook"}], gio),
        ])
        self.assertEqual([t["chu"] for t in tin], ["đã sửa lỗi ở hook"])

    def test_cat_khoi_dan(self):
        tin = self.doc([ban_ghi("user", 'xem giúp <pasted_content id="1">dữ liệu khách</pasted_content id="1"> nhé',
                                "2026-12-27T01:00:00Z")])
        self.assertNotIn("dữ liệu khách", tin[0]["chu"])


class TestDocAgy(unittest.TestCase):
    def test_chi_lay_phien_cua_du_an_va_bo_cong_cu_va_suy_nghi(self):
        dong = [
            {"type": "USER_INPUT", "created_at": "2026-12-27T01:00:00Z",
             "content": "<USER_REQUEST>sửa lỗi hook giúp</USER_REQUEST><ADDITIONAL_METADATA>x</ADDITIONAL_METADATA>"},
            {"type": "PLANNER_RESPONSE", "created_at": "2026-12-27T01:01:00Z", "thinking": "nghĩ thầm nhiều"},
            {"type": "PLANNER_RESPONSE", "created_at": "2026-12-27T01:02:00Z", "content": "đã sửa xong hook"},
            {"type": "GENERIC", "created_at": "2026-12-27T01:03:00Z", "content": "kết quả lệnh PASSWORD=1"},
        ]
        with tempfile.TemporaryDirectory() as d:
            goc = Path(d)
            (goc / "history.jsonl").write_text("\n".join(json.dumps(h) for h in [
                {"conversationId": "cua-ta", "workspace": "/du/an"},
                {"conversationId": "cua-khac", "workspace": "/du/khac"}]), encoding="utf-8")
            for phien in ("cua-ta", "cua-khac"):
                log = goc / "brain" / phien / ".system_generated" / "logs"
                log.mkdir(parents=True)
                (log / "transcript.jsonl").write_text("\n".join(json.dumps(x) for x in dong), encoding="utf-8")
            tin = hd.doc_tin_agy(goc, Path("/du/an"), luc("2026-12-27T00:00:00"), luc("2026-12-28T00:00:00"))
        self.assertEqual([(t["vai"], t["chu"]) for t in tin],
                         [("user", "sửa lỗi hook giúp"), ("assistant", "đã sửa xong hook")])


class TestCheBiMat(unittest.TestCase):
    def test_che_cac_dang_thuong_gap(self):
        mau = ["pass" + "word=Sup3rS3cret!", "mật khẩu là Abc@12345", "token: " + "glpat-" + "abcdefghijklmnopqrst",
               "Authorization: Bearer abc.def-ghi_jkl123456", "postgres://admin:hunter22@db:5432/x",
               "nguoi.dung@example.com", "sk-" + "ant-api03-" + "A" * 24,
               "-----BEGIN " + "PRIVATE KEY-----\nMIIabc\n-----END PRIVATE KEY-----", '"api_key": "k9f8d7s6a5"']
        bi_mat = ["Sup3rS3cret", "Abc@12345", "glpat-abc", "abc.def-ghi", "hunter22", "nguoi.dung@", "sk-ant-api03",
                  "MIIabc", "k9f8d7s6a5"]
        for chuoi, lo in zip(mau, bi_mat):
            with self.subTest(lo):
                self.assertNotIn(lo, hd.che(chuoi))

    def test_giu_nguyen_cau_binh_thuong(self):
        cau = "bỏ giới hạn số file trong AGENTS.md dòng 12 rồi chạy refresh.py"
        self.assertEqual(hd.che(cau), cau)


class TestLoVaDeXuat(unittest.TestCase):
    def test_chia_lo_theo_tran_va_moc_la_tin_cuoi_da_lay(self):
        tin = [{"gio": luc(f"2026-12-27T0{i}:00:00"), "vai": "user", "chu": "x" * 40} for i in range(1, 6)]
        lo, moc = hd.chia_lo(tin, tran=100, toi_da=2)
        self.assertEqual(len(lo), 2)
        self.assertEqual(moc, tin[len("".join(lo).split("[user]")) - 2]["gio"])
        self.assertLess(moc, tin[-1]["gio"])

    def test_chi_giu_de_xuat_co_trich_dan_that(self):
        tra_loi = 'Kết quả:\n[{"tieu_de":"A","noi_dung":"a","trich":"bỏ giới hạn số file"},' \
                  '{"tieu_de":"B","noi_dung":"b","trich":"câu bịa ra"}]'
        giu = hd.loc_de_xuat(tra_loi, "người dùng: bỏ giới hạn\n số file đi")
        self.assertEqual([d["tieu_de"] for d in giu], ["A"])

    def test_tra_loi_hong_thi_khong_co_de_xuat(self):
        self.assertIsNone(hd.loc_de_xuat("không phải json", "x"))


class TestTrungVaToken(unittest.TestCase):
    def test_bo_de_xuat_gan_trung_tieu_de_da_co(self):
        moi = [{"tieu_de": "Message commit tối đa 72 ký tự."}, {"tieu_de": "Test phải cô lập biến môi trường"}]
        giu = hd.loai_trung(moi + [moi[1]], ["message commit tối đa 72 ký tự"])
        self.assertEqual([d["tieu_de"] for d in giu], ["Test phải cô lập biến môi trường"])

    def test_lay_noi_dung_va_so_token(self):
        ra = json.dumps({"result": "[]", "total_cost_usd": 0.0123, "usage": {
            "input_tokens": 100, "cache_creation_input_tokens": 20, "cache_read_input_tokens": 3, "output_tokens": 7}})
        self.assertEqual(hd.doc_tra_loi(ra), ("[]", "token vào 123, ra 7, 0.012 USD"))
        self.assertEqual(hd.doc_tra_loi("hỏng"), (None, ""))


if __name__ == "__main__":
    unittest.main()
