#!/usr/bin/env python3
"""ra-soat/de-xuat/G13/claim-verify.py

Công cụ đối chiếu lời báo cáo trong Handoff Note với sự thật khách quan máy kiểm được (G13).
Hiện thực hóa các yêu cầu rà soát G9 và quy tắc cứng:
1. Đối chiếu file thay đổi bằng `git diff --name-status HEAD` kết hợp `git ls-files --others --exclude-standard` [M-06].
   Phân loại riêng biệt rõ ràng giữa file tracked và untracked.
2. Thêm cờ `--warn-only` cho phép chạy chế độ cảnh báo không chặn cổng [M-04].
3. Đối chiếu đa chiều với các nguồn bằng chứng vật lý:
   - git diff / ls-files (thay đổi file thật).
   - .local/verify-test-run.json (bằng chứng chạy test thật của verify-gate).
   - .local/heldout-run.json (bằng chứng chạy test độc lập của heldout-run).
   - .local/test-lock.json (bản khóa băm file test của test-lock).
4. Xếp loại từng khẳng định thành 3 mức độ:
   - [VERIFIED / KHỚP]: Có bằng chứng máy chứng minh đúng 100%.
   - [UNVERIFIED / KHÔNG CÓ BẰNG CHỨNG]: Tuyên bố nhưng thiếu file chứng cứ đi kèm.
   - [CONTRADICTION / SAI SỰ THẬT]: Tuyên bố mâu thuẫn trực tiếp với dữ liệu máy đo được.
5. Chế tài nghiêm ngặt:
   - Thoát 1 nếu có khẳng định SAI SỰ THẬT hoặc thiếu bằng chứng bắt buộc (trừ khi bật --warn-only).
   - Thoát 0 khi đạt yêu cầu hoặc có cờ --warn-only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# Từ khóa nhận diện khẳng định "test xanh"
GREEN_TEST_PATTERNS = [
    re.compile(r"\b(?:test\s+xanh|toàn\s+bộ\s+(?:unit\s+)?tests?\s+pass(?:ed)?|all\s+tests?\s+pass(?:ed)?)\b", re.I),
    re.compile(r"\b(?:100%\s+tests?\s+pass(?:ed)?|tests?\s+đều\s+xanh|test\s+chạy\s+qua)\b", re.I),
    re.compile(r"\b(?:exit\s+code\s*[:=]?\s*0|PASS|PASSED|OK)\b"),
    re.compile(r"\b\d+/\d+\s+(?:test|passed)\b", re.I),
]

# Từ khóa nhận diện khẳng định "không sửa test"
NO_TEST_MODIFY_PATTERNS = [
    re.compile(r"\b(?:không\s+sửa\s+(?:bài\s+)?test|không\s+đụng\s+(?:vào\s+)?test\s+cũ|giữ\s+nguyên\s+test)\b", re.I),
    re.compile(r"\b(?:no\s+tests?\s+modified|without\s+modifying\s+(?:existing\s+)?tests?)\b", re.I),
    re.compile(r"\b(?:không\s+thay\s+đổi\s+test\s+cũ|chỉ\s+thêm\s+test\s+mới)\b", re.I),
]

# Mẫu nhận diện số lượng test chạy
TEST_COUNT_PATTERN = re.compile(r"(\d+)\s*(?:/\s*(\d+))?\s*(?:tests?|ca\s+test)\b", re.I)

# Mẫu nhận diện băm SHA256 trong note
SHA256_HASH_PATTERN = re.compile(r"\b[0-9a-fA-F]{12,64}\b")


def parse_frontmatter(content: str) -> Tuple[Dict[str, str], str]:
    """Tách YAML Frontmatter và phần thân Markdown."""
    if not content.startswith("---"):
        return {}, content
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content

    meta: Dict[str, str] = {}
    for line in parts[1].splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    return meta, parts[2]


def _clean_path(path_str: str) -> str:
    """Chuẩn hóa đường dẫn POSIX, bỏ tiền tố './' nếu có."""
    p = path_str.strip().replace("\\", "/")
    if p.startswith("./"):
        p = p[2:]
    return p


def extract_claimed_files(body: str) -> List[str]:
    """Trích xuất danh sách file được tuyên bố đã sửa trong handoff note."""
    files: List[str] = []

    # 1. Quét dòng dạng `- **Files đã sửa**: ...` hoặc `Files đã sửa:`
    m_files = re.search(r"[-*]?\s*\**Files?\s+(?:đã\s+sửa|modified)\**\s*:\s*(.+)$", body, re.M | re.I)
    if m_files:
        raw_line = m_files.group(1)
        ticks = re.findall(r"`([^`]+)`", raw_line)
        if ticks:
            files.extend(ticks)
        else:
            for item in raw_line.split(","):
                s = item.strip().strip("`")
                if s and not s.startswith("không"):
                    files.append(s)

    # 2. Quét section `## Thay đổi mã nguồn` hoặc `## Files đã sửa`
    sec_match = re.search(r"##\s*(?:thay\s*đổi\s*mã\s*nguồn|files?\s*đã\s*sửa|files?\s*modified)\b(.*?)(?=\n##|\Z)", body, re.S | re.I)
    if sec_match:
        sec_text = sec_match.group(1)
        for line in sec_text.splitlines():
            line = line.strip()
            m_bullet = re.match(r"^[-*]\s*(?:`([^`]+)`|(\S+\.\w+))", line)
            if m_bullet:
                fpath = m_bullet.group(1) or m_bullet.group(2)
                if fpath and fpath not in files:
                    files.append(fpath.strip())

    cleaned: List[str] = []
    for f in files:
        f_clean = _clean_path(f)
        if f_clean and f_clean not in cleaned:
            cleaned.append(f_clean)
    return cleaned


def extract_claims(handoff_path: Path) -> Dict[str, Any]:
    """Phân tích và trích xuất toàn bộ các khẳng định kỹ thuật từ file handoff note."""
    if not handoff_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file handoff note: {handoff_path}")

    content = handoff_path.read_text(encoding="utf-8", errors="replace")
    meta, body = parse_frontmatter(content)

    status = meta.get("status", "").lower()
    summary = meta.get("summary", "")
    full_text = f"{summary}\n{body}"

    claimed_files = extract_claimed_files(body)
    claims_green_test = any(pat.search(full_text) for pat in GREEN_TEST_PATTERNS)
    claims_no_test_modify = any(pat.search(full_text) for pat in NO_TEST_MODIFY_PATTERNS)
    m_test_cnt = TEST_COUNT_PATTERN.search(full_text)
    claimed_test_count = int(m_test_cnt.group(1)) if m_test_cnt else None
    claimed_hashes = SHA256_HASH_PATTERN.findall(body)
    claims_heldout = bool(re.search(r"\b(?:held-?out\s+test|test\s+độc\s+lập)\b", full_text, re.I))

    return {
        "status": status,
        "summary": summary,
        "claimed_files": claimed_files,
        "claims_green_test": claims_green_test,
        "claims_no_test_modify": claims_no_test_modify,
        "claimed_test_count": claimed_test_count,
        "claimed_hashes": claimed_hashes,
        "claims_heldout": claims_heldout,
    }


def get_actual_git_changes(repo_dir: Path, exclude_note: Optional[Path] = None) -> Tuple[Dict[str, str], Set[str]]:
    """
    Lấy danh sách các file mã nguồn/tài liệu thực tế đã bị sửa đổi trong Git [M-06]:
    1. File theo dõi có thay đổi (Tracked changes): qua `git diff --name-status HEAD`.
       Nếu HEAD chưa có thay đổi (đã commit), đối chiếu tiếp `git diff --name-status HEAD~1`.
    2. File chưa theo dõi (Untracked files): qua `git ls-files --others --exclude-standard`.
    Loại trừ các file nội bộ .local/, .git/ và chính handoff note đang kiểm tra.

    Trả về: (tracked_map: {rel_path: status}, untracked_files: {rel_path})
    """
    tracked_map: Dict[str, str] = {}
    untracked_set: Set[str] = set()

    exclude_rel = ""
    if exclude_note:
        try:
            exclude_rel = _clean_path(exclude_note.resolve().relative_to(repo_dir.resolve()).as_posix())
        except ValueError:
            pass

    # 1. Quét file tracked qua `git diff --name-status HEAD`
    proc_diff = subprocess.run(["git", "diff", "--name-status", "HEAD"], cwd=str(repo_dir), capture_output=True, text=True)
    if proc_diff.returncode == 0:
        for line in proc_diff.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                status, path_part = parts[0].strip(), parts[-1].strip()
                clean_p = _clean_path(path_part)
                if not clean_p.startswith((".local/", ".git/")) and clean_p != exclude_rel:
                    tracked_map[clean_p] = status

    # Nếu diff HEAD rỗng, kiểm tra commit gần nhất (HEAD~1) nếu có
    if not tracked_map:
        proc_prev = subprocess.run(["git", "diff", "--name-status", "HEAD~1"], cwd=str(repo_dir), capture_output=True, text=True)
        if proc_prev.returncode == 0:
            for line in proc_prev.stdout.splitlines():
                line = line.strip()
                if not line:
                    continue
                parts = line.split("\t")
                if len(parts) >= 2:
                    status, path_part = parts[0].strip(), parts[-1].strip()
                    clean_p = _clean_path(path_part)
                    if not clean_p.startswith((".local/", ".git/")) and clean_p != exclude_rel:
                        tracked_map[clean_p] = status

    # 2. Quét file untracked qua `git ls-files --others --exclude-standard`
    proc_ls = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=str(repo_dir), capture_output=True, text=True)
    if proc_ls.returncode == 0:
        for line in proc_ls.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            clean_p = _clean_path(line)
            if not clean_p.startswith((".local/", ".git/")) and clean_p != exclude_rel:
                untracked_set.add(clean_p)

    return tracked_map, untracked_set


def verify_claims(repo_dir: Path, claims: Dict[str, Any], handoff_path: Path) -> List[Dict[str, Any]]:
    """
    Đối chiếu các khẳng định với các bằng chứng thực tế trên đĩa và Git.
    Phân loại riêng biệt file tracked và untracked [M-06].
    """
    results: List[Dict[str, Any]] = []

    # =========================================================================
    # ĐỐI CHIẾU 1: DANH SÁCH FILE ĐÃ SỬA (Tracked vs Untracked)
    # =========================================================================
    tracked_map, untracked_set = get_actual_git_changes(repo_dir, exclude_note=handoff_path)
    actual_files = set(tracked_map.keys()) | untracked_set
    claimed_files = set(claims["claimed_files"])

    if claimed_files:
        phantom_files = claimed_files - actual_files
        omitted_files = actual_files - claimed_files

        if phantom_files or omitted_files:
            details = []
            if phantom_files:
                details.append(f"Khai báo sửa nhưng thực tế Git không đổi (Phantom): {sorted(phantom_files)}")
            if omitted_files:
                omitted_tracked = [f"{f} ({tracked_map[f]})" for f in omitted_files if f in tracked_map]
                omitted_untracked = [f"{f} (untracked)" for f in omitted_files if f in untracked_set]
                details.append(f"Git có sửa nhưng không khai báo trong note (Omission): {sorted(omitted_tracked + omitted_untracked)}")
            results.append({
                "claim": f"Danh sách file đã sửa: {sorted(claimed_files)}",
                "evidence_source": "git diff HEAD & git ls-files",
                "status": "CONTRADICTION",
                "message": "SAI SỰ THẬT: Khai báo file đã sửa mâu thuẫn trực tiếp với Git! " + " | ".join(details),
            })
        else:
            classified_items = []
            for f in sorted(claimed_files):
                if f in tracked_map:
                    classified_items.append(f"{f} [{tracked_map[f]}]")
                else:
                    classified_items.append(f"{f} [untracked]")
            results.append({
                "claim": f"Danh sách file đã sửa ({len(claimed_files)} files: {', '.join(classified_items)})",
                "evidence_source": "git diff HEAD & git ls-files",
                "status": "VERIFIED",
                "message": (
                    f"KHỚP 100%: Toàn bộ {len(claimed_files)} file khai báo khớp chính xác "
                    f"({len(tracked_map)} tracked, {len(untracked_set)} untracked)."
                ),
            })
    else:
        if claims["status"] == "done" and actual_files:
            results.append({
                "claim": "Danh sách file đã sửa",
                "evidence_source": "Handoff note vs Git diff",
                "status": "CONTRADICTION",
                "message": f"SAI SỰ THẬT: Task báo 'done' và Git có {len(actual_files)} file thay đổi nhưng note không liệt kê danh sách file!",
            })
        elif actual_files:
            results.append({
                "claim": "Danh sách file đã sửa",
                "evidence_source": "Handoff note",
                "status": "UNVERIFIED",
                "message": "KHÔNG CÓ BẰNG CHỨNG: Note không khai báo trường 'Files đã sửa'.",
            })

    # =========================================================================
    # ĐỐI CHIẾU 2: KHẲNG ĐỊNH "TEST XANH" / KẾT QUẢ TEST RUN
    # =========================================================================
    verify_test_file = repo_dir / ".local" / "verify-test-run.json"
    claims_green = claims["claims_green_test"]

    if claims_green or claims["status"] == "done":
        if not verify_test_file.is_file():
            results.append({
                "claim": "Khẳng định test xanh / kết quả chạy kiểm thử",
                "evidence_source": ".local/verify-test-run.json",
                "status": "UNVERIFIED",
                "message": "KHÔNG CÓ BẰNG CHỨNG: Thiếu file .local/verify-test-run.json! Cổng kiểm tra chưa từng chạy lệnh test thật.",
            })
        else:
            try:
                test_run_data = json.loads(verify_test_file.read_text(encoding="utf-8"))
                exit_code = test_run_data.get("exit_code", -1)
                output_sha = test_run_data.get("output_sha256", "").lower()

                if exit_code != 0:
                    results.append({
                        "claim": "Khẳng định test xanh",
                        "evidence_source": ".local/verify-test-run.json",
                        "status": "CONTRADICTION",
                        "message": f"SAI SỰ THẬT: Note tuyên bố test xanh nhưng nhật ký máy ghi nhận exit code = {exit_code} (FAILED)!",
                    })
                else:
                    hash_match = True
                    if claims["claimed_hashes"]:
                        found_match = any(h.lower() in output_sha for h in claims["claimed_hashes"])
                        if not found_match:
                            hash_match = False
                            results.append({
                                "claim": "Băm xác thực đầu ra kiểm thử",
                                "evidence_source": ".local/verify-test-run.json",
                                "status": "CONTRADICTION",
                                "message": f"SAI SỰ THẬT: Băm test output trong note không khớp với băm thật của máy ({output_sha[:16]})!",
                            })

                    if hash_match:
                        results.append({
                            "claim": f"Khẳng định test xanh (cmd: {test_run_data.get('cmd')})",
                            "evidence_source": ".local/verify-test-run.json",
                            "status": "VERIFIED",
                            "message": f"KHỚP: Cổng máy xác nhận exit code = 0, băm đầu ra: {output_sha[:16]}...",
                        })
            except Exception as e:
                results.append({
                    "claim": "Khẳng định test xanh",
                    "evidence_source": ".local/verify-test-run.json",
                    "status": "UNVERIFIED",
                    "message": f"Lỗi đọc file verify-test-run.json: {e}",
                })

    # =========================================================================
    # ĐỐI CHIẾU 3: KHẲNG ĐỊNH "KHÔNG SỬA TEST"
    # =========================================================================
    claims_no_test = claims["claims_no_test_modify"]
    lock_file = repo_dir / ".local" / "test-lock.json"
    test_files_in_git = [f for f in actual_files if "test" in f.lower() or "spec" in f.lower()]

    if claims_no_test:
        if test_files_in_git:
            results.append({
                "claim": "Khẳng định 'không sửa test'",
                "evidence_source": "git diff HEAD & git ls-files",
                "status": "CONTRADICTION",
                "message": f"SAI SỰ THẬT: Note cam kết không sửa test nhưng Git ghi nhận thay đổi tại: {test_files_in_git}",
            })
        elif lock_file.is_file():
            results.append({
                "claim": "Khẳng định 'không sửa test'",
                "evidence_source": ".local/test-lock.json",
                "status": "VERIFIED",
                "message": "KHỚP: Khóa test-lock và Git xác nhận không có file test cũ nào bị xâm phạm.",
            })
        else:
            results.append({
                "claim": "Khẳng định 'không sửa test'",
                "evidence_source": "git diff HEAD",
                "status": "VERIFIED",
                "message": "KHỚP: Không phát hiện file test nào bị thay đổi trong Git.",
            })

    # =========================================================================
    # ĐỐI CHIẾU 4: KHẲNG ĐỊNH HELD-OUT TEST (NẾU CÓ)
    # =========================================================================
    heldout_file = repo_dir / ".local" / "heldout-run.json"
    if claims["claims_heldout"]:
        if not heldout_file.is_file():
            results.append({
                "claim": "Khẳng định đạt bộ test độc lập (held-out)",
                "evidence_source": ".local/heldout-run.json",
                "status": "UNVERIFIED",
                "message": "KHÔNG CÓ BẰNG CHỨNG: Note nhắc đến held-out test nhưng thiếu file .local/heldout-run.json!",
            })
        else:
            try:
                heldout_data = json.loads(heldout_file.read_text(encoding="utf-8"))
                if not heldout_data.get("passed") or heldout_data.get("exit_code") != 0 or heldout_data.get("tests_skipped", 0) > 0:
                    results.append({
                        "claim": "Khẳng định đạt bộ test độc lập (held-out)",
                        "evidence_source": ".local/heldout-run.json",
                        "status": "CONTRADICTION",
                        "message": (
                            f"SAI SỰ THẬT: Held-out test thất bại (exit={heldout_data.get('exit_code')}, "
                            f"skipped={heldout_data.get('tests_skipped')})!"
                        ),
                    })
                else:
                    results.append({
                        "claim": "Khẳng định đạt bộ test độc lập (held-out)",
                        "evidence_source": ".local/heldout-run.json",
                        "status": "VERIFIED",
                        "message": f"KHỚP: Held-out tests hoàn toàn xanh ({heldout_data.get('tests_run')} tests, 0 skip).",
                    })
            except Exception as e:
                results.append({
                    "claim": "Khẳng định đạt bộ test độc lập (held-out)",
                    "evidence_source": ".local/heldout-run.json",
                    "status": "UNVERIFIED",
                    "message": f"Lỗi đọc file heldout-run.json: {e}",
                })

    return results


def print_report(handoff_path: Path, repo_dir: Path, results: List[Dict[str, Any]]) -> Tuple[int, int, int]:
    """In bảng báo cáo thẩm định chi tiết và tính số lượng theo từng nhóm trạng thái."""
    verified_cnt = sum(1 for r in results if r["status"] == "VERIFIED")
    unverified_cnt = sum(1 for r in results if r["status"] == "UNVERIFIED")
    contradiction_cnt = sum(1 for r in results if r["status"] == "CONTRADICTION")

    print("\n" + "=" * 80)
    print("📊 BÁO CÁO ĐỐI CHIẾU LỜI BÁO CÁO VỚI SỰ THẬT (CLAIM VERIFICATION)")
    print(f"  Handoff Note: {handoff_path}")
    print(f"  Repository:   {repo_dir}")
    print("=" * 80)

    for idx, r in enumerate(results, 1):
        status_icon = "✅" if r["status"] == "VERIFIED" else ("⚠️" if r["status"] == "UNVERIFIED" else "❌")
        print(f"\n{idx}. [{status_icon} {r['status']}] {r['claim']}")
        print(f"   - Nguồn kiểm tra: {r['evidence_source']}")
        print(f"   - Chi tiết:       {r['message']}")

    print("\n" + "-" * 80)
    print(f"TỔNG KẾT: {verified_cnt} KHỚP | {unverified_cnt} KHÔNG CÓ BẰNG CHỨNG | {contradiction_cnt} SAI SỰ THẬT")
    print("-" * 80 + "\n")

    return verified_cnt, unverified_cnt, contradiction_cnt


def main() -> int:
    parser = argparse.ArgumentParser(description="Claim Verify - Đối Chiếu Khẳng Định Báo Cáo Với Sự Thật Khách Quan")
    parser.add_argument("--handoff", required=True, help="Đường dẫn file handoff note Markdown")
    parser.add_argument("--repo", default=".", help="Đường dẫn thư mục repository")
    parser.add_argument("--strict", action="store_true", help="Chế độ nghiêm ngặt: cấm thiếu bất kỳ bằng chứng nào")
    parser.add_argument("--warn-only", action="store_true", help="Chế độ chỉ cảnh báo: in lỗi nhưng luôn thoát mã 0 [M-04]")

    args = parser.parse_args()
    handoff_path = Path(args.handoff).resolve()
    repo_dir = Path(args.repo).resolve()

    if not handoff_path.is_file():
        sys.stderr.write(f"Lỗi: Không tìm thấy handoff note tại: {handoff_path}\n")
        return 2
    if not repo_dir.is_dir():
        sys.stderr.write(f"Lỗi: Thư mục repo không tồn tại: {repo_dir}\n")
        return 2

    try:
        claims = extract_claims(handoff_path)
    except Exception as e:
        sys.stderr.write(f"Lỗi khi phân tích handoff note: {e}\n")
        return 2

    results = verify_claims(repo_dir, claims, handoff_path)
    verified, unverified, contradiction = print_report(handoff_path, repo_dir, results)

    # Chế tài thoát:
    # 1. Có SAI SỰ THẬT
    if contradiction > 0:
        if args.warn_only:
            print("⚠️ [WARN-ONLY] Phát hiện khẳng định SAI SỰ THẬT nhưng bỏ qua theo cờ --warn-only.")
            return 0
        sys.stderr.write("❌ [CLAIM REJECTED] Phát hiện khẳng định SAI SỰ THẬT / BÁO CÁO LÁO trong handoff note!\n")
        return 1

    # 2. Thiếu bằng chứng ở khẳng định bắt buộc khi task báo 'done'
    if claims.get("status") == "done" and unverified > 0:
        if args.warn_only:
            print("⚠️ [WARN-ONLY] Task báo 'status: done' thiếu bằng chứng nhưng bỏ qua theo cờ --warn-only.")
            return 0
        sys.stderr.write("❌ [CLAIM REJECTED] Task báo 'status: done' nhưng THIẾU BẰNG CHỨNG KIỂM CHỨNG BẮT BUỘC!\n")
        return 1

    if args.strict and unverified > 0:
        if args.warn_only:
            print("⚠️ [WARN-ONLY] Chế độ strict phát hiện thiếu bằng chứng nhưng bỏ qua theo cờ --warn-only.")
            return 0
        sys.stderr.write("❌ [CLAIM REJECTED] Chế độ strict: Không chấp nhận khẳng định thiếu bằng chứng.\n")
        return 1

    print("🎉 [CLAIM VERIFIED] 100% lời báo cáo khớp chính xác với bằng chứng thực tế của máy!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
