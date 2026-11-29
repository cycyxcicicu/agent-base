#!/usr/bin/env python3
"""scripts/repro-trace.py

Chuẩn hóa thu thập bằng chứng tái hiện lỗi (Playwright Trace / Video / Screenshot / CDP Fallback).
Tự động phát hiện Python Playwright hoặc Node Playwright ở dự án đích; nếu chưa cài đặt
thì dùng bộ thu thập CDP/HTTP JSON không phụ thuộc ngoài (`dependencies = []`).

Xuất:
  build/repro/<bug-id>/summary.json
  Khối Markdown bằng chứng tương thích với `agents/protocols/bug-repro.md`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


def _has_python_playwright(project_root: Path) -> tuple[bool, str | None]:
    """Kiểm tra Playwright cho Python trong interpreter hiện tại hoặc .venv dự án."""
    if importlib.util.find_spec("playwright") is not None:
        return True, sys.executable
    for venv_dir in (".venv", "venv"):
        py_bin = project_root / venv_dir / "bin" / "python"
        if py_bin.is_file():
            pw_pkg = project_root / venv_dir / "lib"
            if any(pw_pkg.glob("python*/site-packages/playwright")):
                return True, str(py_bin)
    return False, None


def _has_node_playwright(project_root: Path) -> tuple[bool, str | None]:
    """Kiểm tra Node Playwright hoặc @playwright/test trong thư mục dự án."""
    pw_dirs = (
        project_root / "node_modules" / "@playwright" / "test",
        project_root / "node_modules" / "playwright",
    )
    bin_pw = project_root / "node_modules" / ".bin" / "playwright"
    if any(d.is_dir() for d in pw_dirs):
        exe = str(bin_pw) if bin_pw.is_file() else (shutil.which("npx") or "npx")
        return True, exe
    pkg_json = project_root / "package.json"
    if pkg_json.is_file():
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
            deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
            if ("playwright" in deps or "@playwright/test" in deps) and bin_pw.is_file():
                return True, str(bin_pw)
        except Exception:
            pass
    return False, None


def detect_playwright_runtime(project_root: Path) -> dict[str, Any]:
    """Tự động phát hiện runtime Playwright khả dụng hoặc fallback không phụ thuộc."""
    has_py, py_exe = _has_python_playwright(project_root)
    has_node, node_exe = _has_node_playwright(project_root)
    if has_py:
        runtime = "python-playwright"
        executable = py_exe
    elif has_node:
        runtime = "node-playwright"
        executable = node_exe
    else:
        runtime = "cdp-fallback"
        executable = None
    return {
        "runtime": runtime,
        "python_playwright": has_py,
        "node_playwright": has_node,
        "executable": executable,
    }


def _extract_console_text(event: dict[str, Any]) -> str:
    """Trích xuất nội dung thông báo console từ sự kiện CDP hoặc Playwright."""
    if event.get("text"):
        return str(event["text"])
    args = event.get("args") or []
    parts = [str(a.get("value") or a.get("description") or "") for a in args if isinstance(a, dict)]
    return " ".join(p for p in parts if p).strip() or str(event.get("message", ""))


def _record_console_event(event: dict[str, Any], acc: dict[str, Any]) -> None:
    """Ghi nhận sự kiện console nếu là mức error hoặc assert."""
    method = str(event.get("method") or "")
    if method == "Runtime.consoleAPICalled":
        params = event.get("params", {})
        level = str(params.get("type") or event.get("level") or "").lower()
        if level not in ("error", "assert"):
            return
        text = _extract_console_text(params)
        acc["console_errors"].append({"level": level, "message": text, "url": params.get("url", "")})
        return
    level = str(event.get("messageType") or event.get("level") or event.get("type") or "").lower()
    if level in ("error", "assert") or event.get("kind") == "console_error":
        acc["console_errors"].append({
            "level": level or "error",
            "message": _extract_console_text(event),
            "url": str(event.get("url") or event.get("location") or ""),
        })


def _record_page_error(event: dict[str, Any], acc: dict[str, Any]) -> None:
    """Ghi nhận lỗi runtime chưa bắt (uncaught exception / pageerror)."""
    params = event.get("params", {}) if event.get("method") == "Runtime.exceptionThrown" else event
    details = params.get("exceptionDetails", {}) if isinstance(params, dict) else {}
    exc = details.get("exception", {}) if isinstance(details, dict) else {}
    msg = (
        exc.get("description")
        or details.get("text")
        or params.get("message")
        or params.get("error")
        or str(event.get("text") or "")
    )
    if msg:
        acc["page_errors"].append({"message": str(msg), "url": str(details.get("url") or params.get("url") or "")})


def _record_network_failure(event: dict[str, Any], acc: dict[str, Any]) -> None:
    """Ghi nhận request thất bại (4xx/5xx hoặc lỗi kết nối mạng)."""
    params = event.get("params", {}) if isinstance(event.get("params"), dict) else event
    resp = params.get("response") or params.get("snapshot", {}).get("response") or {}
    req = params.get("request") or params.get("snapshot", {}).get("request") or {}
    status = int(resp.get("status") or params.get("status") or 0)
    url = str(resp.get("url") or req.get("url") or params.get("url") or "")
    method = str(req.get("method") or params.get("method_http") or "GET")
    if status >= 400 or event.get("method") == "Network.loadingFailed" or event.get("type") == "requestfailed":
        error_text = str(params.get("errorText") or params.get("failure") or resp.get("statusText") or f"HTTP {status}")
        acc["failed_requests"].append({"url": url, "method": method, "status": status, "error": error_text})


def _record_failing_step(event: dict[str, Any], acc: dict[str, Any]) -> None:
    """Cập nhật bước thao tác bị lỗi đầu tiên (hoặc bước có thông tin lỗi rõ nhất)."""
    err = event.get("error")
    if not err and event.get("status") not in ("failed", "error", "timeout"):
        return
    msg = err.get("message", str(err)) if isinstance(err, dict) else str(err or event.get("message") or "Step failed")
    acc["failing_step"] = {
        "action": str(event.get("action") or event.get("apiName") or event.get("method") or "step"),
        "selector": str(event.get("selector") or event.get("target") or ""),
        "error": msg,
    }


def parse_cdp_events(events: list[dict[str, Any]], base_summary: dict[str, Any] | None = None) -> dict[str, Any]:
    """Phân tích danh sách sự kiện CDP/Playwright thành cấu trúc lỗi chuẩn."""
    acc: dict[str, Any] = {
        "console_errors": list((base_summary or {}).get("console_errors", [])),
        "page_errors": list((base_summary or {}).get("page_errors", [])),
        "failed_requests": list((base_summary or {}).get("failed_requests", [])),
        "failing_step": (base_summary or {}).get("failing_step"),
    }
    dispatch = {
        "Runtime.consoleAPICalled": _record_console_event,
        "console": _record_console_event,
        "Runtime.exceptionThrown": _record_page_error,
        "pageerror": _record_page_error,
        "error": _record_page_error,
        "Network.responseReceived": _record_network_failure,
        "Network.loadingFailed": _record_network_failure,
        "requestfailed": _record_network_failure,
        "resource-snapshot": _record_network_failure,
        "step": _record_failing_step,
        "before": _record_failing_step,
        "after": _record_failing_step,
        "action": _record_failing_step,
    }
    for raw_ev in events:
        if not isinstance(raw_ev, dict):
            continue
        ev_key = str(raw_ev.get("method") or raw_ev.get("type") or raw_ev.get("kind") or "")
        handler = dispatch.get(ev_key)
        if handler:
            handler(raw_ev, acc)
    return acc


def parse_playwright_trace_zip(trace_zip: Path) -> dict[str, Any]:
    """Giải nén và phân tích Playwright `trace.zip` bằng thư viện chuẩn Python."""
    events: list[dict[str, Any]] = []
    if not trace_zip.is_file():
        return parse_cdp_events(events)
    with zipfile.ZipFile(trace_zip, "r") as zf:
        trace_names = [n for n in sorted(zf.namelist()) if n.endswith((".trace", ".network"))]
        for name in trace_names:
            raw_lines = zf.read(name).decode("utf-8", errors="replace").splitlines()
            events.extend(json.loads(line) for line in raw_lines if line.strip())
    return parse_cdp_events(events)


def load_events_file(events_file: Path) -> list[dict[str, Any]]:
    """Đọc file JSON array hoặc NDJSON chứa các sự kiện CDP/trace."""
    text = events_file.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if text.startswith("["):
        data = json.loads(text)
        return data if isinstance(data, list) else []
    if text.startswith("{"):
        try:
            obj = json.loads(text)
            if isinstance(obj, dict) and isinstance(obj.get("events"), list):
                return obj["events"]
            if isinstance(obj, dict):
                return [obj]
        except json.JSONDecodeError:
            pass
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def collect_fallback_http_probe(url: str, timeout: float = 5.0) -> dict[str, Any]:
    """Kiểm tra nhanh URL bằng stdlib urllib khi môi trường chưa cài Playwright."""
    acc = parse_cdp_events([])
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            if status >= 400:
                acc["failed_requests"].append({"url": url, "method": "GET", "status": status, "error": f"HTTP {status}"})
    except urllib.error.HTTPError as exc:
        acc["failed_requests"].append({"url": url, "method": "GET", "status": exc.code, "error": str(exc.reason)})
        acc["failing_step"] = {"action": "goto", "selector": url, "error": f"HTTP {exc.code}: {exc.reason}"}
    except Exception as exc:
        acc["failed_requests"].append({"url": url, "method": "GET", "status": 0, "error": str(exc)})
        acc["failing_step"] = {"action": "goto", "selector": url, "error": str(exc)}
    return acc


def _run_python_playwright_probe(url: str, out_dir: Path, python_exe: str, timeout_ms: int) -> dict[str, Any]:
    """Chạy probe Playwright Python tối giản để thu video, screenshot, trace.zip và sự kiện."""
    script = (
        "import json, sys\n"
        "from pathlib import Path\n"
        "from playwright.sync_api import sync_playwright\n"
        "url, out_dir, timeout_ms = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])\n"
        "events = []\n"
        "with sync_playwright() as p:\n"
        "    browser = p.chromium.launch(headless=True)\n"
        "    ctx = browser.new_context(record_video_dir=str(out_dir))\n"
        "    ctx.tracing.start(screenshots=True, snapshots=True)\n"
        "    page = ctx.new_page()\n"
        "    page.on('console', lambda m: events.append({'type': 'console', 'level': m.type, 'text': m.text}))\n"
        "    page.on('pageerror', lambda e: events.append({'type': 'pageerror', 'message': str(e)}))\n"
        "    page.on('response', lambda r: events.append({'type': 'resource-snapshot', 'response': {'url': r.url, 'status': r.status}}))\n"
        "    try:\n"
        "        page.goto(url, timeout=timeout_ms, wait_until='load')\n"
        "    except Exception as exc:\n"
        "        events.append({'type': 'step', 'action': 'goto', 'selector': url, 'error': str(exc)})\n"
        "    page.screenshot(path=str(out_dir / 'screenshot.png'))\n"
        "    ctx.tracing.stop(path=str(out_dir / 'trace.zip'))\n"
        "    ctx.close()\n"
        "    browser.close()\n"
        "(out_dir / 'events.json').write_text(json.dumps(events), encoding='utf-8')\n"
    )
    proc = subprocess.run([python_exe, "-c", script, url, str(out_dir), str(timeout_ms)], capture_output=True, text=True)
    events_file = out_dir / "events.json"
    if proc.returncode == 0 and events_file.is_file():
        return parse_cdp_events(load_events_file(events_file))
    fallback = collect_fallback_http_probe(url)
    if not fallback["failing_step"]:
        fallback["failing_step"] = {"action": "playwright_launch", "selector": url, "error": proc.stderr.strip()[:300]}
    return fallback


def _run_node_playwright_probe(url: str, out_dir: Path, timeout_ms: int) -> dict[str, Any]:
    """Chạy probe Playwright Node tối giản nếu dự án cài Node Playwright."""
    node_bin = shutil.which("node")
    if not node_bin:
        return collect_fallback_http_probe(url, timeout=max(1.0, timeout_ms / 1000.0))
    js = (
        "const fs = require('fs'), path = require('path');\n"
        "(async () => {\n"
        "  const { chromium } = require('playwright');\n"
        "  const [url, outDir, ms] = process.argv.slice(1);\n"
        "  const events = [];\n"
        "  const browser = await chromium.launch({ headless: true });\n"
        "  const ctx = await browser.newContext({ recordVideo: { dir: outDir } });\n"
        "  await ctx.tracing.start({ screenshots: true, snapshots: true });\n"
        "  const page = await ctx.newPage();\n"
        "  page.on('console', m => events.push({ type: 'console', level: m.type(), text: m.text() }));\n"
        "  page.on('pageerror', e => events.push({ type: 'pageerror', message: String(e) }));\n"
        "  page.on('response', r => events.push({ type: 'resource-snapshot', response: { url: r.url(), status: r.status() } }));\n"
        "  try { await page.goto(url, { timeout: Number(ms) }); } catch (e) { events.push({ type: 'step', action: 'goto', selector: url, error: String(e) }); }\n"
        "  await page.screenshot({ path: path.join(outDir, 'screenshot.png') });\n"
        "  await ctx.tracing.stop({ path: path.join(outDir, 'trace.zip') });\n"
        "  await ctx.close(); await browser.close();\n"
        "  fs.writeFileSync(path.join(outDir, 'events.json'), JSON.stringify(events));\n"
        "})().catch(e => { console.error(e); process.exit(1); });"
    )
    proc = subprocess.run([node_bin, "-e", js, url, str(out_dir), str(timeout_ms)], capture_output=True, text=True)
    events_file = out_dir / "events.json"
    if proc.returncode == 0 and events_file.is_file():
        return parse_cdp_events(load_events_file(events_file))
    fallback = collect_fallback_http_probe(url, timeout=max(1.0, timeout_ms / 1000.0))
    if not fallback["failing_step"]:
        fallback["failing_step"] = {"action": "node_playwright_launch", "selector": url, "error": proc.stderr.strip()[:300]}
    return fallback


def _rel_path(path: Path | None, project_root: Path) -> str | None:
    """Chuyển đổi đường dẫn sang dạng POSIX tương đối với project_root nếu nằm trong đó."""
    if not path or not path.exists():
        return None
    try:
        return path.resolve().relative_to(project_root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _find_first_artifact(out_dir: Path, patterns: tuple[str, ...]) -> Path | None:
    """Tìm file artifact đầu tiên khớp danh sách glob trong out_dir."""
    for pat in patterns:
        matches = sorted(out_dir.glob(pat))
        if matches:
            return matches[0]
    return None


def discover_artifacts(out_dir: Path, project_root: Path, overrides: dict[str, Path | None] | None = None) -> dict[str, str | None]:
    """Định vị đường dẫn screenshot, video và trace trong thư mục xuất bằng chứng."""
    ov = overrides or {}
    shot = ov.get("screenshot") or _find_first_artifact(out_dir, ("screenshot.png", "*.png", "*.jpg"))
    video = ov.get("video") or _find_first_artifact(out_dir, ("video.webm", "*.webm", "*.mp4"))
    trace = ov.get("trace") or _find_first_artifact(out_dir, ("trace.zip", "*.zip"))
    return {
        "screenshot_path": _rel_path(shot, project_root),
        "video_path": _rel_path(video, project_root),
        "trace_path": _rel_path(trace, project_root),
    }


def build_repro_summary(
    bug_id: str,
    parsed: dict[str, Any],
    runtime: str,
    out_dir: Path,
    project_root: Path,
    url: str = "",
    artifacts: dict[str, str | None] | None = None,
) -> dict[str, Any]:
    """Tạo đối tượng summary.json chuẩn cho bug reproduction."""
    has_failure = bool(
        parsed.get("console_errors")
        or parsed.get("page_errors")
        or parsed.get("failed_requests")
        or parsed.get("failing_step")
    )
    art = artifacts or discover_artifacts(out_dir, project_root)
    return {
        "bug_id": bug_id,
        "url": url,
        "runtime": runtime,
        "status": "reproduced" if has_failure else "clean",
        "console_errors": parsed.get("console_errors", []),
        "page_errors": parsed.get("page_errors", []),
        "failed_requests": parsed.get("failed_requests", []),
        "failing_step": parsed.get("failing_step"),
        "screenshot_path": art.get("screenshot_path"),
        "video_path": art.get("video_path"),
        "trace_path": art.get("trace_path"),
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def format_markdown_evidence(summary: dict[str, Any]) -> str:
    """Sinh khối bằng chứng Markdown tương thích với `agents/protocols/bug-repro.md`."""
    verdict = "TÁI HIỆN ĐƯỢC" if summary.get("status") == "reproduced" else "KHÔNG TÁI HIỆN ĐƯỢC"
    step = summary.get("failing_step") or {}
    step_text = f"`{step.get('action', 'N/A')}` ({step.get('selector', '-')}) -> {step.get('error', '')}" if step else "Không có"
    lines = [
        f"## Bằng chứng tái hiện lỗi (`{summary.get('bug_id')}`)",
        f"- **Kết quả (bug-repro.md):** {verdict}",
        f"- **Runtime:** `{summary.get('runtime', 'cdp-fallback')}` | **URL:** `{summary.get('url') or 'N/A'}`",
        f"- **Bước gãy (`failing_step`):** {step_text}",
        f"- **Lỗi console (`console_errors`):** {len(summary.get('console_errors', []))}",
        f"- **Lỗi trang (`page_errors`):** {len(summary.get('page_errors', []))}",
        f"- **Request lỗi (`failed_requests`):** {len(summary.get('failed_requests', []))}",
        f"- **Hiện vật:** screenshot=`{summary.get('screenshot_path')}`, video=`{summary.get('video_path')}`, trace=`{summary.get('trace_path')}`",
    ]
    for err in summary.get("console_errors", [])[:3]:
        lines.append(f"  - `[console]` {err.get('message', '')}")
    for err in summary.get("page_errors", [])[:3]:
        lines.append(f"  - `[pageerror]` {err.get('message', '')}")
    for req in summary.get("failed_requests", [])[:3]:
        lines.append(f"  - `[network {req.get('status')}]` {req.get('method')} {req.get('url')} ({req.get('error')})")
    return "\n".join(lines)


def _resolve_runtime_choice(requested: str, detected: dict[str, Any]) -> str:
    """Chọn runtime cuối cùng dựa trên cờ CLI và kết quả auto-detect."""
    if requested == "auto":
        return str(detected["runtime"])
    mapping = {
        "python": "python-playwright",
        "node": "node-playwright",
        "fallback": "cdp-fallback",
    }
    return mapping.get(requested, "cdp-fallback")


def _collect_parsed_data(args: argparse.Namespace, runtime: str, detected: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Thu thập hoặc phân tích dữ liệu lỗi theo nguồn đầu vào (trace.zip / events / URL)."""
    if args.trace:
        return parse_playwright_trace_zip(Path(args.trace))
    if args.events:
        return parse_cdp_events(load_events_file(Path(args.events)))
    if not args.url:
        return parse_cdp_events([])
    if runtime == "python-playwright" and detected.get("executable"):
        return _run_python_playwright_probe(args.url, out_dir, str(detected["executable"]), args.timeout_ms)
    if runtime == "node-playwright":
        return _run_node_playwright_probe(args.url, out_dir, args.timeout_ms)
    return collect_fallback_http_probe(args.url, timeout=max(1.0, args.timeout_ms / 1000.0))


def main() -> int:
    ap = argparse.ArgumentParser(description="Thu thập & phân tích trace/video/console/network tái hiện lỗi.")
    ap.add_argument("--bug-id", required=True, help="Mã lỗi hoặc mã task card (vd: BUG-101)")
    ap.add_argument("--root", default=".", help="Thư mục gốc dự án")
    ap.add_argument("--url", default="", help="URL mục tiêu cần kiểm tra/tái hiện")
    ap.add_argument("--trace", default="", help="Đường dẫn tới Playwright trace.zip có sẵn để phân tích")
    ap.add_argument("--events", default="", help="Đường dẫn file JSON/NDJSON sự kiện CDP để phân tích")
    ap.add_argument("--screenshot", default="", help="Đường dẫn file ảnh chụp lỗi kèm theo")
    ap.add_argument("--video", default="", help="Đường dẫn file video lỗi kèm theo")
    ap.add_argument("--runtime", choices=("auto", "python", "node", "fallback"), default="auto", help="Chọn runtime thu thập")
    ap.add_argument("--timeout-ms", type=int, default=5000, help="Timeout mỗi bước (ms)")
    ap.add_argument("--json", action="store_true", help="In summary.json ra stdout thay vì Markdown")
    args = ap.parse_args()

    project_root = Path(args.root).resolve()
    out_dir = project_root / "build" / "repro" / args.bug_id
    out_dir.mkdir(parents=True, exist_ok=True)

    detected = detect_playwright_runtime(project_root)
    runtime = _resolve_runtime_choice(args.runtime, detected)
    parsed = _collect_parsed_data(args, runtime, detected, out_dir)
    overrides = {
        "screenshot": Path(args.screenshot) if args.screenshot else None,
        "video": Path(args.video) if args.video else None,
        "trace": Path(args.trace) if args.trace else None,
    }
    artifacts = discover_artifacts(out_dir, project_root, overrides=overrides)
    summary = build_repro_summary(args.bug_id, parsed, runtime, out_dir, project_root, url=args.url, artifacts=artifacts)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md_block = format_markdown_evidence(summary)
    (out_dir / "evidence.md").write_text(md_block + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False) if args.json else md_block)
    return 0


if __name__ == "__main__":
    sys.exit(main())
