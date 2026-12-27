"""Template Code Mode (chỉ đọc) cho Antigravity `run_workflow`.

Dùng để gom nhiều truy vấn MCP độc lập chạy song song (`parallel` + `call_tool`),
lọc gọn dữ liệu ngay trong Python trước khi trả về context của model.
LƯU Ý AN TOÀN: Mọi thao tác GHI (TestLink, Mantis, DB) bắt buộc đi qua MCP chuẩn,
không đi vòng bằng REST API/script rời để giữ nguyên MCP Skill Guard và phân quyền.
"""

from __future__ import annotations


def main(args: dict) -> dict:
    """Mẫu workflow tổng hợp thông tin chỉ-đọc từ XERJ + TestLink + Mantis."""
    keyword = str(args.get("keyword", "")).strip()
    prefix = str(args.get("prefix", "gdt")).strip()
    if not keyword:
        return {"error": "Thiếu tham số keyword"}

    # Trong `run_workflow` của Antigravity, các biến `parallel` và `call_tool` được runtime tiêm sẵn.
    tasks = [
        lambda: call_tool("xerj", "xerj_search", {"query": keyword, "prefix": prefix, "limit": 5}),
        lambda: call_tool("mantisbt", "list_issues", {"search": keyword, "page_size": 10}),
    ]
    xerj_res, mantis_res = parallel(tasks)

    # Lọc gọn kết quả trước khi trả về model để tiết kiệm context window.
    issues = [
        {"id": it.get("id"), "summary": it.get("summary"), "status": (it.get("status") or {}).get("name")}
        for it in (mantis_res.get("issues") or [])[:5]
    ]
    return {
        "keyword": keyword,
        "code_hits": (xerj_res.get("results") or [])[:5],
        "mantis_hits": issues,
    }
