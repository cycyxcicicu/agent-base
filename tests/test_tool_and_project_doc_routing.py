#!/usr/bin/env python3
"""tests/test_tool_and_project_doc_routing.py

Kiểm thử:
- Danh mục 25 CLI tools `agents/tool-catalog.json` (mọi script đều tồn tại thật).
- Bộ định tuyến 4-trong-1 `knowledge-hook.py`: tài liệu Active của dự án nối, cảnh báo stale DOC-INDEX,
  micro-digest, CLI Tool Router, không đánh thức sai câu chat thường, và tách hub_root vs project_root.
- `session-map.py` phát hiện tài liệu dự án hiện tại + Cite-or-Abstain trong ngân sách < 1.500 tokens.
"""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
TOOL_CATALOG = ROOT / "agents" / "tool-catalog.json"


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


kh_mod = _load_mod("knowledge_hook_4in1", SCRIPTS / "knowledge-hook.py")
sm_mod = _load_mod("session_map_downstream", SCRIPTS / "session-map.py")


class TestToolAndProjectDocRouting(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.state_dir = self.tmp_dir / ".local"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.env = dict(os.environ, AGENT_BASE_STATE_DIR=str(self.state_dir), AGENT_BASE_NO_AUTO_LEARN="1")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_tool_catalog_has_25_real_scripts(self) -> None:
        data = json.loads(TOOL_CATALOG.read_text(encoding="utf-8"))
        tools = data.get("tools", [])
        self.assertGreaterEqual(len(tools), 25)
        for tool in tools:
            for field in ("id", "script", "command_template", "intents", "roles"):
                self.assertIn(field, tool, f"Thiếu trường {field} ở {tool}")
            self.assertTrue((ROOT / tool["script"]).is_file(), f"Thiếu script {tool['script']}")
            self.assertTrue(len(tool["intents"]) >= 2, f"Ít intent ở {tool['id']}")

    def test_knowledge_hook_routes_downstream_active_docs_and_warns_stale(self) -> None:
        doc_dir = self.tmp_dir / "doc" / "features"
        doc_dir.mkdir(parents=True, exist_ok=True)
        (self.tmp_dir / "doc" / "archive").mkdir(parents=True, exist_ok=True)
        (doc_dir / "uc04-filter.md").write_text("# UC-04 Bo loc don hang\n## Quy tac loc\nLoc theo ngay tao.\n", encoding="utf-8")
        (self.tmp_dir / "doc" / "archive" / "uc04-old.md").write_text("# UC-04 Old\n", encoding="utf-8")

        doc_index = {
            "schema_version": 1,
            "documents": [
                {
                    "path": "doc/features/uc04-filter.md",
                    "title": "UC-04 Bộ lọc đơn hàng",
                    "purpose": "Đặc tả bộ lọc đơn hàng theo ngày tạo và trạng thái",
                    "keywords": ["bo loc", "don hang", "uc04", "filter"],
                    "read_when": ["bo loc don hang"],
                    "status": "active",
                    "sections": [{"title": "Quy tắc lọc", "line": 2}],
                },
                {
                    "path": "doc/archive/uc04-old.md",
                    "title": "UC-04 Bản cũ",
                    "purpose": "Bộ lọc đơn hàng cũ đã thay thế",
                    "keywords": ["bo loc", "don hang", "uc04"],
                    "status": "superseded",
                    "sections": [{"title": "Cũ", "line": 1}],
                },
            ],
        }
        idx_file = self.tmp_dir / "doc" / "DOC-INDEX.json"
        idx_file.write_text(json.dumps(doc_index, ensure_ascii=False), encoding="utf-8")
        # Tạo file mới hơn DOC-INDEX.json để kích hoạt cảnh báo stale
        time.sleep(0.02)
        new_doc = doc_dir / "uc04-update.md"
        new_doc.write_text("# Update\n", encoding="utf-8")
        future_ts = idx_file.stat().st_mtime + 10.0
        os.utime(new_doc, (future_ts, future_ts))

        payload = {
            "conversationId": "conv-ds-1",
            "workspacePaths": [str(self.tmp_dir)],
            "cwd": str(self.tmp_dir),
            "lastUserInput": "Kiểm tra đặc tả bộ lọc đơn hàng UC-04",
        }
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "knowledge-hook.py")],
            input=json.dumps(payload, ensure_ascii=False),
            text=True,
            capture_output=True,
            env=self.env,
            cwd=str(self.tmp_dir),
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = json.loads(proc.stdout)
        msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("doc/features/uc04-filter.md", msg)
        self.assertNotIn("uc04-old.md", msg)
        self.assertIn("DOC-INDEX cũ", msg)
        self.assertLessEqual(kh_mod.estimate_tokens(msg), kh_mod.MAX_BUDGET_TOKENS)

        # Kiểm tra cả payload Claude Code (is_agy=False) có cwd nhưng không truyền --root và chạy từ ROOT
        claude_payload = {"prompt": "Kiểm tra đặc tả bộ lọc đơn hàng UC-04", "cwd": str(self.tmp_dir)}
        proc_cl = subprocess.run(
            [sys.executable, str(SCRIPTS / "knowledge-hook.py")],
            input=json.dumps(claude_payload, ensure_ascii=False),
            text=True,
            capture_output=True,
            env=self.env,
            cwd=str(ROOT),
            check=False,
        )
        self.assertEqual(proc_cl.returncode, 0, proc_cl.stderr)
        cl_msg = json.loads(proc_cl.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("doc/features/uc04-filter.md", cl_msg)

    def test_knowledge_hook_4in1_routes_cli_tools_and_stays_silent_on_casual(self) -> None:
        res = kh_mod.suggest(
            "vẽ sơ đồ architecture diagram bằng spec.json và drawio",
            root=ROOT,
            bypass_dedup=True,
            state_file=self.state_dir / "s.json",
            log_file=self.state_dir / "p.jsonl",
        )
        self.assertTrue(res["output"])
        self.assertNotIn("Kỹ năng:", res["output"])
        self.assertIn("ve-so-do", [t["id"] for t in res["tools"]])
        self.assertIn("Tool CLI:", res["output"])

        casual = kh_mod.suggest(
            "xin chào buổi sáng bạn khỏe không",
            root=ROOT,
            bypass_dedup=True,
            state_file=self.state_dir / "s.json",
            log_file=self.state_dir / "p.jsonl",
        )
        self.assertEqual(casual["output"], "")

    def test_session_map_detects_downstream_project_docs_and_role_profile(self) -> None:
        (self.tmp_dir / "PROJECT.md").write_text("# Downstream Project\n", encoding="utf-8")
        (self.tmp_dir / "doc").mkdir(parents=True, exist_ok=True)
        (self.tmp_dir / "doc" / "DOC-INDEX.json").write_text("{}", encoding="utf-8")
        (self.tmp_dir / "doc" / "ban-do-tai-lieu.md").write_text("# Map\n", encoding="utf-8")
        (self.state_dir / "role").write_text("ba", encoding="utf-8")

        orig_env = os.environ.get("AGENT_BASE_STATE_DIR")
        os.environ["AGENT_BASE_STATE_DIR"] = str(self.state_dir)
        try:
            text = sm_mod.generate_session_map(self.tmp_dir)
        finally:
            if orig_env is None:
                os.environ.pop("AGENT_BASE_STATE_DIR", None)
            else:
                os.environ["AGENT_BASE_STATE_DIR"] = orig_env

        self.assertIn("`ba`", text)
        self.assertIn("PROJECT.md", text)
        self.assertIn("doc/DOC-INDEX.json", text)
        self.assertIn("Cite-or-Abstain", text)
        self.assertLess(sm_mod.estimate_tokens(text), sm_mod.MAX_TOKEN_BUDGET)
        self.assertLess(len(text), sm_mod.MAX_OUTPUT_CHARS)

    def test_knowledge_hook_correction_signal_is_non_blocking(self) -> None:
        payload = {"prompt": "lần sau đừng dùng grep khi tra cứu symbol Java trong gdt-workspace"}
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "knowledge-hook.py"), "--root", str(ROOT)],
            input=json.dumps(payload, ensure_ascii=False),
            text=True,
            capture_output=True,
            env=self.env,
            cwd=str(ROOT),
            check=False,
        )
        self.assertEqual(proc.returncode, 0)

    def test_ordinary_vietnamese_meta_prompts_stay_silent_and_technical_still_hit(self) -> None:
        silent_prompts = (
            "kiểm tra lại xem còn cái gì còn lưu ý mà tôi chưa thể để ý hết được không",
            "còn 1 cái nữa chưa nói đến tri thức sao mỗi lần nhắc đến thì nó mới đi tìm",
            "thực hiện cho chính xác đi",
        )
        for p in silent_prompts:
            res = kh_mod.suggest(
                p,
                root=ROOT,
                bypass_dedup=True,
                state_file=self.state_dir / "s.json",
                log_file=self.state_dir / "p.jsonl",
            )
            self.assertEqual(res["output"], "", f"Prompt phổ thông không được đẩy tri thức: {p}")
            self.assertEqual(res["nodes"], [], f"Prompt phổ thông không được khớp node: {p}")

        tech_prompts = (
            "viết migration Liquibase thêm cột bảng postgres",
            "vẽ sơ đồ hoạt động check trùng",
            "viết unit test JUnit5 Mockito",
        )
        for p in tech_prompts:
            res = kh_mod.suggest(
                p,
                root=ROOT,
                bypass_dedup=True,
                state_file=self.state_dir / "s.json",
                log_file=self.state_dir / "p.jsonl",
            )
            self.assertTrue(res["output"], f"Prompt kỹ thuật phải trả về gợi ý: {p}")
            self.assertTrue(len(res["nodes"]) >= 1 or len(res["skills"]) >= 1 or len(res["tools"]) >= 1, p)


if __name__ == "__main__":
    unittest.main()
