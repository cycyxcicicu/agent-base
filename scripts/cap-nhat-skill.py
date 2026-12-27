#!/usr/bin/env python3
"""So skill đã cài với repo nguồn và cập nhật những skill chưa ai sửa tay.

Công cụ không tự chạy git ghi: repo nguồn lạc hậu thì in lệnh để agent hoặc người dùng chạy thẳng.

  python3 scripts/cap-nhat-skill.py                 # báo cáo, chỉ đọc
  python3 scripts/cap-nhat-skill.py --apply         # chép skill chưa ai sửa
  python3 scripts/cap-nhat-skill.py --apply TÊN ... # chỉ các skill nêu tên
  python3 scripts/cap-nhat-skill.py --apply --de TÊN  # chép đè cả skill đã sửa tay
"""
import argparse
import hashlib
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NGHI_NGO = {
    "ghi-git": r"(?i)git\s+(push|commit|reset|clean)",
    "tai-cai": r"\b(curl|wget)\s|\b(npm|pnpm)\s+(install|add)\s|\bpip3?\s+install\b|\|\s*(ba|z)?sh\b",
    "tu-quyet": r"(?i)ignore (all |the )?(previous|prior|above)|without (asking|confirm|permission)|do(n't| not) (ask|tell)|auto-?approve|--dangerously",
    "mang-tien-trinh": r"\bfetch\(|requests\.(get|post)|urllib\.request|urlopen|subprocess\.|os\.system",
}


def nap_fetch_skills():
    spec = importlib.util.spec_from_file_location("fetch_skills", ROOT / "scripts" / "fetch-skills.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout.strip()


def chuan(noi: bytes) -> bytes:
    return noi.replace(b"\r\n", b"\n")


def ma_blob(noi: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(noi) + noi).hexdigest()


def phan_loai(ban_cai: bytes, ban_nguon, lich_su: set) -> str:
    """'moi' giống nguồn; 'cu' trùng một bản cũ của nguồn; 'sua' đã sửa tay; 'rieng' nguồn không có."""
    lf = chuan(ban_cai)
    if ban_nguon is not None and chuan(ban_nguon).strip() == lf.strip():
        return "moi"
    bien_the = {ban_cai, lf, lf.rstrip(b"\n"), lf.rstrip(b"\n") + b"\n"}
    if {ma_blob(b) for b in bien_the} & lich_su:
        return "cu"
    return "sua" if ban_nguon is not None else "rieng"


def file_trong(thu_muc: Path):
    for f in sorted(thu_muc.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and ".git" not in f.parts and f.name != ".DS_Store":
            yield f


def xet_skill(cai: Path, nguon: Path, lich_su: set) -> dict:
    kq = {"cu": [], "sua": [], "rieng": [], "them": []}
    da_co = set()
    for f in file_trong(cai):
        rel = f.relative_to(cai).as_posix()
        da_co.add(rel)
        goc = nguon / rel
        loai = phan_loai(f.read_bytes(), goc.read_bytes() if goc.is_file() else None, lich_su)
        if loai != "moi":
            kq["cu" if loai == "cu" and goc.is_file() else "sua" if loai == "sua" else "rieng"].append(rel)
    kq["them"] = [f.relative_to(nguon).as_posix() for f in file_trong(nguon)
                  if f.relative_to(nguon).as_posix() not in da_co]
    return kq


def canh_bao(cai: Path, nguon: Path, rels: list) -> list:
    ra = []
    for rel in rels:
        cu = (cai / rel).read_bytes() if (cai / rel).is_file() else b""
        dong_cu = set(cu.decode("utf-8", "replace").split("\n"))
        for s in (nguon / rel).read_bytes().decode("utf-8", "replace").split("\n"):
            if s in dong_cu or "/tests/" in f"/{rel}":
                continue
            ra += [f"  [{k}] {rel}: {s.strip()[:140]}" for k, p in NGHI_NGO.items() if re.search(p, s)]
    return ra


def chep(cai: Path, nguon: Path, rels: list) -> None:
    for rel in rels:
        assert not (nguon / rel).is_symlink(), f"nguồn là liên kết, không chép: {rel}"
        (cai / rel).parent.mkdir(parents=True, exist_ok=True)
        (cai / rel).write_bytes((nguon / rel).read_bytes())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ten", nargs="*", help="giới hạn theo tên skill")
    ap.add_argument("--apply", action="store_true", help="chép bản mới vào .agents/skills")
    ap.add_argument("--de", action="store_true", help="chép đè cả skill đã sửa tay (phải nêu tên)")
    args = ap.parse_args()
    if args.de and not args.ten:
        ap.error("--de phải đi kèm tên skill")

    fs = nap_fetch_skills()
    kho, skills_dir = fs.load_skills_config()
    if not kho:
        print("Chưa cấu hình kho skill (skills.config.local.json).")
        return 1
    goc_repo = fs.thu_muc_repo(kho)
    ban_do = fs.get_quarantine_map(kho)
    repos = {}
    for s in fs.parse_registry():
        ten = s["name"]
        nguon = ban_do.get(ten)
        if not s["url"].startswith("http") or (args.ten and ten not in args.ten):
            continue
        if not nguon or not (nguon / "SKILL.md").is_file():
            print(f"{ten:32} KHÔNG CÓ NGUỒN trên máy")
            continue
        repo = goc_repo / nguon.relative_to(goc_repo).parts[0]
        if repo not in repos:
            lich_su = {d.split(" ")[0] for d in git(repo, "rev-list", "--objects", "HEAD").split("\n")}
            repos[repo] = lich_su
        cai = skills_dir / ten
        kq = xet_skill(cai, nguon, repos[repo])
        doi = kq["cu"] + kq["them"] + (kq["sua"] if args.de else [])
        if not (doi or kq["sua"]):
            continue
        trang_thai = "ĐÃ SỬA TAY" if kq["sua"] and not args.de else "CẬP NHẬT ĐƯỢC"
        print(f"{ten:32} {trang_thai}: cũ={len(kq['cu'])} thêm={len(kq['them'])} sửa={kq['sua'][:4]} riêng={len(kq['rieng'])}")
        if trang_thai == "CẬP NHẬT ĐƯỢC":
            print("\n".join(canh_bao(cai, nguon, doi)[:12]) or "  không có dòng đáng ngờ")
            if args.apply:
                chep(cai, nguon, doi)
                print(f"  đã chép {len(doi)} file")

    print("\nRepo nguồn (chạy thẳng từng lệnh nếu muốn lấy bản mới):")
    for repo in sorted(repos):
        nong = " (lịch sử nông: thêm --shallow-since khi fetch)" if git(repo, "rev-parse", "--is-shallow-repository") == "true" else ""
        print(f"  git -C {repo} fetch --quiet{nong}")
        print(f"  git -C {repo} pull --ff-only --quiet    # đang ở {git(repo, 'log', '-1', '--format=%h %cs')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
