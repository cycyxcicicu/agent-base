#!/usr/bin/env python3
"""scripts/verify-repos.py

Chạy cổng kiểm (`verify-gate.py run`) trên MỌI repo con đang có thay đổi, dùng cho Stop hook ở thư mục gốc
multi-repo (gốc không phải repo git nên `verify-gate run --root .` ở gốc luôn lỗi mã 2).

- Thư mục hiện tại là repo git: chỉ kiểm repo đó. Không phải: tìm repo con (sâu tối đa 3 cấp), bỏ
  node_modules, worktrees, thư mục ẩn.
- Chỉ kiểm repo có thay đổi chưa commit (`git status --porcelain` khác rỗng); diff so với HEAD.
- Không có repo nào thay đổi: thoát 0 (không chặn).
- Có repo vi phạm: in tên repo và thoát 2 (để Stop hook chặn và trả lý do cho agent).

Cách dùng: python3 scripts/verify-repos.py [--root DIR]
"""

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
SKIP_DIRS = {"node_modules", "worktrees", "target", "dist", "build", "__pycache__"}
MAX_DEPTH = 3


def find_repos(root: Path, depth: int = 0):
    if (root / ".git").exists():
        yield root
        return
    if depth >= MAX_DEPTH:
        return
    for child in sorted(root.iterdir()):
        if child.is_dir() and not child.name.startswith(".") and child.name not in SKIP_DIRS:
            yield from find_repos(child, depth + 1)


def has_changes(repo: Path) -> bool:
    res = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True)
    return res.returncode == 0 and bool(res.stdout.strip())


def verify(repo: Path) -> int:
    cmd = [sys.executable, str(SCRIPTS / "verify-gate.py"), "run", "--root", str(repo), "--changed-against", "HEAD"]
    return subprocess.run(cmd, cwd=str(repo)).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    failed = []
    checked = 0
    for repo in find_repos(root):
        if not has_changes(repo):
            continue
        checked += 1
        print(f"##### {repo}", flush=True)
        if verify(repo) != 0:
            failed.append(repo)
    if failed:
        print("\n[verify-repos] Repo vi phạm cổng kiểm: " + ", ".join(str(r) for r in failed), file=sys.stderr)
        return 2
    print(f"[verify-repos] Đã kiểm {checked} repo có thay đổi: đạt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
