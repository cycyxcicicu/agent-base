#!/usr/bin/env python3
"""test_doi_agent.py

Bộ kiểm thử tự động cho G33 (dieu-phoi.py, nhat-ky-doi.py).
Mọi test đều đặt AGENT_BASE_STATE_DIR vào thư mục tạm (TemporaryDirectory),
không ghi bất kỳ tệp nào ra ngoài thư mục tạm.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# ==============================================================================
# CẤU HÌNH ĐƯỜNG DẪN NẠP SCRIPT
# Khi chép test này sang `agent-base/tests/test_doi_agent.py` và các script sang
# `agent-base/scripts/`, chỉ cần đổi SCRIPTS_DIR thành:
#   SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
# ==============================================================================
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def _nap_module(ten_module: str, ten_file: str):
    """Nạp động module Python từ SCRIPTS_DIR."""
    duong_dan = SCRIPTS_DIR / ten_file
    spec = importlib.util.spec_from_file_location(ten_module, duong_dan)
    if spec is None or spec.loader is None:
        raise ImportError(f"Không nạp được module từ {duong_dan}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _tim_config_dir() -> Path:
    """Tìm thư mục chứa quyen-theo-vai.json và vung-tri-thuc.json."""
    here = Path(__file__).resolve().parent
    for cand in (
        here / ".." / "G31",
        here.parent / "agents",
        Path.home() / "Documents" / "agent-base" / "agents",
    ):
        p = cand.resolve()
        if (p / "quyen-theo-vai.json").is_file():
            return p
    raise FileNotFoundError("Không tìm thấy quyen-theo-vai.json để chạy test")


def _tim_hoi_vai_script() -> Path:
    """Tìm hoi-vai.py ở G31 lân cận hoặc agent-base/scripts."""
    here = Path(__file__).resolve().parent
    for cand in (
        here / ".." / "G31" / "hoi-vai.py",
        here.parent / "scripts" / "hoi-vai.py",
        Path.home() / "Documents" / "agent-base" / "scripts" / "hoi-vai.py",
    ):
        p = cand.resolve()
        if p.is_file():
            return p
    raise FileNotFoundError("Không tìm thấy hoi-vai.py")


class TestDoiAgent(unittest.TestCase):
    """Kiểm thử điều phối đội agent và tổng hợp nhật ký đội."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.dieu_phoi = _nap_module("dieu_phoi", "dieu-phoi.py")
        cls.nhat_ky = _nap_module("nhat_ky_doi", "nhat-ky-doi.py")
        cls.config_dir = _tim_config_dir()
        cls.policy_quyen = json.loads(
            (cls.config_dir / "quyen-theo-vai.json").read_text(encoding="utf-8")
        )
        cls.hoi_vai_script = _tim_hoi_vai_script()

    def test_so_file_khong_quyet_dinh_co_viec(self) -> None:
        co, _ = self.dieu_phoi.chon_co_viec("Thêm endpoint API xuất báo cáo, chỉ sửa 2 file")
        self.assertEqual(co, "vua")

    def test_1_phan_co_va_chon_vai_cho_6_viec_that(self) -> None:
        """Phủ ít nhất 6 mô tả việc thật của dự án (tham chiếu tasks/BOARD.md và quy trình)."""
        cac_viec = [
            # 1. Việc nhỏ cục bộ (1 file)
            (
                "Sửa lỗi nhỏ kiểm tra chuỗi rỗng trong hàm normalize_payload (1 file)",
                "nho",
                ["dev"],
            ),
            # 2. Việc nhỏ sửa nhãn tài liệu
            (
                "Cập nhật nhãn và sửa lỗi chính tả typo trong tài liệu hướng dẫn",
                "nho",
                ["writer"],
            ),
            # 3. Việc vừa: REST API + test một phân hệ
            (
                "Thêm endpoint REST API tra cứu trạng thái hóa đơn đầu vào và viết test",
                "vua",
                ["ba", "architect", "dev", "reviewer", "qa"],
            ),
            # 4. Việc vừa: tối ưu UI component
            (
                "Bổ sung bộ lọc theo ngày cho màn hình danh sách tờ khai và kiểm thử",
                "vua",
                ["ba", "architect", "dev", "reviewer", "qa"],
            ),
            # 5. Việc lớn: Crawler Jina đa năng (tham chiếu T-02 trong BOARD.md)
            (
                "Thiết kế tổng thể và xây dựng engine crawler Jina đa năng kèm tải ảnh và nghiệm thu hệ thống",
                "lon",
                ["product", "ba", "analyst", "researcher", "architect", "dev", "reviewer", "qa"],
            ),
            # 6. Việc lớn: Knowledge Graph 2.0 + bảo mật + migration (tham chiếu T-06, T-07)
            (
                "Thiết kế kiến trúc Knowledge Graph 2.0 phân vùng RBAC, bảo mật token và Liquibase migration zero-downtime",
                "lon",
                ["product", "ba", "analyst", "architect", "dba", "ai-eng", "dev", "reviewer", "qa", "security"],
            ),
        ]

        roles_cfg = self.policy_quyen["roles"]
        for mo_ta, co_ky_vong, vai_bat_buoc in cac_viec:
            with self.subTest(mo_ta=mo_ta):
                co_thuc, _ = self.dieu_phoi.chon_co_viec(mo_ta)
                self.assertEqual(co_thuc, co_ky_vong)
                ds_vai = self.dieu_phoi.chon_danh_sach_vai(co_thuc, mo_ta, roles_cfg)
                if co_ky_vong == "nho":
                    self.assertEqual(len(ds_vai), 1)
                for v in vai_bat_buoc:
                    self.assertIn(v, ds_vai)

    def test_2_khoi_doi_viec_dung_dinh_dang(self) -> None:
        """Khối ## Đội việc (tự sinh) đủ các phần bắt buộc và lời nhắc mẫu."""
        ke_hoach = self.dieu_phoi.tao_ke_hoach_doi(
            mo_ta="Thêm endpoint REST API xuất báo cáo đối soát hóa đơn",
            co_chi_dinh="vua",
            task_id="T-88",
            policy_quyen=self.policy_quyen,
            skills=[{"name": "api-design", "path": ".agents/skills/api-design", "score": 2.1}],
            knowledge_hits=[{"id": "K-01", "title": "Chuẩn REST API", "file": "agents/knowledge/api.md"}],
        )
        van_ban = self.dieu_phoi.dinh_dang_van_ban(ke_hoach)

        self.assertIn("## Đội việc (tự sinh)", van_ban)
        self.assertIn("- **Task:** `T-88`", van_ban)
        self.assertIn("- **Cỡ việc:** `vua`", van_ban)
        self.assertIn("`lead -> ba -> architect -> dev -> reviewer -> qa -> lead`", van_ban)
        self.assertIn("| Bước | Vai | Vùng tri thức được đọc | Vai được phép hỏi |", van_ban)
        self.assertIn("### Lời nhắc gọi Agent mẫu theo từng bước", van_ban)
        self.assertIn("### Mẫu SendMessage giữa các vai", van_ban)
        self.assertIn("không thay sự đồng ý của người dùng", van_ban)

    def test_3_cli_dieu_phoi_help_va_exit_code(self) -> None:
        """Kiểm tra --help, JSON output và mã thoát lỗi tham số của dieu-phoi.py."""
        script = SCRIPTS_DIR / "dieu-phoi.py"
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env["AGENT_BASE_STATE_DIR"] = tmp

            res_help = subprocess.run(
                [sys.executable, str(script), "--help"],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(res_help.returncode, 0)
            self.assertIn("--mo-ta", res_help.stdout)

            res_empty = subprocess.run(
                [sys.executable, str(script), "-t", "   "],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(res_empty.returncode, 2)

            res_json = subprocess.run(
                [
                    sys.executable, str(script),
                    "-t", "Sửa lỗi nhỏ 1 file parser",
                    "--task", "T-101",
                    "--config", str(self.config_dir / "quyen-theo-vai.json"),
                    "--khong-goi-ngoai",
                    "--format", "json",
                ],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(res_json.returncode, 0, res_json.stderr)
            payload = json.loads(res_json.stdout)
            self.assertEqual(payload["task_id"], "T-101")
            self.assertEqual(payload["co_viec"], "nho")

    def test_4_nhat_ky_doi_doc_du_lieu_mau(self) -> None:
        """nhat-ky-doi.py tổng hợp chính xác nhật ký mẫu cả 4 nhóm thông tin."""
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            (state_dir / "hoi-vai.jsonl").write_text(
                json.dumps({
                    "ts": "2026-11-29T08:00:00+00:00",
                    "vai_hoi": "dev",
                    "vai_tra_loi": "ba",
                    "vung": "nghiep-vu-va-srs",
                    "cau_hoi": "Quy tắc làm tròn thuế?",
                }, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            (state_dir / "knowledge-push.jsonl").write_text(
                json.dumps({
                    "ts": "2026-11-29T08:01:00+00:00",
                    "session_id": "s1",
                    "q": "tdd",
                    "pushed_nodes": ["K-TDD-01"],
                    "pushed_skills": ["springboot-tdd"],
                    "tokens": 280,
                }, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            (state_dir / "knowledge-usage.jsonl").write_text(
                json.dumps({
                    "ts": "2026-11-29T08:02:00+00:00",
                    "role": "dev",
                    "q": "tdd",
                    "hits": ["K-TDD-01"],
                    "related": [],
                }, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            (state_dir / "hook-blocks.jsonl").write_text(
                json.dumps({
                    "ts": "2026-11-29T08:03:00+00:00",
                    "role": "dev",
                    "decision": "deny",
                    "tool_name": "Read",
                }, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

            data = self.nhat_ky.tong_hop_nhat_ky(state_dir)
            self.assertEqual(data["ai_lam_gi"]["dev"]["gui_cau_hoi"], 1)
            self.assertEqual(data["ai_lam_gi"]["dev"]["tra_cuu_tri_thuc"], 1)
            self.assertEqual(data["ai_lam_gi"]["dev"]["bi_chan"], 1)
            self.assertEqual(data["ai_hoi_ai"][0]["vai_hoi"], "dev")
            self.assertEqual(data["ai_hoi_ai"][0]["vai_tra_loi"], "ba")
            self.assertEqual(data["vai_bi_chan"]["dev"]["deny"], 1)
            self.assertEqual(data["goi_tri_thuc"]["node_duoc_day"]["K-TDD-01"], 1)
            self.assertEqual(data["goi_tri_thuc"]["node_duoc_doc"]["K-TDD-01"], 1)

    def test_5_nhat_ky_doi_doc_nhat_ky_that_tu_hoi_vai_va_hook(self) -> None:
        """Chạy thật hoi-vai.py và ghi nhận qua nhat-ky-doi.py trong thư mục tạm."""
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            env = os.environ.copy()
            env["AGENT_BASE_STATE_DIR"] = str(state_dir)

            res_hoi = subprocess.run(
                [
                    sys.executable,
                    str(self.hoi_vai_script),
                    "--toi", "dev",
                    "--hoi", "ba",
                    "--vung", "nghiep-vu-va-srs",
                    "--cau-hoi", "Quy tắc làm tròn thuế trên hóa đơn theo SRS?",
                    "--config", str(self.config_dir / "quyen-theo-vai.json"),
                    "--vung-config", str(self.config_dir / "vung-tri-thuc.json"),
                    "--state-dir", str(state_dir),
                ],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(res_hoi.returncode, 0, res_hoi.stderr)
            self.assertTrue((state_dir / "hoi-vai.jsonl").is_file())

            # Chạy thật hook kiem-vung-tri-thuc.py ở chế độ mặc định (--warn-only)
            kiem_vung_script = self.hoi_vai_script.parent / "kiem-vung-tri-thuc.py"
            if kiem_vung_script.is_file():
                hook_payload = json.dumps({
                    "agent_type": "dev",
                    "tool_name": "Read",
                    "tool_input": {"file_path": "agents/knowledge/srs/mau-srs.md"},
                })
                res_hook = subprocess.run(
                    [
                        sys.executable,
                        str(kiem_vung_script),
                        "--config", str(self.config_dir / "quyen-theo-vai.json"),
                        "--vung", str(self.config_dir / "vung-tri-thuc.json"),
                    ],
                    input=hook_payload,
                    capture_output=True, text=True, env=env, check=False,
                )
                self.assertEqual(res_hook.returncode, 0, res_hook.stderr)
                self.assertIn("WARN-ONLY", res_hook.stderr)

            res_nk = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "nhat-ky-doi.py"),
                    "--state-dir", str(state_dir),
                    "--format", "json",
                ],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(res_nk.returncode, 0, res_nk.stderr)
            nk_data = json.loads(res_nk.stdout)
            self.assertEqual(nk_data["dem_ban_ghi"]["hoi_vai"], 1)
            self.assertEqual(nk_data["ai_hoi_ai"][0]["vai_hoi"], "dev")
            self.assertEqual(nk_data["ai_hoi_ai"][0]["vai_tra_loi"], "ba")
            self.assertEqual(nk_data["ai_hoi_ai"][0]["vung"], "nghiep-vu-va-srs")


if __name__ == "__main__":
    unittest.main(verbosity=2)
