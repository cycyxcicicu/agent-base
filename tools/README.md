# Công cụ Độc lập (`tools/`)

Thư mục này chứa các **công cụ chạy độc lập theo nhu cầu (on-demand tools)** và tiện ích cho người/QA/Eval, tách biệt khỏi `scripts/` (vốn giữ hook, cổng kiểm, quản trị vai trò và đồng bộ adapter của khung).

## Phân nhóm thư mục

| Thư mục | Chức năng | Công cụ chính |
|---|---|---|
| `tools/evals/` | Đo lường & chấm điểm Skill / Knowledge Hook (G14) | `do-chon-dung.py`, `do-goi-y.py`, `cham-cau-tra-loi.py`, `heldout-run.py`, `skill-eval.py` |
| `tools/qa/` | Kiểm chuẩn TestLink & Ma trận truy vết (RTM) | `testlink-lint.py`, `testlink-reconcile.py`, `rtm.py` |
| `tools/diagrams/` | Kiểm bộ sơ đồ & tương thích vẽ lớp | `kiem-bo-so-do.py`, `ve-so-do-lop.py` |
| `tools/media/` | Thu thập YouTube, Web sạch & lưu kết quả Drive | `youtube-transcript.py`, `fetch-web-text.py`, `save-drive-result.py` |
| `tools/dashboard/` | Sinh trang tiến độ & giám sát swarm | `generate-dashboard.py`, `watch-swarm.py` |
| `tools/testlink-mcp/` | MCP Server tích hợp TestLink | `server.py` |
| `tools/viewer/` | Tài nguyên UI cho bảng điều khiển | `dashboard/`, `assets/` |
| `tools/research_tools/` | Script nghiên cứu/đối chuẩn tham khảo | `deep_dive_30_repos.py` |

## Quy tắc phân biệt `tools/` vs `scripts/`
- **`scripts/`**: Hook runtime (`.claude/settings.json`, `.agents/role-hooks/`), cổng kiểm (`verify-gate.py`, `merge-gate.py`, `task-gate.py`, `launch-gate.py`), tra cứu tri thức/skill lõi, quản lý worktree và đồng bộ adapter (`sync-adapters.py`, `refresh.py`).
- **`tools/`**: Công cụ tiện ích độc lập, chạy theo tác vụ cụ thể (eval, QA TestLink, dashboard, trích xuất tài liệu ngoài, kiểm bộ sơ đồ).
