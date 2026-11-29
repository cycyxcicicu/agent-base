#!/usr/bin/env python3
"""Unit tests cho các quy tắc xếp hạng mới trong tim-tai-lieu.py (G37)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

# ==============================================================================
# HẰNG SỐ SCRIPTS_DIR:
# Khi chạy độc lập trong thư mục ra-soat/de-xuat/G37/, trỏ tới thư mục chứa tim-tai-lieu.py (cùng thư mục).
# KHI CHÉP SANG agent-base/tests/: ĐỔI DÒNG DƯỚI THÀNH:
# SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
# ==============================================================================
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if not (SCRIPTS_DIR / "tim-tai-lieu.py").is_file():
    SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def _load_module(name: str, filename: str):
    """Nạp động module Python từ SCRIPTS_DIR."""
    script_path = SCRIPTS_DIR / filename
    spec = importlib.util.spec_from_file_location(name, str(script_path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


search_mod = _load_module("tim_tai_lieu", "tim-tai-lieu.py")


class TestTimTaiLieuXepHang(unittest.TestCase):
    """Kiểm thử đơn vị cho 5 quy tắc xếp hạng tổng quát trên dữ liệu mẫu tự dựng."""

    def test_01_filename_and_dirname_signal(self) -> None:
        """(a) Tên tệp và tên thư mục khớp từ khóa phải xếp trên tệp chỉ khớp ở mục con."""
        index_data = {
            "version": 1,
            "documents": [
                {
                    "path": "doc/misc/general-notes.md",
                    "title": "Ghi chú chung",
                    "purpose": "Tổng hợp ghi chú dự án",
                    "read_when": [],
                    "keywords": [],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "batch search", "line": 10}],
                },
                {
                    "path": "doc/features/batch-search/order-batch-search-design.md",
                    "title": "Thiết kế tìm kiếm",
                    "purpose": "Đặc tả kỹ thuật xử lý danh sách mã",
                    "read_when": [],
                    "keywords": [],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Tổng quan", "line": 1}],
                },
            ],
        }
        hits = search_mod.search_docs(index_data, "batch search")
        self.assertGreaterEqual(len(hits), 2)
        self.assertEqual(hits[0]["path"], "doc/features/batch-search/order-batch-search-design.md")

    def test_02_date_matching_dd_mm_and_yyyy_mm_dd(self) -> None:
        """(a) Câu hỏi có ngày dạng dd/mm (vd: 25/11) phải khớp đúng tệp có ngày 2026-11-25."""
        index_data = {
            "version": 1,
            "documents": [
                {
                    "path": "doc/notes/note-feature-2026-11-12.md",
                    "title": "Ghi chú làm việc ngày 12/11/2026",
                    "purpose": "Ghi chú làm việc ngày 12/11",
                    "read_when": ["Xem lại ghi chú làm việc"],
                    "keywords": ["note"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [],
                },
                {
                    "path": "doc/notes/note-feature-2026-10-25.md",
                    "title": "Ghi chú làm việc ngày 25/10/2026",
                    "purpose": "Ghi chú làm việc ngày 25/10",
                    "read_when": ["Xem lại ghi chú làm việc"],
                    "keywords": ["note"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [],
                },
                {
                    "path": "doc/notes/note-feature-2026-11-25.md",
                    "title": "Ghi chú làm việc ngày 25/11/2026",
                    "purpose": "Ghi chú làm việc",
                    "read_when": ["Xem lại ghi chú làm việc"],
                    "keywords": ["note"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [],
                },
            ],
        }
        hits = search_mod.search_docs(index_data, "ghi chú làm việc ngày 25/11")
        self.assertGreaterEqual(len(hits), 1)
        self.assertEqual(hits[0]["path"], "doc/notes/note-feature-2026-11-25.md")

    def test_03_bilingual_expansion_on_filename_and_camel_case(self) -> None:
        """(b) Câu hỏi tiếng Việt mở rộng song ngữ sang tên tệp tiếng Anh và camelCase."""
        index_data = {
            "version": 1,
            "documents": [
                {
                    "path": "doc/integrations/en/orderserve-cancelOrder.md",
                    "title": "Headers",
                    "purpose": "Headers — Request method POST",
                    "read_when": ["API documentation"],
                    "keywords": ["orderserve"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Headers", "line": 10}],
                },
                {
                    "path": "doc/integrations/en/other-freight.md",
                    "title": "Headers",
                    "purpose": "Headers — Freight calculation",
                    "read_when": ["API documentation"],
                    "keywords": ["freight"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [{"title": "Headers", "line": 10}],
                },
            ],
        }
        hits = search_mod.search_docs(index_data, "API hủy đơn")
        self.assertGreaterEqual(len(hits), 1)
        self.assertEqual(hits[0]["path"], "doc/integrations/en/orderserve-cancelOrder.md")

    def test_04_penalizes_readme_when_specific_doc_matches(self) -> None:
        """(c) Phạt README.md khi có tài liệu cụ thể khớp cùng chủ đề."""
        index_data = {
            "version": 1,
            "documents": [
                {
                    "path": "doc/features/UC-99/README.md",
                    "title": "Tổng quan UC-99",
                    "purpose": "Mục lục tài liệu thiết kế hàng đợi sự kiện",
                    "read_when": ["Tìm hiểu tổng quan UC-99", "Thiết kế hàng đợi sự kiện"],
                    "keywords": ["event", "queue"],
                    "status": "active",
                    "suy-ra": False,
                    "sections": [{"title": "Hàng đợi sự kiện", "line": 5}],
                },
                {
                    "path": "doc/features/UC-99/event-queue-design.md",
                    "title": "Thiết kế hàng đợi sự kiện",
                    "purpose": "Chi tiết thiết kế hàng đợi sự kiện và retry",
                    "read_when": ["Thiết kế hàng đợi sự kiện"],
                    "keywords": ["event", "queue"],
                    "status": "active",
                    "suy-ra": False,
                    "sections": [{"title": "Hàng đợi sự kiện", "line": 3}],
                },
            ],
        }
        hits = search_mod.search_docs(index_data, "thiết kế hàng đợi sự kiện")
        self.assertEqual(len(hits), 2)
        self.assertEqual(hits[0]["path"], "doc/features/UC-99/event-queue-design.md")

    def test_05_contiguous_phrase_beats_scattered_tokens(self) -> None:
        """(d) Cụm từ liền nhau phải được chấm điểm cao hơn từ rời rạc."""
        index_data = {
            "version": 1,
            "documents": [
                {
                    "path": "doc/scattered.md",
                    "title": "Quy định chung về lớp dữ liệu và ước lượng sự cố phát sinh khi có kiện hàng",
                    "purpose": "Tài liệu quy định ước lượng sự cố kiện hàng",
                    "read_when": [],
                    "keywords": [],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [],
                },
                {
                    "path": "doc/contiguous.md",
                    "title": "Quy ước sự kiện hệ thống",
                    "purpose": "Đặc tả quy ước sự kiện giữa các service",
                    "read_when": [],
                    "keywords": [],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [],
                },
            ],
        }
        hits = search_mod.search_docs(index_data, "quy ước sự kiện")
        self.assertEqual(len(hits), 2)
        self.assertEqual(hits[0]["path"], "doc/contiguous.md")

    def test_06_superseded_always_ranks_below_active(self) -> None:
        """(e) Khi include_superseded=True, tài liệu superseded luôn đứng dưới bản hiện hành."""
        index_data = {
            "version": 1,
            "documents": [
                {
                    "path": "doc/old-v1-webhook-spec.md",
                    "title": "Đặc tả webhook vận đơn v1",
                    "purpose": "Đặc tả webhook vận đơn chi tiết",
                    "read_when": ["Xử lý webhook vận đơn", "Cấu hình webhook vận đơn"],
                    "keywords": ["webhook", "van don"],
                    "status": "superseded",
                    "suy-ra": False,
                    "sections": [{"title": "Webhook vận đơn", "line": 1}],
                },
                {
                    "path": "doc/new-v2-webhook-spec.md",
                    "title": "Đặc tả webhook vận đơn v2",
                    "purpose": "Bản mới xử lý webhook",
                    "read_when": [],
                    "keywords": ["webhook"],
                    "status": "active",
                    "suy-ra": True,
                    "sections": [],
                },
            ],
        }
        hits = search_mod.search_docs(index_data, "xử lý webhook vận đơn", include_superseded=True)
        self.assertEqual(len(hits), 2)
        self.assertEqual(hits[0]["path"], "doc/new-v2-webhook-spec.md")
        self.assertEqual(hits[1]["path"], "doc/old-v1-webhook-spec.md")
        self.assertLess(hits[1]["score"], hits[0]["score"])


if __name__ == "__main__":
    unittest.main()
