#!/usr/bin/env python3
"""scripts/qa-3layer-gate.py

Cổng 2 — Post-Code QA 3-Layer Gate:
- Tự động phát hiện thay đổi BE/SQL (.java, .sql) và FE (.ts, .tsx, .css, .scss).
- Bắt buộc có bằng chứng kiểm thật trong `<root>/.local/qa-proof.json`:
  * BE/SQL -> `be_db.status == "PASS"` (test trên Postgres/Docker hoặc API local thật).
  * FE     -> `fe_browser.status == "PASS"` và `console_errors == 0` (Chrome DevTools / qa-web).
- Nếu thiếu hoặc môi trường chưa bật -> trả BLOCKED_ENV (exit 2), cấm đánh PASS giả.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

BE_EXTS = {".java", ".sql"}
FE_EXTS = {".ts", ".tsx", ".jsx", ".js", ".css", ".scss"}


def _discover_git_repos(root_dir: Path) -> List[Path]:
    repos: List[Path] = []
    if (root_dir / ".git").exists():
        repos.append(root_dir)
    for sub in ("business-services", "front-end", "business", "frontend"):
        d = root_dir / sub
        if not d.is_dir():
            continue
        for child in sorted(d.iterdir()):
            if child.is_dir() and (child / ".git").exists():
                repos.append(child)
    return repos


def _scan_changed_layers(root_dir: Path) -> Tuple[List[str], List[str]]:
    be_files: List[str] = []
    fe_files: List[str] = []
    for repo in _discover_git_repos(root_dir):
        res = subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"],
            capture_output=True, text=True, check=False,
        )
        if res.returncode != 0:
            continue
        for line in res.stdout.splitlines():
            if len(line) < 4:
                continue
            fpath = line[3:].strip().split(" -> ")[-1]
            ext = Path(fpath).suffix.lower()
            rel = f"{repo.name}/{fpath}" if repo != root_dir else fpath
            if ext in BE_EXTS and "/test/" not in f"/{fpath}":
                be_files.append(rel)
            elif ext in FE_EXTS and not fpath.endswith((".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx")):
                fe_files.append(rel)
    return be_files, fe_files


def record_proof(
    root_dir: Path,
    layer: str,
    status: str,
    cmd: str,
    console_errors: int,
    evidence: str,
) -> Path:
    proof_path = root_dir / ".local" / "qa-proof.json"
    proof_path.parent.mkdir(parents=True, exist_ok=True)
    data: Dict[str, Any] = {}
    if proof_path.is_file():
        try:
            data = json.loads(proof_path.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    data[layer] = {
        "status": status.upper(),
        "cmd": cmd,
        "console_errors": console_errors,
        "evidence": evidence,
        "recorded_at": datetime.now().isoformat(timespec="seconds"),
    }
    proof_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Đã ghi bằng chứng QA ({layer}={status.upper()}) vào {proof_path}")
    return proof_path


def check_proof(root_dir: Path) -> int:
    be_files, fe_files = _scan_changed_layers(root_dir)
    if not be_files and not fe_files:
        print("[PASS] qa-3layer-gate: không có thay đổi BE/SQL hoặc FE chưa commit.")
        return 0

    proof_path = root_dir / ".local" / "qa-proof.json"
    proof: Dict[str, Any] = {}
    if proof_path.is_file():
        try:
            proof = json.loads(proof_path.read_text(encoding="utf-8"))
        except Exception:
            proof = {}

    blocked = False
    if be_files:
        be_rec = proof.get("be_db") or {}
        if be_rec.get("status") != "PASS":
            blocked = True
            print(f"[BLOCKED_ENV] qa-3layer-gate (BE/SQL): có {len(be_files)} file BE/SQL thay đổi nhưng thiếu bằng chứng DB/API thật PASS.")
            print("  -> Bật Docker/Postgres hoặc `./manage.sh status` rồi chạy `*ContainerIT`, sau đó ghi bằng chứng:")
            print("     `python3 ~/Documents/agent-base/scripts/qa-3layer-gate.py record --root . --layer be_db --status PASS --cmd \"./mvnw test -Dtest=*ContainerIT\"`")
    if fe_files:
        fe_rec = proof.get("fe_browser") or {}
        if fe_rec.get("status") != "PASS" or int(fe_rec.get("console_errors", 1)) != 0:
            blocked = True
            print(f"[BLOCKED_ENV] qa-3layer-gate (FE): có {len(fe_files)} file FE thay đổi nhưng thiếu bằng chứng Chrome DevTools PASS (console_errors=0).")
            print("  -> Mở giao diện thật bằng Chrome DevTools (`qa-web`), chụp ảnh đối chiếu 1:1, xác nhận Console=0, rồi ghi:")
            print("     `python3 ~/Documents/agent-base/scripts/qa-3layer-gate.py record --root . --layer fe_browser --status PASS --console-errors 0 --evidence \"<url/screenshot>\"`")
    if not blocked:
        print(f"[PASS] qa-3layer-gate: đủ bằng chứng thật (be={len(be_files)}, fe={len(fe_files)}).")
        return 0
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description="Cổng kiểm QA 3 lớp (BE DB/API + FE Browser).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_chk = sub.add_parser("check", help="Kiểm tra bằng chứng QA theo thay đổi git hiện tại")
    p_chk.add_argument("--root", default=".")

    p_rec = sub.add_parser("record", help="Ghi bằng chứng kiểm thật vào .local/qa-proof.json")
    p_rec.add_argument("--root", default=".")
    p_rec.add_argument("--layer", required=True, choices=("be_db", "fe_browser", "spec_audit"))
    p_rec.add_argument("--status", required=True, choices=("PASS", "BLOCKED_ENV", "FAIL"))
    p_rec.add_argument("--cmd", default="")
    p_rec.add_argument("--console-errors", type=int, default=0)
    p_rec.add_argument("--evidence", default="")

    args = parser.parse_args()
    root_dir = Path(args.root).expanduser().resolve()
    if args.cmd == "check":
        return check_proof(root_dir)
    record_proof(root_dir, args.layer, args.status, args.cmd, args.console_errors, args.evidence)
    return 0


if __name__ == "__main__":
    sys.exit(main())
