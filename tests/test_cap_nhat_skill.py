"""Test phân loại file của scripts/cap-nhat-skill.py."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cap_nhat_skill", Path(__file__).resolve().parent.parent / "scripts" / "cap-nhat-skill.py")
cns = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cns)


class TestPhanLoai(unittest.TestCase):
    def test_phan_loai_bon_truong_hop(self):
        cu = {cns.ma_blob(b"ban cu\n")}
        self.assertEqual(cns.phan_loai(b"ban moi\r\n", b"ban moi\n", cu), "moi")
        self.assertEqual(cns.phan_loai(b"ban cu\r\n", b"ban moi\n", cu), "cu")
        self.assertEqual(cns.phan_loai(b"sua tay\n", b"ban moi\n", cu), "sua")
        self.assertEqual(cns.phan_loai(b"cua du an\n", None, cu), "rieng")

    def test_file_nguon_da_bo_khong_tinh_la_cap_nhat(self):
        with tempfile.TemporaryDirectory() as tam:
            cai, nguon = Path(tam, "cai"), Path(tam, "nguon")
            cai.mkdir()
            nguon.mkdir()
            (cai / "bo.md").write_bytes(b"ban cu\n")
            (nguon / "them.md").write_bytes(b"x\n")
            kq = cns.xet_skill(cai, nguon, {cns.ma_blob(b"ban cu\n")})
        self.assertEqual((kq["cu"], kq["rieng"], kq["them"]), ([], ["bo.md"], ["them.md"]))


if __name__ == "__main__":
    unittest.main()
