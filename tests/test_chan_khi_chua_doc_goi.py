#!/usr/bin/env python3
"""tests/test_chan_khi_chua_doc_goi.py

Bộ kiểm thử đơn vị unittest tự chứa cho chan-khi-chua-doc-goi.py.
Nạp script từ `Path(__file__).resolve().parent.parent / "scripts"` theo quy chuẩn agent-base.
Mọi test đều cô lập trạng thái qua `AGENT_BASE_STATE_DIR` trong thư mục tạm, không ghi vào `.local` thật.
Bao gồm:
- Toàn bộ 7 ca kiểm thử cốt lõi từ G20 (đã cập nhật đọc knowledge-push.jsonl và knowledge-usage.jsonl).
- Ca kiểm thử tích hợp thực tế: "nhật ký do hook thật ghi ra thì cổng nhìn thấy" (chạy hook thật trong thư mục tạm).
- Ca kiểm thử chuyển hướng thư mục trạng thái và kiểm tra đầu ra JSON hook PreToolUse.
"""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if not (SCRIPTS_DIR / "chan-khi-chua-doc-goi.py").is_file():
    SCRIPTS_DIR = Path(__file__).resolve().parent

SCRIPT_PATH = SCRIPTS_DIR / "chan-khi-chua-doc-goi.py"
spec = importlib.util.spec_from_file_location("chan_khi_chua_doc_goi", str(SCRIPT_PATH))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

check_knowledge_gate = mod.check_knowledge_gate
is_source_code_file = mod.is_source_code_file
is_test_file = mod.is_test_file
extract_required_knowledge_from_card = mod.extract_required_knowledge_from_card
load_knowledge_usage_history = mod.load_knowledge_usage_history

HOOK_PATH = SCRIPTS_DIR / "knowledge-hook.py"


class TestChanKhiChuaDocGoi(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        # Tạo thư mục trạng thái tạm thời cho test
        self.state_dir = self.root / "state"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self._old_state_env = os.environ.get("AGENT_BASE_STATE_DIR")
        os.environ["AGENT_BASE_STATE_DIR"] = str(self.state_dir)

        self.tasks_dir = self.root / "tasks"
        self.tasks_dir.mkdir(parents=True, exist_ok=True)

        # Tạo Task Card mẫu có status doing và khối tự sinh (có con trỏ dải dòng)
        self.card_file = self.tasks_dir / "T-01.md"
        self.card_content = """---
id: T-01
title: Cập nhật hóa đơn điện tử
status: doing
---

# Nhiệm vụ T-01

Mô tả nghiệp vụ...

## Gói tri thức và skill (tự sinh)
- Tri thức:
  - `Node:quy-trinh-13-buoc-tdd`: `agents/knowledge/quy-trinh/quy-trinh-13-buoc-tdd.md:1-50` — Lý do: Áp dụng TDD
  - `Requirement:baccm-and-cr`: `agents/knowledge/nghiep-vu/baccm.md:10-35` — Lý do: Chuẩn nghiệp vụ
- Kỹ năng:
  - `database-migrations`: `agents/skills/database-migrations/SKILL.md` — Lý do: Viết migration
"""
        self.card_file.write_text(self.card_content, encoding="utf-8")

        # Đặt làm task hiện hành trong thư mục trạng thái
        (self.state_dir / "current-task").write_text(str(self.card_file), encoding="utf-8")

    def tearDown(self):
        if self._old_state_env is None:
            os.environ.pop("AGENT_BASE_STATE_DIR", None)
        else:
            os.environ["AGENT_BASE_STATE_DIR"] = self._old_state_env
        self.temp_dir.cleanup()

    def test_01_non_source_files_are_allowed(self):
        """Ca 1: File không phải mã nguồn (.md, .drawio, .csv, .txt) luôn được phép sửa (allow)."""
        res_md = check_knowledge_gate("docs/intake.md", "Edit", self.root)
        self.assertEqual(res_md["decision"], "allow")
        self.assertIn("phi mã nguồn", res_md["reason"])

        res_drawio = check_knowledge_gate("architecture/so-do.drawio", "Write", self.root)
        self.assertEqual(res_drawio["decision"], "allow")

    def test_02_test_files_are_allowed_for_tdd(self):
        """Ca 2: File kiểm thử mới (Test.java, test_*.py, *.spec.ts) được phép sửa trước (hỗ trợ TDD)."""
        res_java_test = check_knowledge_gate("src/test/java/OrderServiceTest.java", "Write", self.root)
        self.assertEqual(res_java_test["decision"], "allow")
        self.assertIn("TDD", res_java_test["reason"])

        res_py_test = check_knowledge_gate("tests/test_calculator.py", "Edit", self.root)
        self.assertEqual(res_py_test["decision"], "allow")

    def test_03_bypass_flag_and_env_var(self):
        """Ca 3: Biến môi trường AGENT_BASE_NO_GATE=1 hoặc cờ bypass bỏ qua kiểm tra an toàn."""
        res_bypass = check_knowledge_gate("src/OrderService.java", "Edit", self.root, bypass=True)
        self.assertEqual(res_bypass["decision"], "allow")

        old_val = os.environ.get("AGENT_BASE_NO_GATE")
        try:
            os.environ["AGENT_BASE_NO_GATE"] = "1"
            res_env = check_knowledge_gate("src/OrderService.java", "Edit", self.root)
            self.assertEqual(res_env["decision"], "allow")
        finally:
            if old_val is not None:
                os.environ["AGENT_BASE_NO_GATE"] = old_val
            else:
                os.environ.pop("AGENT_BASE_NO_GATE", None)

    def test_04_no_task_card_allows_modification(self):
        """Ca 4: Khi chưa có Task Card: file không khớp map -> allow; file khớp file_knowledge_map -> warn (không chặn)."""
        (self.state_dir / "current-task").unlink(missing_ok=True)
        self.card_file.unlink(missing_ok=True)

        res_unmatched = check_knowledge_gate("src/main.rb", "Edit", self.root)
        self.assertEqual(res_unmatched["decision"], "allow")
        self.assertIn("Chưa có task card", res_unmatched["reason"])

        res_java = check_knowledge_gate("src/OrderService.java", "Edit", self.root, enforce=True)
        self.assertEqual(res_java["decision"], "warn")
        self.assertIn("CẢNH BÁO FILE MAP", res_java["reason"])

    def test_05_all_knowledge_and_skills_read_allows(self):
        """Ca 5: Đã tra cứu đầy đủ tri thức và kỹ năng trong knowledge-usage.jsonl -> cho phép sửa; push log không mở cổng."""
        push_log = self.state_dir / "knowledge-push.jsonl"
        push_log.write_text(json.dumps({
            "ts": "2026-11-29T00:00:00Z",
            "pushed_nodes": ["Node:quy-trinh-13-buoc-tdd", "Requirement:baccm-and-cr"],
            "pushed_skills": ["database-migrations"],
        }) + "\n", encoding="utf-8")

        # Chỉ có push log -> vẫn phải bị chặn (không tự chứng nhận)
        res_push_only = check_knowledge_gate("src/OrderService.java", "Edit", self.root, enforce=True)
        self.assertEqual(res_push_only["decision"], "deny")

        usage_log = self.state_dir / "knowledge-usage.jsonl"
        entry_read = {
            "ts": "2026-11-29T00:00:00Z",
            "source": "post_read",
            "hits": ["Node:quy-trinh-13-buoc-tdd", "Requirement:baccm-and-cr"],
            "skills": ["database-migrations"],
        }
        usage_log.write_text(json.dumps(entry_read) + "\n", encoding="utf-8")

        res = check_knowledge_gate("src/OrderService.java", "Edit", self.root, enforce=True)
        self.assertEqual(res["decision"], "allow")
        self.assertIn("Đã tra cứu đầy đủ", res["reason"])

    def test_06_missing_knowledge_behavior_warn_vs_enforce(self):
        """Ca 6: Thiếu tri thức/kỹ năng: mặc định warn-only cho qua kèm cảnh báo, enforce thì deny."""
        usage_log = self.state_dir / "knowledge-usage.jsonl"
        entry_nodes = {
            "ts": "2026-11-29T00:00:00Z",
            "hits": ["Node:quy-trinh-13-buoc-tdd"],
        }
        usage_log.write_text(json.dumps(entry_nodes) + "\n", encoding="utf-8")

        # 1. Chế độ mặc định (warn-only): decision là 'warn'
        res_warn = check_knowledge_gate("src/OrderService.java", "Edit", self.root, enforce=False)
        self.assertEqual(res_warn["decision"], "warn")
        self.assertIn("CẢNH BÁO PRE-CODE", res_warn["reason"])
        self.assertIn("database-migrations", res_warn["missing_skills"])
        self.assertIn("Requirement:baccm-and-cr", res_warn["missing_nodes"])

        # 2. Chế độ bắt buộc (enforce): decision là 'deny'
        res_deny = check_knowledge_gate("src/OrderService.java", "Edit", self.root, enforce=True)
        self.assertEqual(res_deny["decision"], "deny")
        self.assertIn("BỊ CHẶN", res_deny["reason"])
        self.assertIn("database-migrations", res_deny["missing_skills"])
        self.assertIn("Requirement:baccm-and-cr", res_deny["missing_nodes"])

    def test_07_irrelevant_tool_is_ignored(self):
        """Ca 7: Các công cụ khác (Read, Bash, Glob...) không bị cổng Edit/Write can thiệp."""
        res_read = check_knowledge_gate("src/OrderService.java", "Read", self.root)
        self.assertEqual(res_read["decision"], "allow")

        res_bash = check_knowledge_gate("", "Bash", self.root)
        self.assertEqual(res_bash["decision"], "allow")

    def test_08_real_hook_generates_log_seen_by_gate(self):
        """
        Ca 8 (Quan trọng): Chạy hook thật (knowledge-hook.py) để sinh nhật ký knowledge-push.jsonl,
        sau đó cổng chan-khi-chua-doc-goi.py đọc đúng nhật ký thật đó và mở quyền.
        """
        self.assertTrue(HOOK_PATH.is_file(), f"Tệp hook thật phải tồn tại: {HOOK_PATH}")

        # Nạp hook thật
        spec_h = importlib.util.spec_from_file_location("knowledge_hook_real", str(HOOK_PATH))
        hook_real = importlib.util.module_from_spec(spec_h)
        spec_h.loader.exec_module(hook_real)

        log_file = self.state_dir / "knowledge-push.jsonl"
        state_file = self.state_dir / "knowledge-session-state.json"
        root_base = SCRIPTS_DIR.parent

        # 1. Chạy hook thật với câu truy vấn kỹ thuật để sinh nhật ký thực tế
        res_hook = hook_real.suggest(
            prompt="viết changeset liquibase thêm cột mới vào bảng",
            root=root_base,
            session_id="real-test-session",
            bypass_dedup=False,
            state_file=state_file,
            log_file=log_file,
        )

        self.assertTrue(log_file.is_file(), "Hook thật phải tạo tệp nhật ký knowledge-push.jsonl tại state_dir")
        pushed_nodes = [n["id"] for n in res_hook.get("nodes", [])]
        pushed_skills = [s["name"] for s in res_hook.get("skills", [])]
        self.assertTrue(pushed_skills, f"Hook thật phải đẩy được ít nhất 1 kỹ năng: {res_hook}")

        # 2. Tạo Task Card yêu cầu đúng kỹ năng và tri thức mà hook thật đẩy ra
        card_t02 = self.tasks_dir / "T-02.md"
        node_lines = [f"  - `{nid}`: `path/to/file.md:1-50` — Lý do: Cần thiết" for nid in pushed_nodes]
        skill_lines = [f"  - `{sk}`: `agents/skills/{sk}/SKILL.md` — Lý do: Quy chuẩn" for sk in pushed_skills]

        card_content = [
            "---",
            "id: T-02",
            "title: Nhiệm vụ kiểm thử tích hợp",
            "status: doing",
            "---",
            "",
            "## Gói tri thức và skill (tự sinh)",
        ]
        if node_lines:
            card_content.append("- Tri thức:")
            card_content.extend(node_lines)
        if skill_lines:
            card_content.append("- Kỹ năng:")
            card_content.extend(skill_lines)

        card_t02.write_text("\n".join(card_content) + "\n", encoding="utf-8")
        (self.state_dir / "current-task").write_text(str(card_t02), encoding="utf-8")

        # 3. Chỉ mới có push log từ hook -> cổng vẫn chặn (deny)
        res_push_only = check_knowledge_gate("src/InvoiceService.java", "Edit", self.root, enforce=True, session_id="real-test-session")
        self.assertEqual(res_push_only["decision"], "deny")

        # 4. Agent đọc thật tri thức và gọi Skill trong cùng session -> mở cổng
        usage_log = self.state_dir / "knowledge-usage.jsonl"
        usage_entries = [
            json.dumps({"source": "post_read", "session_id": "real-test-session", "hits": pushed_nodes, "skills": []}),
            json.dumps({"source": "post_skill", "session_id": "real-test-session", "hits": [], "skills": pushed_skills}),
        ]
        usage_log.write_text("\n".join(usage_entries) + "\n", encoding="utf-8")

        res_after = check_knowledge_gate("src/InvoiceService.java", "Edit", self.root, enforce=True, session_id="real-test-session")
        self.assertEqual(res_after["decision"], "allow")
        self.assertIn("Đã tra cứu đầy đủ", res_after["reason"])

        # 5. Session khác không được kế thừa bằng chứng của session cũ
        res_other_sess = check_knowledge_gate("src/InvoiceService.java", "Edit", self.root, enforce=True, session_id="other-new-session")
        self.assertEqual(res_other_sess["decision"], "deny")

    def test_09_cli_subprocess_output_json_format(self):
        """Ca 9: Kiểm tra CLI chạy qua subprocess nhận stdin và xuất JSON đúng định dạng Claude Code hook."""
        # 1. Trường hợp thiếu tri thức ở chế độ mặc định (warn-only): permissionDecision: allow + additionalContext
        payload = {
            "hookEventName": "PreToolUse",
            "tool_name": "Edit",
            "tool_input": {"file_path": "src/OrderService.java"},
            "cwd": str(self.root),
        }
        proc_warn = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--root", str(self.root)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc_warn.returncode, 0)
        data_warn = json.loads(proc_warn.stdout)
        out_warn = data_warn["hookSpecificOutput"]
        self.assertEqual(out_warn["permissionDecision"], "allow")
        self.assertIn("additionalContext", out_warn)
        self.assertIn("CẢNH BÁO PRE-CODE", out_warn["additionalContext"])

        # 2. Trường hợp thiếu tri thức ở chế độ --enforce: permissionDecision: deny
        proc_deny = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--root", str(self.root), "--enforce"],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc_deny.returncode, 0)
        data_deny = json.loads(proc_deny.stdout)
        out_deny = data_deny["hookSpecificOutput"]
        self.assertEqual(out_deny["permissionDecision"], "deny")
        self.assertIn("BỊ CHẶN", out_deny["permissionDecisionReason"])

    def test_10_post_tool_read_skill_and_knowledge_unlocks_gate(self):
        """Ca 10: Đọc trực tiếp SKILL.md và file agents/knowledge/*.md qua PostToolUse mở khóa cổng --enforce."""
        for p in (
            ".agents/skills/database-migrations/SKILL.md",
            "agents/knowledge/quy-trinh/quy-trinh-13-buoc-tdd.md",
            "agents/knowledge/nghiep-vu/baccm-and-cr.md",
        ):
            post_payload = {"hook_event_name": "PostToolUse", "tool_name": "Read", "tool_input": {"file_path": p}, "cwd": str(self.root)}
            res = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--root", str(self.root), "--event", "PostToolUse"],
                input=json.dumps(post_payload),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(res.returncode, 0)

        edit_payload = {"hookEventName": "PreToolUse", "tool_name": "Edit", "tool_input": {"file_path": "src/OrderService.java"}, "cwd": str(self.root)}
        proc_ok = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--root", str(self.root), "--enforce"],
            input=json.dumps(edit_payload),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc_ok.returncode, 0)
        self.assertEqual(json.loads(proc_ok.stdout)["hookSpecificOutput"]["permissionDecision"], "allow")

    def test_11_post_tool_skill_and_session_scoping(self):
        """Ca 11: PostToolUse Skill ghi nhận đúng theo session_id và mở khóa chỉ cho session đó."""
        for ev in (
            {"hook_event_name": "PostToolUse", "session_id": "sess-1", "tool_name": "Skill", "tool_input": {"skill": "database-migrations"}, "cwd": str(self.root)},
            {"hook_event_name": "PostToolUse", "session_id": "sess-1", "tool_name": "Read", "tool_input": {"file_path": "agents/knowledge/quy-trinh/quy-trinh-13-buoc-tdd.md"}, "cwd": str(self.root)},
            {"hook_event_name": "PostToolUse", "session_id": "sess-1", "tool_name": "Read", "tool_input": {"file_path": "agents/knowledge/nghiep-vu/baccm-and-cr.md"}, "cwd": str(self.root)},
        ):
            r = subprocess.run([sys.executable, str(SCRIPT_PATH), "--root", str(self.root), "--event", "PostToolUse"], input=json.dumps(ev), capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0)

        ok_s1 = subprocess.run([sys.executable, str(SCRIPT_PATH), "--root", str(self.root), "--enforce"], input=json.dumps({"hookEventName": "PreToolUse", "session_id": "sess-1", "tool_name": "Edit", "tool_input": {"file_path": "src/OrderService.java"}, "cwd": str(self.root)}), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(json.loads(ok_s1.stdout)["hookSpecificOutput"]["permissionDecision"], "allow")

        deny_s2 = subprocess.run([sys.executable, str(SCRIPT_PATH), "--root", str(self.root), "--enforce"], input=json.dumps({"hookEventName": "PreToolUse", "session_id": "sess-2", "tool_name": "Edit", "tool_input": {"file_path": "src/OrderService.java"}, "cwd": str(self.root)}), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(json.loads(deny_s2.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_12_tiered_mode_and_lay_doan_session_scoping(self):
        """Ca 12: --mode tiered không crash NameError và lay-doan.py ghi đúng session_id + project state."""
        res_t = check_knowledge_gate("src/OrderService.java", "Edit", self.root, mode="tiered", session_id="sess-t")
        self.assertEqual(res_t["decision"], "deny")

        # Empty session_id trong log không được mở khóa phiên có session_id
        (self.state_dir / "knowledge-usage.jsonl").write_text(
            json.dumps({"source": "lay_doan", "session_id": "", "hits": ["Node:quy-trinh-13-buoc-tdd", "Requirement:baccm-and-cr"], "skills": ["database-migrations"]}) + "\n",
            encoding="utf-8",
        )
        res_empty = check_knowledge_gate("src/OrderService.java", "Edit", self.root, enforce=True, session_id="sess-t")
        self.assertEqual(res_empty["decision"], "deny")

        # lay-doan.py với --session-id ghi đúng vào state_dir của dự án và mở khóa đúng session
        kdoc = self.root / "agents" / "knowledge" / "quy-trinh" / "quy-trinh-13-buoc-tdd.md"
        kdoc.parent.mkdir(parents=True, exist_ok=True)
        kdoc.write_text("# TDD\nLine 2\n", encoding="utf-8")
        lay_doan = SCRIPTS_DIR / "lay-doan.py"
        r = subprocess.run([sys.executable, str(lay_doan), f"{kdoc}:1-2", "--root", str(self.root), "--session-id", "sess-lay"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        entries = [json.loads(x) for x in (self.state_dir / "knowledge-usage.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        self.assertTrue(any(e.get("source") == "lay_doan" and e.get("session_id") == "sess-lay" and "quy-trinh-13-buoc-tdd" in e.get("hits", []) for e in entries))

    def test_13_search_only_log_blocked_and_claude_code_session_env_works(self):
        """Ca 13: Log tìm kiếm (không có source) không mở cổng; CLAUDE_CODE_SESSION_ID qua lay-doan.py mở đúng cổng."""
        (self.state_dir / "knowledge-usage.jsonl").write_text(
            json.dumps({"q": "tdd", "hits": ["Node:quy-trinh-13-buoc-tdd", "Requirement:baccm-and-cr"], "related": []}) + "\n",
            encoding="utf-8",
        )
        res_search_only = check_knowledge_gate("src/OrderService.java", "Edit", self.root, enforce=True, session_id="cc-env-1")
        self.assertEqual(res_search_only["decision"], "deny")

        kdoc = self.root / "agents" / "knowledge" / "quy-trinh" / "quy-trinh-13-buoc-tdd.md"
        kdoc.parent.mkdir(parents=True, exist_ok=True)
        kdoc.write_text("# TDD\nLine 2\n", encoding="utf-8")
        lay_doan = SCRIPTS_DIR / "lay-doan.py"
        env = dict(os.environ, CLAUDE_CODE_SESSION_ID="cc-env-1")
        r = subprocess.run([sys.executable, str(lay_doan), f"{kdoc}:1-2", "--root", str(self.root)], env=env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        entries = [json.loads(x) for x in (self.state_dir / "knowledge-usage.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        self.assertTrue(any(e.get("source") == "lay_doan" and e.get("session_id") == "cc-env-1" for e in entries))

    def test_14_mcp_testlink_guard_blocks_until_skill_invoked(self):
        """Ca 14: MCP TestLink bị chặn khi chưa gọi Skill trong session; Chrome DevTools chỉ cảnh báo."""
        tl_tool = "mcp__testlink__testlink_create_test_case"
        res_block = check_knowledge_gate("", tl_tool, self.root, enforce=True, session_id="mcp-s1")
        self.assertEqual(res_block["decision"], "deny")
        self.assertIn("testlink-qa-writing", res_block["reason"])

        # Gọi Skill trong mcp-s1 -> mở khóa đúng phiên mcp-s1, vẫn chặn mcp-s2 và phiên rỗng ""
        mod.record_skill_usage("testlink-qa-writing", self.root, session_id="mcp-s1")
        res_ok = check_knowledge_gate("", tl_tool, self.root, enforce=True, session_id="mcp-s1")
        self.assertEqual(res_ok["decision"], "allow")
        res_upd = check_knowledge_gate("", "mcp__testlink__testlink_update_test_case", self.root, enforce=True, session_id="mcp-s1")
        self.assertEqual(res_upd["decision"], "allow")
        res_other = check_knowledge_gate("", tl_tool, self.root, enforce=True, session_id="mcp-s2")
        self.assertEqual(res_other["decision"], "deny")
        res_empty = check_knowledge_gate("", tl_tool, self.root, enforce=True, session_id="")
        self.assertEqual(res_empty["decision"], "deny")

        # enforce=False -> warn; bypass=True -> allow
        res_warn = check_knowledge_gate("", tl_tool, self.root, enforce=False, session_id="mcp-s2")
        self.assertEqual(res_warn["decision"], "warn")
        res_bypass = check_knowledge_gate("", tl_tool, self.root, enforce=True, bypass=True, session_id="mcp-s2")
        self.assertEqual(res_bypass["decision"], "allow")

        # Chrome DevTools chỉ cảnh báo (warn), không deny
        res_chrome = check_knowledge_gate("", "mcp__chrome-devtools__navigate_page", self.root, enforce=True, session_id="mcp-s1")
        self.assertEqual(res_chrome["decision"], "warn")

    def test_15_post_tool_use_falls_back_to_claude_code_session_env(self):
        """Ca 15: PostToolUse Skill & Read ghi đúng session_id từ CLAUDE_CODE_SESSION_ID khi payload thiếu session_id."""
        env = dict(os.environ, CLAUDE_CODE_SESSION_ID="cc-post-99")
        for ev in (
            {"hook_event_name": "PostToolUse", "tool_name": "Skill", "tool_input": {"skill": "database-migrations"}, "cwd": str(self.root)},
            {"hook_event_name": "PostToolUse", "tool_name": "Read", "tool_input": {"file_path": "agents/knowledge/quy-trinh/quy-trinh-13-buoc-tdd.md"}, "cwd": str(self.root)},
        ):
            r = subprocess.run([sys.executable, str(SCRIPT_PATH), "--root", str(self.root), "--event", "PostToolUse"], input=json.dumps(ev), env=env, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
        entries = [json.loads(x) for x in (self.state_dir / "knowledge-usage.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        self.assertTrue(any(e.get("source") == "post_skill" and e.get("session_id") == "cc-post-99" for e in entries))
        self.assertTrue(any(e.get("source") == "post_read" and e.get("session_id") == "cc-post-99" for e in entries))


if __name__ == "__main__":
    unittest.main()
