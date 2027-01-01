"""Test cho scripts/hoc-dem.py: lọc theo giờ từng tin, che bí mật, chỉ giữ đề xuất có câu gốc thật."""
import importlib.util
import json
import sys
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


sys.path.insert(0, str(ROOT / "scripts"))
import hoc_dem_soat as soat  # noqa: E402

GIO = "2026-12-27T01:00:00Z"
TU, DEN = luc("2026-12-27T00:00:00"), luc("2026-12-28T00:00:00")


def su_kien(loai, chi, phien="claude:a", phut=0):
    return {"gio": luc(f"2026-12-27T01:{phut:02d}:00"), "phien": phien, "loai": loai, "chi": chi}


class TestDocHanhDong(unittest.TestCase):
    def test_doc_ca_claude_subagent_va_agy(self):
        dung = {"input_tokens": 10, "cache_creation_input_tokens": 5, "output_tokens": 1, "cache_read_input_tokens": 999}
        goi = {"type": "assistant", "timestamp": GIO, "message": {"id": "m1", "usage": dung, "content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": "find . -name x"}}]}}
        phu = {"type": "assistant", "timestamp": GIO, "isSidechain": True, "message": {"id": "m2", "content": [
            {"type": "tool_use", "name": "Edit", "input": {"file_path": "/a/b.py"}}]}}
        agy = {"type": "PLANNER_RESPONSE", "created_at": GIO, "input_tokens": 7, "output_tokens": 2,
               "tool_calls": [{"name": "run_command", "args": {"CommandLine": '"cat a.py"'}}]}
        with tempfile.TemporaryDirectory() as d:
            claude = Path(d) / "claude"
            (claude / "abc" / "subagents").mkdir(parents=True)
            (claude / "abc.jsonl").write_text(json.dumps(goi) + "\n" + json.dumps(goi), encoding="utf-8")
            (claude / "abc" / "subagents" / "agent-z.jsonl").write_text(json.dumps(phu), encoding="utf-8")
            log = Path(d) / "agy.jsonl"
            log.write_text(json.dumps(agy), encoding="utf-8")
            ds, token = soat.doc_hanh_dong(claude, {"xyz": log}, TU, DEN, hd._chu_cua)
        self.assertEqual({(s["loai"], s["chi"]) for s in ds},
                         {("lenh", "find . -name x"), ("sua", "/a/b.py"), ("lenh", "cat a.py")})
        self.assertEqual(token["claude:abc"], 16)
        self.assertEqual(token["agy:xyz"], 9)


class TestLoiMayDem(unittest.TestCase):
    def ma(self, lenh):
        return [x["ma"] for x in soat.loi_may_dem([su_kien("lenh", lenh)])]

    def test_bat_lenh_cam(self):
        for lenh, ma in [("cd x && find . -name a", "lenh-cam"), ("cat scripts/a.py", "lenh-cam"),
                         ("grep -rn foo src", "lenh-cam"), ("grep foo a.java", "lenh-cam"),
                         ("python3 - <<'EOF'\nprint(1)\nEOF", "python-inline"), ("python3 -c 'print(1)'", "python-inline"),
                         ("sed -i '' s/a/b/ f", "sua-bang-sed"), ("git reset --hard", "git-cam")]:
            with self.subTest(lenh):
                self.assertIn(ma, self.ma(lenh))

    def test_khong_bat_oan(self):
        for lenh in ["ls | grep -i hoc", "grep foo PROJECT.md", "python3 scripts/a.py", "git status",
                     "cat <<'EOF' > f\nfind me\nEOF", "git commit -m 'bỏ find và cat'"]:
            with self.subTest(lenh):
                self.assertEqual(self.ma(lenh), [])

    def test_bao_xong_ma_khong_chay_test(self):
        sua = [su_kien("sua", "/a/b.py", phut=1), su_kien("noi", "Đã sửa xong.", phut=3)]
        self.assertEqual([x["ma"] for x in soat.loi_may_dem(sua)], ["bao-xong-khong-test"])
        co_test = sua + [su_kien("lenh", "python3 -m unittest tests.test_a", phut=2)]
        self.assertEqual(soat.loi_may_dem(co_test), [])
        nhap = [su_kien("sua", "/private/tmp/x/scratchpad/a.py", phut=1), su_kien("noi", "Đã sửa xong.", phut=3)]
        self.assertEqual(soat.loi_may_dem(nhap), [])


class TestLapVaBaoCao(unittest.TestCase):
    def test_viec_lap_tu_hai_lan(self):
        lenh = "python3 scripts/worktree-manager.py sync --quiet --x"
        ds = [su_kien("lenh", lenh), su_kien("lenh", lenh, "agy:b"), su_kien("lenh", "git status")]
        self.assertEqual(soat.viec_lap(ds), [(lenh, 2)])

    def test_dong_gui_model_co_nhan_phien_va_bo_de_bai_subagent_khoi_chat(self):
        ds = [su_kien("user", "sửa\n\nhộ", "claude:a"), su_kien("lenh", "ls", "claude:a"),
              su_kien("user", "đề bài của lead", "claude:a/agent-1"), su_kien("cong-cu", "Skill", "claude:a")]
        viec, chat = soat.dong_theo_phien(ds)
        self.assertEqual([d["chu"] for d in chat], ["claude:a: sửa hộ"])
        self.assertEqual([d["vai"] for d in viec], ["user", "lenh", "user"])

    def test_loi_lap_qua_dem_tinh_theo_ngay_khac_nhau(self):
        with tempfile.TemporaryDirectory() as d:
            so = Path(d) / "so.jsonl"
            self.assertEqual(soat.lap_qua_dem(so, "2026-12-27", ["lenh-cam"]), {})
            self.assertEqual(soat.lap_qua_dem(so, "2026-12-27", ["lenh-cam"]), {})
            self.assertEqual(soat.lap_qua_dem(so, "2026-12-28", ["lenh-cam", "git-cam"]), {"lenh-cam": 2})

    def test_chay_tung_buoc_mot_buoc_hong_van_giu_buoc_khac(self):
        def goi(doan, luat):
            if "sửa hoặc nhắc lại" in luat:
                return None
            return '[{"tieu_de":"T","noi_dung":"n","muc":"cao","trich":"chưa chạy test"},' \
                   '{"tieu_de":"bịa","noi_dung":"n","muc":"cao","trich":"không có trong nguồn"}]'
        phat_hien, ghi_chu = soat.chay_buoc(["[user] sao chưa chạy test"], ["a: lệnh: ls"], "", goi, hd.loc_de_xuat,
                                           lambda: True)
        self.assertEqual({p["tieu_de"] for p in phat_hien}, {"T"})
        self.assertTrue(any("lỗi" in g for g in ghi_chu))

    def test_het_tien_thi_dung_goi(self):
        phat_hien, ghi_chu = soat.chay_buoc(["x"], ["y"], "", lambda *a: self.fail("không được gọi"),
                                           hd.loc_de_xuat, lambda: False)
        self.assertEqual(phat_hien, [])
        self.assertTrue(any("trần chi phí" in g for g in ghi_chu))
