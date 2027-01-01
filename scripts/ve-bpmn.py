#!/usr/bin/env python3
"""
scripts/ve-bpmn.py
Công cụ chuẩn 1 lệnh vẽ & kiểm định sơ đồ BPMN 2.0 cho agent-base.

Cách dùng:
  python3 scripts/ve-bpmn.py --mau
  python3 scripts/ve-bpmn.py <ten>.spec.json [--check-only] [-o <thu-muc>]
                             [--flavor omg|camunda] [--orientation horizontal|vertical]
                             [--no-message-flows] [--download-xsd]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
BPMN_SCRIPTS = ROOT / ".agents" / "skills" / "bpmn-assistant" / "scripts"
BUILD_SCRIPT = BPMN_SCRIPTS / "build_bpmn.py"
REVIEW_SCRIPT = BPMN_SCRIPTS / "review_bpmn.py"

MAU_SPEC = {
    "process_name": "Phê duyệt yêu cầu",
    "orientation": "horizontal",
    "pools": [
        {
            "id": "nguoi_gui",
            "name": "Người yêu cầu",
            "nodes": [
                {"id": "p1_start", "type": "startEvent", "name": "Phát sinh nhu cầu"},
                {"id": "p1_send", "type": "sendTask", "name": "Gửi yêu cầu"},
                {"id": "p1_end", "type": "endEvent", "name": "Hoàn tất gửi"},
            ],
        },
        {
            "id": "bo_phan_duyet",
            "name": "Đơn vị xử lý",
            "lanes": [
                {"id": "tiep_nhan", "name": "Tiếp nhận"},
                {"id": "phe_duyet", "name": "Phê duyệt"},
            ],
            "nodes": [
                {"id": "p2_start", "type": "startEvent", "name": "Nhận yêu cầu", "lane": "tiep_nhan", "event": "message"},
                {"id": "p2_check", "type": "userTask", "name": "Kiểm tra hồ sơ", "lane": "tiep_nhan"},
                {"id": "p2_gw", "type": "exclusiveGateway", "name": "Hợp lệ?", "lane": "tiep_nhan"},
                {"id": "p2_reject", "type": "endEvent", "name": "Từ chối hồ sơ", "lane": "tiep_nhan"},
                {"id": "p2_approve", "type": "userTask", "name": "Phê duyệt yêu cầu", "lane": "phe_duyet"},
                {"id": "p2_done", "type": "endEvent", "name": "Đã phê duyệt", "lane": "phe_duyet"},
            ],
        },
    ],
    "flows": [
        {"source": "p1_start", "target": "p1_send"},
        {"source": "p1_send", "target": "p1_end"},
        {"source": "p2_start", "target": "p2_check"},
        {"source": "p2_check", "target": "p2_gw"},
        {"source": "p2_gw", "target": "p2_reject", "name": "Không"},
        {"source": "p2_gw", "target": "p2_approve", "name": "Có"},
        {"source": "p2_approve", "target": "p2_done"},
    ],
    "message_flows": [
        {"source": "p1_send", "target": "p2_start", "name": "Hồ sơ yêu cầu"},
    ],
}


def stem_name(spec_path: Path) -> str:
    name = spec_path.name
    if name.endswith(".spec.json"):
        return name[: -len(".spec.json")]
    if name.endswith(".json"):
        return name[: -len(".json")]
    return spec_path.stem


def find_drawio_bin() -> str | None:
    mac_app = Path("/Applications/draw.io.app/Contents/MacOS/draw.io")
    if mac_app.is_file():
        return str(mac_app)
    for cand in ("drawio", "draw.io"):
        found = shutil.which(cand)
        if found:
            return found
    return None


def run_step(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def parse_review_counts(stdout: str) -> tuple[int, int, int, str]:
    m_err = re.search(r"errors=(\d+)", stdout)
    m_warn = re.search(r"warnings=(\d+)", stdout)
    m_lay = re.search(r"layout=(\d+)", stdout)
    m_xsd = re.search(r"xsd=(\w+)", stdout)
    return (
        int(m_err.group(1)) if m_err else -1,
        int(m_warn.group(1)) if m_warn else 0,
        int(m_lay.group(1)) if m_lay else -1,
        m_xsd.group(1) if m_xsd else "unknown",
    )


def build_and_check(args: argparse.Namespace) -> int:
    spec_path = Path(args.spec).resolve()
    if not spec_path.is_file():
        print(f"LỖI: Không tìm thấy file spec: {spec_path}", file=sys.stderr)
        return 2
    if not BUILD_SCRIPT.is_file() or not REVIEW_SCRIPT.is_file():
        print("LỖI: Thiếu script trong .agents/skills/bpmn-assistant/scripts/.", file=sys.stderr)
        return 1

    base = stem_name(spec_path)
    out_dir = Path(args.out_dir).resolve() if args.out_dir else spec_path.parent
    if not args.check_only:
        out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ve-bpmn-") as tmp:
        work_dir = Path(tmp) if args.check_only else out_dir
        bpmn_out = work_dir / f"{base}.bpmn"
        drawio_out = work_dir / f"{base}.drawio"
        svg_out = work_dir / f"{base}.svg"
        html_out = work_dir / f"{base}.review.html"
        png_out = work_dir / f"{base}.png"

        common_flags = ["--orientation", args.orientation]
        if args.no_message_flows:
            common_flags.append("--no-message-flows")

        targets = [
            ("bpmn", bpmn_out, ["--flavor", args.flavor]),
            ("svg", svg_out, []),
        ]
        if not args.no_drawio:
            targets.append(("drawio", drawio_out, []))
        for fmt, path, extra in targets:
            cmd = [sys.executable, str(BUILD_SCRIPT), str(spec_path), str(path), "--format", fmt, *common_flags, *extra]
            res = run_step(cmd)
            if res.returncode != 0:
                if res.stdout:
                    print(res.stdout, end="")
                if res.stderr:
                    print(res.stderr, end="", file=sys.stderr)
                return res.returncode

        rev_cmd = [sys.executable, str(REVIEW_SCRIPT), str(bpmn_out), str(html_out)]
        if args.download_xsd:
            rev_cmd.append("--download-xsd")
        rev = run_step(rev_cmd)
        if rev.stdout:
            print(rev.stdout.strip())
        if rev.stderr:
            print(rev.stderr.strip(), file=sys.stderr)
        if rev.returncode != 0:
            return rev.returncode

        errors, warnings, layout, xsd = parse_review_counts(rev.stdout)
        if not args.check_only:
            out_names = [bpmn_out.name, svg_out.name, html_out.name]
            if not args.no_drawio:
                out_names.append(drawio_out.name)
                drawio_bin = find_drawio_bin()
                if drawio_bin:
                    png_res = run_step([drawio_bin, "-x", "-f", "png", "-s", "2", "-o", str(png_out), str(drawio_out)])
                    if png_res.returncode == 0 and png_out.is_file():
                        out_names.append(png_out.name)
                        print(f"Wrote {png_out}")
                    elif png_res.stderr:
                        print(f"CẢNH BÁO PNG: {png_res.stderr.strip()}", file=sys.stderr)
            print(f"Files: {', '.join(out_names)}")

        if errors == 0 and layout == 0:
            print(f"KIỂM: đạt (errors={errors}, warnings={warnings}, layout={layout}, xsd={xsd})")
            return 0
        print(f"KIỂM: lỗi (errors={errors}, warnings={warnings}, layout={layout}, xsd={xsd})", file=sys.stderr)
        return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Công cụ chuẩn 1 lệnh vẽ & kiểm định sơ đồ BPMN 2.0.")
    ap.add_argument("spec", nargs="?", help="Đường dẫn file <ten>.spec.json")
    ap.add_argument("--mau", action="store_true", help="In khuôn JSON spec mẫu ra stdout")
    ap.add_argument("-o", "--out-dir", help="Thư mục xuất file (mặc định: cùng thư mục với spec)")
    ap.add_argument("--flavor", choices=["omg", "camunda"], default="omg")
    ap.add_argument("--orientation", choices=["horizontal", "vertical"], default="horizontal")
    ap.add_argument("--no-message-flows", action="store_true")
    ap.add_argument("--check-only", action="store_true", help="Chỉ kiểm chuẩn trong thư mục tạm, không ghi file")
    ap.add_argument("--no-drawio", action="store_true", help="Bỏ qua xuất .drawio và .png (mặc định xuất cả .bpmn và .drawio)")
    ap.add_argument("--download-xsd", action="store_true", help="Tải bộ XSD OMG để kiểm chứng lược đồ XML")
    args = ap.parse_args()

    if args.mau:
        print(json.dumps(MAU_SPEC, ensure_ascii=False, indent=2))
        return 0
    if not args.spec:
        ap.error("Cần truyền đường dẫn file spec hoặc dùng --mau.")
    return build_and_check(args)


if __name__ == "__main__":
    sys.exit(main())
