#!/usr/bin/env python3
"""scripts/signoff-gate.py

Cổng 1 — Pre-Code Multi-Role Sign-off Gate (BA/User + Tech/DB + QA UAT).
Chế độ:
  1. Hook PreToolUse (--engine antigravity|claude): kiểm tra phiếu duyệt trước khi sửa mã nguồn.
  2. CLI `init`: tạo phiếu duyệt chuẩn (small hoặc feature) và ghim vào `.local/active-signoff`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SOURCE_EXTENSIONS = {
    ".java", ".ts", ".tsx", ".js", ".jsx", ".sql",
    ".py", ".go", ".kt", ".vue", ".css", ".scss",
}
EDIT_TOOL_NAMES = {
    "Edit", "Write", "MultiEdit",
    "edit_file", "write_file", "write_to_file", "replace_file_content", "multi_replace_file_content",
}
TEST_FILE_PATTERNS = (
    r"[\\/]test[\\/]", r"[\\/]tests[\\/]", r"[\\/]__tests__[\\/]",
    r"Test\.java$", r"Tests\.java$", r"IT\.java$",
    r"\.spec\.[jt]sx?$", r"\.test\.[jt]sx?$",
    r"(?:^|[\\/])test_.*\.py$", r"(?:^|[\\/]).*_test\.py$",
)
EXEMPT_PREFIXES = ("docs/scripts/", "doc/scripts/", "scripts/")


def _strip_dot_slash(s: str) -> str:
    return re.sub(r"^(?:\./)+", "", s.lstrip("/"))


def _rel_posix(file_path: str, root_dir: Path) -> str:
    raw = (file_path or "").replace("\\", "/").strip()
    if not raw:
        return ""
    p = Path(raw)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(root_dir.resolve()).as_posix()
        except ValueError:
            return raw
    return _strip_dot_slash(raw)


def _match_glob(rel_path: str, pattern: str) -> bool:
    pat = _strip_dot_slash(pattern.replace("\\", "/").strip())
    if pat == "*":
        return True
    if pat.endswith("/") and rel_path.startswith(pat):
        return True
    parts = [re.escape(p).replace(r"\*", "[^/]*").replace(r"\?", "[^/]") for p in pat.split("**")]
    regex_str = ("^" + ".*".join(parts) + "$").replace("/.*/", "/(?:.*/)?")
    if regex_str.startswith("^.*/"):
        regex_str = "^(?:.*/)?" + regex_str[4:]
    return bool(re.match(regex_str, rel_path))


def _is_exempt(file_path: str, rel_path: str) -> bool:
    if not file_path:
        return True
    if Path(file_path).suffix.lower() not in SOURCE_EXTENSIONS:
        return True
    if any(re.search(pat, file_path.replace("\\", "/"), re.IGNORECASE) for pat in TEST_FILE_PATTERNS):
        return True
    if any(rel_path.startswith(pref) for pref in EXEMPT_PREFIXES):
        return True
    return False


def _load_gate_mode(root_dir: Path) -> str:
    cfg = root_dir / ".agentbase" / "project.json"
    if cfg.is_file():
        try:
            mode = str(json.loads(cfg.read_text(encoding="utf-8")).get("signoff_gate") or "").strip().lower()
            if mode in ("enforce", "warn", "off"):
                return mode
        except Exception:
            pass
    return "warn"


def _read_active_signoff(root_dir: Path) -> Optional[Path]:
    ptr = root_dir / ".local" / "active-signoff"
    if not ptr.is_file():
        return None
    lines = [ln.strip() for ln in ptr.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return None
    p = Path(lines[0])
    resolved = p if p.is_absolute() else (root_dir / p).resolve()
    return resolved if resolved.is_file() else None


def _extract_section(text: str, heading: str) -> str:
    m = re.search(rf"(?ms)^##\s*{re.escape(heading)}\s*\n(.*?)(?=^##\s|\Z)", text)
    if not m:
        return ""
    body = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.DOTALL).strip()
    return body


def _validate_signoff(signoff_path: Path, rel_target: str) -> Tuple[bool, str]:
    text = signoff_path.read_text(encoding="utf-8", errors="replace")
    m_status = re.search(r"(?mi)^STATUS:\s*(\S+)", text)
    status = m_status.group(1).upper() if m_status else ""
    if status != "APPROVED":
        return False, f"Phiếu '{signoff_path.name}' chưa APPROVED (STATUS={status or 'MISSING'})."

    m_size = re.search(r"(?mi)^SIZE:\s*(\S+)", text)
    size = m_size.group(1).lower() if m_size else "small"

    m_scope = re.search(r"(?mi)^SCOPE:\s*(.+)$", text)
    scopes = [s.strip() for s in (m_scope.group(1).split(",") if m_scope else []) if s.strip()]
    if not scopes:
        return False, f"Phiếu '{signoff_path.name}' thiếu SCOPE."
    if rel_target and not any(_match_glob(rel_target, pat) for pat in scopes):
        return False, f"File '{rel_target}' nằm ngoài SCOPE của phiếu '{signoff_path.name}' ({scopes})."

    for sec in ("[BA/USER]", "[TECH/DB]", "[QA-UAT]"):
        body = _extract_section(text, sec)
        if not body or "<điền" in body or "<chưa" in body:
            return False, f"Phiếu '{signoff_path.name}' thiếu nội dung thực ở mục `## {sec}`."

    for field in ("REUSE_CHECK", "WEB_RESEARCH"):
        m_fld = re.search(rf"(?mi)^{field}:\s*(.+)$", text)
        val = m_fld.group(1).strip() if m_fld else ""
        if not val or val.startswith("<"):
            return False, f"Phiếu '{signoff_path.name}' thiếu `{field}:` (tái sử dụng code/tool sẵn hoặc tra cứu hệ thống lớn)."

    if size == "feature":
        for sig in ("SIGNED_QA", "SIGNED_ARCHITECT"):
            m_sig = re.search(rf"(?mi)^{sig}:\s*(.+)$", text)
            val = m_sig.group(1).strip() if m_sig else ""
            if not val or val.startswith("<"):
                return False, f"Phiếu feature '{signoff_path.name}' thiếu chữ ký độc lập `{sig}:`."
    return True, "OK"


def check_signoff(tool_name: str, file_path: str, root_dir: Path) -> Dict[str, Any]:
    if tool_name not in EDIT_TOOL_NAMES:
        return {"decision": "allow", "reason": "Không phải công cụ sửa file."}
    rel_target = _rel_posix(file_path, root_dir)
    if _is_exempt(file_path, rel_target):
        return {"decision": "allow", "reason": "File miễn trừ (tài liệu/test/script)."}

    mode = _load_gate_mode(root_dir)
    if mode == "off":
        return {"decision": "allow", "reason": "signoff_gate=off."}

    if os.environ.get("AGENT_BASE_BYPASS_SIGNOFF") == "1":
        log_path = root_dir / ".local" / "signoff-bypass.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(f"{datetime.now().isoformat(timespec='seconds')} BYPASS {rel_target}\n")
        return {"decision": "allow", "reason": "Bypass qua AGENT_BASE_BYPASS_SIGNOFF=1 (đã ghi log)."}

    signoff_path = _read_active_signoff(root_dir)
    if not signoff_path:
        msg = (
            f"Chưa có Phiếu Duyệt Đa Vai (BA/User + Tech/DB + QA-UAT) cho '{rel_target}'. "
            "Chạy: `python3 ~/Documents/agent-base/scripts/signoff-gate.py init --root . --size small|feature --slug <ten> --scope \"<glob>\"` "
            "rồi điền đủ 3 mục và đặt `STATUS: APPROVED`."
        )
        return {"decision": ("deny" if mode == "enforce" else "warn"), "reason": msg}

    ok, detail = _validate_signoff(signoff_path, rel_target)
    if ok:
        return {"decision": "allow", "reason": f"Đã duyệt bởi {signoff_path.name}."}
    return {"decision": ("deny" if mode == "enforce" else "warn"), "reason": detail}


def init_signoff(root_dir: Path, size: str, slug: str, scope: str) -> Path:
    day = datetime.now().strftime("%Y-%m-%d")
    safe_slug = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-") or "task"
    out_dir = root_dir / "docs" / "signoff"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{day}-{safe_slug}.md"

    extra_sigs = (
        "SIGNED_QA: <subagent qa xác nhận viết được UAT & tài liệu không lỗi>\n"
        "SIGNED_ARCHITECT: <subagent architect xác nhận schema/contract/impact>\n"
        if size == "feature"
        else ""
    )
    content = (
        f"# Sign-off Đa Vai: {safe_slug}\n\n"
        f"SIZE: {size}\n"
        f"STATUS: PENDING\n"
        f"SCOPE: {scope}\n"
        "REUSE_CHECK: <đã tra xerj/graphify/Common Kit/tool sẵn để tái sử dụng chưa>\n"
        "WEB_RESEARCH: <N/A (đã có TRUTH/knowledge) hoặc nguồn hệ thống lớn trên mạng>\n"
        f"{extra_sigs}\n"
        "## [BA/USER]\n"
        "- <điền mục tiêu user, luồng chính/biên, đối chiếu WBS/ảnh gốc>\n\n"
        "## [TECH/DB]\n"
        "- <điền bảng/API chạm tới (TRUTH.md), tra xerj/graphify, rủi ro>\n\n"
        "## [QA-UAT]\n"
        "- <điền kịch bản UAT Given->When->Then & xác nhận tài liệu không mơ hồ>\n"
    )
    out_file.write_text(content, encoding="utf-8")
    ptr = root_dir / ".local" / "active-signoff"
    ptr.parent.mkdir(parents=True, exist_ok=True)
    ptr.write_text(str(out_file.relative_to(root_dir)) + "\n", encoding="utf-8")
    print(f"[OK] Đã tạo phiếu duyệt ({size}): {out_file}")
    print(f"[OK] Đã ghim vào: {ptr}")
    return out_file


def _emit(res: Dict[str, Any], engine: str) -> None:
    dec, reason = res["decision"], res["reason"]
    if engine == "antigravity":
        if dec == "deny":
            print(json.dumps({"decision": "deny", "reason": f"BỊ CHẶN (Sign-off Gate): {reason}"}, ensure_ascii=False))
            sys.stderr.write(f"BỊ CHẶN (Sign-off Gate): {reason}\n")
            return
        if dec == "warn":
            sys.stderr.write(f"⚠️ [Sign-off Gate WARN] {reason}\n")
        print(json.dumps({"decision": "allow"}, ensure_ascii=False))
        return
    if dec == "deny":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}, ensure_ascii=False))
        sys.stderr.write(reason + "\n")
        return
    if dec == "warn":
        sys.stderr.write(f"⚠️ [Sign-off Gate WARN] {reason}\n")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow", "permissionDecisionReason": reason}}, ensure_ascii=False))


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "init":
        p = argparse.ArgumentParser(prog="signoff-gate.py init")
        p.add_argument("cmd")
        p.add_argument("--root", default=".")
        p.add_argument("--size", choices=("small", "feature"), default="small")
        p.add_argument("--slug", required=True)
        p.add_argument("--scope", required=True)
        args = p.parse_args()
        init_signoff(Path(args.root).resolve(), args.size, args.slug, args.scope)
        return 0

    p = argparse.ArgumentParser(description="Pre-Code Multi-Role Sign-off Gate")
    p.add_argument("--root", default=None)
    p.add_argument("--engine", default="auto", choices=("auto", "claude", "antigravity"))
    args = p.parse_args()

    payload = {}
    if not sys.stdin.isatty():
        try:
            raw = sys.stdin.read()
            payload = json.loads(raw) if raw.strip() else {}
        except Exception:
            payload = {}
    tool_call = payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    tool_name = str(payload.get("tool_name") or tool_call.get("name") or "")
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else (
        tool_call.get("args") if isinstance(tool_call.get("args"), dict) else {}
    )
    file_path = str(
        tool_input.get("file_path") or tool_input.get("path") or tool_input.get("Path") or tool_input.get("TargetFile") or ""
    )
    ws_paths = payload.get("workspacePaths") if isinstance(payload.get("workspacePaths"), list) else []
    cwd_cand = args.root or payload.get("cwd") or (ws_paths[0] if ws_paths else None)
    root_dir = Path(cwd_cand).expanduser().resolve() if cwd_cand else Path.cwd().resolve()
    engine = args.engine if args.engine != "auto" else ("antigravity" if ("toolCall" in payload or "conversationId" in payload) else "claude")
    res = check_signoff(tool_name, file_path, root_dir)
    _emit(res, engine)
    return 0


if __name__ == "__main__":
    sys.exit(main())
