#!/usr/bin/env python3
"""Đo độ đúng của gợi ý tri thức/skill (knowledge-hook) trên bộ câu hỏi mẫu.

File câu mẫu là JSON: [{"q": "...", "dung": ["tên skill hoặc id tri thức", ...]}].
"dung" rỗng nghĩa là câu đó nên im lặng.

  python3 scripts/do-goi-y.py .local/goi-y-mau.json
  python3 scripts/do-goi-y.py .local/goi-y-mau.json MIN_KNOWLEDGE_SCORE=300   # thử ngưỡng, không sửa hook
  python3 scripts/do-goi-y.py .local/goi-y-mau.json --head                      # đo bản hook đã commit
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def nap_hook(ban_head: bool = False):
    duong = ROOT / "scripts" / "knowledge-hook.py"
    spec = importlib.util.spec_from_file_location("knowledge_hook", duong)
    mod = importlib.util.module_from_spec(spec)
    if ban_head:  # bản đã commit, để so trước/sau
        nguon = subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:scripts/knowledge-hook.py"],
                               capture_output=True, text=True, check=True).stdout
        exec(compile(nguon, str(duong), "exec"), mod.__dict__)
    else:
        spec.loader.exec_module(mod)
    return mod


def cham(cac_cau: list, goi_y) -> dict:
    """goi_y(q) -> (ds skill, ds tri thức). Trả số câu đúng và các gợi ý lạc."""
    kq = {"im_dung": 0, "can_im": 0, "trung": 0, "can_trung": 0, "lac": 0, "tong_goi_y": 0, "chi_tiet": []}
    for c in cac_cau:
        skills, nodes = goi_y(c["q"])
        tat_ca, dung = skills + [n.split(":", 1)[-1] for n in nodes], set(c.get("dung", []))
        kq["tong_goi_y"] += len(tat_ca)
        kq["lac"] += len([x for x in tat_ca if x not in dung])
        if dung:
            kq["can_trung"] += 1
            kq["trung"] += bool(dung & set(tat_ca))
        else:
            kq["can_im"] += 1
            kq["im_dung"] += not tat_ca
        kq["chi_tiet"].append((c["q"], skills, nodes))
    return kq


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    hook = nap_hook("--head" in sys.argv)
    for cap in [a for a in sys.argv[2:] if a != "--head"]:
        ten, gia_tri = cap.split("=", 1)
        assert hasattr(hook, ten), f"hook không có hằng {ten}"
        setattr(hook, ten, type(getattr(hook, ten))(gia_tri))

    def goi_y(q: str):
        r = hook.suggest(q, root=ROOT, bypass_dedup=True, max_knowledge=hook.MAX_KNOWLEDGE_HITS)
        return [s["name"] for s in r["skills"]], [n["id"] for n in r["nodes"]]

    kq = cham(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), goi_y)
    for q, skills, nodes in kq["chi_tiet"]:
        print(f"{q[:52]:52} | skill={skills} tri-thuc={[n[:34] for n in nodes]}")
    print(f"\nIm đúng {kq['im_dung']}/{kq['can_im']} · Trúng {kq['trung']}/{kq['can_trung']} · Gợi ý lạc {kq['lac']}/{kq['tong_goi_y']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
