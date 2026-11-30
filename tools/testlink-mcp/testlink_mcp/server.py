"""Local stdio MCP server for TestLink 1.9.20 XML-RPC."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from typing import Any

from mcp.server.fastmcp import FastMCP

from testlink_mcp.client import TestLinkAPIError, TestLinkClient


DEFAULT_TESTLINK_URL = "https://testlink.gdttech.net/lib/api/xmlrpc/v1/xmlrpc.php"


def _parse_bool_env(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() not in {"false", "0", "no", "off", ""}


def _parse_strict_true_env(name: str) -> bool:
    """Whitelist parse for destructive flags: only true/1/yes/on enable; anything else is off."""
    raw = os.environ.get(name)
    return raw is not None and raw.strip().lower() in {"true", "1", "yes", "on"}


def _parse_timeout_env() -> float:
    raw = os.environ.get("TESTLINK_TIMEOUT", "15").strip()
    try:
        val = float(raw)
        return val if val > 0 else 15.0
    except ValueError:
        return 15.0


def _ok(data: Any) -> str:
    return json.dumps({"ok": True, "data": data}, ensure_ascii=False, indent=2)


def _err(exc: Exception) -> str:
    if isinstance(exc, TestLinkAPIError):
        payload: dict[str, Any] = {"ok": False, "error": exc.message}
        if exc.code is not None:
            payload["code"] = exc.code
        return json.dumps(payload, ensure_ascii=False, indent=2)
    return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2)


def _safe_call(fn: Callable[[], Any]) -> str:
    try:
        return _ok(fn())
    except (TestLinkAPIError, ValueError) as exc:
        return _err(exc)


def create_client_from_env() -> TestLinkClient:
    """Instantiate TestLinkClient using environment configuration."""
    return TestLinkClient(
        url=os.environ.get("TESTLINK_URL", DEFAULT_TESTLINK_URL),
        api_key=os.environ.get("TESTLINK_API_KEY", ""),
        timeout=_parse_timeout_env(),
        verify_ssl=_parse_bool_env("TESTLINK_VERIFY_SSL", True),
    )


def _register_read_tools(mcp: FastMCP, tl: TestLinkClient) -> None:
    @mcp.tool()
    def testlink_ping() -> str:
        """Check connectivity to the TestLink XML-RPC server without requiring an API key."""
        return _safe_call(tl.ping)

    @mcp.tool()
    def testlink_about() -> str:
        """Return TestLink API version information without requiring an API key."""
        return _safe_call(tl.about)

    @mcp.tool()
    def testlink_check_auth() -> str:
        """Verify that TESTLINK_API_KEY is configured and accepted by TestLink."""
        return _safe_call(tl.check_dev_key)

    @mcp.tool()
    def testlink_list_projects() -> str:
        """List all Test Projects accessible to the configured API key."""
        return _safe_call(tl.get_projects)

    @mcp.tool()
    def testlink_get_project(project_name: str) -> str:
        """Get details of a single Test Project by exact project name."""
        return _safe_call(lambda: tl.get_project_by_name(project_name))

    @mcp.tool()
    def testlink_list_test_plans(project_id: int) -> str:
        """List all Test Plans in a Test Project by project_id."""
        return _safe_call(lambda: tl.get_project_test_plans(project_id))

    @mcp.tool()
    def testlink_list_builds(testplan_id: int) -> str:
        """List all Builds defined under a Test Plan by testplan_id."""
        return _safe_call(lambda: tl.get_builds_for_test_plan(testplan_id))

    @mcp.tool()
    def testlink_list_test_suites(
        project_id: int | None = None,
        parent_suite_id: int | None = None,
    ) -> str:
        """List top-level Test Suites for project_id, or child suites for parent_suite_id."""
        def _run() -> list[dict[str, Any]]:
            if parent_suite_id is not None:
                return tl.get_child_test_suites(parent_suite_id)
            if project_id is not None:
                return tl.get_first_level_test_suites(project_id)
            raise ValueError("Provide either project_id or parent_suite_id")

        return _safe_call(_run)

    @mcp.tool()
    def testlink_list_test_cases(
        testsuite_id: int,
        deep: bool = True,
        details: str = "simple",
    ) -> str:
        """List Test Cases inside a Test Suite (details: 'simple' or 'full')."""
        return _safe_call(lambda: tl.get_test_cases_for_suite(testsuite_id, deep=deep, details=details))

    @mcp.tool()
    def testlink_get_test_case(
        testcase_id: int | None = None,
        testcase_external_id: str | None = None,
        version: int | None = None,
    ) -> str:
        """Get a Test Case by internal testcase_id or external ID (e.g. 'PROJ-12')."""
        return _safe_call(
            lambda: tl.get_test_case(
                testcase_id=testcase_id,
                testcase_external_id=testcase_external_id,
                version=version,
            )
        )

    @mcp.tool()
    def testlink_list_plan_test_cases(
        testplan_id: int,
        build_id: int | None = None,
        execution_status: str | None = None,
    ) -> str:
        """List Test Cases assigned to a Test Plan (optionally filtered by build_id or execution_status)."""
        return _safe_call(
            lambda: tl.get_test_cases_for_plan(
                testplan_id=testplan_id,
                build_id=build_id,
                execution_status=execution_status,
            )
        )

    @mcp.tool()
    def testlink_get_last_execution(
        testplan_id: int,
        testcase_id: int | None = None,
        testcase_external_id: str | None = None,
    ) -> str:
        """Get the latest execution result for a Test Case within a Test Plan."""
        return _safe_call(
            lambda: tl.get_last_execution_result(
                testplan_id=testplan_id,
                testcase_id=testcase_id,
                testcase_external_id=testcase_external_id,
            )
        )

    @mcp.tool()
    def testlink_get_plan_totals(testplan_id: int) -> str:
        """Get aggregated execution totals for a Test Plan."""
        return _safe_call(lambda: tl.get_totals_for_test_plan(testplan_id))


def _register_write_tools(mcp: FastMCP, tl: TestLinkClient) -> None:
    @mcp.tool()
    def testlink_create_test_suite(
        project_id: int,
        suite_name: str,
        details: str = "",
        parent_id: int | None = None,
    ) -> str:
        """Create a new Test Suite in TestLink (enabled only when TESTLINK_READ_ONLY=false)."""
        return _safe_call(
            lambda: tl.create_test_suite(
                project_id=project_id,
                suite_name=suite_name,
                details=details,
                parent_id=parent_id,
            )
        )

    @mcp.tool()
    def testlink_create_test_case(
        project_id: int,
        testsuite_id: int,
        name: str,
        author_login: str,
        summary: str = "",
        preconditions: str = "",
        steps: list[dict[str, Any]] | None = None,
    ) -> str:
        """Create a new Test Case in TestLink (enabled only when TESTLINK_READ_ONLY=false)."""
        return _safe_call(
            lambda: tl.create_test_case(
                project_id=project_id,
                testsuite_id=testsuite_id,
                name=name,
                author_login=author_login,
                summary=summary,
                preconditions=preconditions,
                steps=steps,
            )
        )

    @mcp.tool()
    def testlink_report_tc_result(
        testplan_id: int,
        status: str,
        testcase_id: int | None = None,
        testcase_external_id: str | None = None,
        build_id: int | None = None,
        build_name: str | None = None,
        notes: str = "",
        overwrite: bool = False,
    ) -> str:
        """Report a Test Case execution result: status 'p' (passed), 'f' (failed), or 'b' (blocked)."""
        return _safe_call(
            lambda: tl.report_tc_result(
                testplan_id=testplan_id,
                status=status,
                testcase_id=testcase_id,
                testcase_external_id=testcase_external_id,
                build_id=build_id,
                build_name=build_name,
                notes=notes,
                overwrite=overwrite,
            )
        )

    @mcp.tool()
    def testlink_update_test_case(
        testcase_external_id: str,
        version: int | None = None,
        name: str | None = None,
        summary: str | None = None,
        preconditions: str | None = None,
        steps: list[dict[str, Any]] | None = None,
        importance: int | None = None,
    ) -> str:
        """Update a Test Case by external ID (e.g. 'PROJ-12'); only provided fields change.

        steps: list of {step_number, actions, expected_results, execution_type}.
        Enabled only when TESTLINK_READ_ONLY=false.
        """
        return _safe_call(
            lambda: tl.update_test_case(
                testcase_external_id=testcase_external_id,
                version=version,
                name=name,
                summary=summary,
                preconditions=preconditions,
                steps=steps,
                importance=importance,
            )
        )

    @mcp.tool()
    def testlink_update_test_suite(
        testsuite_id: int,
        project_id: int,
        name: str | None = None,
        details: str | None = None,
        parent_id: int | None = None,
    ) -> str:
        """Update a Test Suite; project_id is required by TestLink, other fields change only if given."""
        return _safe_call(
            lambda: tl.update_test_suite(
                testsuite_id=testsuite_id,
                project_id=project_id,
                name=name,
                details=details,
                parent_id=parent_id,
            )
        )


def _confirm_required(action: str) -> str:
    return _err(ValueError(f"Refusing to {action}: pass confirm=true to proceed"))


def _register_delete_tools(mcp: FastMCP, tl: TestLinkClient) -> None:
    @mcp.tool()
    def testlink_delete_test_case_steps(
        testcase_external_id: str,
        steps: list[int],
        version: int | None = None,
        confirm: Any = False,
    ) -> str:
        """DESTRUCTIVE: delete steps (by step_number) of a Test Case; requires confirm=true."""
        if confirm is not True:
            return _confirm_required("delete test case steps")
        if not steps:
            return _err(ValueError("Refusing to delete test case steps: steps must not be empty"))
        return _safe_call(
            lambda: tl.delete_test_case_steps(
                testcase_external_id=testcase_external_id, steps=steps, version=version
            )
        )

    @mcp.tool()
    def testlink_delete_execution(execution_id: int, confirm: Any = False) -> str:
        """DESTRUCTIVE: delete one execution result; requires confirm=true."""
        if confirm is not True:
            return _confirm_required("delete execution")
        return _safe_call(lambda: tl.delete_execution(execution_id=execution_id))


def build_server(
    client: TestLinkClient | None = None,
    read_only: bool | None = None,
) -> FastMCP:
    """Build and configure the FastMCP server with read (and optional write) tools."""
    tl = client or create_client_from_env()
    is_read_only = _parse_bool_env("TESTLINK_READ_ONLY", True) if read_only is None else read_only

    mcp = FastMCP("testlink")
    _register_read_tools(mcp, tl)
    if not is_read_only:
        _register_write_tools(mcp, tl)
        if _parse_strict_true_env("TESTLINK_ALLOW_DELETE"):
            _register_delete_tools(mcp, tl)
    return mcp


def main() -> None:
    mcp = build_server()
    mcp.run()


if __name__ == "__main__":
    main()
