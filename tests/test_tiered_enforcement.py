#!/usr/bin/env python3
"""tests/test_tiered_enforcement.py

Kiểm thử cơ chế ép buộc 2 tầng (--mode tiered) cho:
- scripts/chuyen-hook-theo-cong-cu.py (Safety Floor, Tier 1 warn vs Tier 2 deny, Tool Redirect Guard)
- scripts/chan-khi-chua-doc-goi.py (AGY engine, Tier 1 Leaf allow, Tier 2 trunk/card/human-doc deny & PostToolUse unlock ngoài repo)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
CHUYEN_HOOK = SCRIPTS / "chuyen-hook-theo-cong-cu.py"
CHAN_GOI = SCRIPTS / "chan-khi-chua-doc-goi.py"
QUYEN_CFG = ROOT / "agents" / "quyen-theo-vai.json"
VUNG_CFG = ROOT / "agents" / "vung-tri-thuc.json"


def _run_json_hook(script: Path, payload: dict, args: list[str], env: dict[str, str], cwd: Path) -> tuple[int, str, str]:
    proc = subprocess.run(
        [sys.executable, str(script), *args],
        input=json.dumps(payload, ensure_ascii=False),
        text=True,
        capture_output=True,
        env=env,
        cwd=str(cwd),
        check=False,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


class TestTieredEnforcement(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp())
        (self.tmp_dir / ".local").mkdir(parents=True, exist_ok=True)
        (self.tmp_dir / "src").mkdir(parents=True, exist_ok=True)
        self.state_dir = self.tmp_dir / ".state"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.env = dict(os.environ, AGENT_BASE_STATE_DIR=str(self.state_dir))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_chuyen_hook_tiered_always_denies_safety_floor_at_tier1(self) -> None:
        (self.tmp_dir / ".local" / "role").write_text("dev", encoding="utf-8")
        rm_payload = {
            "conversationId": "c1",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "run_command", "args": {"CommandLine": "rm -rf /*"}},
        }
        code, out, _ = _run_json_hook(
            CHUYEN_HOOK,
            rm_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG), "--vung", str(VUNG_CFG)],
            self.env,
            self.tmp_dir,
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "deny")

        env_payload = {
            "conversationId": "c2",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "write_file", "args": {"Path": ".env.local", "Content": "SECRET=1"}},
        }
        _, out2, _ = _run_json_hook(
            CHUYEN_HOOK,
            env_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG)],
            self.env,
            self.tmp_dir,
        )
        self.assertEqual(json.loads(out2)["decision"], "deny")

    def test_chuyen_hook_tiered_tier1_warns_and_tier2_denies_role_violation(self) -> None:
        (self.tmp_dir / ".local" / "role").write_text("reviewer", encoding="utf-8")
        leaf_payload = {
            "conversationId": "c-t1",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "edit_file", "args": {"Path": "src/leaf.py"}},
        }
        _, out1, err1 = _run_json_hook(
            CHUYEN_HOOK,
            leaf_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG)],
            self.env,
            self.tmp_dir,
        )
        self.assertEqual(json.loads(out1)["decision"], "allow")
        self.assertIn("WARN ONLY", err1)

        trunk_payload = {
            "conversationId": "c-t2",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "edit_file", "args": {"Path": "scripts/core_gate.py"}},
        }
        _, out2, _ = _run_json_hook(
            CHUYEN_HOOK,
            trunk_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG)],
            self.env,
            self.tmp_dir,
        )
        res2 = json.loads(out2)
        self.assertEqual(res2["decision"], "deny")
        self.assertIn("chon-vai.py", res2["reason"])

        # Kích hoạt Tier 2 bằng Task Card status: doing
        (self.tmp_dir / "tasks").mkdir(parents=True, exist_ok=True)
        (self.tmp_dir / "tasks" / "T-1.md").write_text("---\nid: T-1\nstatus: doing\n---\n", encoding="utf-8")
        _, out3, _ = _run_json_hook(
            CHUYEN_HOOK,
            leaf_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG)],
            self.env,
            self.tmp_dir,
        )
        self.assertEqual(json.loads(out3)["decision"], "deny")

    def test_chuyen_hook_tool_redirect_guard_drawio_and_gdoc(self) -> None:
        (self.tmp_dir / ".local" / "role").write_text("dev", encoding="utf-8")
        (self.tmp_dir / "tasks").mkdir(parents=True, exist_ok=True)
        (self.tmp_dir / "tasks" / "T-2.md").write_text("---\nid: T-2\nstatus: doing\n---\n", encoding="utf-8")

        drawio_payload = {
            "conversationId": "c-draw",
            "cwd": str(self.tmp_dir),
            "toolCall": {
                "name": "write_to_file",
                "args": {"TargetFile": "docs/diagrams/flow.drawio", "CodeContent": "<mxfile host='app'>...</mxfile>"},
            },
        }
        _, out_draw, _ = _run_json_hook(
            CHUYEN_HOOK,
            drawio_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG)],
            self.env,
            self.tmp_dir,
        )
        res_draw = json.loads(out_draw)
        self.assertEqual(res_draw["decision"], "deny")
        self.assertIn("ve-so-do.py", res_draw["reason"])

        gdoc_payload = {
            "conversationId": "c-gdoc",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "run_command", "args": {"CommandLine": "curl -s https://docs.google.com/document/d/abc"}},
        }
        _, out_gdoc, _ = _run_json_hook(
            CHUYEN_HOOK,
            gdoc_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG)],
            self.env,
            self.tmp_dir,
        )
        res_gdoc = json.loads(out_gdoc)
        self.assertEqual(res_gdoc["decision"], "deny")
        self.assertIn("gdoc-tool.py", res_gdoc["reason"])

    def test_chuyen_hook_lead_tier2_never_suggests_chon_vai(self) -> None:
        (self.tmp_dir / ".local" / "role").write_text("lead", encoding="utf-8")
        trunk_payload = {
            "conversationId": "c-lead-t2",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "edit_file", "args": {"Path": "scripts/core_gate.py"}},
        }
        _, out, _ = _run_json_hook(
            CHUYEN_HOOK,
            trunk_payload,
            ["--engine", "antigravity", "--mode", "tiered", "--config", str(QUYEN_CFG)],
            self.env,
            self.tmp_dir,
        )
        res = json.loads(out)
        self.assertEqual(res["decision"], "deny")
        self.assertIn("invoke_subagent", res["reason"])
        self.assertNotIn("chon-vai.py", res["reason"])

    def test_chan_khi_chua_doc_goi_tiered_and_external_skill_unlock(self) -> None:
        # Đặt policy giả lập có trunk_paths, file_knowledge_map và writing_audience=human
        (self.tmp_dir / "agents").mkdir(parents=True, exist_ok=True)
        policy = {
            "global_defaults": {
                "trunk_paths": ["scripts/**", "**/migrations/**"],
                "file_knowledge_map": [
                    {"globs": ["**/migrations/**", "**/*.sql"], "knowledge_ids": ["zero-downtime-migrations"], "skills": ["database-migrations"]},
                ],
            },
            "roles": {
                "dba": {"skills_bat_buoc": ["postgres-patterns"], "writing_audience": "mixed"},
                "ba": {"skills_bat_buoc": ["in-your-own-words"], "writing_audience": "human"},
            },
        }
        (self.tmp_dir / "agents" / "quyen-theo-vai.json").write_text(json.dumps(policy), encoding="utf-8")
        (self.state_dir / "role").write_text("dba", encoding="utf-8")

        # 1. Tier 1 Leaf (src/leaf.py, không có Task Card): cho phép allow
        leaf_call = {"conversationId": "g1", "cwd": str(self.tmp_dir), "toolCall": {"name": "edit_file", "args": {"Path": "src/leaf.py"}}}
        _, out_leaf, _ = _run_json_hook(CHAN_GOI, leaf_call, ["--engine", "antigravity", "--event", "PreToolUse", "--mode", "tiered"], self.env, self.tmp_dir)
        self.assertEqual(json.loads(out_leaf)["decision"], "allow")

        # 2. Tier 2 Migration (**/migrations/** thuộc trunk_paths & file_knowledge_map): chặn thiếu skill
        mig_call = {"conversationId": "g2", "cwd": str(self.tmp_dir), "toolCall": {"name": "write_file", "args": {"Path": "db/migrations/V1__init.sql"}}}
        _, out_mig, _ = _run_json_hook(CHAN_GOI, mig_call, ["--engine", "antigravity", "--event", "PreToolUse", "--mode", "tiered"], self.env, self.tmp_dir)
        res_mig = json.loads(out_mig)
        self.assertEqual(res_mig["decision"], "deny")
        self.assertIn("database-migrations", res_mig["reason"])

        # 3. PostToolUse đọc SKILL.md ngoài repo (/Users/.../Documents/skill/...) -> mở khóa
        ext_skill_read = {
            "conversationId": "g3",
            "cwd": str(self.tmp_dir),
            "toolCall": {"name": "read_file", "args": {"Path": "/external/skill/database-migrations/SKILL.md"}},
        }
        _run_json_hook(CHAN_GOI, ext_skill_read, ["--event", "PostToolUse"], self.env, self.tmp_dir)
        _run_json_hook(
            CHAN_GOI,
            {"conversationId": "g4", "cwd": str(self.tmp_dir), "toolCall": {"name": "read_file", "args": {"Path": "/external/skill/postgres-patterns/SKILL.md"}}},
            ["--event", "PostToolUse"],
            self.env,
            self.tmp_dir,
        )
        _run_json_hook(
            CHAN_GOI,
            {"conversationId": "g5", "cwd": str(self.tmp_dir), "toolCall": {"name": "read_file", "args": {"Path": "agents/knowledge/zero-downtime-migrations.md"}}},
            ["--event", "PostToolUse"],
            self.env,
            self.tmp_dir,
        )
        _, out_after, _ = _run_json_hook(CHAN_GOI, mig_call, ["--engine", "antigravity", "--event", "PreToolUse", "--mode", "tiered"], self.env, self.tmp_dir)
        self.assertEqual(json.loads(out_after)["decision"], "allow")

        # 4. Vai human (ba) sửa docs/spec/uc01.md ở Tier 2 (có card doing): bắt buộc in-your-own-words hoặc humanizer
        (self.state_dir / "role").write_text("ba", encoding="utf-8")
        (self.tmp_dir / "tasks").mkdir(parents=True, exist_ok=True)
        (self.tmp_dir / "tasks" / "T-10.md").write_text("---\nid: T-10\nstatus: doing\n---\n", encoding="utf-8")
        spec_call = {"conversationId": "g6", "cwd": str(self.tmp_dir), "toolCall": {"name": "replace_file_content", "args": {"TargetFile": "docs/spec/uc01.md"}}}
        _, out_spec, _ = _run_json_hook(CHAN_GOI, spec_call, ["--engine", "antigravity", "--event", "PreToolUse", "--mode", "tiered"], self.env, self.tmp_dir)
        self.assertEqual(json.loads(out_spec)["decision"], "deny")


if __name__ == "__main__":
    unittest.main()
