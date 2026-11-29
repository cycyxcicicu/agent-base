#!/usr/bin/env python3
"""Unit tests cho tính năng purpose-sidecar trong build-doc-index.py."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

# ==============================================================================
# HẰNG SỐ SCRIPTS_DIR:
# Khi chạy độc lập trong thư mục ra-soat/de-xuat/G35/, trỏ tới thư mục chứa build-doc-index.py (trong G35).
# KHI CHÉP SANG agent-base/tests/: ĐỔI DÒNG DƯỚI THÀNH:
# SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
# ==============================================================================
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if not (SCRIPTS_DIR / "build-doc-index.py").is_file():
    SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def _load_module(name: str, filename: str):
    script_path = SCRIPTS_DIR / filename
    spec = importlib.util.spec_from_file_location(name, str(script_path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


build_mod = _load_module("build_doc_index", "build-doc-index.py")


class TestPurposeSidecar(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "doc" / "features" / "UC-03").mkdir(parents=True)
        (self.root / "business" / "accounting-service").mkdir(parents=True)

        # 1. File thuần túy không có frontmatter
        (self.root / "doc" / "features" / "UC-03" / "spec.md").write_text(
            "# UC-03 Đặc tả kết nối J&T Express\n\nNội dung chi tiết kết nối API.\n",
            encoding="utf-8",
        )

        # 2. File có frontmatter purpose
        (self.root / "doc" / "features" / "UC-03" / "fm-doc.md").write_text(
            "---\n"
            'purpose: "Mục đích từ frontmatter."\n'
            "read_when:\n"
            '  - "Đọc từ frontmatter"\n'
            "status: active\n"
            "---\n\n# Tài liệu có sẵn FM\n",
            encoding="utf-8",
        )

        # 3. File CLAUDE.md có đoạn text trích dẫn từ khóa SUPERSEDED BY nhưng thực tế là active
        (self.root / "business" / "accounting-service" / "CLAUDE.md").write_text(
            "# accounting-service — Sổ tay nội bộ\n\n"
            "Kiểm tra trước khi code: bỏ qua file gắn STATUS: SUPERSEDED BY và archive/.\n\n"
            "## 1. Thông tin cốt lõi\nChi tiết build.\n",
            encoding="utf-8",
        )

        # 4. Sidecar dữ liệu
        self.sidecar_data = {
            "doc/features/UC-03/spec.md": {
                "purpose": "Đặc tả kỹ thuật chính thức kết nối J&T Express.",
                "read_when": [
                    "Đổi lược đồ lưu mã vận đơn J&T",
                    "Xử lý webhook J&T cập nhật trạng thái đơn",
                    "Sửa API tạo đơn vận chuyển",
                ],
                "status": "active",
            },
            "doc/features/UC-03/fm-doc.md": {
                "purpose": "Mục đích này trong sidecar sẽ bị frontmatter ghi đè.",
                "read_when": ["Đọc từ sidecar"],
                "status": "active",
            },
            "business/accounting-service/CLAUDE.md": {
                "purpose": "Sổ tay nội bộ hướng dẫn AI và developer về kiến trúc accounting-service.",
                "read_when": [
                    "Bắt đầu làm việc trên repo accounting-service",
                    "Build multi-module ws-library và accounting-service",
                    "Tuân thủ Clean Architecture và kỷ luật code Java",
                ],
                "status": "active",
            },
        }

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_01_sidecar_loads_purpose_and_read_when(self) -> None:
        sidecar_file = self.root / "doc" / "purpose-bo-sung.json"
        sidecar_file.write_text(json.dumps(self.sidecar_data, ensure_ascii=False), encoding="utf-8")

        payload, _ = build_mod.build_index(self.root, sidecar_path=str(sidecar_file))
        docs = {d["path"]: d for d in payload["documents"]}

        spec = docs["doc/features/UC-03/spec.md"]
        self.assertEqual(spec["purpose"], "Đặc tả kỹ thuật chính thức kết nối J&T Express.")
        self.assertFalse(spec["suy-ra"])
        self.assertEqual(spec["nguon"], "khai-bao")
        self.assertEqual(spec["status"], "active")
        self.assertIn("Đổi lược đồ lưu mã vận đơn J&T", spec["read_when"])
        self.assertIn("Xử lý webhook J&T cập nhật trạng thái đơn", spec["read_when"])

    def test_02_frontmatter_takes_precedence_over_sidecar(self) -> None:
        sidecar_file = self.root / "doc" / "purpose-bo-sung.json"
        sidecar_file.write_text(json.dumps(self.sidecar_data, ensure_ascii=False), encoding="utf-8")

        payload, _ = build_mod.build_index(self.root, sidecar_path=str(sidecar_file))
        docs = {d["path"]: d for d in payload["documents"]}

        fm_doc = docs["doc/features/UC-03/fm-doc.md"]
        # Phải lấy purpose từ frontmatter thay vì sidecar
        self.assertEqual(fm_doc["purpose"], "Mục đích từ frontmatter.")
        self.assertFalse(fm_doc["suy-ra"])
        self.assertEqual(fm_doc["nguon"], "khai-bao")
        self.assertIn("Đọc từ frontmatter", fm_doc["read_when"])

    def test_03_sidecar_status_active_overrides_accidental_superseded_regex(self) -> None:
        # File CLAUDE.md chứa chuỗi 'STATUS: SUPERSEDED BY' trong đoạn dẫn
        # Không có sidecar -> bị regex nhận nhầm là superseded
        payload_no_sidecar, _ = build_mod.build_index(self.root, sidecar_path=None)
        docs_no = {d["path"]: d for d in payload_no_sidecar["documents"]}
        self.assertEqual(docs_no["business/accounting-service/CLAUDE.md"]["status"], "superseded")

        # Có sidecar chỉ định status: active -> được chuẩn hóa thành active
        sidecar_file = self.root / "doc" / "purpose-bo-sung.json"
        sidecar_file.write_text(json.dumps(self.sidecar_data, ensure_ascii=False), encoding="utf-8")

        payload, _ = build_mod.build_index(self.root, sidecar_path=str(sidecar_file))
        docs = {d["path"]: d for d in payload["documents"]}
        claude_doc = docs["business/accounting-service/CLAUDE.md"]
        self.assertEqual(claude_doc["status"], "active")
        self.assertEqual(claude_doc["nguon"], "khai-bao")
        self.assertFalse(claude_doc["suy-ra"])

    def test_04_sidecar_explicit_superseded_status(self) -> None:
        # Sidecar có thể đánh dấu 1 file ngoài archive là superseded
        self.sidecar_data["doc/features/UC-03/spec.md"]["status"] = "superseded"
        sidecar_file = self.root / "doc" / "purpose-bo-sung.json"
        sidecar_file.write_text(json.dumps(self.sidecar_data, ensure_ascii=False), encoding="utf-8")

        payload, _ = build_mod.build_index(self.root, sidecar_path=str(sidecar_file))
        docs = {d["path"]: d for d in payload["documents"]}
        self.assertEqual(docs["doc/features/UC-03/spec.md"]["status"], "superseded")

    def test_05_default_sidecar_discovery_in_doc_dir(self) -> None:
        # Khi không truyền tham số sidecar_path, nếu có doc/purpose-bo-sung.json thì tự nạp
        default_sidecar = self.root / "doc" / "purpose-bo-sung.json"
        default_sidecar.write_text(json.dumps(self.sidecar_data, ensure_ascii=False), encoding="utf-8")

        payload, _ = build_mod.build_index(self.root)
        self.assertIsNotNone(payload.get("sidecar"))
        docs = {d["path"]: d for d in payload["documents"]}
        self.assertEqual(docs["doc/features/UC-03/spec.md"]["nguon"], "khai-bao")

    def test_06_cli_purpose_sidecar_flag(self) -> None:
        custom_sidecar = self.root / "custom-sidecar.json"
        custom_sidecar.write_text(json.dumps(self.sidecar_data, ensure_ascii=False), encoding="utf-8")
        out_json = self.root / "OUT.json"

        cmd = [
            sys.executable,
            str(SCRIPTS_DIR / "build-doc-index.py"),
            "--root", str(self.root),
            "--purpose-sidecar", str(custom_sidecar),
            "--out-json", str(out_json),
            "--out-md", str(self.root / "OUT.md"),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, f"CLI thất bại: {res.stderr}")

        data = json.loads(out_json.read_text(encoding="utf-8"))
        self.assertEqual(data["stats"]["explicit"], 3)
        self.assertEqual(data["stats"]["inferred"], 0)


if __name__ == "__main__":
    unittest.main()
