#!/usr/bin/env python3
"""tests/test_sync_mcp.py

Kiểm thử bộ đồng bộ MCP đa nền tảng (scripts/sync-mcp.py):
- Xuất Claude Code đúng tên `.mcp.json` (không dùng `mcp.json`) và tự xóa `mcp.json` legacy.
- Lọc server theo `scope: "project"` và `projects: [...]` (loại khỏi global, chỉ vào đúng dự án).
- Tự động thêm `.mcp.json` vào `.gitignore`.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYNC_MCP_PATH = ROOT / "scripts" / "sync-mcp.py"

_spec = importlib.util.spec_from_file_location("sync_mcp", str(SYNC_MCP_PATH))
sync_mcp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sync_mcp)


class TestSyncMcp(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="test_sync_mcp_"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_sync_project_writes_dot_mcp_json_removes_legacy_and_updates_gitignore(self) -> None:
        proj = self.tmp_dir / "demo-proj"
        proj.mkdir()
        legacy = proj / "mcp.json"
        legacy.write_text('{"mcpServers": {}}\n', encoding="utf-8")

        servers = {
            "xerj": {"command": "xerj", "args": ["mcp"], "disabled": False},
            "disabled-srv": {"command": "noop", "disabled": True},
        }
        sync_mcp.sync_project(proj, servers)

        self.assertFalse(legacy.exists(), "File legacy mcp.json phải bị xóa")
        dot_mcp = proj / ".mcp.json"
        self.assertTrue(dot_mcp.is_file(), "Phải sinh file .mcp.json")
        data = json.loads(dot_mcp.read_text(encoding="utf-8"))
        self.assertIn("xerj", data["mcpServers"])
        self.assertNotIn("disabled-srv", data["mcpServers"])

        gitignore = (proj / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".mcp.json", gitignore)

    def test_filter_servers_by_scope_and_projects(self) -> None:
        servers = {
            "xerj": {"command": "xerj", "scope": "global"},
            "default-global": {"command": "npx"},
            "mantisbt": {"command": "mantisbt", "scope": "project", "projects": ["gdt-workspace"]},
        }

        global_only = sync_mcp.filter_servers(servers, is_global=True)
        self.assertEqual(set(global_only.keys()), {"xerj", "default-global"})

        gdt_proj = sync_mcp.filter_servers(servers, target_name="gdt-workspace", is_global=False)
        self.assertEqual(set(gdt_proj.keys()), {"xerj", "default-global", "mantisbt"})

        other_proj = sync_mcp.filter_servers(servers, target_name="tiktok_shoppe_jt", is_global=False)
        self.assertEqual(set(other_proj.keys()), {"xerj", "default-global"})

    def test_set_server_disabled_toggles_without_losing_existing_keys(self) -> None:
        local_file = self.tmp_dir / "mcp-servers.local.json"
        local_file.write_text(
            json.dumps({"mcpServers": {"custom": {"command": "echo", "env": {"TOKEN": "keep"}, "disabled": False}}}),
            encoding="utf-8",
        )
        toggled = sync_mcp.set_server_disabled(local_file, ["chrome-devtools-mcp,custom"], True)
        self.assertEqual(toggled, ["chrome-devtools-mcp", "custom"])

        saved = json.loads(local_file.read_text(encoding="utf-8"))
        self.assertTrue(saved["mcpServers"]["chrome-devtools-mcp"]["disabled"])
        self.assertTrue(saved["mcpServers"]["custom"]["disabled"])
        self.assertEqual(saved["mcpServers"]["custom"]["env"]["TOKEN"], "keep")

        sync_mcp.set_server_disabled(local_file, ["custom"], False)
        saved2 = json.loads(local_file.read_text(encoding="utf-8"))
        self.assertFalse(saved2["mcpServers"]["custom"]["disabled"])


if __name__ == "__main__":
    unittest.main()
