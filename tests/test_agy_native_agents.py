#!/usr/bin/env python3
"""tests/test_agy_native_agents.py

Kiểm chứng sinh đồng bộ 21 vai Antigravity (.agents/agents/*.md + .agents/role-hooks/*.json),
cấu hình always_on cho 01-orchestration.md, hướng dẫn GEMINI.md, và cổng kiểm chinh-sach-check + tool-catalog.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

_spec = importlib.util.spec_from_file_location("sync_adapters_agy", ROOT / "scripts" / "sync-adapters.py")
_argv = sys.argv
try:
    sys.argv = [str(ROOT / "scripts" / "sync-adapters.py"), "--check"]
    sa = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(sa)
finally:
    sys.argv = _argv


class TestAgyNativeBuilders(unittest.TestCase):
    def test_build_lead_primary_agent(self) -> None:
        meta = {"name": "lead", "description": "Lead", "mode": "primary", "bash": "readonly",
                "web": "deny", "model_tier": "strong", "edit_allow": ["tasks/**"]}
        text = sa.build_antigravity_agent(meta, "# Lead\nBody", "agents/roles/lead.md", ["dev", "reviewer"])
        self.assertIn("mainAgent: true", text)
        self.assertIn("subagent: false", text)
        self.assertIn("model: pro", text)
        self.assertIn("../role-hooks/lead.json", text)
        self.assertIn("dev.md", text)
        self.assertIn("invoke_subagent", text)
        self.assertNotIn("search_web", text)

    def test_build_dev_and_runner_and_researcher_tools(self) -> None:
        dev_meta = {"name": "dev", "description": "Dev", "mode": "all", "bash": "full",
                    "web": "deny", "model_tier": "standard", "edit_allow": ["*"]}
        dev_txt = sa.build_antigravity_agent(dev_meta, "# Dev\nBody", "agents/roles/dev.md", [])
        self.assertIn("mainAgent: false", dev_txt)
        self.assertIn("subagent: true", dev_txt)
        self.assertIn("model: flash", dev_txt)
        self.assertIn("- edit_file", dev_txt)
        self.assertIn("- write_file", dev_txt)
        self.assertIn("- run_command", dev_txt)
        self.assertNotIn("search_web", dev_txt)
        self.assertNotIn("call_mcp_tool", dev_txt)
        self.assertNotIn("list_resources", dev_txt)
        self.assertNotIn("read_resource", dev_txt)

        run_meta = {"name": "runner", "description": "Runner", "mode": "all", "bash": "readonly",
                    "web": "deny", "model_tier": "fast", "edit_allow": []}
        run_txt = sa.build_antigravity_agent(run_meta, "# Runner\nBody", "agents/roles/runner.md", [])
        self.assertIn("model: flash_lite", run_txt)
        self.assertIn("- run_command", run_txt)
        self.assertNotIn("- edit_file", run_txt)
        self.assertNotIn("- write_file", run_txt)

        res_meta = {"name": "researcher", "description": "Researcher", "mode": "all", "bash": "deny",
                    "web": "allow", "model_tier": "standard", "edit_allow": ["docs/**"]}
        res_txt = sa.build_antigravity_agent(res_meta, "# Researcher\nBody", "agents/roles/researcher.md", [])
        self.assertIn("- search_web", res_txt)

    def test_build_antigravity_role_hook_json(self) -> None:
        raw = sa.build_antigravity_role_hook("reviewer", has_edit=True)
        data = json.loads(raw)
        self.assertIn("agent-role-guard", data)
        self.assertIn("agent-delegation-guard", data)
        role_cmd = data["agent-role-guard"]["PreToolUse"][0]["hooks"][0]["command"]
        self.assertIn("--role reviewer", role_cmd)
        self.assertIn("--mode enforce --lock-policy", role_cmd)
        del_cmd = data["agent-delegation-guard"]["PreToolUse"][0]["hooks"][0]["command"]
        self.assertIn("kiem-giao-viec-agy.py", del_cmd)
        self.assertIn("--role reviewer", del_cmd)


class TestAgyGeneratedOutputsInRepo(unittest.TestCase):
    def test_21_agents_and_role_hooks_and_orchestration_always_on(self) -> None:
        agents_dir = ROOT / ".agents" / "agents"
        hooks_dir = ROOT / ".agents" / "role-hooks"
        self.assertTrue(agents_dir.is_dir(), "thiếu .agents/agents/")
        self.assertTrue(hooks_dir.is_dir(), "thiếu .agents/role-hooks/")
        self.assertEqual(len(list(agents_dir.glob("*.md"))), 21)
        self.assertEqual(len(list(hooks_dir.glob("*.json"))), 21)

        orch = (ROOT / ".agents" / "rules" / "01-orchestration.md").read_text(encoding="utf-8")
        self.assertIn("trigger: always_on", orch)
        self.assertIn(".agents/agents/", orch)

        gemini = (ROOT / "GEMINI.md").read_text(encoding="utf-8")
        self.assertIn(".agents/agents/", gemini)
        self.assertIn("invoke_subagent", gemini)
        self.assertIn("agents/model-theo-tang.json", gemini)


class TestChinhSachCheckAgyAndCatalog(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        for rel in ("agents", ".agents/agents", ".agents/role-hooks", "scripts"):
            (self.tmp / rel).mkdir(parents=True, exist_ok=True)
        for src in (ROOT / "agents" / "roles").glob("*.md"):
            dest = self.tmp / "agents" / "roles" / src.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dest)
        for src in (ROOT / ".agents" / "agents").glob("*.md"):
            shutil.copy(src, self.tmp / ".agents" / "agents" / src.name)
        for src in (ROOT / ".agents" / "role-hooks").glob("*.json"):
            shutil.copy(src, self.tmp / ".agents" / "role-hooks" / src.name)
        for f in ("quyen-theo-vai.json", "vung-tri-thuc.json", "model-theo-tang.json", "tool-catalog.json"):
            shutil.copy(ROOT / "agents" / f, self.tmp / "agents" / f)
        (self.tmp / "agents" / "executors").mkdir(exist_ok=True)
        shutil.copy(ROOT / "agents" / "executors" / "agy.md", self.tmp / "agents" / "executors" / "agy.md")
        pol = json.loads((ROOT / "agents" / "quyen-theo-vai.json").read_text(encoding="utf-8"))
        for rel in pol["global_defaults"]["policy_protected_paths"]:
            p = self.tmp / rel
            if not p.exists():
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("x", encoding="utf-8")
        for s in (ROOT / "scripts").glob("*.py"):
            shutil.copy(s, self.tmp / "scripts" / s.name)
        for s in (ROOT / "tools").rglob("*.py"):
            dest = self.tmp / s.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(s, dest)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_check(self) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "chinh-sach-check.py"), "--root", str(self.tmp), "--skip-sync"],
            text=True, capture_output=True, check=False,
        )

    def test_detects_missing_agy_agent_wrong_model_and_missing_catalog_script(self) -> None:
        ok_res = self._run_check()
        self.assertEqual(ok_res.returncode, 0, ok_res.stdout)

        (self.tmp / ".agents" / "agents" / "dev.md").unlink()
        res1 = self._run_check()
        self.assertEqual(res1.returncode, 1)
        self.assertIn("dev.md", res1.stdout)

        shutil.copy(ROOT / ".agents" / "agents" / "dev.md", self.tmp / ".agents" / "agents" / "dev.md")
        runner_p = self.tmp / ".agents" / "agents" / "runner.md"
        runner_p.write_text(runner_p.read_text(encoding="utf-8").replace("model: flash_lite", "model: pro"), encoding="utf-8")
        res2 = self._run_check()
        self.assertEqual(res2.returncode, 1)
        self.assertIn("runner.md", res2.stdout)

        shutil.copy(ROOT / ".agents" / "agents" / "runner.md", runner_p)
        cat_p = self.tmp / "agents" / "tool-catalog.json"
        cat = json.loads(cat_p.read_text(encoding="utf-8"))
        cat["tools"].append({"id": "ghost-tool", "script": "scripts/khong-ton-tai.py", "command_template": "x", "intents": ["x"], "roles": ["dev"]})
        cat_p.write_text(json.dumps(cat), encoding="utf-8")
        res3 = self._run_check()
        self.assertEqual(res3.returncode, 1)
        self.assertIn("khong-ton-tai.py", res3.stdout)


class TestToolCatalogDiscovery(unittest.TestCase):
    def test_new_tools_registered_and_routed_by_knowledge_hook(self) -> None:
        catalog = json.loads((ROOT / "agents" / "tool-catalog.json").read_text(encoding="utf-8"))
        ids = {t["id"]: t["script"] for t in catalog["tools"]}
        for tid, script in (
            ("testlink-lint", "tools/qa/testlink-lint.py"),
            ("testlink-reconcile", "tools/qa/testlink-reconcile.py"),
            ("agy-giao", "scripts/agy-giao.py"),
            ("chinh-sach-check", "scripts/chinh-sach-check.py"),
        ):
            self.assertEqual(ids.get(tid), script)
            self.assertTrue((ROOT / script).is_file())

        payload = {"lastUserInput": "Hãy chạy testlink lint kiểm chuẩn XML và chạy chinh-sach-check"}
        res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "knowledge-hook.py"), "--root", str(ROOT), "--bypass-dedup", "--text"],
            cwd=ROOT, input=json.dumps(payload), text=True, capture_output=True, check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("testlink-lint.py", res.stdout)


if __name__ == "__main__":
    unittest.main()
