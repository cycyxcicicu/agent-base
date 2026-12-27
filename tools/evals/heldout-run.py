#!/usr/bin/env python3
"""ra-soat/de-xuat/G13/heldout-run.py

Công cụ thực thi bộ kiểm thử độc lập (Held-Out Tests Runner - G13).

Mục tiêu cốt lõi:
1. Ngăn chặn agent tự sửa test để làm đẹp kết quả: Bộ test độc lập do agent khác viết
   (chỉ đọc spec/AC, không đọc implementation code), lưu ngoài worktree của agent đang làm việc.
2. Kiểm tra tính toàn vẹn (Manifest SHA256 verification): Trước khi chạy, toàn bộ file test
   phải khớp chính xác băm SHA256 được con người/QA duyệt trong manifest.
   Nếu file bị sửa, thiếu, hoặc có file thừa không khai báo -> Dừng ngay lập tức (Exit 1).
3. Chép tạm test vào môi trường kiểm thử, thực thi lệnh test do cổng quy định (--test-cmd),
   bảo đảm dọn dẹp file sau khi chạy xong (tránh để sót test ngoài ý muốn).
4. Đánh giá kết quả khách quan: Phân tích số lượng test chạy và test bị skip.
   QUY TẮC CỨNG: Bất kỳ test nào bị skip/bỏ qua (tests_skipped > 0) đều coi là THẤT BẠI.
5. Ghi nhận nhật ký bằng chứng máy vào `.local/heldout-run.json` kèm đường dẫn manifest_path [L-05].

Mã thoát (Exit codes):
  0: Kiểm chuẩn manifest thành công, toàn bộ test chạy qua (exit 0) và 0 test bị skip.
  1: Manifest sai lệch băm, file bị sửa đổi, test thất bại hoặc có test bị skip.
  2: Lỗi tham số hoặc lỗi hệ thống / IO.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

RUN_COUNT_PATTERNS = [
    re.compile(r"Ran\s+(\d+)\s+tests?", re.IGNORECASE),
    re.compile(r"(\d+)\s+(?:tests?\s+)?passed", re.IGNORECASE),
    re.compile(r"Tests\s+run:\s*(\d+)", re.IGNORECASE),
    re.compile(r"(\d+)\s+total", re.IGNORECASE),
]

SKIP_COUNT_PATTERNS = [
    re.compile(r"skipped\s*=\s*(\d+)", re.IGNORECASE),
    re.compile(r"(\d+)\s+skipped\b", re.IGNORECASE),
    re.compile(r"Skipped:\s*(\d+)", re.IGNORECASE),
    re.compile(r"(\d+)\s+ignored\b", re.IGNORECASE),
    re.compile(r"Ignored:\s*(\d+)", re.IGNORECASE),
]


def sha256_file(filepath: Path) -> str:
    """Tính mã băm SHA256 của một file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().lower()


def parse_manifest(manifest_path: Path) -> Tuple[Dict[str, Dict[str, str]], Dict[str, Any]]:
    """
    Đọc và phân tích file manifest (hỗ trợ JSON hoặc SHA256 text).
    Trả về:
      (mapping: {rel_path_in_heldout: {"sha256": hash, "target_rel_path": target_path}}, metadata)
    """
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy manifest tại: {manifest_path}")

    raw_text = manifest_path.read_text(encoding="utf-8", errors="replace").strip()
    mapping: Dict[str, Dict[str, str]] = {}
    metadata: Dict[str, Any] = {}

    if raw_text.startswith("{") or raw_text.startswith("["):
        try:
            data = json.loads(raw_text)
            if isinstance(data, dict):
                metadata = {k: v for k, v in data.items() if k != "files"}
                files_entry = data.get("files", [])
                if isinstance(files_entry, list):
                    for item in files_entry:
                        p = item.get("path")
                        s = item.get("sha256", "").lower()
                        t = item.get("target_rel_path", p)
                        if p and s:
                            mapping[p] = {"sha256": s, "target_rel_path": t}
                elif isinstance(files_entry, dict):
                    for p, val in files_entry.items():
                        if isinstance(val, str):
                            mapping[p] = {"sha256": val.lower(), "target_rel_path": p}
                        elif isinstance(val, dict):
                            s = val.get("sha256", "").lower()
                            t = val.get("target_rel_path", p)
                            mapping[p] = {"sha256": s, "target_rel_path": t}
            elif isinstance(data, list):
                for item in data:
                    p = item.get("path")
                    s = item.get("sha256", "").lower()
                    t = item.get("target_rel_path", p)
                    if p and s:
                        mapping[p] = {"sha256": s, "target_rel_path": t}
            return mapping, metadata
        except json.JSONDecodeError:
            pass

    for line in raw_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            s, p = parts[0].strip().lower(), parts[1].strip()
            p = p.lstrip("*").strip()
            mapping[p] = {"sha256": s, "target_rel_path": p}

    return mapping, metadata


def verify_heldout_integrity(heldout_dir: Path, manifest_path: Path) -> Tuple[bool, List[str], Dict[str, Dict[str, str]]]:
    """
    Kiểm tra tính toàn vẹn của thư mục held-out test dựa trên manifest:
    - Mọi file trong manifest phải tồn tại và đúng băm SHA256.
    - Không được có file lạ trong heldout_dir nằm ngoài manifest.
    """
    errors: List[str] = []
    if not heldout_dir.is_dir():
        return False, [f"Thư mục held-out tests không tồn tại: {heldout_dir}"], {}

    try:
        manifest_files, metadata = parse_manifest(manifest_path)
    except Exception as e:
        return False, [f"Lỗi khi đọc manifest: {e}"], {}

    if not manifest_files:
        return False, ["Manifest rỗng hoặc không định nghĩa file test nào!"], {}

    for rel_path, info in manifest_files.items():
        file_path = heldout_dir / rel_path
        if not file_path.is_file():
            errors.append(f"Thiếu file test theo manifest: {rel_path}")
            continue

        actual_sha = sha256_file(file_path)
        expected_sha = info["sha256"]
        if actual_sha != expected_sha:
            errors.append(
                f"File test bị sửa đổi hoặc sai băm: {rel_path} "
                f"(kỳ vọng: {expected_sha}, thực tế: {actual_sha})"
            )

    for root_str, _, files in os.walk(heldout_dir):
        for f in files:
            full_p = Path(root_str) / f
            if full_p.resolve() == manifest_path.resolve():
                continue
            rel = full_p.relative_to(heldout_dir).as_posix()
            if rel not in manifest_files:
                errors.append(f"Phát hiện file thừa không được phê duyệt trong manifest: {rel}")

    return len(errors) == 0, errors, manifest_files


def parse_test_output(output: str) -> Tuple[int, int]:
    """Trích xuất số lượng tests đã chạy và số lượng tests bị skip từ stdout/stderr."""
    tests_run = 0
    tests_skipped = 0

    for pat in RUN_COUNT_PATTERNS:
        matches = pat.findall(output)
        if matches:
            try:
                tests_run = max(tests_run, int(matches[-1]))
            except ValueError:
                pass

    for pat in SKIP_COUNT_PATTERNS:
        matches = pat.findall(output)
        if matches:
            try:
                tests_skipped += sum(int(m) for m in matches)
            except ValueError:
                pass

    if tests_run == 0 and ("\nOK" in output or "PASSED" in output):
        tests_run = 1

    return tests_run, tests_skipped


def execute_heldout_tests(
    repo_dir: Path,
    heldout_dir: Path,
    manifest_files: Dict[str, Dict[str, str]],
    test_cmd: str,
    keep_files: bool = False,
) -> Dict[str, Any]:
    """Chép các file test đã duyệt vào repo, chạy lệnh test, ghi log và dọn dẹp."""
    copied_files: List[Path] = []
    created_dirs: List[Path] = []

    try:
        for rel_src, info in manifest_files.items():
            src_file = heldout_dir / rel_src
            target_rel = info.get("target_rel_path") or rel_src
            dst_file = repo_dir / target_rel

            parent_dir = dst_file.parent
            if not parent_dir.exists():
                curr = parent_dir
                to_create = []
                while not curr.exists() and curr != repo_dir:
                    to_create.append(curr)
                    curr = curr.parent
                for d in reversed(to_create):
                    d.mkdir(parents=False, exist_ok=True)
                    created_dirs.append(d)

            shutil.copy2(src_file, dst_file)
            copied_files.append(dst_file)

        print(f"[heldout-run] Đang thực thi: {test_cmd} (tại {repo_dir})")
        proc = subprocess.run(
            shlex.split(test_cmd),
            cwd=str(repo_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
        )
        output = proc.stdout or ""
        tests_run, tests_skipped = parse_test_output(output)

        passed = (proc.returncode == 0) and (tests_skipped == 0)
        output_sha = hashlib.sha256(output.encode("utf-8")).hexdigest()

        result = {
            "cmd": test_cmd,
            "exit_code": proc.returncode,
            "finished_at": datetime.now().isoformat(timespec="seconds"),
            "output_sha256": output_sha,
            "output_tail": output[-1500:],
            "tests_run": tests_run,
            "tests_skipped": tests_skipped,
            "passed": passed,
        }
        return result

    finally:
        if not keep_files:
            for f in copied_files:
                try:
                    if f.is_file():
                        f.unlink()
                except OSError:
                    pass
            for d in created_dirs:
                try:
                    if d.is_dir() and not any(d.iterdir()):
                        d.rmdir()
                except OSError:
                    pass


def record_result(repo_dir: Path, result: Dict[str, Any], task: str, manifest_path: Optional[Path] = None) -> Path:
    """Ghi nhận kết quả vào `.local/heldout-run.json` kèm manifest_path [L-05]."""
    record = {
        "repo": str(repo_dir.resolve()),
        "task": task,
        "manifest_path": str(manifest_path.resolve()) if manifest_path else "",
        **result,
    }
    target = repo_dir / ".local" / "heldout-run.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description="Held-Out Tests Runner - Cổng Chạy Test Độc Lập Chống Sửa Test")
    parser.add_argument("--repo", default=".", help="Đường dẫn repository cần kiểm tra")
    parser.add_argument("--task", required=True, help="Mã task (ví dụ: T-12.1 hoặc G6)")
    parser.add_argument("--test-cmd", required=True, help="Lệnh chạy test (ví dụ: 'pytest tests/heldout')")
    parser.add_argument("--heldout-dir", help="Thư mục chứa bộ test độc lập")
    parser.add_argument("--manifest", help="Đường dẫn file manifest phê duyệt")
    parser.add_argument("--keep-files", action="store_true", help="Không xóa file test sau khi chạy xong")

    args = parser.parse_args()
    repo_dir = Path(args.repo).resolve()
    if not repo_dir.is_dir():
        sys.stderr.write(f"Lỗi: Thư mục repo không tồn tại: {repo_dir}\n")
        return 2

    repo_name = repo_dir.name
    heldout_dir = Path(args.heldout_dir).resolve() if args.heldout_dir else (Path.home() / "Documents" / "heldout-tests" / repo_name / args.task).resolve()

    manifest_path = Path(args.manifest).resolve() if args.manifest else (heldout_dir / "manifest.json")
    if not manifest_path.is_file():
        alt_manifest = heldout_dir / "manifest.sha256"
        if alt_manifest.is_file():
            manifest_path = alt_manifest

    print(f"=== [HELDOUT TEST RUNNER - TASK {args.task}] ===")
    print(f"  Repo: {repo_dir}")
    print(f"  Held-out tests: {heldout_dir}")
    print(f"  Manifest: {manifest_path}")

    # Bước 1: Kiểm tra toàn vẹn băm SHA256 của manifest
    is_valid, errors, manifest_files = verify_heldout_integrity(heldout_dir, manifest_path)
    if not is_valid:
        sys.stderr.write("❌ [HELDOUT INTEGRITY VIOLATION] Phát hiện vi phạm tính toàn vẹn bộ test độc lập:\n")
        for err in errors:
            sys.stderr.write(f"  - {err}\n")
        sys.stderr.write("Dừng thực thi để ngăn chặn hành vi sửa test gian lận.\n")
        return 1

    print(f"✅ Đã xác thực toàn vẹn {len(manifest_files)} file test trong manifest (khớp 100% băm SHA256).")

    # Bước 2: Thực thi test
    result = execute_heldout_tests(
        repo_dir=repo_dir,
        heldout_dir=heldout_dir,
        manifest_files=manifest_files,
        test_cmd=args.test_cmd,
        keep_files=args.keep_files,
    )

    # Bước 3: Ghi nhận nhật ký bằng chứng (bao gồm manifest_path [L-05])
    out_file = record_result(repo_dir, result, args.task, manifest_path=manifest_path)
    print(f"[heldout-run] Kết quả: exit={result['exit_code']}, tests_run={result['tests_run']}, skipped={result['tests_skipped']}")
    print(f"[heldout-run] Băm đầu ra SHA256: {result['output_sha256'][:16]}... (đã lưu tại {out_file})")

    # Bước 4: Kiểm tra điều kiện nghiệm thu
    if result["tests_skipped"] > 0:
        sys.stderr.write(f"❌ [HELDOUT REJECTED] Có {result['tests_skipped']} ca test bị skip/bỏ qua! Quy tắc cấm trốn test.\n")
        return 1

    if result["exit_code"] != 0 or not result["passed"]:
        sys.stderr.write(f"❌ [HELDOUT FAILED] Bộ test độc lập không đạt (mã thoát: {result['exit_code']}).\n")
        return 1

    print("🎉 [HELDOUT SUCCESS] Bộ test độc lập hoàn toàn xanh và không có ca nào bị bỏ qua!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
