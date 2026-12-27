#!/usr/bin/env python3
"""tests/test_agy_giao.py

scripts/agy-giao.py: chọn model agy theo tầng, từ chối model cấm / vai Trunk, dry-run không chạy cầu nối,
bộ giải protobuf trên .db tổng hợp, đọc chỉ đọc, không đọc được -> "khong-doc-duoc" mà không fail lượt.
Không chạy agy thật, không chạy cầu nối thật.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "agy-giao.py"
BANG = json.loads((ROOT / "agents" / "model-theo-tang.json").read_text(encoding="utf-8"))
_STATE_DIR = tempfile.TemporaryDirectory()
# Hook thật chạy với --root ROOT: chuyển nhật ký vi phạm sang thư mục tạm, không ghi vào .local thật.
HOOK_ENV = {**os.environ, "AGENT_BASE_STATE_DIR": _STATE_DIR.name}


def _load():
    spec = importlib.util.spec_from_file_location("agy_giao_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def _ld(num: int, payload: bytes) -> bytes:
    return _varint((num << 3) | 2) + _varint(len(payload)) + payload


def _vi(num: int, value: int) -> bytes:
    return _varint(num << 3) + _varint(value)


def blob(model: str, usage: tuple[int, int, int] = (0, 0, 0), noi_dung: str = "") -> bytes:
    """Protobuf tổng hợp: trường 1 = {1: nội dung, 4: {2,3,5: số}, 19: tên model}."""
    usage_msg = _vi(2, usage[0]) + _vi(3, usage[1]) + _vi(5, usage[2])
    inner = _ld(1, noi_dung.encode()) + _ld(4, usage_msg) + _ld(19, model.encode())
    return _ld(1, inner)


def tao_db(path: Path, blobs: list[bytes]) -> None:
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE gen_metadata (id INTEGER PRIMARY KEY, data BLOB)")
    con.executemany("INSERT INTO gen_metadata (data) VALUES (?)", [(b,) for b in blobs])
    con.commit()
    con.close()


class TestChonModel(unittest.TestCase):
    def setUp(self) -> None:
        self.g = _load()

    def test_theo_tang_chi_dinh(self) -> None:
        for tier in ("strong", "standard", "fast"):
            self.assertEqual(self.g.chon_model(ROOT, tier=tier), (tier, BANG["agy"][tier]["model"]))

    def test_theo_vai_dung_model_tier_cua_vai(self) -> None:
        tier, model = self.g.chon_model(ROOT, vai="dev")
        self.assertIn(tier, ("strong", "standard", "fast"))
        self.assertEqual(model, BANG["agy"][tier]["model"])

    def test_vai_trunk_bi_tu_choi(self) -> None:
        for vai in ("dba", "devops", "sre", "security"):
            with self.assertRaises(self.g.GiaoLoi, msg=vai):
                self.g.chon_model(ROOT, vai=vai)

    def test_researcher_duoc_giao(self) -> None:
        self.assertIn(self.g.chon_model(ROOT, vai="researcher")[0], ("strong", "standard", "fast"))

    def test_thieu_vai_va_tier(self) -> None:
        with self.assertRaises(self.g.GiaoLoi):
            self.g.chon_model(ROOT)

    def test_tier_la_bi_tu_choi(self) -> None:
        with self.assertRaises(self.g.GiaoLoi):
            self.g.chon_model(ROOT, tier="ultra")

    def _root_voi_bang(self, sua) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        bang = json.loads(json.dumps(BANG))
        sua(bang)
        (tmp / "agents").mkdir()
        (tmp / "agents" / "model-theo-tang.json").write_text(json.dumps(bang), encoding="utf-8")
        return tmp

    def test_id_model_sai_mau_bi_tu_choi(self) -> None:
        root = self._root_voi_bang(lambda b: b["agy"]["fast"].__setitem__("model", "llama-9; rm -rf"))
        with self.assertRaises(self.g.GiaoLoi):
            self.g.chon_model(root, tier="fast")

    def test_id_model_cam_bi_tu_choi(self) -> None:
        root = self._root_voi_bang(lambda b: b["agy"]["fast"].__setitem__("model", "gemini-fable-low"))
        with self.assertRaises(self.g.GiaoLoi):
            self.g.chon_model(root, tier="fast")

    def test_thieu_bang_bi_tu_choi(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        with self.assertRaises(self.g.GiaoLoi):
            self.g.chon_model(tmp, tier="fast")


class TestProtobuf(unittest.TestCase):
    def setUp(self) -> None:
        self.g = _load()

    def test_giai_truong_co_ban(self) -> None:
        buf = _vi(1, 300) + _ld(2, b"abc")
        self.assertEqual(self.g.giai_protobuf(buf), [(1, 0, 300), (2, 2, b"abc")])

    def test_buffer_hong_khong_nem_loi(self) -> None:
        self.assertEqual(self.g.giai_protobuf(b"\x0a\xff\xff"), [])

    def test_trich_model_va_usage(self) -> None:
        info = self.g.trich_gen_metadata(blob("gemini-4-argon", (10, 20, 30)))
        self.assertEqual(info["model"], "gemini-4-argon")
        self.assertEqual(info["usage"], {2: 10, 3: 20, 5: 30})

    def test_ten_model_la_bi_bo_qua(self) -> None:
        self.assertIsNone(self.g.trich_gen_metadata(blob("rac thai co dau cach\n"))["model"])


class TestDocDb(unittest.TestCase):
    def setUp(self) -> None:
        self.g = _load()
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.db = self.tmp / "sess-1.db"

    def test_doc_model_thuc_te(self) -> None:
        tao_db(self.db, [blob("gemini-4-argon", (5, 6, 7)), blob("gemini-4-argon", (1, 1, 1))])
        kq = self.g.doc_db_phien(self.db)
        self.assertEqual(kq["models"], ["gemini-4-argon"])
        self.assertEqual(kq["usage"], {2: 6, 3: 7, 5: 8})

    def test_doc_chi_doc_khong_ghi(self) -> None:
        tao_db(self.db, [blob("gemini-4-argon")])
        truoc = hashlib.sha256(self.db.read_bytes()).hexdigest()
        self.g.doc_db_phien(self.db)
        self.assertEqual(hashlib.sha256(self.db.read_bytes()).hexdigest(), truoc)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["sess-1.db"])
        con = self.g.mo_db_chi_doc(self.db)
        self.addCleanup(con.close)
        with self.assertRaises(sqlite3.OperationalError):
            con.execute("INSERT INTO gen_metadata (data) VALUES (x'00')")

    def test_khong_doc_duoc_tra_none(self) -> None:
        self.assertIsNone(self.g.doc_db_phien(self.tmp / "khong-co.db"))
        (self.tmp / "hong.db").write_bytes(b"khong phai sqlite")
        self.assertIsNone(self.g.doc_db_phien(self.tmp / "hong.db"))

    def test_session_id_la_khong_duoc_dung_lam_duong_dan(self) -> None:
        self.assertIsNone(self.g.duong_dan_db("../../etc/passwd", self.tmp))
        self.assertEqual(self.g.duong_dan_db("sess-1", self.tmp), self.tmp / "sess-1.db")


class TestMain(unittest.TestCase):
    def setUp(self) -> None:
        self.g = _load()
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.brief = self.tmp / "brief.md"
        self.brief.write_text("viet tai lieu", encoding="utf-8")
        self.report = self.tmp / "bao-cao.md"
        self.report.write_text("# bao cao goc\n", encoding="utf-8")
        self.db_dir = self.tmp / "conv"
        self.db_dir.mkdir()
        self.g.DB_DIR = self.db_dir
        self.g.doc_phien_ban_agy = lambda: "agy 9.9.9"
        self.cap = self.tmp / "argv.json"

    def _gia_cau_noi(self, status_line: str, code: int = 0) -> None:
        script = self.tmp / "fake_bridge.py"
        script.write_text(
            "import json, sys\n"
            f"open({str(self.cap)!r}, 'w').write(json.dumps(sys.argv[1:]))\n"
            "print('bat dau', flush=True)\n"
            f"print({status_line!r}, flush=True)\n"
            "print('FILES: 0 changed []', flush=True)\n"
            f"print({'REPORT: ' + str(self.report)!r}, flush=True)\n"
            f"sys.exit({code})\n", encoding="utf-8")
        self.g.BRIDGE = script

    def _chay(self, *extra: str) -> tuple[int, str]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.g.main(["--tier", "fast", "--task-file", str(self.brief), "--dir", str(self.tmp), *extra])
        return code, buf.getvalue()

    def test_dry_run_khong_chay_cau_noi(self) -> None:
        self.g.BRIDGE = self.tmp / "khong-ton-tai.py"
        code, out = self._chay("--dry-run")
        self.assertEqual(code, 0)
        plan = json.loads(out.strip().splitlines()[-1])
        self.assertEqual(plan["model"], BANG["agy"]["fast"]["model"])
        self.assertIn("--model", plan["argv"])
        self.assertFalse(self.cap.exists())

    def test_vai_trunk_tu_choi_voi_ma_thoat_khac_0(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            code = self.g.main(["--vai", "dba", "--task-file", str(self.brief), "--dir", str(self.tmp)])
        self.assertNotEqual(code, 0)

    def test_chay_giu_ba_dong_va_ma_thoat_ghi_them_model(self) -> None:
        tao_db(self.db_dir / "sess-1.db", [blob("gemini-4-argon", (1, 2, 3), noi_dung="NOI-DUNG-BI-MAT-HOI-THOAI")])
        self._gia_cau_noi("STATUS: ok session=sess-1 tokens=777 denied=0", code=0)
        code, out = self._chay("--allow-write", "a.md", "--allow-write", "b.md", "--worktree", "--seed", "s.md")
        self.assertEqual(code, 0)
        dong = out.splitlines()
        self.assertTrue(any(x.startswith("EVENT ") for x in dong))
        self.assertIn("STATUS: ok session=sess-1 tokens=777 denied=0", dong)
        self.assertIn("FILES: 0 changed []", dong)
        self.assertIn(f"REPORT: {self.report}", dong)
        self.assertIn(f"MODEL: yeu_cau={BANG['agy']['fast']['model']} thuc_te=gemini-4-argon", dong)
        self.assertNotIn("NOI-DUNG-BI-MAT", out)
        argv = json.loads(self.cap.read_text(encoding="utf-8"))
        self.assertEqual(argv[0], "run")
        self.assertEqual(argv[argv.index("--model") + 1], BANG["agy"]["fast"]["model"])
        self.assertEqual(argv.count("--allow-write"), 2)
        self.assertIn("--worktree", argv)
        text = self.report.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# bao cao goc\n"))
        self.assertIn("gemini-4-argon", text)
        self.assertIn("agy 9.9.9", text)
        self.assertIn("tham khảo", text)
        self.assertNotIn("NOI-DUNG-BI-MAT", text)

    def test_vai_duoc_chen_vao_brief_va_xoa_file_tam(self) -> None:
        self._gia_cau_noi("STATUS: ok session=khong-co tokens=5 denied=0")
        script = self.g.BRIDGE
        noi_dung = self.tmp / "noi-dung.md"
        script.write_text(script.read_text(encoding="utf-8").replace(
            "print('bat dau', flush=True)\n",
            f"a = sys.argv; open({str(noi_dung)!r}, 'w').write(open(a[a.index('--task-file') + 1]).read())\n"), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            code = self.g.main(["--vai", "researcher", "--task-file", str(self.brief), "--dir", str(self.tmp)])
        self.assertEqual(code, 0)
        gui = noi_dung.read_text(encoding="utf-8")
        self.assertIn("Vai của bạn trong lượt này: researcher", gui)
        self.assertIn("KHÔNG đưa tên dự án", gui)
        self.assertIn("viet tai lieu", gui)
        self.assertEqual(sorted(p.name for p in self.tmp.glob("brief*.md")), ["brief.md"])

    def test_khong_doc_duoc_db_khong_lam_fail(self) -> None:
        self._gia_cau_noi("STATUS: ok session=khong-co tokens=5 denied=0", code=0)
        code, out = self._chay()
        self.assertEqual(code, 0)
        self.assertIn(f"MODEL: yeu_cau={BANG['agy']['fast']['model']} thuc_te=khong-doc-duoc", out.splitlines())
        self.assertIn("khong-doc-duoc", self.report.read_text(encoding="utf-8"))

    def test_ma_thoat_cau_noi_duoc_giu(self) -> None:
        self._gia_cau_noi("STATUS: fail session=none tokens=0 denied=0", code=2)
        code, out = self._chay()
        self.assertEqual(code, 2)
        self.assertIn("STATUS: fail session=none tokens=0 denied=0", out.splitlines())


class TestQuyenExecutorAgy(unittest.TestCase):
    """Hook ép quyền phải nhận agent_type=agy là executor: chỉ chạy được lệnh giao việc, không sửa file."""

    def _hook(self, tool: str, tool_input: dict) -> dict | None:
        import subprocess
        payload = {"hook_event_name": "PreToolUse", "tool_name": tool, "agent_type": "agy", "tool_input": tool_input}
        res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "ep-quyen-theo-vai.py"), "--config",
             str(ROOT / "agents" / "quyen-theo-vai.json"), "--root", str(ROOT), "--default-role", "lead", "--enforce"],
            input=json.dumps(payload), text=True, capture_output=True, check=False, env=HOOK_ENV)
        return json.loads(res.stdout)["hookSpecificOutput"] if res.stdout.strip() else None

    def test_lenh_giao_viec_duoc_phep(self) -> None:
        cmd = "python3 scripts/agy-giao.py --tier fast --task-file /tmp/b.md --dir /tmp/x --dry-run"
        self.assertIsNone(self._hook("Bash", {"command": cmd}))

    def test_cac_dang_duong_dan_chinh_thuc_duoc_phep(self) -> None:
        for cmd in ("python3 scripts/agy-giao.py --tier fast --dry-run",
                    "python3 ~/Documents/agent-base/scripts/agy-giao.py --tier fast",
                    "python3 scripts/agy-giao.py --vai dev --task-file docs/x.md --dir .",
                    "python3 scripts/agy-giao.py --tier standard --dry-run --task-file docs/notes/inbox/x.md --dir .",
                    "python3 $HOME/Documents/agent-base/scripts/agy-giao.py --vai qa --task-file b.md --dir ."):
            self.assertIsNone(self._hook("Bash", {"command": cmd}), cmd)

    def test_chuoi_tan_cong_reviewer_bi_hook_that_chan(self) -> None:
        for cmd in ('python3 -Ic "__import__(\'os\').system(\'id\')" /x/scripts/agy-giao.py y',
                    'python3 -c"x" scripts/agy-giao.py',
                    "python3 -m timeit -s 'x' /scripts/agy-giao.py y",
                    "python3 -m pip install x /scripts/agy-giao.py y",
                    "python3 /tmp/evil/scripts/agy-giao.py x",
                    "python3 ../../tmp/evil/scripts/agy-giao.py x",
                    "python3 evil.py scripts/agy-giao.py x",
                    "python3 scripts/agy-giao.py x ; rm -rf y",
                    "python3 scripts/agy-giao.py x | tee CLAUDE.md",
                    "python3 scripts/agy-giao.py --dir $(id)",
                    'bash -c "x"',
                    "python3 scripts/../evil.py"):
            out = self._hook("Bash", {"command": cmd})
            self.assertIsNotNone(out, cmd)
            self.assertEqual(out["permissionDecision"], "deny", cmd)

    def test_lach_qua_mau_agy_giao_bi_chan(self) -> None:
        for cmd in ('python3 -c "import os" agy-giao.py', "python3 evil.py agy-giao.py",
                    "python3 scripts/agy-giao.py x && rm -rf y", "python3 scripts/agy-giao.py $(id)",
                    "python3 scripts/agy-giao.py `id`", "python3 scripts/agy-giao.py x > out.txt",
                    "python3 evil.py scripts/agy-giao.py x", "python3 evil.py /scripts/agy-giao.py x",
                    "python3 scripts/agy-giao.py x; rm y"):
            out = self._hook("Bash", {"command": cmd})
            self.assertIsNotNone(out, cmd)
            self.assertEqual(out["permissionDecision"], "deny", cmd)

    def test_lenh_khac_va_sua_file_bi_chan(self) -> None:
        for tool, ti in (("Bash", {"command": "rm -f x"}), ("Bash", {"command": "python3 scripts/merge-gate.py --branch x"}),
                         ("Bash", {"command": "python3 scripts/agy-giao.py --tier fast && rm x"}),
                         ("Edit", {"file_path": str(ROOT / "docs" / "a.md")})):
            out = self._hook(tool, ti)
            self.assertIsNotNone(out, (tool, ti))
            self.assertEqual(out["permissionDecision"], "deny", (tool, ti))


class TestChuanHoaVai(unittest.TestCase):
    def setUp(self) -> None:
        self.g = _load()

    def test_vai_viet_hoa_hoac_thua_khoang_trang_van_la_trunk(self) -> None:
        for vai in ("DBA", " dba ", "Security"):
            with self.assertRaises(self.g.GiaoLoi, msg=vai):
                self.g.chon_model(ROOT, vai=vai)

    def test_vai_sai_mau_bi_tu_choi(self) -> None:
        for vai in ("../x", "a/b", "dev;rm", "dev x"):
            with self.assertRaises(self.g.GiaoLoi, msg=vai):
                self.g.chon_model(ROOT, vai=vai)

    def test_vai_hop_le_sau_chuan_hoa(self) -> None:
        self.assertEqual(self.g.chon_model(ROOT, vai=" Dev ")[0], self.g.chon_model(ROOT, vai="dev")[0])

    def test_help_noi_ro_tier_khong_kiem_trunk(self) -> None:
        import subprocess
        res = subprocess.run([sys.executable, str(SCRIPT), "--help"], text=True, capture_output=True, check=False)
        self.assertIn("Trunk", res.stdout)


class TestKiemThamSo(unittest.TestCase):
    def setUp(self) -> None:
        self.g = _load()
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.brief = self.tmp / "brief.md"
        self.brief.write_text("x", encoding="utf-8")
        self.g.BRIDGE = self.tmp / "khong-chay.py"  # bridge không được chạy khi bị từ chối

    def _main(self, *extra: str, brief: Path | None = None, dir_: Path | None = None) -> tuple[int, str]:
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = self.g.main(["--tier", "fast", "--task-file", str(brief or self.brief),
                                "--dir", str(dir_ or self.tmp), "--dry-run", *extra])
        return code, err.getvalue()

    def test_hop_le_qua(self) -> None:
        self.assertEqual(self._main("--allow-write", "docs/a.md")[0], 0)

    def test_allow_write_ngoai_dir_bi_tu_choi(self) -> None:
        for p in ("../x.md", "/etc/hosts", "docs/../../x.md"):
            code, err = self._main("--allow-write", p)
            self.assertEqual(code, 1, p)
            self.assertIn("allow-write", err)

    def test_allow_write_glob_bi_tu_choi(self) -> None:
        for p in ("docs/*.md", "a?.md", "d[0].md"):
            self.assertEqual(self._main("--allow-write", p)[0], 1, p)

    def test_allow_write_file_chinh_sach_bi_tu_choi(self) -> None:
        for p in ("AGENTS.md", "agents/quyen-theo-vai.json", "AGENTS.MD", "./scripts/ep-quyen-theo-vai.py",
                  "docs/../agents/vung-tri-thuc.json", ".agents/hooks.json"):
            code, err = self._main("--allow-write", p)
            self.assertEqual(code, 1, p)
            self.assertIn("chính sách", err)

    def test_file_chinh_sach_tinh_theo_root_repo_khi_dir_la_thu_muc_con(self) -> None:
        code, err = self._main("--allow-write", "ep-quyen-theo-vai.py", dir_=ROOT / "scripts", brief=ROOT / "scripts" / "README.md")
        self.assertEqual(code, 1)
        self.assertIn("chính sách", err)

    def test_dry_run_truyen_duong_dan_da_resolve(self) -> None:
        (self.tmp / "docs").mkdir()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.g.main(["--tier", "fast", "--task-file", "./docs/../brief.md", "--dir", str(self.tmp) + "/.",
                                "--allow-write", "docs/../a.md", "--dry-run"])
        self.assertEqual(code, 0)
        argv = json.loads(buf.getvalue().strip().splitlines()[-1])["argv"]
        self.assertEqual(argv[argv.index("--dir") + 1], str(self.tmp))
        self.assertEqual(argv[argv.index("--task-file") + 1], str(self.brief))
        self.assertEqual(argv[argv.index("--allow-write") + 1], str(self.tmp / "a.md"))

    def test_allow_write_file_bi_mat_bi_tu_choi(self) -> None:
        for p in (".env", ".env.local", "k/server.pem", "a.key", "id_rsa", "x/my-credentials.json"):
            self.assertEqual(self._main("--allow-write", p)[0], 1, p)

    def test_task_file_phai_la_md_trong_dir(self) -> None:
        ngoai = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, ngoai, True)
        (ngoai / "b.md").write_text("x", encoding="utf-8")
        (self.tmp / "b.txt").write_text("x", encoding="utf-8")
        (self.tmp / ".env.md").write_text("x", encoding="utf-8")
        for b in (ngoai / "b.md", self.tmp / "b.txt", self.tmp / ".env.md", self.tmp / "khong-co.md"):
            code, err = self._main(brief=b)
            self.assertEqual(code, 1, str(b))
            self.assertIn("task-file", err)

    def test_task_file_duoi_inbox_hop_le_duoc_phep(self) -> None:
        hop = self.tmp / "docs" / "notes" / "inbox" / "T-1"
        hop.mkdir(parents=True)
        (hop / "brief.md").write_text("x", encoding="utf-8")
        self.assertEqual(self._main(brief=hop / "brief.md")[0], 0)

    def test_dir_phai_ton_tai_va_la_thu_muc(self) -> None:
        for d in (self.tmp / "khong-co", self.brief):
            code, err = self._main(dir_=d)
            self.assertEqual(code, 1, str(d))
            self.assertIn("--dir", err)

    def test_vi_pham_khong_chay_cau_noi(self) -> None:
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = self.g.main(["--tier", "fast", "--task-file", str(self.brief), "--dir", str(self.tmp),
                                "--allow-write", "AGENTS.md"])
        self.assertEqual(code, 1)  # BRIDGE trỏ file không tồn tại: nếu chạy sẽ ném lỗi khác


class TestProtobufCucLon(unittest.TestCase):
    def test_length_delimited_cuc_lon_khong_treo_khong_memoryerror(self) -> None:
        g = _load()
        buf = _varint((1 << 3) | 2) + _varint(1 << 62) + b"abc"
        self.assertEqual(g.giai_protobuf(buf), [])
        self.assertEqual(g.trich_gen_metadata(buf), {"model": None, "usage": {}})
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        tao_db(tmp / "s.db", [buf])
        self.assertIsNone(g.doc_db_phien(tmp / "s.db"))


class TestVungTriThucExecutor(unittest.TestCase):
    def _hook(self, agent: str, path: str) -> dict | None:
        import subprocess
        payload = {"hook_event_name": "PreToolUse", "tool_name": "Read", "agent_type": agent,
                   "tool_input": {"file_path": path}}
        res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "kiem-vung-tri-thuc.py"), "--config",
             str(ROOT / "agents" / "quyen-theo-vai.json"), "--vung", str(ROOT / "agents" / "vung-tri-thuc.json"),
             "--root", str(ROOT), "--role-file", str(ROOT / ".khong-co-vai"), "--enforce"],
            input=json.dumps(payload), text=True, capture_output=True, check=False, env=HOOK_ENV)
        return json.loads(res.stdout)["hookSpecificOutput"] if res.stdout.strip() else None

    def test_agy_bi_chan_doc_vung_tri_thuc(self) -> None:
        out = self._hook("agy", "agents/knowledge/srs/x.md")
        self.assertIsNotNone(out)
        self.assertEqual(out["permissionDecision"], "deny")

    def test_agy_van_doc_duoc_vung_chung(self) -> None:
        self.assertIsNone(self._hook("agy", "agents/knowledge/README.md"))

    def test_vai_thuong_khong_doi(self) -> None:
        self.assertIsNone(self._hook("lead", "agents/knowledge/srs/x.md"))
        out = self._hook("devops", "agents/knowledge/srs/x.md")
        self.assertIsNotNone(out)
        self.assertEqual(out["permissionDecision"], "deny")


class TestExecutorSinh(unittest.TestCase):
    def test_file_sinh_agy_la_tang_re_nhat_va_chi_bash_giao_viec(self) -> None:
        text = (ROOT / ".claude" / "agents" / "agy.md").read_text(encoding="utf-8")
        head = text.split("\n---", 1)[0]
        self.assertIn("name: agy", head)
        self.assertIn("model: haiku", head)
        self.assertIn("effort: medium", head)
        tools = head.split("tools:", 1)[1].splitlines()[0]
        self.assertIn("Bash", tools)
        for cam in ("Edit", "Write", "WebFetch", "WebSearch"):
            self.assertNotIn(cam, tools)
        self.assertIn("agy-giao.py", text)


if __name__ == "__main__":
    unittest.main()
