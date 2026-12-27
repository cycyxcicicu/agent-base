"""End-to-end tests cho kiến trúc Đa Dự Án: Node.js, Python và GDT (Core · Stack · Profile)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOTSTRAP = ROOT / "scripts" / "bootstrap-project.py"
LIQUIBASE_GUARD = ROOT / "scripts" / "liquibase-guard.py"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent_core.core.project_config import load_project_config  # noqa: E402

_spec_gate = importlib.util.spec_from_file_location("chan_goi_mp", ROOT / "scripts" / "chan-khi-chua-doc-goi.py")
_mod_gate = importlib.util.module_from_spec(_spec_gate)
_spec_gate.loader.exec_module(_mod_gate)

_spec_sync = importlib.util.spec_from_file_location("sync_mp", ROOT / "scripts" / "sync-adapters.py")
_mod_sync = importlib.util.module_from_spec(_spec_sync)
_spec_sync.loader.exec_module(_mod_sync)


def _init_git_repo(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-b", "main"], cwd=path, check=True, capture_output=True)


class TestMultiProjectArchitecture(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_bootstrap(self, target: Path, extra_args: list[str]) -> None:
        cmd = [sys.executable, str(BOOTSTRAP), "--target", str(target), "--mode", "hidden", *extra_args]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_01_node_project_is_clean_and_neutral(self) -> None:
        proj = self.base / "my-node-app"
        _init_git_repo(proj)
        self._run_bootstrap(proj, ["--stack", "node-next", "--prefix", "my-node"])

        # Không mang tài liệu công ty hay skill/rule GDT/Java
        self.assertFalse((proj / "agents" / "knowledge" / "quy-trinh" / "cong-ty").exists())
        self.assertFalse((proj / ".agents" / "skills" / "ship-gdt").exists())
        self.assertFalse((proj / ".agents" / "skills" / "testlink-qa-writing").exists())
        self.assertFalse((proj / ".claude" / "rules" / "spring-jpa.md").exists())
        self.assertFalse((proj / ".claude" / "rules" / "testlink-qa.md").exists())

        # Có rule Core + rule Node
        self.assertTrue((proj / ".claude" / "rules" / "diagrams-json-first.md").is_file())
        self.assertTrue((proj / ".claude" / "rules" / "node-standards.md").is_file())

        cfg = load_project_config(proj, hub_root=ROOT)
        self.assertTrue(cfg["has_project_config"])
        self.assertEqual(cfg["prefix"], "my-node")
        self.assertEqual(cfg["liquibase_author"], "")

        # Dự án Node không bị chặn bởi MCP TestLink guard của GDT khi chạy hook dạng CLI độc lập
        tl_payload = json.dumps({"hookEventName": "PreToolUse", "session_id": "s-node", "tool_name": "mcp__testlink__testlink_create_test_case", "tool_input": {}, "cwd": str(proj)})
        r_tl = subprocess.run([sys.executable, str(ROOT / "scripts" / "chan-khi-chua-doc-goi.py"), "--root", str(proj), "--enforce"], input=tl_payload, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r_tl.returncode, 0, r_tl.stderr)
        self.assertEqual(json.loads(r_tl.stdout)["hookSpecificOutput"]["permissionDecision"], "allow")

    def test_02_python_project_is_isolated_from_gdt_and_hub_liquibase_author(self) -> None:
        proj = self.base / "my-py-app"
        _init_git_repo(proj)
        self._run_bootstrap(proj, ["--stack", "python", "--prefix", "my-py"])

        self.assertTrue((proj / ".claude" / "rules" / "python-standards.md").is_file())
        self.assertFalse((proj / ".claude" / "rules" / "rest-api.md").exists())

        # liquibase-guard trên dự án trung lập không ép author='ducnvh' kể cả khi chạy từ cwd=ROOT
        cs = proj / "db" / "changelog" / "001.sql"
        cs.parent.mkdir(parents=True, exist_ok=True)
        cs.write_text("--liquibase formatted sql\n--changeset alice:1\nCREATE TABLE t(id INT);\n--rollback DROP TABLE t;\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(LIQUIBASE_GUARD), str(cs)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_03_gdt_profile_preserves_all_gdt_rules_skills_and_guards(self) -> None:
        proj = self.base / "gdt-clone"
        _init_git_repo(proj)
        self._run_bootstrap(proj, ["--profile", "gdt", "--stack", "java-spring,liquibase", "--prefix", "gdt"])

        for rule in ("diagrams-json-first.md", "spring-jpa.md", "rest-api.md", "liquibase-migrations.md", "gdt-liquibase-author.md", "testlink-qa.md"):
            self.assertTrue((proj / ".claude" / "rules" / rule).is_file(), f"Thiếu rule GDT: {rule}")
        self.assertTrue((proj / "agents" / "knowledge" / "quy-trinh" / "cong-ty").is_dir())
        self.assertTrue((proj / ".agents" / "skills" / "liquibase-gdt").is_dir())

        cfg = load_project_config(proj, hub_root=ROOT)
        self.assertEqual(cfg["profile"], "gdt")
        self.assertEqual(cfg["liquibase_author"], "ducnvh")

        # GDT vẫn chặn author != ducnvh
        cs = proj / "db" / "changelog" / "002.sql"
        cs.parent.mkdir(parents=True, exist_ok=True)
        cs.write_text("--liquibase formatted sql\n--changeset bob:2\nCREATE TABLE x(id INT);\n--rollback DROP TABLE x;\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(LIQUIBASE_GUARD), str(cs)], cwd=proj, capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(r.returncode, 0)

        # GDT vẫn chặn TestLink MCP khi chạy hook dạng CLI độc lập
        tl_payload = json.dumps({"hookEventName": "PreToolUse", "session_id": "s-gdt", "tool_name": "mcp__testlink__testlink_create_test_case", "tool_input": {}, "cwd": str(proj)})
        r_tl = subprocess.run([sys.executable, str(ROOT / "scripts" / "chan-khi-chua-doc-goi.py"), "--root", str(proj), "--enforce"], input=tl_payload, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r_tl.returncode, 0, r_tl.stderr)
        self.assertEqual(json.loads(r_tl.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_04_sync_global_claude_does_not_leak_other_projects(self) -> None:
        from unittest.mock import patch
        fake_global = self.base / "global_settings.json"
        fake_global.write_text(json.dumps({"permissions": {"additionalDirectories": []}}), encoding="utf-8")
        with patch.object(_mod_sync, "_load_registered_project_dirs", return_value=["/tmp/other-client-repo"]) as mock_loader:
            _mod_sync.sync_global_claude_permissions({"permissions": {"allow": ["Read"], "deny": [], "ask": [], "additionalDirectories": []}}, target_path=fake_global)
        mock_loader.assert_not_called()
        saved = json.loads(fake_global.read_text(encoding="utf-8"))
        self.assertEqual(saved["permissions"]["additionalDirectories"], [])


if __name__ == "__main__":
    unittest.main()
