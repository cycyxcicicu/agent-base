#!/usr/bin/env python3
"""Unit tests cho build-doc-index.py và tim-tai-lieu.py."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

G27_DIR = Path(__file__).resolve().parent.parent / "scripts"  # script ở scripts/, test ở tests/


def _load_module(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, str(G27_DIR / filename))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


build_mod = _load_module("build_doc_index", "build-doc-index.py")
search_mod = _load_module("tim_tai_lieu", "tim-tai-lieu.py")


class TestBuildDocIndex(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "doc" / "features" / "UC-99").mkdir(parents=True)
        (self.root / "doc" / "archive").mkdir(parents=True)
        (self.root / "business" / "order-svc" / "docs").mkdir(parents=True)

        # 1. File có đầy đủ khối purpose
        (self.root / "doc" / "features" / "UC-99" / "README.md").write_text(
            "---\n"
            'purpose: "Đặc tả luồng tạo vận đơn J&T."\n'
            "read_when:\n"
            '  - "Đổi lược đồ lưu mã vận đơn"\n'
            '  - "Sửa API tạo vận đơn"\n'
            'scope: "business/order-svc"\n'
            'keywords: ["waybill", "J&T"]\n'
            "status: active\n"
            "owner_role: architect\n"
            "---\n\n"
            "# UC-99: Tạo vận đơn\n\n## 1. Lược đồ bảng orders\nChi tiết cột waybill.\n",
            encoding="utf-8",
        )

        # 2. File thiếu khối purpose -> suy-ra: true
        (self.root / "business" / "order-svc" / "docs" / "pancake-job.md").write_text(
            "# Đẩy đơn Pancake bằng job nền\n\n"
            "Job quét đơn chờ đẩy sang Pancake theo batch và xử lý webhook.\n\n"
            "## Xử lý lỗi\nChi tiết retry.\n",
            encoding="utf-8",
        )

        # 3. File đã thay thế (front-matter status: superseded & file trong archive/)
        (self.root / "doc" / "features" / "UC-99" / "old-spec.md").write_text(
            "---\n"
            'purpose: "Bản cũ tạo vận đơn."\n'
            "read_when:\n"
            '  - "Đổi lược đồ lưu mã vận đơn"\n'
            "status: superseded\n"
            'superseded_by: "doc/features/UC-99/README.md"\n'
            "---\n\n# Bản cũ\n",
            encoding="utf-8",
        )
        (self.root / "doc" / "archive" / "legacy.md").write_text(
            "# Tài liệu lưu trữ cũ\n\nKhông dùng để code.\n",
            encoding="utf-8",
        )

        # 4. File không có tiêu đề #
        (self.root / "doc" / "raw-table.md").write_text(
            "| col1 | col2 |\n|---|---|\n| a | b |\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_build_index_handles_all_doc_types(self) -> None:
        payload, md_text = build_mod.build_index(self.root)
        docs = {d["path"]: d for d in payload["documents"]}

        # Có 5 file
        self.assertEqual(payload["stats"]["total"], 5)

        # 1. File có purpose
        uc99 = docs["doc/features/UC-99/README.md"]
        self.assertFalse(uc99["suy-ra"])
        self.assertEqual(uc99["status"], "active")
        self.assertEqual(uc99["owner_role"], "architect")
        self.assertIn("Đổi lược đồ lưu mã vận đơn", uc99["read_when"])

        # 2. File thiếu purpose -> suy-ra: True
        job_doc = docs["business/order-svc/docs/pancake-job.md"]
        self.assertTrue(job_doc["suy-ra"])
        self.assertIn("Đẩy đơn Pancake bằng job nền", job_doc["purpose"])

        # 3. File superseded và archive
        self.assertEqual(docs["doc/features/UC-99/old-spec.md"]["status"], "superseded")
        self.assertEqual(docs["doc/archive/legacy.md"]["status"], "superseded")

        # 4. File không tiêu đề
        raw = docs["doc/raw-table.md"]
        self.assertTrue(raw["suy-ra"])
        self.assertTrue(len(raw["purpose"]) > 0)

        # Bảng Markdown có đầy đủ cột
        self.assertIn("| Đường dẫn | Mục đích | Đọc khi nào | Trạng thái |", md_text)


class TestTimTaiLieu(unittest.TestCase):
    def setUp(self) -> None:
        self.index_data = {
            "version": 1,
            "documents": [
                {
                    "path": "doc/a-read-when.md",
                    "title": "Hướng dẫn A",
                    "purpose": "Quản lý cấu hình chung",
                    "read_when": ["Đổi lược đồ lưu mã vận đơn trên bảng orders"],
                    "scope": "accounting-service",
                    "keywords": ["order"],
                    "status": "active",
                    "suy-ra": False,
                    "sections": [
                        {"title": "Giới thiệu", "line": 1},
                        {"title": "Lược đồ lưu mã vận đơn", "line": 14},
                    ],
                },
                {
                    "path": "doc/b-keyword-only.md",
                    "title": "Từ điển dữ liệu",
                    "purpose": "Danh sách cột hiển thị",
                    "read_when": ["Xem danh sách cột màn hình"],
                    "scope": "frontend",
                    "keywords": ["mã vận đơn", "lược đồ"],
                    "status": "active",
                    "suy-ra": False,
                    "sections": [{"title": "Cột", "line": 3}],
                },
                {
                    "path": "doc/c-superseded.md",
                    "title": "Bản cũ",
                    "purpose": "Đổi lược đồ lưu mã vận đơn",
                    "read_when": ["Đổi lược đồ lưu mã vận đơn"],
                    "scope": "accounting-service",
                    "keywords": ["waybill"],
                    "status": "superseded",
                    "suy-ra": False,
                    "sections": [{"title": "Cũ", "line": 1}],
                },
                {
                    "path": "business/ws-iam/docs/Auth.md",
                    "title": "Authorization Flow",
                    "purpose": "Luồng phân quyền và kiểm tra quyền qua Redis trong ws-iam",
                    "read_when": ["Sửa lỗi phân quyền ws-iam"],
                    "scope": "business/ws-iam",
                    "keywords": ["ws-iam", "permission", "RBAC"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Kiểm tra quyền", "line": 22}],
                },
                {
                    "path": "doc/d1.md",
                    "title": "Phân quyền bổ sung 1",
                    "purpose": "Phân quyền màn hình",
                    "read_when": ["Phân quyền"],
                    "scope": "doc",
                    "keywords": ["ws-iam"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Mục 1", "line": 2}],
                },
                {
                    "path": "doc/d2.md",
                    "title": "Phân quyền bổ sung 2",
                    "purpose": "Phân quyền API",
                    "read_when": ["Phân quyền"],
                    "scope": "doc",
                    "keywords": ["ws-iam"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Mục 2", "line": 2}],
                },
                {
                    "path": "doc/d3.md",
                    "title": "Phân quyền bổ sung 3",
                    "purpose": "Phân quyền kho",
                    "read_when": ["Phân quyền"],
                    "scope": "doc",
                    "keywords": ["ws-iam"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Mục 3", "line": 2}],
                },
                {
                    "path": "doc/d4.md",
                    "title": "Phân quyền bổ sung 4",
                    "purpose": "Phân quyền CSKH",
                    "read_when": ["Phân quyền"],
                    "scope": "doc",
                    "keywords": ["ws-iam"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Mục 4", "line": 2}],
                },
                {
                    "path": "doc/d5.md",
                    "title": "Phân quyền bổ sung 5",
                    "purpose": "Phân quyền kế toán",
                    "read_when": ["Phân quyền"],
                    "scope": "doc",
                    "keywords": ["ws-iam"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Mục 5", "line": 2}],
                },
            ],
        }

    def test_01_read_when_ranks_above_keywords(self) -> None:
        hits = search_mod.search_docs(self.index_data, "đổi lược đồ lưu mã vận đơn")
        self.assertGreaterEqual(len(hits), 1)
        self.assertEqual(hits[0]["path"], "doc/a-read-when.md")

    def test_02_vietnamese_no_accent_matches(self) -> None:
        hits = search_mod.search_docs(self.index_data, "doi luoc do luu ma van don")
        self.assertEqual(hits[0]["path"], "doc/a-read-when.md")

    def test_03_excludes_superseded_by_default(self) -> None:
        hits = search_mod.search_docs(self.index_data, "đổi lược đồ lưu mã vận đơn")
        paths = [h["path"] for h in hits]
        self.assertNotIn("doc/c-superseded.md", paths)

    def test_04_include_superseded_flag(self) -> None:
        hits = search_mod.search_docs(
            self.index_data, "đổi lược đồ lưu mã vận đơn", include_superseded=True
        )
        paths = [h["path"] for h in hits]
        self.assertIn("doc/c-superseded.md", paths)

    def test_05_limit_max_5_results(self) -> None:
        hits = search_mod.search_docs(self.index_data, "phân quyền ws-iam", limit=5)
        self.assertEqual(len(hits), 5)
        self.assertEqual(hits[0]["path"], "business/ws-iam/docs/Auth.md")

    def test_06_returns_matching_section_line(self) -> None:
        hits = search_mod.search_docs(self.index_data, "đổi lược đồ lưu mã vận đơn")
        self.assertEqual(hits[0]["locator"], "doc/a-read-when.md:14")

    def test_07_cli_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            idx_file = Path(td) / "DOC-INDEX.json"
            idx_file.write_text(json.dumps(self.index_data, ensure_ascii=False), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(G27_DIR / "tim-tai-lieu.py"), "-q", "sửa lỗi phân quyền ws-iam", "--index", str(idx_file), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(res.stdout)
            self.assertEqual(data["count"], 5)
            self.assertEqual(data["results"][0]["path"], "business/ws-iam/docs/Auth.md")

    def test_08_empty_or_unmatched_query(self) -> None:
        hits = search_mod.search_docs(self.index_data, "xyzabc123khongtontai")
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
