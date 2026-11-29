#!/usr/bin/env python3
"""tests/test_ap_dung_gate.py

Bộ kiểm thử đơn vị (unittest) cho Cổng kiểm chứng thực tế áp dụng tri thức và kỹ năng (ap-dung-gate.py).
Nạp script từ `Path(__file__).resolve().parent.parent / "scripts"` để chạy chuẩn trong `agent-base/tests/`.
"""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
GATE_SCRIPT = SCRIPTS_DIR / "ap-dung-gate.py"
HOOK_SCRIPT = SCRIPTS_DIR / "knowledge-hook.py"

spec = importlib.util.spec_from_file_location("ap_dung_gate", str(GATE_SCRIPT))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class TestApDungGate(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dir_path = Path(self.temp_dir.name)
        self.state_dir = self.dir_path / "state"
        self._old_state_env = os.environ.get("AGENT_BASE_STATE_DIR")
        os.environ["AGENT_BASE_STATE_DIR"] = str(self.state_dir)

    def tearDown(self):
        if self._old_state_env is None:
            os.environ.pop("AGENT_BASE_STATE_DIR", None)
        else:
            os.environ["AGENT_BASE_STATE_DIR"] = self._old_state_env
        self.temp_dir.cleanup()

    def _create_file(self, filename: str, content: str) -> Path:
        p = self.dir_path / filename
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return p

    def test_01_dat_day_du(self):
        """Ca 1: Đạt đầy đủ - Tri thức có tra trong log, skill có bằng chứng file:dòng và checklist hành động."""
        card_content = """# Task: T-12.1 - Viết migration bảng auth

## Gói tri thức và skill (tự sinh)
- Tri thức:
  - `Design:chuan-sql-va-loi`: `agents/knowledge/ky-thuat/chuan-sql-va-loi.md` — Lý do: Chuẩn SQL và xử lý lỗi DB
- Kỹ năng:
  - `liquibase-gdt`: `.agents/skills/liquibase-gdt/SKILL.md` — Lý do: Viết changeset Liquibase cho gdt-workspace

## Mô tả
Viết changeset tạo bảng người dùng.
"""
        handoff_content = """---
task: T-12.1
role: dev
skills: [liquibase-gdt]
status: done
summary: Hoàn thành tạo changeset Liquibase cho bảng auth
---

# Bàn giao T-12.1

## Bằng chứng áp dụng kỹ năng
- Skill đã chọn & áp dụng: liquibase-gdt
- Tri thức đã áp dụng: `Design:chuan-sql-va-loi` tuân thủ chuẩn đặt tên bảng chữ thường snake_case.
- Checklist đã tuân thủ:
  - [x] Đặt author="ducnvh" tại `src/main/resources/db/changelog/001-auth.sql#L10`
  - [x] Không sửa changeset cũ, kiểm tra diff hoàn toàn mới
"""
        log_content = json.dumps({
            "ts": "2026-11-28T20:00:00Z",
            "role": "dev",
            "q": "chuẩn sql và liquibase",
            "hits": ["Design:chuan-sql-va-loi"],
            "related": []
        }) + "\n"

        self._create_file("card_01.md", card_content)
        self._create_file("handoff_01.md", handoff_content)
        log_file = self._create_file("usage_01.jsonl", log_content)

        req_nodes, req_skills = gate.parse_card_block(card_content)
        self.assertEqual(req_nodes, ["Design:chuan-sql-va-loi"])
        self.assertEqual(req_skills, ["liquibase-gdt"])

        logged_nodes = gate.load_usage_log(log_file)
        self.assertIn("design:chuan-sql-va-loi", logged_nodes)

        ok, errors, details = gate.audit_adherence(
            handoff_text=handoff_content,
            required_nodes=req_nodes,
            required_skills=req_skills,
            logged_nodes=logged_nodes,
        )

        self.assertTrue(ok, f"Mong đợi đạt nhưng có lỗi: {errors}")
        self.assertEqual(len(errors), 0)
        self.assertIn("Design:chuan-sql-va-loi", details["checked_nodes_ok"])
        self.assertIn("liquibase-gdt", details["checked_skills_ok"])

    def test_02_thieu_tra_tri_thuc(self):
        """Ca 2: Thiếu tra tri thức - Nút tri thức yêu cầu không có trong nhật ký sử dụng (chỉ sinh 1 lỗi)."""
        card_content = """# Task: T-12.2

## Gói tri thức và skill (tự sinh)
- Tri thức:
  - `Design:chuan-sql-va-loi`: `agents/knowledge/ky-thuat/chuan-sql-va-loi.md` — Lý do: Chuẩn SQL
- Kỹ năng:
  - `liquibase-gdt`: `.agents/skills/liquibase-gdt/SKILL.md` — Lý do: Viết changeset

## Mô tả
Viết changeset DB.
"""
        handoff_content = """---
task: T-12.2
role: dev
skills: [liquibase-gdt]
status: done
summary: Viết changeset
---

## Bằng chứng áp dụng kỹ năng
- Skill đã chọn & áp dụng: liquibase-gdt
- Áp dụng tại `src/db/changelog.sql#L15` với quy tắc chuẩn.
- Đã đọc Design:chuan-sql-va-loi.
"""
        log_file = self._create_file("usage_02_empty.jsonl", "")

        req_nodes, req_skills = gate.parse_card_block(card_content)
        logged_nodes = gate.load_usage_log(log_file)

        ok, errors, _ = gate.audit_adherence(
            handoff_text=handoff_content,
            required_nodes=req_nodes,
            required_skills=req_skills,
            logged_nodes=logged_nodes,
        )

        self.assertFalse(ok)
        knowledge_errors = [e for e in errors if "tri thức" in e]
        self.assertEqual(len(knowledge_errors), 1, f"Chỉ được có 1 lỗi tri thức duy nhất: {knowledge_errors}")
        self.assertIn("Thiếu tra cứu tri thức", knowledge_errors[0])

    def test_03_ghi_ten_skill_nhung_khong_co_bang_chung(self):
        """Ca 3: Ghi tên skill nhưng không có bằng chứng - Chỉ chép tên skill, thiếu file:dòng hoặc rỗng."""
        card_content = """# Task: T-50

## Gói tri thức và skill (tự sinh)
- Kỹ năng:
  - `jpa-patterns`: `.agents/skills/jpa-patterns/SKILL.md` — Lý do: Tối ưu N+1
"""
        handoff_content = """---
task: T-50
role: dev
skills: [jpa-patterns]
status: done
summary: Tối ưu N+1 truy vấn cho Order
---

## Bằng chứng áp dụng kỹ năng
Em đã áp dụng jpa-patterns rất chuẩn chỉ và cẩn thận, khắc phục triệt để lỗi N+1 theo quy tắc.
"""
        req_nodes, req_skills = gate.parse_card_block(card_content)
        ok, errors, _ = gate.audit_adherence(
            handoff_text=handoff_content,
            required_nodes=req_nodes,
            required_skills=req_skills,
            logged_nodes=set(),
        )

        self.assertFalse(ok)
        self.assertTrue(any("thiếu trích dẫn file và dòng code" in e for e in errors))

    def test_04_skill_khuyen_nghi_khong_dung_va_khong_giai_thich(self):
        """Ca 4: Skill khuyến nghị không được dùng và không giải thích -> Fail; có giải trình -> Pass."""
        card_content = """# Task: T-55

## Gói tri thức và skill (tự sinh)
- Kỹ năng:
  - `jpa-patterns`: `.agents/skills/jpa-patterns/SKILL.md` — Lý do: Tối ưu N+1
"""
        handoff_unexplained = """---
task: T-55
role: dev
status: done
summary: Sửa logic tính giá tiền
---

## Đã làm
Sửa lại công thức cộng tiền trong OrderService.
"""
        req_nodes, req_skills = gate.parse_card_block(card_content)

        ok_a, errors_a, _ = gate.audit_adherence(
            handoff_text=handoff_unexplained,
            required_nodes=req_nodes,
            required_skills=req_skills,
            logged_nodes=set(),
        )
        self.assertFalse(ok_a)
        self.assertTrue(any("Skill khuyến nghị 'jpa-patterns' không được áp dụng và không có giải trình" in e for e in errors_a))

        handoff_explained = """---
task: T-55
role: dev
status: done
summary: Sửa logic tính giá tiền
---

## Đã làm
Sửa lại công thức cộng tiền trong OrderService.

## Giải trình kỹ năng
- Lý do không dùng skill jpa-patterns: Task này là tính toán bộ nhớ thuần túy (In-Memory Logic), không truy vấn database nên không cần áp dụng JPA rules.
"""
        ok_b, errors_b, details_b = gate.audit_adherence(
            handoff_text=handoff_explained,
            required_nodes=req_nodes,
            required_skills=req_skills,
            logged_nodes=set(),
        )
        self.assertTrue(ok_b, f"Mong đợi đạt khi có giải trình hợp lệ, nhưng báo lỗi: {errors_b}")
        self.assertEqual(len(details_b["omitted_skills_explained"]), 1)
        self.assertEqual(details_b["omitted_skills_explained"][0]["skill"], "jpa-patterns")

    def test_05_khong_co_skill_khop_dat(self):
        """Ca 5: Không có skill khớp -> Đạt."""
        card_content = """# Task: T-99 - Cập nhật README

## Gói tri thức và skill (tự sinh)
(Không có tri thức hoặc kỹ năng chuyên biệt vượt ngưỡng cho thẻ tác vụ này)

## Mô tả
Sửa lỗi chính tả trong file hướng dẫn.
"""
        handoff_content = """---
task: T-99
role: writer
status: done
summary: Sửa lỗi chính tả trong README
---

## Đã làm
Đã sửa 2 từ sai chính tả trong README.md.
"""
        req_nodes, req_skills = gate.parse_card_block(card_content)
        self.assertEqual(len(req_nodes), 0)
        self.assertEqual(len(req_skills), 0)

        ok, errors, _ = gate.audit_adherence(
            handoff_text=handoff_content,
            required_nodes=req_nodes,
            required_skills=req_skills,
            logged_nodes=set(),
        )

        self.assertTrue(ok)
        self.assertEqual(len(errors), 0)

    def test_06_cli_execution_and_warn_only(self):
        """Kiểm thử thực thi CLI độc lập, kiểm tra exit code 0/1 và cờ --warn-only."""
        card_file = self._create_file("cli_card.md", """## Gói tri thức và skill (tự sinh)
- Kỹ năng:
  - `jpa-patterns`: `skills/jpa-patterns/SKILL.md`
""")
        handoff_file = self._create_file("cli_handoff.md", """---
task: T-CLI
role: dev
skills: [jpa-patterns]
status: done
summary: Thiếu bằng chứng dòng code
---
## Bằng chứng áp dụng kỹ năng
Chỉ nói miệng, không có dòng code.
""")

        env = dict(os.environ, AGENT_BASE_STATE_DIR=str(self.state_dir))
        cmd_fail = [
            sys.executable,
            str(GATE_SCRIPT),
            "--card", str(card_file),
            "--handoff", str(handoff_file),
            "--root", str(self.dir_path),
        ]
        res_fail = subprocess.run(cmd_fail, capture_output=True, text=True, env=env)
        self.assertEqual(res_fail.returncode, 1)
        self.assertIn("KHÔNG ĐẠT", res_fail.stdout)

        cmd_warn = cmd_fail + ["--warn-only"]
        res_warn = subprocess.run(cmd_warn, capture_output=True, text=True, env=env)
        self.assertEqual(res_warn.returncode, 0)
        self.assertIn("CẢNH BÁO (WARN-ONLY)", res_warn.stdout)

    def test_07_cli_task_flag_mode(self):
        """Kiểm thử cờ --task (tự động suy diễn yêu cầu từ mô tả task thay vì đọc từ card)."""
        handoff_content = """---
task: T-TASK-MODE
role: dev
skills: [liquibase-gdt]
status: done
summary: Viết changeset Liquibase cho bảng thanh toán
---
## Bằng chứng áp dụng kỹ năng
- Skill đã chọn & áp dụng: liquibase-gdt
- Tri thức: Design:chuan-sql-va-loi
- Checklist đã tuân thủ:
  - [x] Tạo changeset Liquibase tại `src/db/changelog/payment.sql#L12`
"""
        log_content = json.dumps({"hits": ["Design:chuan-sql-va-loi"]}) + "\n"
        handoff_file = self._create_file("task_mode_handoff.md", handoff_content)
        log_file = self._create_file("task_mode_log.jsonl", log_content)

        env = dict(os.environ, AGENT_BASE_STATE_DIR=str(self.state_dir))
        cmd = [
            sys.executable,
            str(GATE_SCRIPT),
            "--task", "Viết changeset liquibase tạo bảng payment",
            "--handoff", str(handoff_file),
            "--usage-log", str(log_file),
            "--root", str(self.dir_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(res.returncode, 0, f"Mong đợi exit code 0 nhưng bị: {res.stdout}\n{res.stderr}")
        self.assertIn("KẾT QUẢ: ĐẠT (PASS)", res.stdout)

    def test_08_parse_frontmatter_multiline_list(self):
        """Ca 8: Kiểm tra hỗ trợ YAML Frontmatter dạng multiline list."""
        content_multiline = """---
task: T-YAML
role: dev
skills:
  - liquibase-gdt
  - jpa-patterns
status: done
---
# Body
"""
        meta, _ = gate.parse_frontmatter(content_multiline)
        self.assertIn("skills", meta)
        self.assertEqual(meta["skills"], ["liquibase-gdt", "jpa-patterns"])
        skills = gate.extract_declared_skills(content_multiline)
        self.assertIn("liquibase-gdt", skills)
        self.assertIn("jpa-patterns", skills)

    def test_09_gate_uses_public_hook_api(self):
        """Ca 9: Kiểm tra knowledge-hook cung cấp hàm công khai ổn định `resolve_task_requirements`."""
        self.assertTrue(HOOK_SCRIPT.is_file(), f"Không tìm thấy {HOOK_SCRIPT}")
        h_spec = importlib.util.spec_from_file_location("knowledge_hook_pub", str(HOOK_SCRIPT))
        h_mod = importlib.util.module_from_spec(h_spec)
        h_spec.loader.exec_module(h_mod)
        self.assertTrue(hasattr(h_mod, "resolve_task_requirements"))

        nodes, skills = gate.resolve_requirements_from_task(
            "viết changeset liquibase thêm cột",
            root=Path(__file__).resolve().parent.parent,
            hook_module=h_mod,
        )
        self.assertIsInstance(nodes, list)
        self.assertIsInstance(skills, list)

    def test_10_gate_resilient_when_hook_internals_change(self):
        """Ca 10: Khi nội bộ hook thay đổi hoàn toàn (không còn `suggest`), gate vẫn chạy qua hàm công khai."""
        fake_hook = types.SimpleNamespace(
            resolve_task_requirements=lambda task_desc, root=None: (
                ["Design:custom-node"],
                ["custom-skill"],
            )
        )
        nodes, skills = gate.resolve_requirements_from_task(
            "bất kỳ mô tả nào",
            root=self.dir_path,
            hook_module=fake_hook,
        )
        self.assertEqual(nodes, ["Design:custom-node"])
        self.assertEqual(skills, ["custom-skill"])


if __name__ == "__main__":
    unittest.main()
