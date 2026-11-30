#!/usr/bin/env python3
"""tests/test_quyen_theo_vai_audit.py

Các điểm lệch quyền đã xác minh trong agents/quyen-theo-vai.json (pha 3):
web chỉ researcher, bash_allow không quá rộng, dev có vùng tri thức kiểm thử.
"""

from __future__ import annotations

import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
POLICY = json.loads((ROOT / "agents" / "quyen-theo-vai.json").read_text(encoding="utf-8"))
VUNG = json.loads((ROOT / "agents" / "vung-tri-thuc.json").read_text(encoding="utf-8"))

_spec = importlib.util.spec_from_file_location("ep_quyen", ROOT / "scripts" / "ep-quyen-theo-vai.py")
ep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ep)


def _bash(role: str, command: str) -> bool:
    with mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "AGENT_BASE_POLICY_EDIT"}, clear=True):
        return ep.evaluate_tool_call("Bash", {"command": command}, role, POLICY, ROOT)[0]


class TestWebOnlyResearcher(unittest.TestCase):
    def test_only_researcher_has_web_tools(self) -> None:
        for name, cfg in POLICY["roles"].items():
            has_web_tool = any(t in cfg.get("tools", []) for t in ("WebFetch", "WebSearch"))
            if name == "researcher":
                self.assertEqual(cfg["web"], "allow")
                self.assertTrue(has_web_tool)
                continue
            self.assertEqual(cfg["web"], "deny", name)
            self.assertFalse(has_web_tool, f"{name} còn WebFetch/WebSearch trong tools")
            for tool in ("WebFetch", "WebSearch"):
                self.assertIn(tool, cfg.get("disallowedTools", []), f"{name} thiếu {tool} trong disallowedTools")


class TestBashAllowNotTooWide(unittest.TestCase):
    TOO_WIDE = {
        "mvnw*", ".\\mvnw.cmd*", "./mvnw*", "gradlew*", ".\\gradlew.bat*", "./gradlew*",
        "liquibase*", "flyway*", "alembic*", "npx prisma migrate*", "curl *",
    }

    def test_no_overly_broad_patterns(self) -> None:
        for name, cfg in POLICY["roles"].items():
            wide = self.TOO_WIDE & set(cfg.get("bash_allow", []))
            self.assertFalse(wide, f"{name} còn mẫu quá rộng: {sorted(wide)}")

    def test_runner_wrapper_only_safe_goals(self) -> None:
        for cmd in ("./mvnw test", "./mvnw -q test -pl x", "./mvnw verify", "mvnw test", "./gradlew test", "./gradlew check"):
            self.assertTrue(_bash("runner", cmd), cmd)
        for cmd in ("./mvnw deploy", "./mvnw install", "./mvnw exec:java", "./gradlew publish", ".\\mvnw.cmd deploy"):
            self.assertFalse(_bash("runner", cmd), cmd)

    def test_dba_migration_tools_read_only(self) -> None:
        for cmd in ("liquibase status", "liquibase validate", "liquibase update-sql", "flyway info", "flyway validate",
                    "alembic current", "alembic history", "npx prisma migrate status", "npx prisma migrate diff"):
            self.assertTrue(_bash("dba", cmd), cmd)
        for cmd in ("liquibase update", "liquibase rollback", "liquibase drop-all", "flyway migrate", "flyway clean",
                    "alembic upgrade head", "alembic downgrade -1", "npx prisma migrate reset", "npx prisma migrate deploy"):
            self.assertFalse(_bash("dba", cmd), cmd)

    def test_sre_curl_read_only(self) -> None:
        for cmd in ("curl -s http://svc/health", "curl -sS http://svc/health", "curl -I http://svc", "curl http://svc/ready"):
            self.assertTrue(_bash("sre", cmd), cmd)
        for cmd in ("curl -X POST http://svc", "curl -s -X DELETE http://svc", "curl -s -d x=1 http://svc",
                    "curl --data x http://svc", "curl -s -o out.bin http://svc", "curl -O http://svc/f",
                    "curl -T f http://svc", "curl -F a=b http://svc", "curl --upload-file f http://svc", "curl ftp://x"):
            self.assertFalse(_bash("sre", cmd), cmd)

    def test_dba_flyway_allowed_prefix_cannot_smuggle_mutation(self) -> None:
        self.assertTrue(_bash("dba", "flyway info"))
        self.assertTrue(_bash("dba", "flyway validate"))
        for cmd in ("flyway info migrate", "flyway validate clean", "flyway info undo", "flyway info repair",
                    "flyway validate baseline"):
            self.assertFalse(_bash("dba", cmd), cmd)

    def test_runner_wrapper_prefix_cannot_smuggle_deploy(self) -> None:
        for cmd in ("./mvnw test", "./mvnw verify", "./mvnw compile", "./gradlew test", "./gradlew check",
                    "./gradlew build", "./mvnw clean test", "./mvnw clean verify", "./mvnw -pl core test",
                    "./mvnw -q -pl core,api test", "mvn test", "mvn verify",
                    # Tên chứa chữ deploy/install/publish/exec KHÔNG phải goal: không được chặn nhầm.
                    "./mvnw test -Dtest=InstallServiceTest", "./mvnw -pl deploy-module test",
                    "./mvnw test -Dtest=DeployServiceTest", "./gradlew test --tests *ExecutorTest",
                    "./gradlew test --tests com.acme.PublishTest", "./mvnw -pl installer-core test"):
            self.assertTrue(_bash("runner", cmd), cmd)
        for cmd in ("./mvnw test deploy", "./mvnw verify install", "./mvnw test exec:java", "./mvnw test publish",
                    "./gradlew test publish", "./gradlew check install", ".\\mvnw.cmd test deploy",
                    "./mvnw clean deploy", "./mvnw -pl core deploy", "mvn test deploy", "./mvnw clean install",
                    "./mvnw test org.codehaus.mojo:exec-maven-plugin:java", "./mvnw test deploy:deploy-file",
                    "./mvnw test org.apache.maven.plugins:maven-deploy-plugin:deploy", "./mvnw test antrun:run",
                    "./mvnw verify release:perform", "./gradlew check publishToMavenLocal",
                    "./gradlew build publishAllPublicationsToCentralRepository", "./gradlew test deploy",
                    "./mvnw test install -DskipTests", "./mvnw test deploy -Pprod"):
            self.assertFalse(_bash("runner", cmd), cmd)

    def test_sre_curl_combined_short_flags_cannot_write(self) -> None:
        for cmd in ("curl -sS http://svc/health", "curl -I http://svc", "curl --head http://svc", "curl -s http://svc",
                    "curl -s http://my-top-api/x", "curl -s https://svc-doc.internal/health", "curl -sSL http://svc",
                    "curl http://svc-order/ready"):
            self.assertTrue(_bash("sre", cmd), cmd)
        for cmd in ("curl -sXPOST http://svc", "curl -s -XPOST http://svc", "curl -sd x http://svc", "curl -dfoo http://svc",
                    "curl -sT f http://svc", "curl -so out http://svc", "curl -sO http://svc/f", "curl -sSo out http://svc",
                    "curl --json x http://svc", "curl -K cfg http://svc", "curl -s -K cfg http://svc",
                    "curl --config cfg http://svc", "curl --remote-name http://svc/f", "curl --dump-header h http://svc",
                    "curl --cookie-jar j http://svc", "curl --trace t http://svc", "curl -D h http://svc",
                    "curl -s -c jar http://svc", "curl -s -sc jar http://svc", "curl -s --stderr f http://svc",
                    "curl -s --etag-save f http://svc", "curl -s --hsts f http://svc", "curl -s --libcurl f http://svc",
                    "curl -s --create-dirs http://svc", "curl -s --alt-svc f http://svc", "curl -s --output-dir d http://svc",
                    "curl -s -sSLvvvX http://svc", "curl -s -sSLvvvo f http://svc",  # cụm 7 ký tự: giới hạn đã chặn
                    "curl -s -w %{http_code} -o f http://svc"):
            self.assertFalse(_bash("sre", cmd), cmd)

    def test_safe_exec_not_whitelisted_for_readonly_roles(self) -> None:
        # safe-exec chạy lệnh tùy ý và hook không phân tích lệnh con: cho vào bash_allow của vai readonly là lỗ hổng.
        for name, cfg in POLICY["roles"].items():
            if cfg.get("bash_mode") == "full":
                continue
            self.assertFalse(_bash(name, 'python3 scripts/safe-exec.py -c "rm -rf x"'), name)


class TestDevZones(unittest.TestCase):
    def test_dev_has_testing_zone_and_all_zones_exist(self) -> None:
        ids = {z["id"] for z in VUNG["vung_tri_thuc"]}
        dev_zones = POLICY["roles"]["dev"]["vung_doc"]
        self.assertIn("kiem-thu-chat-luong", dev_zones)
        for z in dev_zones:
            self.assertIn(z, ids)


if __name__ == "__main__":
    unittest.main()
