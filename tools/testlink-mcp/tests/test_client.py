"""Unit tests for TestLink client and MCP tool registration."""

from __future__ import annotations

import asyncio
import json
from typing import Any
from unittest.mock import MagicMock

import pytest

from testlink_mcp.client import TestLinkAPIError, TestLinkClient, normalize_testlink_url
from testlink_mcp.server import build_server


class _FakeProxy:
    def __init__(self, responses: dict[str, Any] | None = None) -> None:
        self.responses = responses or {}
        self.calls: list[tuple[str, Any]] = []

    def __getattr__(self, name: str):
        def _handler(*args: Any) -> Any:
            self.calls.append((name, args[0] if args else None))
            val = self.responses.get(name)
            if isinstance(val, Exception):
                raise val
            return val

        return _handler


def test_normalize_testlink_url() -> None:
    expected = "https://testlink.gdttech.net/lib/api/xmlrpc/v1/xmlrpc.php"
    assert normalize_testlink_url("https://testlink.gdttech.net") == expected
    assert normalize_testlink_url("https://testlink.gdttech.net/ ") == expected
    assert normalize_testlink_url(expected) == expected

    with pytest.raises(ValueError):
        normalize_testlink_url("")
    with pytest.raises(ValueError):
        normalize_testlink_url("ftp://testlink.gdttech.net")


def test_as_list_normalization() -> None:
    assert TestLinkClient._as_list(None) == []
    assert TestLinkClient._as_list("") == []
    assert TestLinkClient._as_list([{"id": "1"}]) == [{"id": "1"}]
    assert TestLinkClient._as_list({"id": "10", "name": "Suite A"}) == [{"id": "10", "name": "Suite A"}]
    assert TestLinkClient._as_list({"10": {"id": "10"}, "20": {"id": "20"}}) == [
        {"id": "10"},
        {"id": "20"},
    ]


def test_missing_api_key_blocks_auth_but_allows_ping() -> None:
    client = TestLinkClient("https://testlink.gdttech.net/", api_key="")
    client._proxy = _FakeProxy({"tl.sayHello": "Hello!", "tl.about": "Testlink API Version: 1.1"})

    assert client.ping() == "Hello!"
    assert client.about() == "Testlink API Version: 1.1"

    with pytest.raises(TestLinkAPIError, match="Missing TESTLINK_API_KEY"):
        client.get_projects()


def test_error_payload_detection_and_key_redaction() -> None:
    sample_key = "dummy-dev-key-12345"
    client = TestLinkClient("https://testlink.gdttech.net/", api_key=sample_key)
    client._proxy = _FakeProxy(
        {
            "tl.getProjects": [
                {"code": 2000, "message": f"Invalid devKey {sample_key} for RPC call"}
            ]
        }
    )

    with pytest.raises(TestLinkAPIError) as exc_info:
        client.get_projects()

    assert exc_info.value.code == 2000
    assert sample_key not in str(exc_info.value)
    assert "***" in str(exc_info.value)


def test_report_tc_result_validation() -> None:
    client = TestLinkClient("https://testlink.gdttech.net/", api_key="key-123")
    with pytest.raises(ValueError, match="status"):
        client.report_tc_result(testplan_id=1, status="x", testcase_id=10, build_id=2)
    with pytest.raises(ValueError, match="testcase_id"):
        client.report_tc_result(testplan_id=1, status="p", build_id=2)
    with pytest.raises(ValueError, match="build_id"):
        client.report_tc_result(testplan_id=1, status="p", testcase_id=10)


def test_build_server_read_only_vs_write_tools() -> None:
    client = TestLinkClient("https://testlink.gdttech.net/", api_key="key-123")

    ro_server = build_server(client=client, read_only=True)
    ro_tools = {tool.name for tool in asyncio.run(ro_server.list_tools())}
    assert len(ro_tools) == 13
    assert "testlink_ping" in ro_tools
    assert "testlink_list_projects" in ro_tools
    assert "testlink_create_test_suite" not in ro_tools
    assert "testlink_create_test_case" not in ro_tools
    assert "testlink_report_tc_result" not in ro_tools

    rw_server = build_server(client=client, read_only=False)
    rw_tools = {tool.name for tool in asyncio.run(rw_server.list_tools())}
    assert len(rw_tools) == 18
    assert {"testlink_create_test_suite", "testlink_create_test_case", "testlink_report_tc_result"} <= rw_tools


UPDATE_TOOLS = {"testlink_update_test_case", "testlink_update_test_suite"}
DELETE_TOOLS = {"testlink_delete_test_case_steps", "testlink_delete_execution"}


def _tool_names(read_only: bool, monkeypatch: pytest.MonkeyPatch, allow_delete: str | None) -> set[str]:
    if allow_delete is None:
        monkeypatch.delenv("TESTLINK_ALLOW_DELETE", raising=False)
    else:
        monkeypatch.setenv("TESTLINK_ALLOW_DELETE", allow_delete)
    client = TestLinkClient("https://testlink.gdttech.net/", api_key="key-123")
    server = build_server(client=client, read_only=read_only)
    return {tool.name for tool in asyncio.run(server.list_tools())}


def test_read_only_registers_no_update_or_delete_tools(monkeypatch: pytest.MonkeyPatch) -> None:
    names = _tool_names(True, monkeypatch, "true")
    assert not (names & (UPDATE_TOOLS | DELETE_TOOLS))


def test_delete_tools_hidden_unless_allow_delete(monkeypatch: pytest.MonkeyPatch) -> None:
    names = _tool_names(False, monkeypatch, None)
    assert UPDATE_TOOLS <= names
    assert not (names & DELETE_TOOLS)
    assert not (_tool_names(False, monkeypatch, "false") & DELETE_TOOLS)


def test_delete_tools_registered_with_allow_delete(monkeypatch: pytest.MonkeyPatch) -> None:
    names = _tool_names(False, monkeypatch, "true")
    assert (UPDATE_TOOLS | DELETE_TOOLS) <= names
    forbidden = {"testlink_delete_test_plan", "testlink_delete_test_project",
                 "testlink_delete_test_case", "testlink_delete_test_suite"}
    assert not (names & forbidden)


def _call(server: Any, name: str, args: dict[str, Any]) -> dict[str, Any]:
    result = asyncio.run(server.call_tool(name, args))
    content = result[0] if isinstance(result, tuple) else result
    return json.loads(content[0].text)


def _delete_server(monkeypatch: pytest.MonkeyPatch) -> tuple[Any, Any]:
    monkeypatch.setenv("TESTLINK_ALLOW_DELETE", "true")
    client = MagicMock(spec=TestLinkClient)
    return build_server(client=client, read_only=False), client


def test_delete_without_confirm_does_not_call_client(monkeypatch: pytest.MonkeyPatch) -> None:
    server, client = _delete_server(monkeypatch)
    for args_name, args in (
        ("testlink_delete_execution", {"execution_id": 5}),
        ("testlink_delete_execution", {"execution_id": 5, "confirm": False}),
        ("testlink_delete_test_case_steps", {"testcase_external_id": "P-1", "steps": [1]}),
    ):
        res = _call(server, args_name, args)
        assert res["ok"] is False and "confirm" in res["error"]
    client.delete_execution.assert_not_called()
    client.delete_test_case_steps.assert_not_called()


def test_delete_with_confirm_calls_client_once(monkeypatch: pytest.MonkeyPatch) -> None:
    server, client = _delete_server(monkeypatch)
    client.delete_execution.return_value = {"status": True}
    client.delete_test_case_steps.return_value = {"status": True}

    assert _call(server, "testlink_delete_execution", {"execution_id": 5, "confirm": True})["ok"] is True
    client.delete_execution.assert_called_once_with(execution_id=5)

    res = _call(
        server,
        "testlink_delete_test_case_steps",
        {"testcase_external_id": "P-1", "steps": [2, 3], "version": 1, "confirm": True},
    )
    assert res["ok"] is True
    client.delete_test_case_steps.assert_called_once_with(
        testcase_external_id="P-1", steps=[2, 3], version=1
    )


@pytest.mark.parametrize("raw", ["tru", "disabled", "nope", "2", "", "  ", "enable"])
def test_allow_delete_is_whitelist_only(monkeypatch: pytest.MonkeyPatch, raw: str) -> None:
    assert not (_tool_names(False, monkeypatch, raw) & DELETE_TOOLS)


@pytest.mark.parametrize("raw", ["true", "1", "yes", "on", " TRUE ", "On"])
def test_allow_delete_accepts_whitelisted_values(monkeypatch: pytest.MonkeyPatch, raw: str) -> None:
    assert DELETE_TOOLS <= _tool_names(False, monkeypatch, raw)


@pytest.mark.parametrize("confirm", ["true", "1", 1, None, "yes"])
def test_delete_requires_real_json_boolean_true(monkeypatch: pytest.MonkeyPatch, confirm: Any) -> None:
    server, client = _delete_server(monkeypatch)
    for name, args in (
        ("testlink_delete_execution", {"execution_id": 5, "confirm": confirm}),
        ("testlink_delete_test_case_steps",
         {"testcase_external_id": "P-1", "steps": [1], "confirm": confirm}),
    ):
        res = _call(server, name, args)
        assert res["ok"] is False
        assert "confirm=true" in res["error"]
    client.delete_execution.assert_not_called()
    client.delete_test_case_steps.assert_not_called()


def test_delete_steps_empty_list_does_not_call_client(monkeypatch: pytest.MonkeyPatch) -> None:
    server, client = _delete_server(monkeypatch)
    res = _call(server, "testlink_delete_test_case_steps",
                {"testcase_external_id": "P-1", "steps": [], "confirm": True})
    assert res["ok"] is False and "steps" in res["error"]
    client.delete_test_case_steps.assert_not_called()


def test_update_tools_call_client_with_params(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TESTLINK_ALLOW_DELETE", raising=False)
    client = MagicMock(spec=TestLinkClient)
    client.update_test_case.return_value = {"status": True}
    client.update_test_suite.return_value = {"status": True}
    server = build_server(client=client, read_only=False)

    _call(server, "testlink_update_test_case",
          {"testcase_external_id": "P-1", "version": 2, "name": "New"})
    client.update_test_case.assert_called_once_with(
        testcase_external_id="P-1", version=2, name="New", summary=None,
        preconditions=None, steps=None, importance=None,
    )

    _call(server, "testlink_update_test_suite",
          {"testsuite_id": 9, "project_id": 1, "name": "S", "details": "d"})
    client.update_test_suite.assert_called_once_with(
        testsuite_id=9, project_id=1, name="S", details="d", parent_id=None,
    )


def test_update_error_goes_through_safe_call(monkeypatch: pytest.MonkeyPatch) -> None:
    client = MagicMock(spec=TestLinkClient)
    client.update_test_case.side_effect = TestLinkAPIError(5000, "boom")
    server = build_server(client=client, read_only=False)
    res = _call(server, "testlink_update_test_case", {"testcase_external_id": "P-1"})
    assert res == {"ok": False, "error": "boom", "code": 5000}


def test_client_builds_xmlrpc_params() -> None:
    client = TestLinkClient("https://testlink.gdttech.net/", api_key="key-123")
    proxy = _FakeProxy({"tl.updateTestCase": [{"status": True}], "tl.updateTestSuite": {"status": True},
                        "tl.deleteTestCaseSteps": {"status": True}, "tl.deleteExecution": {"status": True}})
    client._proxy = proxy

    client.update_test_case("P-1", version=2, name="N", importance=3)
    client.update_test_suite(9, project_id=1, name="S")
    client.delete_test_case_steps("P-1", [1, 2])
    client.delete_execution(77)

    sent = {name: args for name, args in proxy.calls}
    assert sent["tl.updateTestCase"] == {
        "devKey": "key-123", "testcaseexternalid": "P-1", "version": 2,
        "testcasename": "N", "importance": 3,
    }
    assert sent["tl.updateTestSuite"] == {
        "devKey": "key-123", "testsuiteid": 9, "testprojectid": 1, "testsuitename": "S",
    }
    assert sent["tl.deleteTestCaseSteps"] == {
        "devKey": "key-123", "testcaseexternalid": "P-1", "steps": [1, 2],
    }
    assert sent["tl.deleteExecution"] == {"devKey": "key-123", "executionid": 77}
