#!/usr/bin/env python3
"""
scripts/verify-gate.py

Cổng kiểm tổng hợp 3-trong-1 (hard-check + glossary-check + task-gate) và Stop Hook tin cậy
(chuyển thể từ `gstack-verify-gate` sang Python thuần).

Hai chế độ sử dụng:
  1. Chạy trực tiếp trước khi kết thúc task / tạo MR:
     python3 scripts/verify-gate.py run --root . --changed-against develop --card <card.md> [--strict-ac] [--require-challenge]
  2. Chạy ở Claude Code `Stop` hook (đọc JSON stdin, chặn exit 2 nếu dự án đã bật
     `<!-- agentbase:verify: <cmd> -->` trong CLAUDE.md VÀ người dùng đã xác thực `--trust`;
     nếu chưa khai báo hoặc chưa `--trust` thì fail-open exit 0 để không kẹt các repo khác).
     python3 scripts/verify-gate.py --trust --root .
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
DEFAULT_TRUST_FILE = Path.home() / ".agentbase" / "verify-gate-trust.tsv"
VERIFY_LINE_RE = re.compile(r"^\s*(?:<!--\s*)?agentbase:verify:\s*(.+?)\s*(?:-->)?\s*$")


def extract_verify_command(project_root: Path) -> str:
    claude_md = project_root / "CLAUDE.md"
    if not claude_md.is_file():
        return ""
    for line in claude_md.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = VERIFY_LINE_RE.match(line)
        if m:
            return m.group(1).strip().strip("`")
    return ""


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_trust_map(trust_file: Path) -> dict[str, str]:
    if not trust_file.is_file():
        return {}
    mapping: dict[str, str] = {}
    for line in trust_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "\t" not in line:
            continue
        p, h = line.split("\t", 1)
        if p.strip() and h.strip():
            mapping[p.strip()] = h.strip()
    return mapping


def record_trust(project_root: Path, cmd: str, trust_file: Path = DEFAULT_TRUST_FILE) -> Path:
    trust_file.parent.mkdir(parents=True, exist_ok=True)
    mapping = load_trust_map(trust_file)
    mapping[str(project_root.resolve())] = _sha256(cmd)
    tmp = trust_file.with_suffix(".tmp")
    lines = [f"{k}\t{v}\n" for k, v in sorted(mapping.items())]
    tmp.write_text("".join(lines), encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(trust_file)
    return trust_file


def _build_security_and_craft_steps(changed_against: str | None) -> list[tuple[str, list[str]]]:
    """Tập hợp các bước kiểm an ninh, toàn vẹn và Clean Code."""
    scripts = [
        ("trojan-check", "trojan-check.py"),
        ("test-integrity", "test-integrity-check.py"),
        ("dependency-guard", "dependency-guard.py"),
        ("markdown-leak-guard", "markdown-leak-guard.py"),
        ("code-craft", "code-craft-check.py"),
        ("liquibase-guard", "liquibase-guard.py"),
        ("chinh-sach-check", "chinh-sach-check.py"),
    ]
    res: list[tuple[str, list[str]]] = []
    for label, script_name in scripts:
        cmd = [sys.executable, str(SCRIPTS_DIR / script_name)]
        if changed_against:
            cmd.extend(["--changed-against", changed_against])
        res.append((label, cmd))
    return res


def _detect_changed_files(root: Path, changed_against: str | None) -> list[str]:
    """Lấy danh sách file thay đổi (working tree + diff với changed_against); trả [] nếu không phải git repo."""
    if not (root / ".git").exists():
        return []
    files: set[str] = set()
    cmds: list[list[str]] = [["git", "status", "--porcelain"]]
    if changed_against:
        cmds.append(["git", "diff", "--name-only", f"{changed_against}...HEAD"])
    for cmd in cmds:
        try:
            proc = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True, encoding="utf-8", timeout=5)
        except Exception:
            continue
        if proc.returncode != 0:
            continue
        for line in proc.stdout.splitlines():
            if not line.strip():
                continue
            if cmd[1] == "status":
                entry = line[3:].strip()
                if " -> " in entry:
                    entry = entry.split(" -> ", 1)[1].strip()
                files.add(entry.strip('"'))
            else:
                files.add(line.strip())
    return sorted(files)


def _build_conditional_skill_steps(root: Path, changed_files: list[str]) -> list[tuple[str, list[str]]]:
    """Chỉ chạy check-skills.py cho các thư mục skill có thay đổi trong .agents/skills/."""
    touched: set[str] = set()
    for rel in changed_files:
        norm = rel.replace("\\", "/")
        if norm.startswith(".agents/skills/"):
            parts = norm.split("/")
            if len(parts) >= 3 and parts[2]:
                touched.add(parts[2])
    steps: list[tuple[str, list[str]]] = []
    check_script = SCRIPTS_DIR / "check-skills.py"
    if not check_script.is_file():
        return steps
    for name in sorted(touched):
        skill_dir = root / ".agents" / "skills" / name
        if (skill_dir / "SKILL.md").is_file():
            steps.append((f"check-skills:{name}", [sys.executable, str(check_script), "--path", str(skill_dir)]))
    return steps


def _check_changed_bpmn_files(root: Path, changed_files: list[str]) -> int:
    """Chỉ kiểm tra các file *.bpmn có thay đổi bằng review_bpmn.py (0ms overhead khi không sửa BPMN)."""
    bpmn_files = [root / rel for rel in changed_files if rel.lower().endswith(".bpmn") and (root / rel).is_file()]
    if not bpmn_files:
        return 0
    review_script = root / ".agents" / "skills" / "bpmn-assistant" / "scripts" / "review_bpmn.py"
    if not review_script.is_file():
        review_script = ROOT / ".agents" / "skills" / "bpmn-assistant" / "scripts" / "review_bpmn.py"
    if not review_script.is_file():
        return 0

    print("=== [bpmn-check] ===")
    rc = 0
    with tempfile.TemporaryDirectory(prefix="verify-bpmn-") as tmp:
        for idx, path in enumerate(bpmn_files):
            html_out = Path(tmp) / f"review-{idx}.html"
            proc = subprocess.run(
                [sys.executable, str(review_script), str(path), str(html_out)],
                cwd=str(root),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            if proc.stdout:
                print(f"  {path.name}: {proc.stdout.strip()}")
            if proc.stderr:
                print(f"  {path.name}: {proc.stderr.strip()}", file=sys.stderr)
            m_err = re.search(r"errors=(\d+)", proc.stdout)
            m_lay = re.search(r"layout=(\d+)", proc.stdout)
            errors = int(m_err.group(1)) if m_err else 1
            layout = int(m_lay.group(1)) if m_lay else 1
            if proc.returncode != 0 or errors > 0 or layout > 0:
                rc = 1
    return rc


def _build_all_gate_steps(
    root: Path,
    changed_against: str | None,
    card: str,
    strict_ac: bool,
    require_challenge: bool,
    fast_path: bool,
) -> list[tuple[str, list[str]]]:
    """Tập hợp danh sách câu lệnh kiểm tra cổng hợp nhất."""
    steps: list[tuple[str, list[str]]] = []

    hc_cmd = [sys.executable, str(SCRIPTS_DIR / "hard-check.py"), "--root", str(root)]
    if changed_against:
        hc_cmd.extend(["--changed-against", changed_against, "--diff-lines"])
    steps.append(("hard-check", hc_cmd))

    gc_cmd = [sys.executable, str(SCRIPTS_DIR / "glossary-check.py"), "--root", str(root)]
    if changed_against:
        gc_cmd.extend(["--changed-against", changed_against])
    steps.append(("glossary-check", gc_cmd))

    steps.extend(_build_security_and_craft_steps(changed_against))

    changed_files = _detect_changed_files(root, changed_against)
    steps.extend(_build_conditional_skill_steps(root, changed_files))

    if not fast_path:
        tg_cmd = [sys.executable, str(SCRIPTS_DIR / "task-gate.py"), "audit", "--root", str(root)]
        if changed_against:
            tg_cmd.extend(["--changed-against", changed_against])
        if card:
            tg_cmd.extend(["--card", card])
        if strict_ac:
            tg_cmd.append("--strict-ac")
        if require_challenge:
            tg_cmd.append("--require-challenge")
        steps.append(("task-gate", tg_cmd))

    return steps


def _run_toolify_hint(root: Path) -> None:
    """Gọi nhẹ auto-learn-detect --toolify --quiet sau khi toàn bộ cổng PASS; không bao giờ làm fail gate."""
    script = SCRIPTS_DIR / "auto-learn-detect.py"
    if not script.is_file():
        return
    try:
        proc = subprocess.run(
            [sys.executable, str(script), "--toolify", "--quiet", "--root", str(root)],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=5,
        )
        if proc.returncode != 0 or not proc.stdout.strip():
            return
        candidates = json.loads(proc.stdout).get("candidates") or []
        if not candidates:
            return
        top = candidates[0]
        print(
            f"[toolify] Phát hiện {len(candidates)} thao tác lặp >= 2 lần "
            f"(vd: {top.get('suggested_tool')}, {top.get('count')}x) — "
            "chạy `python3 scripts/auto-learn-detect.py --toolify --write-drafts` để đóng gói CLI."
        )
    except Exception:
        return


def run_bundle(
    root: Path,
    changed_against: str | None = None,
    card: str = "",
    strict_ac: bool = False,
    require_challenge: bool = False,
    fast_path: bool = False,
    test_cmd: str = "",
) -> int:
    steps = _build_all_gate_steps(root, changed_against, card, strict_ac, require_challenge, fast_path)
    overall_rc = 0
    for label, cmd in steps:
        print(f"=== [{label}] ===")
        res = subprocess.run(cmd, cwd=str(root), text=True, encoding="utf-8")
        if res.returncode != 0 and overall_rc == 0:
            overall_rc = res.returncode
    changed_files = _detect_changed_files(root, changed_against)
    if _check_changed_bpmn_files(root, changed_files) != 0 and overall_rc == 0:
        overall_rc = 1
    if test_cmd:
        test_rc = run_tests_and_record(root, test_cmd)
        if test_rc != 0 and overall_rc == 0:
            overall_rc = test_rc
    if overall_rc == 0:
        _run_toolify_hint(root)
    return overall_rc


def run_tests_and_record(root: Path, test_cmd: str) -> int:
    """Chính cổng chạy test (không tin lời agent báo) và ghi kết quả thật: lệnh, mã thoát, băm đầu ra.

    Kết quả ở `<root>/.local/verify-test-run.json`; handoff note phải trích đúng băm này mới coi là bằng chứng."""
    print("=== [test-run] ===")
    proc = subprocess.run(shlex.split(test_cmd), cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    output = proc.stdout or ""
    print(output[-2000:])
    record = {
        "cmd": test_cmd,
        "exit_code": proc.returncode,
        "finished_at": datetime.now().isoformat(timespec="seconds"),
        "output_sha256": hashlib.sha256(output.encode("utf-8")).hexdigest(),
        "output_tail": output[-800:],
    }
    target = root / ".local" / "verify-test-run.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[test-run] exit {proc.returncode}, băm đầu ra {record['output_sha256'][:12]}, ghi {target}")
    return proc.returncode


def _parse_stop_stdin(default_root: Path) -> tuple[Path, dict]:
    """Đọc payload Stop hook từ stdin và chuẩn hóa (project_root, payload)."""
    if sys.stdin.isatty():
        return default_root, {}
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        return default_root, {}
    if not isinstance(payload, dict):
        return default_root, {}
    if payload.get("cwd"):
        return Path(os.path.expanduser(str(payload["cwd"]))).resolve(), payload
    return default_root, payload


def _stop_finish(engine: str, continue_reason: str = "") -> int:
    """Xuất kết quả Stop hook theo đúng contract của Claude hoặc Antigravity."""
    if engine == "antigravity":
        out = {"decision": "continue", "reason": continue_reason} if continue_reason else {}
        print(json.dumps(out, ensure_ascii=False))
        return 0
    if continue_reason:
        sys.stderr.write(continue_reason + "\n")
        sys.stderr.flush()
        return 2
    return 0


def run_stop_hook(
    project_root: Path,
    trust_file: Path = DEFAULT_TRUST_FILE,
    engine: str = "claude",
) -> int:
    project_root, payload = _parse_stop_stdin(project_root)
    if payload.get("stop_hook_active") or payload.get("continuationActive"):
        return _stop_finish(engine)
    term_reason = payload.get("terminationReason")
    if engine == "antigravity" and term_reason and term_reason != "NO_TOOL_CALL":
        return _stop_finish(engine)

    cmd = extract_verify_command(project_root)
    if not cmd:
        return _stop_finish(engine)
    trusted = load_trust_map(trust_file).get(str(project_root.resolve()))
    if trusted != _sha256(cmd):
        return _stop_finish(engine)

    proc = subprocess.run(cmd, cwd=str(project_root), shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")  # cso: allow INJ-02 chạy các tool cổng kiểm tra qua lệnh shell an toàn
    if proc.returncode != 0:
        msg = f"[verify-gate] Lệnh kiểm tra `{cmd}` thất bại (exit {proc.returncode}):\n{(proc.stdout or '')[-1500:]}"
        return _stop_finish(engine, msg)
    return _stop_finish(engine)


def _build_cli_parser() -> argparse.ArgumentParser:
    """Xây dựng bộ phân tích tham số dòng lệnh cho verify-gate."""
    ap = argparse.ArgumentParser(description="Cổng kiểm tổng hợp & Stop Hook tin cậy.")
    sub = ap.add_subparsers(dest="subcmd")

    p_run = sub.add_parser("run", help="Chạy 3 cổng hard-check + glossary-check + task-gate")
    p_run.add_argument("--root", default=".", help="Thư mục gốc dự án/worktree")
    p_run.add_argument("--changed-against", default=None, metavar="REF", help="Nhánh gốc so sánh diff (vd: develop)")
    p_run.add_argument("--card", default="", help="Task Card .md")
    p_run.add_argument("--strict-ac", action="store_true")
    p_run.add_argument("--require-challenge", action="store_true")
    p_run.add_argument("--fast-path", action="store_true", help="Bỏ qua task-gate, chỉ chạy hard-check và glossary-check trên diff nhỏ")
    p_run.add_argument("--test-cmd", default="", help="Lệnh chạy test do chính cổng thực hiện (vd: './mvnw test -Dtest=FooTest'); ghi .local/verify-test-run.json")

    p_hook = sub.add_parser("hook", help="Chạy chế độ Stop hook (Claude hoặc Antigravity)")
    p_hook.add_argument("--root", default=".")
    p_hook.add_argument("--trust-file", default=str(DEFAULT_TRUST_FILE))
    p_hook.add_argument("--engine", choices=["claude", "antigravity"], default="claude")

    ap.add_argument("--trust", action="store_true", help="Ghi dấu tin cậy lệnh `agentbase:verify:` trong CLAUDE.md của --root")
    ap.add_argument("--root", default=".", help="Thư mục gốc dự án khi chạy --trust")
    ap.add_argument("--trust-file", default=str(DEFAULT_TRUST_FILE))
    return ap


def main() -> int:
    ap = _build_cli_parser()
    args = ap.parse_args()
    if args.trust:
        ws = Path(args.root).resolve()
        cmd = extract_verify_command(ws)
        if not cmd:
            print(f"LỖI: Chưa tìm thấy dòng `<!-- agentbase:verify: <lệnh> -->` trong {ws / 'CLAUDE.md'}")
            return 2
        tf = record_trust(ws, cmd, trust_file=Path(args.trust_file))
        print(f"[OK] Đã xác thực tin cậy `{cmd}` cho {ws} tại {tf}")
        return 0

    if args.subcmd == "hook":
        return run_stop_hook(
            Path(args.root).resolve(),
            trust_file=Path(args.trust_file),
            engine=args.engine,
        )

    if args.subcmd == "run":
        return run_bundle(
            root=Path(args.root).resolve(),
            changed_against=args.changed_against,
            card=args.card,
            strict_ac=args.strict_ac,
            require_challenge=args.require_challenge,
            fast_path=args.fast_path,
            test_cmd=args.test_cmd,
        )

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
