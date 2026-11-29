#!/usr/bin/env python3
"""tests/test_auto_learn_and_guards.py

Kiểm thử các công cụ tự động hóa mới:
- auto-learn-detect.py --toolify --write-drafts (tổng hợp lỗi/hỏi lặp >= 2 lần thành draft CLI + test)
- liquibase-guard.py --require-rollback
- security-hook.py kiểm tra lọc Maven trên accounting-service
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

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), str(SCRIPTS / f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


security_hook = _load("security-hook")
liquibase_guard = _load("liquibase-guard")


class TestAutoLearnAndGuards(unittest.TestCase):
    def test_toolify_detects_repeated_friction_and_writes_drafts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            state_dir = tmp_path / ".local"
            state_dir.mkdir(parents=True)
            rows = [
                {"vai": "dev", "cong_cu": "Edit", "muc_tieu": "docs/source/spec.pdf", "ly_do": "ngoai pham vi"},
                {"vai": "dev", "cong_cu": "Edit", "muc_tieu": "docs/source/spec.pdf", "ly_do": "ngoai pham vi"},
                {"vai": "qa", "cong_cu": "Bash", "muc_tieu": "npm install", "ly_do": "readonly"},
            ]
            (state_dir / "vi-pham-vai.jsonl").write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                encoding="utf-8",
            )
            out_dir = tmp_path / "drafts"
            res = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "auto-learn-detect.py"),
                    "--toolify",
                    "--write-drafts",
                    "--root",
                    str(tmp_path),
                    "--out-dir",
                    str(out_dir),
                ],
                env=dict(os.environ, AGENT_BASE_STATE_DIR=str(state_dir)),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(len(payload["candidates"]), 1)
            self.assertEqual(payload["candidates"][0]["count"], 2)
            self.assertTrue((out_dir / "check_dev_edit.py").is_file())
            self.assertTrue((out_dir / "test_check_dev_edit.py").is_file())

    def test_liquibase_require_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "001-create.xml"
            p.write_text(
                '<databaseChangeLog><changeSet id="1" author="ducnvh"><createTable tableName="t"/></changeSet></databaseChangeLog>',
                encoding="utf-8",
            )
            errs = liquibase_guard.check_liquibase_file(p, require_rollback=True)
            self.assertTrue(any("MISSING_LIQUIBASE_ROLLBACK" in e for e in errs))

            p.write_text(
                '<databaseChangeLog><changeSet id="1" author="ducnvh"><createTable tableName="t"/><rollback><dropTable tableName="t"/></rollback></changeSet></databaseChangeLog>',
                encoding="utf-8",
            )
            self.assertEqual(liquibase_guard.check_liquibase_file(p, require_rollback=True), [])

    def test_accounting_maven_filter_guard(self) -> None:
        blocked, msg = security_hook.check_command_violation("./mvnw test", cwd="/tmp/accounting-service")
        self.assertTrue(blocked)
        self.assertIn("-Dtest=", msg)

        ok, _ = security_hook.check_command_violation("./mvnw test -Dtest=OrderServiceTest", cwd="/tmp/accounting-service")
        self.assertFalse(ok)

        blocked_spot, msg_spot = security_hook.check_command_violation("./mvnw spotless:apply", cwd="/tmp/accounting-service")
        self.assertTrue(blocked_spot)
        self.assertIn("-DspotlessFiles=", msg_spot)

        ok_other, _ = security_hook.check_command_violation("./mvnw test", cwd="/tmp/other-service")
        self.assertFalse(ok_other)


if __name__ == "__main__":
    unittest.main()
