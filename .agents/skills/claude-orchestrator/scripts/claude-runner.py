#!/usr/bin/env python3
"""Wrapper điều phối & theo dõi tiến độ realtime cho Claude CLI."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import signal
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

DEFAULT_EFFORT_BY_MODEL = {
    "haiku": "low",
    "sonnet": "medium",
    "opus": "high",
}

DEFAULT_BUDGET_BY_MODEL = {
    "haiku": 0.20,
    "sonnet": 1.00,
    "opus": 3.00,
}

FILE_EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
MAX_TOOLS_HISTORY = 200
RESULT_PREVIEW_LIMIT = 500


def get_state_dir() -> Path:
    raw = os.environ.get("CLAUDE_ORCH_STATE_DIR", "~/.local/state/claude-orchestrator")
    return Path(raw).expanduser().resolve()


def now_iso() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def now_hms() -> str:
    return datetime.datetime.now().strftime("%H:%M:%S")


def resolve_model_defaults(
    model: str, effort: str | None, max_budget: float | None
) -> tuple[str, float]:
    key = model.lower().strip()
    resolved_effort = effort
    if not resolved_effort:
        resolved_effort = next(
            (val for name, val in DEFAULT_EFFORT_BY_MODEL.items() if name in key),
            "medium",
        )
    resolved_budget = max_budget
    if resolved_budget is None:
        resolved_budget = next(
            (val for name, val in DEFAULT_BUDGET_BY_MODEL.items() if name in key),
            1.00,
        )
    return resolved_effort, float(resolved_budget)


def atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    os.replace(tmp_path, path)


def append_progress(progress_path: Path, tag: str, message: str, echo: bool = True) -> None:
    line = f"[{now_hms()}] [{tag}] {message}"
    with progress_path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    if echo:
        print(line, flush=True)


def truncate_text(text: str, limit: int) -> str:
    clean = " ".join(text.strip().split())
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3] + "..."


def extract_tool_target(tool_input: Any) -> str:
    if not isinstance(tool_input, dict):
        return truncate_text(str(tool_input or ""), 120)
    for key in ("file_path", "path", "command", "pattern", "query", "url", "description"):
        val = tool_input.get(key)
        if val:
            return truncate_text(str(val), 120)
    return truncate_text(json.dumps(tool_input, ensure_ascii=False), 120)


def resolve_resume_session(state_dir: Path, resume_arg: str) -> str:
    candidate_status = state_dir / "runs" / resume_arg / "status.json"
    if candidate_status.is_file():
        try:
            data = json.loads(candidate_status.read_text(encoding="utf-8"))
            if data.get("session_id"):
                return str(data["session_id"])
        except (OSError, json.JSONDecodeError):
            pass

    runs_ledger = state_dir / "runs.jsonl"
    if runs_ledger.is_file():
        try:
            for line in reversed(runs_ledger.read_text(encoding="utf-8").splitlines()):
                if not line.strip():
                    continue
                entry = json.loads(line)
                if entry.get("run_id") == resume_arg and entry.get("session_id"):
                    return str(entry["session_id"])
        except (OSError, json.JSONDecodeError):
            pass

    return resume_arg


def is_pid_alive(pid: int | None) -> bool:
    if not pid or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def generate_run_id() -> str:
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    suffix = uuid.uuid4().hex[:4]
    return f"{ts}-{suffix}"


def build_claude_command(
    claude_bin: str,
    prompt_text: str,
    model: str,
    effort: str,
    budget: float,
    permission_mode: str,
    allowed_tools: str | None,
    resume_session: str | None,
    name: str | None,
) -> list[str]:
    cmd = [
        claude_bin,
        "-p",
        prompt_text,
        "--output-format",
        "stream-json",
        "--verbose",
        "--model",
        model,
        "--effort",
        effort,
        "--max-budget-usd",
        f"{budget:.2f}",
        "--permission-mode",
        permission_mode,
    ]
    if allowed_tools:
        cmd.extend(["--allowedTools", allowed_tools])
    if resume_session:
        cmd.extend(["--resume", resume_session])
    if name:
        cmd.extend(["-n", name])
    return cmd


def load_prompt_text(args: argparse.Namespace) -> str:
    if args.prompt is not None:
        return args.prompt
    prompt_path = Path(args.prompt_file).expanduser().resolve()
    return prompt_path.read_text(encoding="utf-8")


def cmd_run(args: argparse.Namespace) -> int:
    state_dir = get_state_dir()
    prompt_text = load_prompt_text(args)
    effort, budget = resolve_model_defaults(args.model, args.effort, args.max_budget_usd)
    cwd = str(Path(args.cwd).expanduser().resolve())
    resume_session = (
        resolve_resume_session(state_dir, args.resume) if args.resume else None
    )

    cmd = build_claude_command(
        claude_bin=args.claude_bin,
        prompt_text=prompt_text,
        model=args.model,
        effort=effort,
        budget=budget,
        permission_mode=args.permission_mode,
        allowed_tools=args.allowed_tools,
        resume_session=resume_session,
        name=args.name,
    )

    if args.dry_run:
        preview_cmd = list(cmd)
        preview_cmd[2] = truncate_text(prompt_text, 100)
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "cwd": cwd,
                    "task": args.task,
                    "model": args.model,
                    "effort": effort,
                    "max_budget_usd": budget,
                    "permission_mode": args.permission_mode,
                    "resume_session": resume_session,
                    "command": preview_cmd,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    run_id = generate_run_id()
    run_dir = state_dir / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    status_path = run_dir / "status.json"
    progress_path = run_dir / "progress.log"
    raw_path = run_dir / "raw.jsonl"
    result_path = run_dir / "result.txt"
    stderr_path = run_dir / "stderr.log"

    start_epoch = time.monotonic()
    status_data: dict[str, Any] = {
        "run_id": run_id,
        "pid": None,
        "status": "running",
        "started_at": now_iso(),
        "updated_at": now_iso(),
        "elapsed_sec": 0.0,
        "cwd": cwd,
        "task": args.task,
        "model": args.model,
        "effort": effort,
        "permission_mode": args.permission_mode,
        "max_budget_usd": budget,
        "session_id": resume_session,
        "current_step": "Khởi tạo Claude CLI",
        "steps_count": 0,
        "tools_used": [],
        "files_touched": [],
        "cost_usd": None,
        "duration_ms": None,
        "exit_code": None,
        "is_error": False,
        "result_preview": "",
    }
    atomic_write_json(status_path, status_data)
    append_progress(
        progress_path,
        "START",
        f"run_id={run_id} model={args.model} effort={effort} mode={args.permission_mode} budget=${budget:.2f} | {args.task}",
    )

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
    except FileNotFoundError:
        err_msg = f"Không tìm thấy binary '{args.claude_bin}'"
        append_progress(progress_path, "ERROR", err_msg)
        status_data["status"] = "failed"
        status_data["is_error"] = True
        status_data["exit_code"] = 127
        status_data["current_step"] = err_msg
        status_data["updated_at"] = now_iso()
        atomic_write_json(status_path, status_data)
        return 127

    status_data["pid"] = proc.pid
    status_data["updated_at"] = now_iso()
    atomic_write_json(status_path, status_data)

    def drain_stderr() -> None:
        assert proc.stderr is not None
        with stderr_path.open("w", encoding="utf-8") as err_fh:
            for line in proc.stderr:
                err_fh.write(line)
                err_fh.flush()

    stderr_thread = threading.Thread(target=drain_stderr, daemon=True)
    stderr_thread.start()

    final_result_text = ""

    assert proc.stdout is not None
    with raw_path.open("w", encoding="utf-8") as raw_fh:
        for raw_line in proc.stdout:
            raw_fh.write(raw_line)
            raw_fh.flush()
            stripped = raw_line.strip()
            if not stripped:
                continue

            try:
                event = json.loads(stripped)
            except json.JSONDecodeError:
                continue

            if not isinstance(event, dict):
                continue

            changed = False
            if event.get("session_id") and not status_data.get("session_id"):
                status_data["session_id"] = str(event["session_id"])
                changed = True

            ev_type = event.get("type")
            if ev_type == "assistant":
                msg = event.get("message") or {}
                contents = msg.get("content")
                if isinstance(contents, list):
                    for block in contents:
                        if not isinstance(block, dict):
                            continue
                        b_type = block.get("type")
                        if b_type == "tool_use":
                            tool_name = str(block.get("name") or "UnknownTool")
                            tool_input = block.get("input")
                            target = extract_tool_target(tool_input)
                            status_data["steps_count"] += 1
                            status_data["current_step"] = f"{tool_name}: {target}"
                            if len(status_data["tools_used"]) < MAX_TOOLS_HISTORY:
                                status_data["tools_used"].append(
                                    {"ts": now_hms(), "tool": tool_name, "target": target}
                                )
                            if tool_name in FILE_EDIT_TOOLS and isinstance(tool_input, dict):
                                fpath = tool_input.get("file_path") or tool_input.get("path")
                                if fpath and str(fpath) not in status_data["files_touched"]:
                                    status_data["files_touched"].append(str(fpath))
                            append_progress(progress_path, "TOOL", f"{tool_name}: {target}")
                            changed = True
                        elif b_type == "text":
                            text_val = str(block.get("text") or "").strip()
                            if text_val:
                                first_line = next(
                                    (ln.strip() for ln in text_val.splitlines() if ln.strip()),
                                    "",
                                )
                                if first_line:
                                    preview = truncate_text(first_line, 160)
                                    status_data["current_step"] = preview
                                    append_progress(progress_path, "MSG", preview)
                                    changed = True
            elif ev_type == "result":
                if event.get("session_id"):
                    status_data["session_id"] = str(event["session_id"])
                final_result_text = str(event.get("result") or "")
                result_path.write_text(final_result_text, encoding="utf-8")
                cost = event.get("total_cost_usd")
                if cost is None:
                    cost = event.get("cost_usd")
                status_data["cost_usd"] = cost
                status_data["duration_ms"] = event.get("duration_ms")
                status_data["is_error"] = bool(event.get("is_error", False))
                status_data["result_preview"] = final_result_text[:RESULT_PREVIEW_LIMIT]
                status_data["current_step"] = "Hoàn tất nhận kết quả"
                changed = True

            if changed:
                status_data["elapsed_sec"] = round(time.monotonic() - start_epoch, 2)
                status_data["updated_at"] = now_iso()
                atomic_write_json(status_path, status_data)

    exit_code = proc.wait()
    stderr_thread.join(timeout=5.0)

    is_failed = exit_code != 0 or bool(status_data.get("is_error"))
    status_data["exit_code"] = exit_code
    status_data["status"] = "failed" if is_failed else "done"
    status_data["elapsed_sec"] = round(time.monotonic() - start_epoch, 2)
    status_data["updated_at"] = now_iso()

    if not result_path.exists():
        result_path.write_text(final_result_text, encoding="utf-8")

    atomic_write_json(status_path, status_data)

    if is_failed:
        append_progress(
            progress_path,
            "ERROR",
            f"exit_code={exit_code} is_error={status_data['is_error']} cost={status_data['cost_usd']}",
        )
    else:
        cost_str = (
            f"${status_data['cost_usd']:.4f}"
            if isinstance(status_data["cost_usd"], (int, float))
            else "N/A"
        )
        append_progress(
            progress_path,
            "DONE",
            f"steps={status_data['steps_count']} cost={cost_str} elapsed={status_data['elapsed_sec']}s",
        )

    ledger_entry = {
        "run_id": run_id,
        "started_at": status_data["started_at"],
        "updated_at": status_data["updated_at"],
        "status": status_data["status"],
        "task": status_data["task"],
        "model": status_data["model"],
        "effort": status_data["effort"],
        "permission_mode": status_data["permission_mode"],
        "session_id": status_data["session_id"],
        "cost_usd": status_data["cost_usd"],
        "elapsed_sec": status_data["elapsed_sec"],
        "steps_count": status_data["steps_count"],
        "files_touched": status_data["files_touched"],
        "exit_code": exit_code,
        "cwd": cwd,
    }
    ledger_path = state_dir / "runs.jsonl"
    with ledger_path.open("a", encoding="utf-8") as ledger_fh:
        ledger_fh.write(json.dumps(ledger_entry, ensure_ascii=False) + "\n")

    print("\n--- TÓM TẮT PHIÊN CLAUDE ---")
    print(f"run_id        : {run_id}")
    print(f"status        : {status_data['status']} (exit={exit_code})")
    print(f"model/effort  : {args.model} / {effort} (mode={args.permission_mode})")
    print(f"session_id    : {status_data['session_id'] or 'N/A'}")
    cost_disp = (
        f"${status_data['cost_usd']:.4f}"
        if isinstance(status_data["cost_usd"], (int, float))
        else "N/A"
    )
    dur_disp = (
        f"{status_data['duration_ms']}ms"
        if status_data.get("duration_ms") is not None
        else f"{status_data['elapsed_sec']}s"
    )
    print(f"cost/duration : {cost_disp} / {dur_disp}")
    print(f"steps_count   : {status_data['steps_count']}")
    print(f"files_touched : {', '.join(status_data['files_touched']) or '(không có)'}")
    print(f"result_file   : {result_path}")
    if status_data["result_preview"]:
        print(f"preview       : {truncate_text(status_data['result_preview'], 300)}")
    if is_failed and stderr_path.is_file():
        stderr_txt = stderr_path.read_text(encoding="utf-8").strip()
        if stderr_txt:
            print(f"stderr_tail   : {truncate_text(stderr_txt, 300)}")

    return 0 if not is_failed else (exit_code if exit_code != 0 else 1)


def load_all_statuses(state_dir: Path) -> list[dict[str, Any]]:
    runs_dir = state_dir / "runs"
    if not runs_dir.is_dir():
        return []
    items: list[dict[str, Any]] = []
    for run_subdir in sorted(runs_dir.iterdir(), key=lambda p: p.name, reverse=True):
        st_file = run_subdir / "status.json"
        if not st_file.is_file():
            continue
        try:
            items.append(json.loads(st_file.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            continue
    return items


def cmd_status(args: argparse.Namespace) -> int:
    state_dir = get_state_dir()
    statuses = load_all_statuses(state_dir)
    if not statuses:
        print("Chưa có phiên Claude nào được ghi nhận.")
        return 0

    targets: list[dict[str, Any]] = []
    if args.run_id:
        for st in statuses:
            if st.get("run_id") == args.run_id:
                targets = [st]
                break
        if not targets:
            print(f"Không tìm thấy run_id: {args.run_id}", file=sys.stderr)
            return 1
    else:
        running = [st for st in statuses if st.get("status") == "running"]
        targets = running if running else [statuses[0]]

    for st in targets:
        run_id = st.get("run_id")
        status_label = st.get("status")
        pid = st.get("pid")
        if status_label == "running" and pid and not is_pid_alive(int(pid)):
            status_label = "running (process_exited)"

        print(f"=== {run_id} ===")
        print(f"Trạng thái   : {status_label} (pid={pid})")
        print(f"Task         : {st.get('task')}")
        print(f"Model/Effort : {st.get('model')} / {st.get('effort')} (mode={st.get('permission_mode')})")
        print(f"Thời gian    : bắt đầu {st.get('started_at')} | đã chạy {st.get('elapsed_sec')}s")
        print(f"Bước hiện tại: {st.get('current_step')}")
        print(f"Tổng bước    : {st.get('steps_count', 0)}")
        touched = st.get("files_touched") or []
        print(f"File đã chạm : {', '.join(touched) if touched else '(chưa có)'}")

        progress_file = state_dir / "runs" / str(run_id) / "progress.log"
        if progress_file.is_file():
            lines = progress_file.read_text(encoding="utf-8").splitlines()
            print("Tiến độ gần nhất:")
            for ln in lines[-10:]:
                print(f"  {ln}")
        print()
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    state_dir = get_state_dir()
    statuses = load_all_statuses(state_dir)
    if args.status:
        statuses = [st for st in statuses if st.get("status") == args.status]
    statuses = statuses[: args.limit]

    if not statuses:
        print("Không có bản ghi phù hợp.")
        return 0

    header = f"{'RUN_ID':<20} {'STATUS':<10} {'MODEL/EFFORT':<16} {'COST':<9} {'STEPS':<6} {'TASK'}"
    print(header)
    print("-" * len(header))
    for st in statuses:
        cost = st.get("cost_usd")
        cost_str = f"${cost:.4f}" if isinstance(cost, (int, float)) else "-"
        me = f"{st.get('model')}/{st.get('effort')}"
        task_str = truncate_text(str(st.get("task") or ""), 50)
        print(
            f"{str(st.get('run_id')):<20} {str(st.get('status')):<10} {me:<16} {cost_str:<9} {str(st.get('steps_count', 0)):<6} {task_str}"
        )
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    state_dir = get_state_dir()
    run_dir = state_dir / "runs" / args.run_id
    st_file = run_dir / "status.json"
    if not st_file.is_file():
        print(f"Không tìm thấy run_id: {args.run_id}", file=sys.stderr)
        return 1

    st = json.loads(st_file.read_text(encoding="utf-8"))
    if args.progress:
        prog_file = run_dir / "progress.log"
        print(prog_file.read_text(encoding="utf-8") if prog_file.is_file() else "(chưa có progress.log)")
        return 0

    if args.raw:
        raw_file = run_dir / "raw.jsonl"
        print(f"raw.jsonl: {raw_file}")
        if raw_file.is_file():
            lines = raw_file.read_text(encoding="utf-8").splitlines()
            for ln in lines[-30:]:
                print(ln)
        return 0

    print(f"run_id        : {st.get('run_id')}")
    print(f"status        : {st.get('status')} (exit={st.get('exit_code')})")
    print(f"task          : {st.get('task')}")
    print(f"model/effort  : {st.get('model')} / {st.get('effort')} (mode={st.get('permission_mode')})")
    print(f"session_id    : {st.get('session_id') or 'N/A'}")
    cost = st.get("cost_usd")
    cost_str = f"${cost:.4f}" if isinstance(cost, (int, float)) else "N/A"
    print(f"cost/elapsed  : {cost_str} / {st.get('elapsed_sec')}s")
    touched = st.get("files_touched") or []
    print(f"files_touched : {', '.join(touched) if touched else '(không có)'}")

    res_file = run_dir / "result.txt"
    print("\n--- KẾT QUẢ ---")
    if res_file.is_file():
        print(res_file.read_text(encoding="utf-8"))
    else:
        print("(chưa có result.txt)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Điều phối & theo dõi tiến độ Claude CLI tiết kiệm token."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="Chạy 1 phiên Claude CLI và ghi log theo dõi")
    p_run.add_argument("--task", required=True, help="Mô tả ngắn của task")
    prompt_grp = p_run.add_mutually_exclusive_group(required=True)
    prompt_grp.add_argument("--prompt", help="Nội dung prompt trực tiếp")
    prompt_grp.add_argument("--prompt-file", help="Đường dẫn file chứa prompt")
    p_run.add_argument("--model", default="sonnet", help="haiku | sonnet | opus (mặc định: sonnet)")
    p_run.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"], help="Mức suy luận")
    p_run.add_argument("--max-budget-usd", type=float, help="Trần chi phí USD")
    p_run.add_argument(
        "--permission-mode",
        default="plan",
        choices=["plan", "acceptEdits", "dontAsk", "auto", "manual"],
        help="Chế độ quyền (mặc định: plan)",
    )
    p_run.add_argument("--allowed-tools", help="Danh sách tool cho phép truyền vào --allowedTools")
    p_run.add_argument("--cwd", default=os.getcwd(), help="Thư mục làm việc")
    p_run.add_argument("--resume", help="run_id hoặc session_id để tiếp tục phiên cũ")
    p_run.add_argument("--name", help="Tên hiển thị của phiên (-n)")
    p_run.add_argument("--claude-bin", default="claude", help="Đường dẫn binary claude")
    p_run.add_argument("--dry-run", action="store_true", help="Chỉ in lệnh & cấu hình, không chạy")

    p_status = sub.add_parser("status", help="Xem tiến độ realtime của phiên đang chạy hoặc gần nhất")
    p_status.add_argument("run_id", nargs="?", help="Mã run_id cụ thể (bỏ trống để xem run đang chạy/gần nhất)")

    p_list = sub.add_parser("list", help="Liệt kê lịch sử các phiên Claude")
    p_list.add_argument("--limit", type=int, default=10, help="Số dòng tối đa")
    p_list.add_argument("--status", choices=["running", "done", "failed"], help="Lọc theo trạng thái")

    p_show = sub.add_parser("show", help="Xem chi tiết kết quả hoặc log tiến độ của 1 run")
    p_show.add_argument("run_id", help="Mã run_id cần xem")
    p_show.add_argument("--progress", action="store_true", help="In toàn bộ progress.log")
    p_show.add_argument("--raw", action="store_true", help="In 30 dòng cuối raw.jsonl")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "run":
        return cmd_run(args)
    if args.command == "status":
        return cmd_status(args)
    if args.command == "list":
        return cmd_list(args)
    if args.command == "show":
        return cmd_show(args)
    return 1


if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
