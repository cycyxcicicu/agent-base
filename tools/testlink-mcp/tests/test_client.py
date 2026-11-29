"""Unit tests for TestLink client and MCP tool registration."""

from __future__ import annotations

import asyncio
from typing import Any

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
    assert len(rw_tools) == 16
    assert {"testlink_create_test_suite", "testlink_create_test_case", "testlink_report_tc_result"} <= rw_tools
