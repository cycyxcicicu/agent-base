# Kiểm đếm tham chiếu `scripts/` & Ứng viên dọn gọn (Đợt 0)

Ngày kiểm: 2026-12-26 | Trạng thái: **Đã hoàn tất Đợt 3: 6 script 0 tham chiếu đã chuyển sang `archive/scripts/` (ngoài `scripts/` để `manifest.txt` không phát xuống dự án con)**

## 1. Phạm vi & Phương pháp đo

Quét toàn bộ `160` file cấp 1 trong `scripts/` (không tính thư mục con `assets/`, `__pycache__/`), tìm cả hai dạng:
- Tên file (`ten-file.py`)
- Tên module import (`ten_file`, với file `.py` có `len(stem) >= 5`)

trên 9 thư mục (`.claude/`, `.agents/`, `.githooks/`, `tests/`, `profiles/`, `agents/`, `docs/`, `scripts/`, `agent_core/`) và 7 file gốc (`AGENTS.md`, `CLAUDE.md`, `CODEX.md`, `GEMINI.md`, `README.md`, `PROJECT.md`, `pyproject.toml`).

| Nhóm | Số file | Hành động đề xuất (Đợt sau) |
|---|---:|---|
| **Nhóm 1 — Lõi, Hook & Script có tham chiếu** | **127** | Giữ nguyên đường dẫn (đặc biệt các file hook trong `.claude/settings.json` và `.agents/role-hooks/`) |
| **Nhóm 2 — Wrapper `.ps1` / `.sh`** | **27** | `12` file còn tham chiếu (giữ); `15` file `0` tham chiếu (**đã chuyển sang `archive/scripts/wrappers/`**) |
| **Nhóm 3 — Đã lưu trữ (`archive/scripts/`)** | **6** | `0` tham chiếu ngoài trong repo (**đã chuyển sang `archive/scripts/`**) |

---

## 2. Nhóm 3 — 6 Script `.py` có 0 tham chiếu ngoài (Đã chuyển sang `archive/scripts/`)

| File | Tham chiếu ngoài | Ghi chú |
|---|---:|---|
| `scripts/knowledge_query_ext.py` | 0 | Cần kiểm tra xem có workspace ngoài (`gdt-workspace`) import hay không trước khi dời |
| `scripts/package-audit.py` | 0 | Kiểm tra trong `agent_core/` hoặc `cso.py` xem đã thay thế chưa |
| `scripts/safety_guard.py` | 0 | Đã thay bằng `scripts/security-hook.py` |
| `scripts/serve-dashboard.py` | 0 | Chỉ tự nhắc tên trong chính file |
| `scripts/simulate-agent-lifecycle.py` | 0 | Script mô phỏng cũ, không còn test hay hook gọi |
| `scripts/task-claim-check.py` | 0 | Đã có `scripts/claim-verify.py` / `scripts/task-gate.py` |

*(Các script từng bị nghi thừa như `youtube-transcript.py`, `xlsx-dien-mau.py`, `generate-dashboard.py`, `harvest-chat.py`, `heldout-run.py`, `cham-cau-tra-loi.py`, `ve-so-do-lop.py` đều còn test hoặc tham chiếu trong kho → **GIỮ NGUYÊN ở Nhóm 1**.)*

---

## 3. Nhóm 2 — 27 Wrapper `.ps1` / `.sh`

### Còn tham chiếu (`12` file — Giữ)
`sync-adapters.ps1` (`59`), `merge-gate.ps1` (`17`), `show-permissions.ps1` (`4`), `detect-project.ps1` (`2`), `install-hooks.ps1` (`2`), `agy-chrome.sh` (`1`), `check-skills.ps1` (`1`), `convert-docs.ps1` (`1`), `convert-docs.sh` (`1`), `merge-gate.sh` (`1`), `new-worktree.ps1` (`1`), `show-permissions.sh` (`1`).

### Không còn tham chiếu trong repo (`15` file — Xem xét dọn)
`agent-base-diff.ps1`, `agent-base-diff.sh`, `bootstrap-project.ps1`, `bootstrap-project.sh`, `check-skills.sh`, `detect-project.sh`, `install-hooks.sh`, `new-worktree.sh`, `setup-skills.ps1`, `setup-skills.sh`, `sync-adapters.sh`, `sync-mcp.sh`, `task-board.ps1`, `task-board.sh`, `toggle-permissions.ps1`.

---

## 4. Nhóm 1 — Top 20 Script Lõi / Hook có mật độ tham chiếu cao nhất

| Script | Số file tham chiếu |
|---|---:|
| `scripts/knowledge.py` | 272 |
| `scripts/verify.py` | 187 |
| `scripts/deploy.py` | 112 |
| `scripts/harvest-chat.py` | 80 |
| `scripts/README.md` | 77 |
| `scripts/doctor.py` | 60 |
| `scripts/worktree-manager.py` | 58 |
| `scripts/chan-khi-chua-doc-goi.py` | 55 |
| `scripts/agy-bridge.py` | 47 |
| `scripts/ep-quyen-theo-vai.py` | 47 |
| `scripts/ve-so-do.py` | 44 |
| `scripts/hard-check.py` | 43 |
| `scripts/sync-adapters.py` | 42 |
| `scripts/verify-gate.py` | 39 |
| `scripts/agy-acp-bridge.py` | 38 |
| `scripts/hoi-vai.py` | 38 |
| `scripts/refresh.py` | 38 |
| `scripts/kiem-vung-tri-thuc.py` | 37 |
| `scripts/merge-gate.py` | 37 |
| `scripts/safe-search.py` | 34 |

---

## 5. Đã lưu trữ trong `docs/research/archive/` (Đợt 1 — đã hoàn tất)

Các bản phân tích repo tham khảo cũ có thể gom vào `docs/research/archive/` để thư mục `docs/research/` chỉ còn tài liệu đang dùng:
- `docs/research/30-repos-analysis.md`
- `docs/research/30-repos-deep-dive.md`
- `docs/research/deep-dive-18-repos-analysis.md`
- `docs/research/m2mba-deep-analysis.md`
- `docs/research/repos-code-synthesis.md`
- `docs/research/uml-deep-analysis.md`
- `docs/research/BOC-TACH-TRI-THUC-TOAN-DIEN.md`
- `docs/research/ke-hoach-hap-thu-logic-va-mo-rong-vai-tro.md`
