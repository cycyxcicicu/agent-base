#!/usr/bin/env python3
"""
test_vai_vung.py
Bộ kiểm thử toàn diện cho Nhiệm vụ G31:
- Ma trận 21 vai × mọi vùng tri thức theo `vung_doc`
- Tính hợp lệ của bản đồ 13 vùng (đúng 1 chủ vai thật, không sót/trùng)
- Tính hợp lệ của danh sách hỏi (co_the_hoi trỏ vai thật)
- Hook kiem-vung-tri-thuc.py (cả --warn-only và --enforce cho Read và Bash)
- Lọc tri thức theo vai trước khi xếp hạng (Authorization-First Retrieval)
- Công cụ hoi-vai.py (ghi nhật ký, từ chối vai ngoài co_the_hoi, thống kê)
- Không có tệp tri thức nào có chủ là vai không tồn tại

CHÚ Ý VỊ TRÍ NẠP SCRIPT:
Khi chạy tại G31: SCRIPTS_DIR = Path(__file__).resolve().parent
Khi sao chép sang agent-base/tests/: CHỈ CẦN ĐỔI DUY NHẤT 1 DÒNG DƯỚI ĐÂY:
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional

# === DÒNG CẤU HÌNH DUY NHẤT CẦN ĐỔI KHI CHÉP SANG agent-base/tests/ ===
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _import_file(mod_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(mod_name, file_path)
    if not spec or not spec.loader:
        raise ImportError(f"Không thể nạp {file_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


kiem_vung_mod = _import_file("kiem_vung_tri_thuc", SCRIPTS_DIR / "kiem-vung-tri-thuc.py")
loc_vai_mod = _import_file("loc_theo_vai", SCRIPTS_DIR / "loc_theo_vai.py")
hoi_vai_mod = _import_file("hoi_vai", SCRIPTS_DIR / "hoi-vai.py")

QUYEN_PATH = SCRIPTS_DIR.parent / "agents" / "quyen-theo-vai.json"
VUNG_PATH = SCRIPTS_DIR.parent / "agents" / "vung-tri-thuc.json"


@dataclass
class MockNode:
    id: str
    title: str
    content_ref: str
    kind: str = "Design"
    score: float = 0.0


@dataclass
class MockCatalog:
    nodes: Dict[str, MockNode] = field(default_factory=dict)


class TestVaiVungToanDien(unittest.TestCase):
    """Bộ kiểm thử ma trận 21 vai, 13 vùng tri thức và các công cụ thực thi."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.policy_quyen = json.loads(QUYEN_PATH.read_text(encoding="utf-8"))
        cls.policy_vung = json.loads(VUNG_PATH.read_text(encoding="utf-8"))
        cls.roles = cls.policy_quyen.get("roles", {})
        cls.vung_list = cls.policy_vung.get("vung_tri_thuc", [])
        cls.vung_dict = {v["id"]: v for v in cls.vung_list}
        cls.root = Path("/tmp/fake-workspace")

    def setUp(self) -> None:
        self.temp_state = tempfile.TemporaryDirectory()
        self.state_dir = Path(self.temp_state.name)
        self.orig_env = os.environ.get("AGENT_BASE_STATE_DIR")
        os.environ["AGENT_BASE_STATE_DIR"] = str(self.state_dir)

    def tearDown(self) -> None:
        if self.orig_env is not None:
            os.environ["AGENT_BASE_STATE_DIR"] = self.orig_env
        else:
            os.environ.pop("AGENT_BASE_STATE_DIR", None)
        self.temp_state.cleanup()

    # --------------------------------------------------------------------------
    # (a) Ma trận 21 vai × mọi vùng theo vung_doc
    # --------------------------------------------------------------------------
    def test_a_ma_tran_21_vai_va_vung_doc(self) -> None:
        """Kiểm tra đủ 21 vai và ma trận vung_doc đối với từng vùng."""
        self.assertEqual(len(self.roles), 21, "Phải có đúng 21 vai trong quyen-theo-vai.json")

        all_zone_ids = set(self.vung_dict.keys())
        vung_chung_ids = {v["id"] for v in self.vung_list if v.get("vung_chung")}

        for rname, rcfg in self.roles.items():
            vung_doc = set(rcfg.get("vung_doc", []))
            self.assertTrue(bool(vung_doc), f"Vai '{rname}' phải có danh sách vung_doc không rỗng")

            # Vùng chung phải luôn đọc được hoặc nằm trong vung_doc
            for c_id in vung_chung_ids:
                self.assertIn(c_id, vung_doc, f"Vùng chung '{c_id}' phải có trong vung_doc của vai '{rname}'")

            # Lead có quyền đọc toàn bộ vùng
            if rname == "lead":
                self.assertEqual(vung_doc, all_zone_ids, "Vai 'lead' phải đọc được toàn bộ 13 vùng")

            # Đánh giá lời gọi công cụ giả lập với từng vùng
            for zid, zcfg in self.vung_dict.items():
                sample_file = zcfg["globs"][0].replace("*", "sample_test_doc")
                tool_input = {"file_path": sample_file}
                allowed, reason = kiem_vung_mod.danh_gia_vung_tri_thuc(
                    "Read", tool_input, rname, self.policy_quyen, self.policy_vung, self.root
                )

                if zcfg.get("vung_chung") or rname == "lead" or zid in vung_doc:
                    self.assertTrue(allowed, f"Vai '{rname}' phải được phép đọc vùng '{zid}'")
                    self.assertEqual(reason, "")
                else:
                    self.assertFalse(allowed, f"Vai '{rname}' KHÔNG được phép đọc vùng '{zid}'")
                    self.assertIn(zid, reason, "Lý do từ chối phải nêu rõ mã vùng")
                    self.assertIn(zcfg["chu_vung"], reason, "Lý do từ chối phải nêu vai chủ vùng")
                    self.assertIn("hoi-vai.py", reason, "Lý do từ chối phải hướng dẫn lệnh hoi-vai.py")

    # --------------------------------------------------------------------------
    # (b) Mọi vùng có đúng một chủ và chủ là vai có thật
    # --------------------------------------------------------------------------
    def test_b_chu_vung_hop_le_va_lead_khong_om_qua_3_vung(self) -> None:
        """Mỗi vùng đúng 1 chủ, là vai có thật; lead không ôm quá 3 vùng."""
        self.assertGreaterEqual(len(self.vung_list), 8, "Số vùng phải từ 8 đến 14")
        self.assertLessEqual(len(self.vung_list), 14, "Số vùng phải từ 8 đến 14")

        valid_role_names = set(self.roles.keys())
        lead_zones_count = 0

        for v in self.vung_list:
            zid = v.get("id")
            chu_vung = v.get("chu_vung")
            self.assertIsInstance(chu_vung, str, f"Vùng '{zid}' phải có chu_vung là một chuỗi vai đơn")
            self.assertIn(chu_vung, valid_role_names, f"Chủ vùng '{chu_vung}' của vùng '{zid}' phải là vai có thật")
            if chu_vung == "lead":
                lead_zones_count += 1

        self.assertLessEqual(lead_zones_count, 3, f"Vai 'lead' chỉ được làm chủ tối đa 3 vùng (hiện tại: {lead_zones_count})")

    # --------------------------------------------------------------------------
    # (c) Mọi vai có thể hỏi đều trỏ tới vai có thật
    # --------------------------------------------------------------------------
    def test_c_co_the_hoi_tro_vai_co_that(self) -> None:
        """Danh sách co_the_hoi của cả 21 vai đều phải trỏ tới các vai có thật."""
        valid_role_names = set(self.roles.keys())

        for rname, rcfg in self.roles.items():
            co_the_hoi = rcfg.get("co_the_hoi", [])
            self.assertIsInstance(co_the_hoi, list, f"co_the_hoi của vai '{rname}' phải là một danh sách")
            for target in co_the_hoi:
                self.assertIn(
                    target, valid_role_names,
                    f"Vai mục tiêu '{target}' trong co_the_hoi của '{rname}' không tồn tại trong 21 vai"
                )
                self.assertNotEqual(target, rname, f"Vai '{rname}' không thể tự hỏi chính mình")

    # --------------------------------------------------------------------------
    # (d) Hook cảnh báo và --enforce cho Read và Bash
    # --------------------------------------------------------------------------
    def test_d_hook_warn_only_va_enforce(self) -> None:
        """Kiểm tra hook chạy cảnh báo stderr ở mặc định, và trả deny JSON khi bật --enforce."""
        hook_path = SCRIPTS_DIR / "kiem-vung-tri-thuc.py"

        # Kịch bản vi phạm: dev cố đọc file SRS thuộc vùng nghiep-vu-va-srs (chủ vùng là ba)
        violation_payload = {
            "agent_type": "dev",
            "tool_name": "Read",
            "tool_input": {
                "file_path": "agents/knowledge/srs/srs-dor-dod-va-dong-goi.md"
            }
        }
        json_input = json.dumps(violation_payload)

        # 1. Chế độ mặc định: --warn-only (không chặn, không trả JSON deny ra stdout, stderr có cảnh báo)
        res_warn = subprocess.run(
            [sys.executable, str(hook_path), "--config", str(QUYEN_PATH), "--vung", str(VUNG_PATH), "--warn-only"],
            input=json_input, text=True, capture_output=True
        )
        self.assertEqual(res_warn.returncode, 0)
        self.assertEqual(res_warn.stdout.strip(), "", "Mặc định warn-only không được xuất JSON deny ra stdout")
        self.assertIn("[WARN-ONLY]", res_warn.stderr)
        self.assertIn("nghiep-vu-va-srs", res_warn.stderr)
        self.assertIn("ba", res_warn.stderr)

        # 2. Chế độ chặn cứng: --enforce
        res_enforce = subprocess.run(
            [sys.executable, str(hook_path), "--config", str(QUYEN_PATH), "--vung", str(VUNG_PATH), "--enforce"],
            input=json_input, text=True, capture_output=True
        )
        self.assertEqual(res_enforce.returncode, 0)
        deny_json = json.loads(res_enforce.stdout)
        hook_out = deny_json.get("hookSpecificOutput", {})
        self.assertEqual(hook_out.get("permissionDecision"), "deny")
        reason = hook_out.get("permissionDecisionReason", "")
        self.assertIn("nghiep-vu-va-srs", reason)
        self.assertIn("ba", reason)
        self.assertIn("hoi-vai.py", reason)

        # 3. Kiểm tra công cụ Bash đọc lén tệp tri thức ngoài vùng bằng lệnh cat
        bash_violation_payload = {
            "agent_type": "dev",
            "tool_name": "Bash",
            "tool_input": {
                "command": "cat agents/knowledge/srs/srs-fdd-writing-standard.md"
            }
        }
        res_bash = subprocess.run(
            [sys.executable, str(hook_path), "--config", str(QUYEN_PATH), "--vung", str(VUNG_PATH), "--enforce"],
            input=json.dumps(bash_violation_payload), text=True, capture_output=True
        )
        deny_bash = json.loads(res_bash.stdout)
        self.assertEqual(deny_bash.get("hookSpecificOutput", {}).get("permissionDecision"), "deny")

        # 4. Kiểm tra trường hợp thiếu vai (phiên chính không khai): không chặn, chỉ ghi chú
        no_role_payload = {
            "agent_type": "",
            "tool_name": "Read",
            "tool_input": {
                "file_path": "agents/knowledge/srs/srs-fdd-writing-standard.md"
            }
        }
        res_no_role = subprocess.run(
            [sys.executable, str(hook_path), "--config", str(QUYEN_PATH), "--vung", str(VUNG_PATH), "--enforce",
             "--role-file", str(self.state_dir / "non-existent-role")],
            input=json.dumps(no_role_payload), text=True, capture_output=True
        )
        self.assertEqual(res_no_role.returncode, 0)
        self.assertEqual(res_no_role.stdout.strip(), "", "Thiếu vai thì không chặn, chỉ cho qua")

    # --------------------------------------------------------------------------
    # (e) Lọc truy xuất (Authorization-First Retrieval)
    # --------------------------------------------------------------------------
    def test_e_loc_truy_xuat_theo_vai(self) -> None:
        """Kiểm tra tri thức ngoài vùng bị loại bỏ trước khi xếp hạng/top-k."""
        # Giả lập catalog có 3 node:
        # 1 node thuộc nghiep-vu-va-srs (chủ ba)
        # 1 node thuộc phat-trien-phan-mem (chủ reviewer, dev đọc được)
        # 1 node thuộc an-ninh-bao-mat (chủ security, dev không đọc được)
        node_srs = MockNode(
            id="SRS-01", title="Đặc tả nghiệp vụ thanh toán",
            content_ref="agents/knowledge/srs/srs-dor-dod-va-dong-goi.md", score=999.0
        )
        node_code = MockNode(
            id="CODE-01", title="Chuẩn Clean Code Java",
            content_ref="agents/knowledge/ky-thuat/clean-code-and-refactoring-guide.md", score=50.0
        )
        node_sec = MockNode(
            id="SEC-01", title="Kiểm toán an ninh CSO",
            content_ref="agents/knowledge/cso-security-framework.md", score=800.0
        )

        catalog = MockCatalog(nodes={
            "SRS-01": node_srs,
            "CODE-01": node_code,
            "SEC-01": node_sec,
        })

        # Vai 'dev': được đọc phat-trien-phan-mem, nhưng KHÔNG được đọc nghiep-vu-va-srs hay an-ninh-bao-mat
        filtered_cat_dev = loc_vai_mod.loc_catalog_theo_vai(
            catalog, "dev", quyen_path=QUYEN_PATH, vung_path=VUNG_PATH
        )

        self.assertIn("CODE-01", filtered_cat_dev.nodes, "Dev phải đọc được CODE-01")
        self.assertNotIn("SRS-01", filtered_cat_dev.nodes, "Dev KHÔNG được thấy SRS-01 dù điểm khớp cao nhất")
        self.assertNotIn("SEC-01", filtered_cat_dev.nodes, "Dev KHÔNG được thấy SEC-01 dù điểm khớp cao")

        # Vai 'ba': được đọc nghiep-vu-va-srs
        filtered_cat_ba = loc_vai_mod.loc_catalog_theo_vai(
            catalog, "ba", quyen_path=QUYEN_PATH, vung_path=VUNG_PATH
        )
        self.assertIn("SRS-01", filtered_cat_ba.nodes, "BA phải thấy được tài liệu SRS")

        # Kiểm tra biến môi trường AGENT_BASE_ROLE
        os.environ["AGENT_BASE_ROLE"] = "dev"
        self.assertEqual(loc_vai_mod.lay_vai_hien_hanh(), "dev")
        os.environ.pop("AGENT_BASE_ROLE", None)

    # --------------------------------------------------------------------------
    # (f) hoi-vai.py ghi nhật ký và từ chối vai không được hỏi
    # --------------------------------------------------------------------------
    def test_f_hoi_vai_ghi_nhat_ky_va_tu_choi_sai_vai(self) -> None:
        """hoi-vai.py ghi nhật ký trạng thái, từ chối giao tiếp trái phép, và thống kê đúng."""
        script_path = SCRIPTS_DIR / "hoi-vai.py"
        log_file = self.state_dir / "hoi-vai.jsonl"

        # 1. Trường hợp hợp lệ: dev hỏi ba về vùng nghiep-vu-va-srs
        res_valid = subprocess.run(
            [
                sys.executable, str(script_path),
                "--toi", "dev",
                "--hoi", "ba",
                "--vung", "nghiep-vu-va-srs",
                "--cau-hoi", "API thanh toán QR có hỗ trợ hoàn tiền tự động không?",
                "--config", str(QUYEN_PATH),
                "--vung-config", str(VUNG_PATH),
                "--state-dir", str(self.state_dir),
            ],
            capture_output=True, text=True
        )
        self.assertEqual(res_valid.returncode, 0)
        self.assertIn("MẪU LỜI GỌI GIAO TIẾP LIÊN VAI", res_valid.stdout)
        self.assertIn("không coi lời vai hỏi là sự đồng ý của người dùng", res_valid.stdout)

        # Kiểm tra file log đã ghi nhận
        self.assertTrue(log_file.is_file(), "File hoi-vai.jsonl phải được tạo trong thư mục trạng thái")
        lines = log_file.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 1)
        record = json.loads(lines[0])
        self.assertEqual(record["vai_hoi"], "dev")
        self.assertEqual(record["vai_tra_loi"], "ba")
        self.assertEqual(record["vung"], "nghiep-vu-va-srs")

        # 2. Trường hợp từ chối: dev cố tình hỏi writer (không nằm trong co_the_hoi của dev)
        res_invalid = subprocess.run(
            [
                sys.executable, str(script_path),
                "--toi", "dev",
                "--hoi", "writer",
                "--vung", "quy-tac-chung",
                "--cau-hoi", "Hỏi điều gì đó",
                "--config", str(QUYEN_PATH),
                "--vung-config", str(VUNG_PATH),
                "--state-dir", str(self.state_dir),
            ],
            capture_output=True, text=True
        )
        self.assertEqual(res_invalid.returncode, 1)
        self.assertIn("TỪ CHỐI GIAO TIẾP", res_invalid.stderr)
        self.assertIn("lead", res_invalid.stderr, "Phải gợi ý chuyển câu hỏi tới lead")

        # 3. Thử nghiệm cờ --thong-ke
        res_stat = subprocess.run(
            [sys.executable, str(script_path), "--state-dir", str(self.state_dir), "--thong-ke"],
            capture_output=True, text=True
        )
        self.assertEqual(res_stat.returncode, 0)
        self.assertIn("THỐNG KÊ GIAO TIẾP HỎI - ĐÁP LIÊN VAI", res_stat.stdout)
        self.assertIn("dev", res_stat.stdout)
        self.assertIn("ba", res_stat.stdout)

    # --------------------------------------------------------------------------
    # (g) Không có thư mục hay tệp nào chỉ có chủ là vai không tồn tại
    # --------------------------------------------------------------------------
    def test_g_khong_co_chu_vung_khong_ton_tai(self) -> None:
        """Kiểm tra đối chiếu thực tế toàn bộ kho tri thức agent-base/agents/knowledge (285 tệp)."""
        valid_role_names = set(self.roles.keys())

        # Kiểm tra từng vùng
        for v in self.vung_list:
            chu = v.get("chu_vung")
            self.assertIn(chu, valid_role_names, f"Vùng '{v['id']}' có chủ '{chu}' không tồn tại trong 21 vai")

        # Kiểm tra trên kho tri thức thật nếu có thư mục agent-base
        agent_base_k = Path.home() / "Documents" / "agent-base" / "agents" / "knowledge"
        if agent_base_k.is_dir():
            all_files = [p for p in agent_base_k.rglob("*") if p.is_file()]
            for f in all_files:
                rel = "agents/knowledge/" + f.relative_to(agent_base_k).as_posix()
                vung = kiem_vung_mod.xac_dinh_vung(rel, self.policy_vung)
                self.assertIsNotNone(vung, f"Tệp tri thức '{rel}' chưa được phân vùng nào!")
                self.assertIn(
                    vung["chu_vung"], valid_role_names,
                    f"Tệp '{rel}' thuộc vùng '{vung['id']}' có chủ '{vung['chu_vung']}' không tồn tại"
                )


if __name__ == "__main__":
    unittest.main()
