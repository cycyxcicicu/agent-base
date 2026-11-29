#!/usr/bin/env python3
"""test_bi_danh_skill.py

Bộ kiểm thử đơn vị tự động cho Nhiệm vụ G38:
1. Mọi skill trong kho .agents/skills đều có bí danh trong bi-danh-skill.json.
2. Mọi tên skill trong bi-danh-skill.json đều tồn tại thật trong kho skills.
3. Không có bí danh rỗng, cấu trúc đủ mo_ta_vi, bi_danh (4-10 cụm), khong_dung_khi (1-3 cụm).
4. Không trùng nguyên văn bí danh giữa hai skill khác nhau quá 30%.
5. Kiểm định tích hợp cơ chế nạp và định tuyến với skill-router.py.
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List

# ==============================================================================
# CẤU HÌNH ĐƯỜNG DẪN NẠP SCRIPT VÀ TÀI NGUYÊN (G38)
# Dòng đổi khi chép sang `agent-base/tests/test_bi_danh_skill.py`:
# Dòng 25: ROOT_DIR = Path(__file__).resolve().parent.parent
# Dòng 26: SCRIPTS_DIR = ROOT_DIR / "scripts"
# Dòng 27: ALIAS_FILE = ROOT_DIR / "agents" / "bi-danh-skill.json"
# Dòng 28: SKILLS_DIR = ROOT_DIR / ".agents" / "skills"
# ==============================================================================
HERE = Path(__file__).resolve().parent
ROOT_DIR = HERE.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
ALIAS_FILE = ROOT_DIR / "agents" / "bi-danh-skill.json"
SKILLS_DIR = ROOT_DIR / ".agents" / "skills"


def _nap_router():
    """Nạp động module skill-router.py từ SCRIPTS_DIR."""
    router_path = SCRIPTS_DIR / "skill-router.py"
    if not router_path.exists():
        raise FileNotFoundError(f"Không tìm thấy script tại {router_path}")
    
    # Bổ sung ROOT_DIR vào sys.path để nạp agent_core
    if str(ROOT_DIR) not in sys.path:
        sys.path.insert(0, str(ROOT_DIR))

    spec = importlib.util.spec_from_file_location("skill_router", str(router_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestBiDanhSkill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Đọc dữ liệu từ điển bí danh
        cls.assertTrue(ALIAS_FILE.exists(), f"Thiếu tệp từ điển bí danh: {ALIAS_FILE}")
        cls.alias_data = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))
        
        # Đọc danh sách skill thật từ thư mục kho lõi và các profile dự án
        cls.assertTrue(SKILLS_DIR.exists(), f"Thiếu thư mục kỹ năng: {SKILLS_DIR}")
        cls.core_skills = set(
            d.name for d in SKILLS_DIR.iterdir()
            if d.is_dir() and not d.name.startswith(".")
        )
        cls.profile_skills = set()
        profiles_dir = ROOT_DIR / "profiles"
        if profiles_dir.is_dir():
            for prof in profiles_dir.iterdir():
                p_skills = prof / "skills"
                if prof.is_dir() and p_skills.is_dir():
                    cls.profile_skills.update(
                        d.name for d in p_skills.iterdir()
                        if d.is_dir() and not d.name.startswith(".")
                    )
        cls.actual_skills = cls.core_skills | cls.profile_skills
        cls.router = _nap_router()

    def test_1_moi_skill_co_bi_danh(self):
        """Mọi skill Hot Core trong .agents/skills và profiles/*/skills đều phải có bí danh và sổ đăng ký."""
        missing = self.actual_skills - set(self.alias_data.keys())
        self.assertEqual(
            len(missing), 0,
            f"Các skill còn thiếu bí danh trong bi-danh-skill.json: {sorted(list(missing))}"
        )
        self.assertGreaterEqual(len(self.core_skills), 52, "Kho lõi .agents/skills phải có ít nhất 52 Hot Core skills.")
        self.assertGreaterEqual(len(self.actual_skills), 57, "Tổng kho Hot Core (core + profiles) phải có ít nhất 57 skills.")
        skills_reg = (ROOT_DIR / "agents" / "knowledge" / "skills.md").read_text(encoding="utf-8")
        unregistered = [
            name for name in sorted(self.core_skills)
            if f"| {name} |" not in skills_reg
        ]
        self.assertEqual(
            len(unregistered), 0,
            f"Các skill Hot Core thiếu dòng đăng ký trong agents/knowledge/skills.md: {unregistered}"
        )

    def test_2_moi_ten_skill_trong_tep_ton_tai_that(self):
        """Mọi tên skill trong bi-danh-skill.json đều phải tồn tại trong Hot Core hoặc Cold Library (skill-graph.json)."""
        import re
        cold_candidates = set()
        graph_file = ROOT_DIR / "agents" / "knowledge" / "skill-graph.json"
        if graph_file.is_file():
            graph_data = json.loads(graph_file.read_text(encoding="utf-8"))
            for node in graph_data.get("nodes", []):
                if isinstance(node, dict) and node.get("name"):
                    cold_candidates.add(str(node["name"]).strip())
        cold_hub = Path("/Users/ducnvh/Documents/skill")
        if cold_hub.is_dir():
            for entry in cold_hub.iterdir():
                if entry.is_dir() and not entry.name.startswith("."):
                    cold_candidates.add(entry.name)
                    sm = entry / "SKILL.md"
                    if sm.is_file():
                        m = re.search(r"^name:\s*(.+)$", sm.read_text(errors="replace")[:1500], re.M)
                        if m:
                            cold_candidates.add(m.group(1).strip().strip("\"'"))
        redundant = set(self.alias_data.keys()) - (self.actual_skills | cold_candidates)
        self.assertEqual(
            len(redundant), 0,
            f"Tên skill trong bi-danh-skill.json không tồn tại ở Hot Core hay Cold Library: {sorted(list(redundant))}"
        )

    def test_3_khong_bi_danh_rong_va_du_cau_truc(self):
        """Kiểm tra tính hợp lệ về cấu trúc: mo_ta_vi (1 câu), bi_danh (4-10 cụm), khong_dung_khi (1-3 cụm)."""
        for name, item in self.alias_data.items():
            # 1. Kiểm tra mô tả tiếng Việt
            self.assertIn("mo_ta_vi", item, f"Skill '{name}' thiếu trường 'mo_ta_vi'")
            mo_ta = item["mo_ta_vi"]
            self.assertIsInstance(mo_ta, str, f"mo_ta_vi của '{name}' phải là chuỗi")
            self.assertTrue(bool(mo_ta.strip()), f"mo_ta_vi của '{name}' không được để trống")

            # 2. Kiểm tra danh sách bí danh
            self.assertIn("bi_danh", item, f"Skill '{name}' thiếu trường 'bi_danh'")
            bi_danh = item["bi_danh"]
            self.assertIsInstance(bi_danh, list, f"bi_danh của '{name}' phải là danh sách")
            self.assertGreaterEqual(
                len(bi_danh), 4,
                f"Skill '{name}' có ít hơn 4 cụm bí danh ({len(bi_danh)})"
            )
            self.assertLessEqual(
                len(bi_danh), 10,
                f"Skill '{name}' có nhiều hơn 10 cụm bí danh ({len(bi_danh)})"
            )
            for a in bi_danh:
                self.assertIsInstance(a, str, f"Bí danh của '{name}' phải là chuỗi")
                self.assertTrue(bool(a.strip()), f"Skill '{name}' chứa bí danh rỗng")

            # 3. Kiểm tra danh sách khong_dung_khi
            self.assertIn("khong_dung_khi", item, f"Skill '{name}' thiếu trường 'khong_dung_khi'")
            khong_dung = item["khong_dung_khi"]
            self.assertIsInstance(khong_dung, list, f"khong_dung_khi của '{name}' phải là danh sách")
            self.assertGreaterEqual(
                len(khong_dung), 1,
                f"Skill '{name}' phải có ít nhất 1 cụm không dùng khi"
            )
            self.assertLessEqual(
                len(khong_dung), 3,
                f"Skill '{name}' có nhiều hơn 3 cụm không dùng khi ({len(khong_dung)})"
            )
            for k in khong_dung:
                self.assertIsInstance(k, str, f"khong_dung_khi của '{name}' phải là chuỗi")
                self.assertTrue(bool(k.strip()), f"Skill '{name}' chứa khong_dung_khi rỗng")

    def test_4_khong_trung_nguyen_van_qua_30_phan_tram(self):
        """Không trùng nguyên văn giữa hai skill khác nhau quá 30% số lượng bí danh."""
        skill_names = sorted(list(self.alias_data.keys()))
        for i in range(len(skill_names)):
            for j in range(i + 1, len(skill_names)):
                n1, n2 = skill_names[i], skill_names[j]
                aliases1 = set(a.lower().strip() for a in self.alias_data[n1]["bi_danh"])
                aliases2 = set(a.lower().strip() for a in self.alias_data[n2]["bi_danh"])
                inter = aliases1.intersection(aliases2)
                overlap_ratio = len(inter) / min(len(aliases1), len(aliases2))
                self.assertLessEqual(
                    overlap_ratio, 0.30,
                    f"Trùng lặp bí danh vượt 30% giữa '{n1}' và '{n2}': {inter} ({overlap_ratio*100:.1f}%)"
                )

    def test_5_dinh_tuyen_skill_pho_thong_chinh_xac(self):
        """Bộ định tuyến skill-router phải gợi ý đúng các skill phổ thông chính khi hỏi bằng tiếng Việt."""
        skills = self.router.discover_all_skills(ROOT_DIR)
        
        ca_kiem = [
            ("tối ưu truy vấn jpa hibernate và sửa lỗi n+1 trong spring boot", "jpa-patterns"),
            ("thiết kế rest api cho phân hệ kế toán chuẩn hóa endpoint", "api-design"),
            ("tạo tài liệu adr ghi nhận quyết định kiến trúc chọn db", "architecture-decision-records"),
            ("tổng hợp thành tài liệu đặc tả kỹ thuật spec từ cuộc trò chuyện", "to-spec"),
            ("chia nhỏ kế hoạch thành các ticket độc lập có phụ thuộc", "to-tickets"),
            ("viết lại cho tự nhiên như người viết để xóa dấu văn phong ai", "humanizer"),
            ("tìm nguyên nhân gốc rễ trước khi sửa lỗi khi test fail", "systematic-debugging"),
            ("quét bảo mật cấu hình claude code và file claude md", "security-scan"),
            ("kiểm thử chất lượng ứng dụng web và săn tìm lỗi frontend", "qa-web"),
            ("tối ưu câu lệnh sql postgresql và đánh chỉ mục index", "postgres-patterns"),
        ]
        
        for task, exp_skill in ca_kiem:
            res = self.router.route_skills(task, skills, top_k=1, min_score=0.5, aliases=self.alias_data)
            self.assertTrue(bool(res), f"Router im lặng khi cần skill '{exp_skill}' cho task: '{task}'")
            got_skill = res[0][1]["name"]
            self.assertEqual(
                got_skill, exp_skill,
                f"Định tuyến sai cho task: '{task}'. Kỳ vọng '{exp_skill}', thực tế '{got_skill}'"
            )

    def test_6_khong_dung_khi_loai_bo_skill_sai(self):
        """khong_dung_khi phải trừ điểm nặng và loại bỏ kỹ năng không phù hợp."""
        skills = self.router.discover_all_skills(ROOT_DIR)
        
        # Task về vẽ sơ đồ dự án gdt bằng ve-so-do.py: archify và diagram-design không được chiếm
        task_gdt = "vẽ sơ đồ activity cho uc gdt bằng ve-so-do.py"
        res_gdt = self.router.route_skills(task_gdt, skills, top_k=3, min_score=0.5, aliases=self.alias_data)
        top_names = [s["name"] for _, s in res_gdt]
        self.assertIn("ve-so-do-gdt", top_names)
        self.assertNotIn("archify", top_names, "archify không được xuất hiện khi vẽ sơ đồ gdt bằng ve-so-do.py")
        self.assertNotIn("diagram-design", top_names, "diagram-design không được xuất hiện khi vẽ sơ đồ gdt bằng ve-so-do.py")

        # Task về tra cứu bằng ast: accounting-service-gdt không được chiếm
        task_ast = "tìm hàm tinhThueThuNhap trong accounting-service bằng ast"
        res_ast = self.router.route_skills(task_ast, skills, top_k=1, min_score=0.5, aliases=self.alias_data)
        self.assertTrue(bool(res_ast))
        self.assertEqual(res_ast[0][1]["name"], "xerj", "Tra cứu AST trong accounting-service phải về xerj")

    def test_7_loi_thuong_van_im_lang(self):
        """Các câu giao tiếp hoặc câu hỏi đời thường bắt buộc router phải im lặng."""
        skills = self.router.discover_all_skills(ROOT_DIR)
        cau_thuong = [
            "chào buổi sáng agy chúc một ngày tốt lành",
            "hôm nay thời tiết thế nào",
            "nấu cơm cho bữa tối ăn gì ngon",
            "thực hiện đi agy có mà ô hay",
            "cứ thế mà triển khai tiếp đi nhé",
            "cảm ơn bạn rất nhiều nhé",
        ]
        for task in cau_thuong:
            res = self.router.route_skills(task, skills, top_k=3, min_score=0.5, aliases=self.alias_data)
            self.assertEqual(
                len(res), 0,
                f"Router không im lặng trên câu lời thường: '{task}' (gợi ý: {[s['name'] for _, s in res]})"
            )

    def test_8_chay_nhu_cu_khi_thieu_tep_bi_danh(self):
        """Khi thiếu tệp bi-danh-skill.json (aliases={}), router vẫn chạy bình thường không phát sinh ngoại lệ."""
        skills = self.router.discover_all_skills(ROOT_DIR)
        # Truyền aliases={} giả lập trường hợp thiếu tệp
        res = self.router.route_skills("viết changeset liquibase", skills, top_k=1, min_score=0.5, aliases={})
        self.assertTrue(bool(res))
        self.assertEqual(res[0][1]["name"], "liquibase-gdt")


if __name__ == "__main__":
    unittest.main()
