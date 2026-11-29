#!/usr/bin/env python3
"""ra-soat/de-xuat/G20/reindex-tri-thuc.py

Công cụ kiểm tra độ cũ và tự động lập lại chỉ mục XERJ cho kho agent-base với prefix 'agentbase'.
Tuân thủ đặc tả G20:
- Sử dụng đúng cú pháp lệnh `xerj autoindex <folder> --prefix agentbase`.
- Kiểm tra độ cũ (staleness) của chỉ mục so với các file tri thức trên đĩa.
- An toàn mặc định: Hỗ trợ `--dry-run`, `--check-stale`, chỉ chạy ghi thật khi có cờ tường minh `--execute`.
- Không gắn cứng đường dẫn tuyệt đối (dùng Path(__file__), AGENT_BASE_DIR, ~).
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# Mốc chỉ mục cũ đã ghi nhận trong đợt đo ngày 29/11/2026 (chỉ mục cũ xây ngày 2026-11-10)
KNOWN_INDEX_STALE_TIMESTAMP = datetime(2026, 11, 10, 0, 0, 0, tzinfo=timezone.utc)


def resolve_agent_base_dir(cli_root: Optional[str] = None) -> Path:
    """Xác định thư mục gốc của agent-base theo thứ tự ưu tiên."""
    if cli_root:
        p = Path(cli_root).expanduser().resolve()
        if p.is_dir():
            return p

    env_root = os.environ.get("AGENT_BASE_DIR") or os.environ.get("AGENT_BASE_ROOT")
    if env_root:
        p = Path(env_root).expanduser().resolve()
        if p.is_dir():
            return p

    # Thử từ vị trí script
    candidate = Path(__file__).resolve().parent.parent.parent.parent.parent / "agent-base"
    if candidate.is_dir():
        return candidate.resolve()

    # Thử thư mục nhà chuẩn ~/Documents/agent-base
    home_candidate = Path.home() / "Documents" / "agent-base"
    if home_candidate.is_dir():
        return home_candidate.resolve()

    # Fallback thư mục hiện tại
    return Path.cwd().resolve()


def check_index_staleness(
    agent_base_dir: Path,
    target_prefix: str = "agentbase",
    reference_time: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Kiểm tra độ cũ của chỉ mục tri thức so với các file thực tế trên đĩa."""
    ref_time = reference_time or KNOWN_INDEX_STALE_TIMESTAMP

    knowledge_dir = agent_base_dir / "agents" / "knowledge"
    if not knowledge_dir.is_dir():
        # Thử tìm thư mục con knowledge
        alt_dir = agent_base_dir / "knowledge"
        if alt_dir.is_dir():
            knowledge_dir = alt_dir
        else:
            knowledge_dir = agent_base_dir

    all_files: List[Path] = []
    if knowledge_dir.is_dir():
        for root_path, _, filenames in os.walk(knowledge_dir):
            for fn in filenames:
                if fn.endswith((".md", ".json", ".yaml", ".yml")):
                    all_files.append(Path(root_path) / fn)

    newer_files: List[Dict[str, Any]] = []
    latest_mtime: Optional[datetime] = None

    for f in all_files:
        try:
            stat = f.stat()
            mtime = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)
            if latest_mtime is None or mtime > latest_mtime:
                latest_mtime = mtime
            if mtime > ref_time:
                rel_path = str(f.relative_to(agent_base_dir)) if f.is_relative_to(agent_base_dir) else str(f)
                newer_files.append({
                    "path": rel_path,
                    "mtime": mtime.isoformat(),
                    "size_bytes": stat.st_size,
                })
        except OSError:
            continue

    is_stale = len(newer_files) > 0

    return {
        "prefix": target_prefix,
        "agent_base_dir": str(agent_base_dir),
        "reference_time": ref_time.isoformat(),
        "is_stale": is_stale,
        "total_knowledge_files": len(all_files),
        "stale_files_count": len(newer_files),
        "latest_file_mtime": latest_mtime.isoformat() if latest_mtime else None,
        "sample_stale_files": [f["path"] for f in newer_files[:10]],
        "diagnostic": (
            f"Chỉ mục '{target_prefix}' bị CŨ: có {len(newer_files)}/{len(all_files)} file tri thức mới hơn mốc chỉ mục ({ref_time.date()}). Cần lập lại chỉ mục."
            if is_stale
            else f"Chỉ mục '{target_prefix}' đồng bộ: không có file tri thức mới hơn mốc chỉ mục."
        ),
    }


def build_autoindex_command(
    agent_base_dir: Path,
    prefix: str = "agentbase",
    dry_run: bool = False,
    fresh: bool = False,
    yes: bool = False,
    extra_flags: Optional[List[str]] = None,
) -> List[str]:
    """Tạo danh sách đối số cho lệnh xerj autoindex chuẩn."""
    cmd = ["xerj", "autoindex", str(agent_base_dir), "--prefix", prefix]

    if dry_run:
        cmd.append("--dry-run")
    if fresh:
        cmd.append("--fresh")
    if yes:
        cmd.append("--yes")

    if extra_flags:
        cmd.extend(extra_flags)

    return cmd


def execute_reindex(
    cmd: List[str],
    dry_run: bool = True,
    execute_real: bool = False,
) -> Tuple[int, str, str]:
    """Thực thi lệnh autoindex an toàn."""
    if not dry_run and not execute_real:
        msg = (
            "⚠️ AN TOÀN: Lệnh ghi chỉ mục thực tế CHƯA KIỂM CHỨNG trên môi trường này.\n"
            "   Để chạy preview an toàn: dùng cờ --dry-run.\n"
            "   Để thực sự ghi đè chỉ mục: cần truyền thêm cờ --execute kèm --yes."
        )
        return 0, msg, ""

    # Kiểm tra lệnh xerj có trong PATH không
    if not shutil.which(cmd[0]):
        return 2, "", f"Lỗi: Không tìm thấy nhị phân '{cmd[0]}' trong PATH của hệ thống."

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except Exception as e:
        return 1, "", f"Lỗi khi thực thi tiến trình: {str(e)}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Kiểm tra độ cũ và lập lại chỉ mục XERJ tự động cho tri thức agent-base (prefix 'agentbase')."
    )
    parser.add_argument("--root", type=str, default=None, help="Đường dẫn thư mục agent-base.")
    parser.add_argument("--prefix", type=str, default="agentbase", help="Prefix namespace XERJ (mặc định: agentbase).")
    parser.add_argument("--check-stale", action="store_true", help="Chỉ kiểm tra độ cũ so với file thực tế, không chạy autoindex.")
    parser.add_argument("--dry-run", action="store_true", help="Chạy xerj autoindex với cờ --dry-run (chỉ lập plan, không ghi index).")
    parser.add_argument("--fresh", action="store_true", help="Yêu cầu rebuild plan mới in-place (--fresh).")
    parser.add_argument("--yes", action="store_true", help="Tự động đồng ý plan phù hợp (--yes).")
    parser.add_argument("--execute", action="store_true", help="Cờ tường minh cho phép thực thi ghi chỉ mục thật.")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dưới dạng JSON.")

    args = parser.parse_args()

    agent_base_dir = resolve_agent_base_dir(args.root)
    if not agent_base_dir.is_dir():
        sys.stderr.write(f"Lỗi: Thư mục agent-base không tồn tại: {agent_base_dir}\n")
        return 2

    # 1. Kiểm tra độ cũ
    staleness = check_index_staleness(agent_base_dir, target_prefix=args.prefix)

    if args.check_stale:
        if args.json:
            print(json.dumps(staleness, indent=2, ensure_ascii=False))
        else:
            print(f"📊 KẾT QUẢ KIỂM ĐỘ CŨ CHỈ MỤC XERJ (Prefix: '{args.prefix}'):")
            print(f"   Thư mục: {staleness['agent_base_dir']}")
            print(f"   Mốc so sánh: {staleness['reference_time']}")
            print(f"   Tổng file tri thức: {staleness['total_knowledge_files']}")
            print(f"   File mới/sửa đổi: {staleness['stale_files_count']}")
            print(f"   Đánh giá: {staleness['diagnostic']}")
            if staleness['sample_stale_files']:
                print("   Một số file chưa được cập nhật vào chỉ mục:")
                for sf in staleness['sample_stale_files']:
                    print(f"     - {sf}")
        return 1 if staleness["is_stale"] else 0

    # 2. Xây dựng lệnh autoindex
    is_dry = args.dry_run or (not args.execute)
    cmd = build_autoindex_command(
        agent_base_dir=agent_base_dir,
        prefix=args.prefix,
        dry_run=is_dry,
        fresh=args.fresh,
        yes=args.yes,
    )

    if args.json and not args.execute:
        out = {
            "staleness": staleness,
            "command": cmd,
            "command_str": " ".join(cmd),
            "status": "dry_run_ready" if is_dry else "execution_required",
            "verified": False,
            "note": "Lệnh ghi chỉ mục thực tế chưa kiểm chứng trên môi trường này; yêu cầu --execute để chạy thật.",
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    print(f"🔄 CHUẨN BỊ LẬP LẠI CHỈ MỤC XERJ (Prefix: '{args.prefix}'):")
    print(f"   Thư mục đích: {agent_base_dir}")
    print(f"   Lệnh dự kiến: {' '.join(cmd)}")
    print(f"   Tình trạng chỉ mục: {staleness['diagnostic']}")

    if not args.execute and not args.dry_run:
        print("\n⚠️ CHẾ ĐỘ AN TOÀN BẬT:")
        print("   Chưa truyền cờ --execute nên script KHÔNG tự ý ghi vào cluster XERJ.")
        print("   Đang chuyển sang chạy thử nghiệm với --dry-run...")
        cmd = build_autoindex_command(agent_base_dir, prefix=args.prefix, dry_run=True, fresh=args.fresh, yes=args.yes)

    ret_code, stdout, stderr = execute_reindex(cmd, dry_run=is_dry, execute_real=args.execute)

    if stdout:
        print("\n[STDOUT]:\n" + stdout)
    if stderr:
        sys.stderr.write("\n[STDERR]:\n" + stderr + "\n")

    return ret_code


if __name__ == "__main__":
    sys.exit(main())
