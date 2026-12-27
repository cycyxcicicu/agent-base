#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/test_session_map.py

Bộ kiểm thử unittest tự chứa cho session-map.py.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scripts" / "session-map.py"
spec = importlib.util.spec_from_file_location("session_map", str(SCRIPT_PATH))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

read_current_role = mod.read_current_role
discover_available_skills = mod.discover_available_skills
generate_session_map = mod.generate_session_map
estimate_tokens = mod.estimate_tokens
MAX_OUTPUT_CHARS = mod.MAX_OUTPUT_CHARS
MAX_TOKEN_BUDGET = mod.MAX_TOKEN_BUDGET


class TestSessionMap(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        # Tạo thư mục .local giả lập
        self.local_dir = self.root / ".local"
        self.local_dir.mkdir(parents=True, exist_ok=True)

        # Tạo thư mục skills giả lập
        self.skills_dir = self.root / ".agents" / "skills"
        self.skills_dir.mkdir(parents=True, exist_ok=True)

        # Tạo 2 skill mẫu
        (self.skills_dir / "api-design").mkdir()
        (self.skills_dir / "api-design" / "SKILL.md").write_text("# API Design\nREST API standards.", encoding="utf-8")

        (self.skills_dir / "ve-so-do-gdt").mkdir()
        (self.skills_dir / "ve-so-do-gdt" / "SKILL.md").write_text("# Ve so do\nQuy trinh ve so do.", encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_01_read_role_from_file(self):
        """Ca 1: Đọc vai trò chính xác từ .local/role khi file tồn tại."""
        role_file = self.local_dir / "role"
        role_file.write_text("architect\n", encoding="utf-8")

        role, is_set = read_current_role(self.root)
        self.assertEqual(role, "architect")
        self.assertTrue(is_set)

    def test_02_read_role_when_missing(self):
        """Ca 2: Trả 'chưa chọn vai' khi file .local/role chưa tồn tại."""
        role, is_set = read_current_role(self.root)
        self.assertEqual(role, "chưa chọn vai")
        self.assertFalse(is_set)

    def test_03_discover_available_skills(self):
        """Ca 3: Quét đúng các kỹ năng có sẵn trong thư mục .agents/skills."""
        skills = discover_available_skills(self.root)
        self.assertIn("api-design", skills)
        self.assertIn("ve-so-do-gdt", skills)

    def test_04_session_map_content_completeness(self):
        """Ca 4: Bản đồ đầu phiên có đủ 3 phần bắt buộc: đường lấy tri thức, bảng skill, quy tắc cứng."""
        map_text = generate_session_map(self.root)

        # 1. Đường lấy tri thức
        self.assertIn("knowledge.py query", map_text)
        self.assertIn("knowledge.py section", map_text)
        self.assertIn("lay-doan.py", map_text)
        self.assertIn('prefix="gdt"', map_text)
        self.assertIn('prefix="agentbase"', map_text)

        # 2. Bảng skill theo loại việc
        self.assertIn("Sửa lỗi nhỏ / Fast-Path", map_text)
        self.assertIn("Thiết kế & Triển khai REST API", map_text)
        self.assertIn("Vẽ sơ đồ kiến trúc & luồng dữ liệu", map_text)

        # 3. Quy tắc cứng tóm tắt
        self.assertIn("Fast-Path Tự Động", map_text)
        self.assertIn("Bảo Mật Bắt Buộc", map_text)
        self.assertIn("Khóa Lệnh Nguy Hiểm", map_text)
        self.assertIn("Sơ Đồ Bắt Buộc JSON-First", map_text)

    def test_05_size_and_token_budget_limits(self):
        """Ca 5: Đảm bảo dung lượng bản đồ nằm gọn trong trần < 1.500 tokens và < 10.000 ký tự."""
        map_text = generate_session_map(self.root)

        char_count = len(map_text)
        token_count = estimate_tokens(map_text)

        self.assertLess(char_count, MAX_OUTPUT_CHARS, f"Vượt trần ký tự: {char_count} >= {MAX_OUTPUT_CHARS}")
        self.assertLess(token_count, MAX_TOKEN_BUDGET, f"Vượt ngân sách token: {token_count} >= {MAX_TOKEN_BUDGET}")

    def test_06_hook_json_structure(self):
        """Ca 6: Kiểm tra cấu trúc JSON output của hook SessionStart chuẩn Claude Code."""
        map_text = generate_session_map(self.root)
        payload = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": map_text,
            }
        }

        raw_json = json.dumps(payload, ensure_ascii=False)
        parsed = json.loads(raw_json)
        self.assertEqual(parsed["hookSpecificOutput"]["hookEventName"], "SessionStart")
        self.assertIn("BẢN ĐỒ ĐIỀU PHỐI", parsed["hookSpecificOutput"]["additionalContext"])

    def test_07_default_dev_and_lead_orchestration_directive(self):
        """Ca 7: Chưa có .local/role thì là dev; chỉ thị chỉ điều phối chỉ hiện khi .local/role = lead."""
        default_text = generate_session_map(self.root)
        self.assertIn("`dev`", default_text)
        self.assertNotIn("Cơ chế Lead", default_text)

        (self.local_dir / "role").write_text("lead\n", encoding="utf-8")
        map_text = generate_session_map(self.root)
        self.assertIn("`lead`", map_text)
        self.assertIn("invoke_subagent", map_text)
        self.assertIn("Agent(subagent_type=", map_text)
        self.assertNotIn("chạy `python3 scripts/chon-vai.py", map_text)
        self.assertLess(estimate_tokens(map_text), MAX_TOKEN_BUDGET)


if __name__ == "__main__":
    unittest.main()
