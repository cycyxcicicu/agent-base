# PROJECT.md — phần riêng của từng dự án

Đây là file duy nhất (cùng `agents/stacks/`) cần sửa khi mang `agent-base` sang dự án mới. Điền đầy đủ trước khi giao việc cho agent.

| Mục | Giá trị |
|---|---|
| Tên dự án | Agent Base Hub |
| Mô tả một câu | Bộ khung điều phối đa AI agent, quy tắc vai trò, cổng kiểm tự động và kho tri thức/sơ đồ dùng chung |
| Stack | `agents/stacks/python.md` (Python >= 3.11, stdlib-first, không phụ thuộc runtime bắt buộc) |
| Nhánh chính | `main` |
| Nhánh tích hợp | `main` |
| Thư mục tài liệu | `docs` |
| Thư mục SRS | `docs/spec` |

## Lệnh

| Việc | Lệnh |
|---|---|
| Cài phụ thuộc | `pip install -e ".[dev]"` |
| Chạy | `python3 -m agent_core.cli --help` |
| Test | `python3 -m unittest discover -s tests -v` (hoặc `pytest`) |
| Lint / format | `python3 scripts/verify-gate.py run --root . --changed-against main --fast-path` |
| Kiểm đồng bộ & chất lượng | `python3 scripts/sync-adapters.py --check && python3 scripts/check-skills.py && python3 scripts/cso.py --strict` |
| Build | `python3 -m build` (tùy chọn, kiểm tra cấu hình `pyproject.toml`) |

## Phạm vi và ràng buộc

- Ngoài phạm vi: Mã nguồn nghiệp vụ cụ thể của dự án đích (chứa ở repo riêng hoặc tách vào `profiles/<tên>/`).
- Ràng buộc kỹ thuật (phiên bản, giấy phép, hạ tầng): Python >= 3.11, chạy đa nền tảng (macOS / Linux / Windows), `pyproject.toml` giữ `dependencies = []` ở runtime.
- File dùng chung, chỉ task được chỉ định mới sửa: `AGENTS.md`, `agents/manifest.txt`, `pyproject.toml`, `.github/workflows/check.yml`.
- File/thư mục cấm agent đụng thêm ngoài quy tắc chung: `docs/source/**`, file sinh tự động (`CLAUDE.md`, `GEMINI.md`, `CODEX.md`, `.agents/rules/**`, `.claude/agents/**`, `.kilo/agents/**`, `.codex/agents/**`, `.qoder/agents/**`).

## Domain

- Thuật ngữ cốt lõi: `Core vs Profile`, `Task Card`, `Handoff Note`, `Verify Gate`, `Merge Gate`, `Launch Gate`, `Skill Router`, `Knowledge Catalog`, `Adapter Sync`.
- Tài liệu tham chiếu quan trọng: `README.md`, `docs/LUONG-LAM-VIEC.md`, `docs/HUONG-DAN-MAY-MOI.md`, `agents/manifest.txt`, `agents/protocols/`.

## Có thao tác không hoàn tác được không?

Repo khung không có CSDL sản phẩm hay hạ tầng deploy; thao tác rủi ro cao là sửa `AGENTS.md` / `agents/manifest.txt` ảnh hưởng mọi dự án con hoặc xóa/di chuyển skill đang được workspace khác symlink (cần kiểm bằng `scripts/doctor.py` và `scripts/link-skills.py --check`).
