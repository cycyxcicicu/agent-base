"""Lightweight TestLink 1.9.20 XML-RPC client."""

from __future__ import annotations

import http.client
import ssl
import xmlrpc.client
from typing import Any
from urllib.parse import urlparse


DEFAULT_XMLRPC_SUFFIX = "/lib/api/xmlrpc/v1/xmlrpc.php"
VALID_DETAIL_LEVELS = {"simple", "full"}
VALID_REPORT_STATUSES = {"p", "f", "b"}


class TestLinkAPIError(Exception):
    """Raised when TestLink XML-RPC returns an API, transport, or auth error."""

    __test__ = False

    def __init__(self, code: int | None, message: str) -> None:
        self.code = code
        self.message = message
        prefix = f"[{code}] " if code is not None else ""
        super().__init__(f"{prefix}{message}")


def normalize_testlink_url(url: str) -> str:
    """Normalize a base TestLink URL or XML-RPC PHP endpoint URL."""
    cleaned = url.strip().rstrip("/")
    if not cleaned:
        raise ValueError("TESTLINK_URL must not be empty")

    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("TESTLINK_URL must start with http:// or https:// and include a host")

    if cleaned.endswith(".php"):
        return cleaned
    return f"{cleaned}{DEFAULT_XMLRPC_SUFFIX}"


class _TimeoutTransport(xmlrpc.client.Transport):
    """HTTP XML-RPC transport with an explicit socket timeout."""

    def __init__(self, timeout: float = 15.0) -> None:
        super().__init__()
        self._timeout = timeout

    def make_connection(self, host: str) -> http.client.HTTPConnection:
        return http.client.HTTPConnection(host, timeout=self._timeout)


class _TimeoutSafeTransport(xmlrpc.client.SafeTransport):
    """HTTPS XML-RPC transport with timeout and configurable SSL verification."""

    def __init__(self, timeout: float = 15.0, verify_ssl: bool = True) -> None:
        context = None if verify_ssl else ssl._create_unverified_context()
        super().__init__(context=context)
        self._timeout = timeout

    def make_connection(self, host: str) -> http.client.HTTPSConnection:
        return http.client.HTTPSConnection(host, timeout=self._timeout, context=self.context)


class TestLinkClient:
    """Client wrapper around TestLink XML-RPC API (`tl.*`)."""

    __test__ = False

    def __init__(
        self,
        url: str,
        api_key: str | None = None,
        timeout: float = 15.0,
        verify_ssl: bool = True,
    ) -> None:
        self.url = normalize_testlink_url(url)
        self._api_key = (api_key or "").strip()
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        transport = (
            _TimeoutSafeTransport(timeout=timeout, verify_ssl=verify_ssl)
            if self.url.startswith("https://")
            else _TimeoutTransport(timeout=timeout)
        )
        self._proxy = xmlrpc.client.ServerProxy(self.url, transport=transport, allow_none=True)

    def _require_api_key(self) -> str:
        if not self._api_key:
            raise TestLinkAPIError(None, "Missing TESTLINK_API_KEY environment variable")
        return self._api_key

    def _redact(self, text: str) -> str:
        if self._api_key and self._api_key in text:
            return text.replace(self._api_key, "***")
        return text

    @staticmethod
    def _as_list(res: Any) -> list[dict[str, Any]]:
        if res is None or res == "":
            return []
        if isinstance(res, list):
            return res
        if isinstance(res, dict):
            if "id" in res:
                return [res]
            if res and all(isinstance(v, dict) for v in res.values()):
                return list(res.values())
            return [res]
        return []

    def _call(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        require_auth: bool = True,
    ) -> Any:
        payload: dict[str, Any] | None = dict(params) if params is not None else None
        if require_auth:
            api_key = self._require_api_key()
            if payload is None:
                payload = {}
            payload["devKey"] = api_key

        try:
            rpc_fn = getattr(self._proxy, f"tl.{method}")
            res = rpc_fn() if payload is None else rpc_fn(payload)
        except xmlrpc.client.Fault as exc:
            raise TestLinkAPIError(exc.faultCode, self._redact(str(exc.faultString))) from exc
        except xmlrpc.client.ProtocolError as exc:
            raise TestLinkAPIError(
                exc.errcode,
                self._redact(f"HTTP {exc.errcode}: {exc.errmsg}"),
            ) from exc
        except OSError as exc:
            raise TestLinkAPIError(None, self._redact(f"Network/SSL error: {exc}")) from exc

        if isinstance(res, list) and res and isinstance(res[0], dict):
            first = res[0]
            if "code" in first and "message" in first:
                code = first.get("code")
                parsed_code = int(code) if isinstance(code, (int, str)) and str(code).lstrip("-").isdigit() else None
                raise TestLinkAPIError(parsed_code, self._redact(str(first.get("message", "TestLink error"))))

        return res

    # --- Read methods ---

    def ping(self) -> str:
        """Call tl.sayHello (no API key required)."""
        return str(self._call("sayHello", require_auth=False))

    def about(self) -> str:
        """Call tl.about (no API key required)."""
        return str(self._call("about", require_auth=False)).strip()

    def check_dev_key(self) -> bool:
        """Verify the configured API key via tl.checkDevKey."""
        return bool(self._call("checkDevKey"))

    def get_projects(self) -> list[dict[str, Any]]:
        """List all accessible Test Projects."""
        return self._as_list(self._call("getProjects"))

    def get_project_by_name(self, project_name: str) -> dict[str, Any]:
        """Get a Test Project by exact name."""
        res = self._call("getTestProjectByName", {"testprojectname": project_name})
        if isinstance(res, list):
            return res[0] if res else {}
        return res if isinstance(res, dict) else {}

    def get_project_test_plans(self, project_id: int) -> list[dict[str, Any]]:
        """List Test Plans inside a Test Project."""
        return self._as_list(self._call("getProjectTestPlans", {"testprojectid": project_id}))

    def get_builds_for_test_plan(self, testplan_id: int) -> list[dict[str, Any]]:
        """List Builds associated with a Test Plan."""
        return self._as_list(self._call("getBuildsForTestPlan", {"testplanid": testplan_id}))

    def get_first_level_test_suites(self, project_id: int) -> list[dict[str, Any]]:
        """List top-level Test Suites for a Test Project."""
        return self._as_list(
            self._call("getFirstLevelTestSuitesForTestProject", {"testprojectid": project_id})
        )

    def get_child_test_suites(self, testsuite_id: int) -> list[dict[str, Any]]:
        """List child Test Suites inside a parent Test Suite."""
        return self._as_list(self._call("getTestSuitesForTestSuite", {"testsuiteid": testsuite_id}))

    def get_test_cases_for_suite(
        self,
        testsuite_id: int,
        deep: bool = True,
        details: str = "simple",
    ) -> list[dict[str, Any]]:
        """List Test Cases inside a Test Suite."""
        if details not in VALID_DETAIL_LEVELS:
            raise ValueError(f"details must be one of {sorted(VALID_DETAIL_LEVELS)}")
        return self._as_list(
            self._call(
                "getTestCasesForTestSuite",
                {"testsuiteid": testsuite_id, "deep": deep, "details": details},
            )
        )

    def get_test_case(
        self,
        testcase_id: int | None = None,
        testcase_external_id: str | None = None,
        version: int | None = None,
    ) -> list[dict[str, Any]]:
        """Get full details of a Test Case by internal ID or external ID."""
        if testcase_id is None and not testcase_external_id:
            raise ValueError("Provide either testcase_id or testcase_external_id")
        params: dict[str, Any] = {}
        if testcase_id is not None:
            params["testcaseid"] = testcase_id
        if testcase_external_id:
            params["testcaseexternalid"] = testcase_external_id
        if version is not None:
            params["version"] = version
        return self._as_list(self._call("getTestCase", params))

    def get_test_cases_for_plan(
        self,
        testplan_id: int,
        build_id: int | None = None,
        execution_status: str | None = None,
    ) -> Any:
        """List Test Cases assigned to a Test Plan."""
        params: dict[str, Any] = {"testplanid": testplan_id}
        if build_id is not None:
            params["buildid"] = build_id
        if execution_status:
            params["executionstatus"] = execution_status
        res = self._call("getTestCasesForTestPlan", params)
        return [] if res == "" or res is None else res

    def get_last_execution_result(
        self,
        testplan_id: int,
        testcase_id: int | None = None,
        testcase_external_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get the latest execution result for a Test Case in a Test Plan."""
        if testcase_id is None and not testcase_external_id:
            raise ValueError("Provide either testcase_id or testcase_external_id")
        params: dict[str, Any] = {"testplanid": testplan_id}
        if testcase_id is not None:
            params["testcaseid"] = testcase_id
        if testcase_external_id:
            params["testcaseexternalid"] = testcase_external_id
        return self._as_list(self._call("getLastExecutionResult", params))

    def get_totals_for_test_plan(self, testplan_id: int) -> Any:
        """Get execution status summary totals for a Test Plan."""
        return self._call("getTotalsForTestPlan", {"testplanid": testplan_id})

    # --- Write methods (gated behind TESTLINK_READ_ONLY=false in server.py) ---

    def create_test_suite(
        self,
        project_id: int,
        suite_name: str,
        details: str = "",
        parent_id: int | None = None,
    ) -> Any:
        """Create a Test Suite in a Test Project."""
        params: dict[str, Any] = {
            "testprojectid": project_id,
            "testsuitename": suite_name,
            "details": details,
        }
        if parent_id is not None:
            params["parentid"] = parent_id
        return self._call("createTestSuite", params)

    def create_test_case(
        self,
        project_id: int,
        testsuite_id: int,
        name: str,
        author_login: str,
        summary: str = "",
        preconditions: str = "",
        steps: list[dict[str, Any]] | None = None,
    ) -> Any:
        """Create a Test Case inside a Test Suite."""
        params: dict[str, Any] = {
            "testprojectid": project_id,
            "testsuiteid": testsuite_id,
            "testcasename": name,
            "authorlogin": author_login,
            "summary": summary,
            "preconditions": preconditions,
            "steps": steps or [],
        }
        return self._call("createTestCase", params)

    def report_tc_result(
        self,
        testplan_id: int,
        status: str,
        testcase_id: int | None = None,
        testcase_external_id: str | None = None,
        build_id: int | None = None,
        build_name: str | None = None,
        notes: str = "",
        overwrite: bool = False,
    ) -> Any:
        """Report a Test Case execution result (`p`, `f`, or `b`)."""
        if status not in VALID_REPORT_STATUSES:
            raise ValueError(f"status must be one of {sorted(VALID_REPORT_STATUSES)}")
        if testcase_id is None and not testcase_external_id:
            raise ValueError("Provide either testcase_id or testcase_external_id")
        if build_id is None and not build_name:
            raise ValueError("Provide either build_id or build_name")

        params: dict[str, Any] = {
            "testplanid": testplan_id,
            "status": status,
            "notes": notes,
            "overwrite": overwrite,
        }
        if testcase_id is not None:
            params["testcaseid"] = testcase_id
        if testcase_external_id:
            params["testcaseexternalid"] = testcase_external_id
        if build_id is not None:
            params["buildid"] = build_id
        if build_name:
            params["buildname"] = build_name
        return self._call("reportTCResult", params)

    def update_test_case(
        self,
        testcase_external_id: str,
        version: int | None = None,
        name: str | None = None,
        summary: str | None = None,
        preconditions: str | None = None,
        steps: list[dict[str, Any]] | None = None,
        importance: int | None = None,
    ) -> Any:
        """Update a Test Case via tl.updateTestCase; only provided fields are sent."""
        params: dict[str, Any] = {"testcaseexternalid": testcase_external_id}
        optional = {
            "version": version,
            "testcasename": name,
            "summary": summary,
            "preconditions": preconditions,
            "steps": steps,
            "importance": importance,
        }
        params.update({key: val for key, val in optional.items() if val is not None})
        return self._call("updateTestCase", params)

    def update_test_suite(
        self,
        testsuite_id: int,
        project_id: int,
        name: str | None = None,
        details: str | None = None,
        parent_id: int | None = None,
    ) -> Any:
        """Update a Test Suite via tl.updateTestSuite (testprojectid is mandatory in the API)."""
        params: dict[str, Any] = {"testsuiteid": testsuite_id, "testprojectid": project_id}
        optional = {"testsuitename": name, "details": details, "parentid": parent_id}
        params.update({key: val for key, val in optional.items() if val is not None})
        return self._call("updateTestSuite", params)

    # --- Delete methods (gated behind TESTLINK_ALLOW_DELETE=true in server.py) ---

    def delete_test_case_steps(
        self,
        testcase_external_id: str,
        steps: list[int],
        version: int | None = None,
    ) -> Any:
        """Delete steps (by step_number) of a Test Case via tl.deleteTestCaseSteps."""
        params: dict[str, Any] = {"testcaseexternalid": testcase_external_id, "steps": steps}
        if version is not None:
            params["version"] = version
        return self._call("deleteTestCaseSteps", params)

    def delete_execution(self, execution_id: int) -> Any:
        """Delete one execution via tl.deleteExecution."""
        return self._call("deleteExecution", {"executionid": execution_id})
