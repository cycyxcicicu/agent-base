"""Kiểm thử cấu trúc dien-dat-lai-gdt/SKILL.md và khả năng chọn skill qua skill-router.py."""

import importlib.util
import re
import shutil
import tempfile
import unittest
from pathlib import Path

# Test nằm ở agent-base/tests/, skill ở agent-base/profiles/gdt/skills/ (đường dẫn tính từ vị trí file, không gắn cứng).
AGENT_BASE_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = AGENT_BASE_ROOT / "profiles" / "gdt" / "skills" / "dien-dat-lai-gdt"
SKILL_MD = SKILL_DIR / "SKILL.md"
SKILL_ROUTER_PATH = AGENT_BASE_ROOT / "scripts" / "skill-router.py"

_spec = importlib.util.spec_from_file_location("skill_router", str(SKILL_ROUTER_PATH))
router = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(router)


class DienDatLaiSkillTest(unittest.TestCase):
    def test_frontmatter_va_ten_duoi_gdt(self):
        self.assertTrue(SKILL_MD.exists(), "Thiếu dien-dat-lai-gdt/SKILL.md")
        content = SKILL_MD.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---"), "SKILL.md phải có YAML frontmatter")
        parts = content.split("---", 2)
        self.assertGreaterEqual(len(parts), 3, "Frontmatter chưa đóng đúng chuẩn")
        fm = parts[1]

        m_name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
        m_desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
        self.assertIsNotNone(m_name, "Thiếu trường name trong frontmatter")
        self.assertIsNotNone(m_desc, "Thiếu trường description trong frontmatter")

        name = m_name.group(1).strip()
        desc = m_desc.group(1).strip()
        self.assertTrue(name.endswith("-gdt"), f"Tên skill '{name}' phải kết thúc bằng '-gdt'")
        self.assertGreater(len(desc), 20, "Description quá ngắn")

    def test_noi_dung_khung_6_dong_va_hoc_tri_thuc(self):
        content = SKILL_MD.read_text(encoding="utf-8")
        for keyword in [
            "Mục tiêu một câu",
            "Phạm vi làm và không làm",
            "Giả định đang dùng",
            "Câu hỏi còn mở",
            "Tiêu chí xong đo được",
            "Rủi ro lớn nhất",
            "Phiên bản học tri thức",
            "Fast-Path",
        ]:
            self.assertIn(keyword, content, f"Thiếu mục bắt buộc: {keyword}")

    def test_skill_router_chon_cho_viec_mo_ho_va_im_lang_cho_viec_nho(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_root = Path(tmp_dir)
            tmp_skills = tmp_root / ".agents" / "skills"
            tmp_skills.mkdir(parents=True, exist_ok=True)
            shutil.copytree(SKILL_DIR, tmp_skills / "dien-dat-lai-gdt")

            skills = router.discover_all_skills(root=tmp_root)
            names = [s["name"] for s in skills]
            self.assertIn("dien-dat-lai-gdt", names)

            # 3 câu giao việc mơ hồ / vừa-lớn phải chọn dien-dat-lai-gdt
            ambiguous_tasks = [
                "cải thiện và làm rõ phạm vi, giả định, rủi ro cho yêu cầu lọc đơn hàng",
                "tự diễn đạt lại mục tiêu, tiêu chí xong và yêu cầu ngầm trước khi làm tính năng mới",
                "học tri thức mới từ tài liệu và làm rõ các câu hỏi mở trước khi thiết kế",
            ]
            for task in ambiguous_tasks:
                found = router.route_skills(task, skills, top_k=3, min_score=router.MIN_SCORE)
                found_names = [s["name"] for _, s in found]
                self.assertIn(
                    "dien-dat-lai-gdt",
                    found_names,
                    f"Mong đợi chọn dien-dat-lai-gdt cho '{task}', nhưng ra: {found_names}",
                )

            # 2 câu việc nhỏ có anchor rõ phải im lặng (không chọn dien-dat-lai-gdt)
            small_tasks = [
                "sửa lỗi typo nhãn nút Lưu trong OrderFormModal.tsx",
                "fix NullPointerException tại OrderExportService.java dòng 142 theo stack trace",
            ]
            for task in small_tasks:
                found = router.route_skills(task, skills, top_k=3, min_score=router.MIN_SCORE)
                found_names = [s["name"] for _, s in found]
                self.assertNotIn(
                    "dien-dat-lai-gdt",
                    found_names,
                    f"Không được chọn dien-dat-lai-gdt cho việc nhỏ '{task}', nhưng ra: {found_names}",
                )


if __name__ == "__main__":
    unittest.main()
