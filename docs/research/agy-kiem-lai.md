# Báo cáo kiểm lại độc lập thay đổi chưa commit

Ngày kiểm: 2026-12-26 | Vai trò: QA (độc lập, chỉ đọc + ghi báo cáo)

## 1. Kết quả chạy lệnh kiểm chứng

| Lệnh | Mã thoát | Kết quả thực tế |
|---|---|---|
| `python3 -m unittest discover -s tests` | `1` | `Ran 1121 tests in 127.704s — FAILED (failures=5)` |
| `python3 scripts/sync-adapters.py --check` | `0` | `OK: generated files are up to date.` |
| `python3 scripts/check-skills.py` | `0` | `Checked 61 skill(s): 0 problem(s), 57 warning(s).` |
| `git status --short` | `0` | `36` file sửa (`M`), `13` mục chưa theo dõi (`??`) |

Chi tiết 5 test trượt:
- `tests/test_knowledge_consistency.py:93` (`test_refresh_check_passes`): `docs/notes/INDEX.md` lệch hộp thư (`docs/notes/inbox/quyen-vai/` mới thêm).
- `tests/test_knowledge_graph.py:121` (`test_fresh_queries_mostly_found`): đạt `11/15` (< ngưỡng `12`, 80%).
- `tests/test_repro_trace.py:160` (`test_cli_http_500_probe_generates_summary_and_markdown`): `400 != 500` (chạy trong sandbox).
- `tests/test_skill_graph.py:341` (`test_cli_skill_graph_actions`): thoát `2`, chưa cấu hình thư mục quarantine trên máy.
- `tests/test_vai_vung.py:377` (`test_g_khong_co_chu_vung_khong_ton_tai`): `agents/knowledge/quy-trinh/cong-ty/quy-tac-dien-google-sheets-wbs-usecase.md` chưa được phân vùng.

## 2. Rà `git diff`: làm yếu cổng kiểm / test, dở dang và mâu thuẫn

### Làm yếu cổng kiểm hoặc test
- `.claude/settings.json:905`: hạ `kiem-vung-tri-thuc.py` từ `--enforce` xuống `--warn-only` (không còn chặn đọc chéo vùng tri thức); `tests/test_role_enforcement_and_zones.py:262` sửa assertion theo `--warn-only`.
- `.claude/settings.json:875`: đổi `--default-role lead` thành `--default-role dev` (phiên chính mặc định có quyền sửa code); `tests/test_role_enforcement_and_zones.py:260` và `tests/test_session_map.py:120-126` sửa assertion theo.
- `scripts/code-craft-check.py:24-56`: xóa `MAX_FUNCTION_LINES = 45` và bỏ kiểm tra `[LONG_METHOD]`.
- `tests/test_kiem_giao_viec.py:23` và `tests/test_kiem_giao_viec_agy.py:74-92`: nới `MATRIX["dev"]` được giao `researcher, runner, reviewer, security, dev`, đổi test chặn `dev -> reviewer` sang `dev -> qa`.

### Dở dang
- `agents/knowledge/skills.md:64` (`claude-orchestrator`) và `profiles/gdt/skills.md:12` (`delivery-handover-gdt`) vẫn ghi `CHỜ DUYỆT`, nhưng file skill, `agents/bi-danh-skill.json:776-811` và `agents/knowledge/knowledge-manifest.json:6853-6873,8242-8266` đã đưa vào repo.
- Thêm `agents/knowledge/quy-trinh/cong-ty/quy-tac-dien-google-sheets-wbs-usecase.md` nhưng chưa phân vùng trong `vung-tri-thuc.json` (làm trượt `test_vai_vung.py:377`); thêm `docs/notes/inbox/quyen-vai/` nhưng chưa chạy `notes-index.py` (làm trượt `test_knowledge_consistency.py:93`).
- `tasks/push-main.sh:1-28` (untracked): script tự chạy `ALLOW_PROTECTED_COMMIT=1` và `ALLOW_PROTECTED_PUSH=1 git push origin main` cho `humanizer`.

### Mâu thuẫn
- `AGENTS.md:12,14,37` (chưa sửa) vẫn giữ `≤ 2 file` cho Fast-Path và `hàm ≤ 45 dòng`, trái với diff đã bỏ `≤ 2 file` sang `1 chức năng` (`agents/protocols/bug-repro.md:9`, `challenger.md:10`, `context-budget.md:16`, `task-execution-cycle.md:36`, `scripts/session-map.py:36,189`, `scripts/task-gate.py:198,297`, `scripts/bootstrap-project.py:40`) và bỏ giới hạn `45 dòng` (`scripts/code-craft-check.py:24-56`, `engineering-mindsets.md:19`, `tech-debt-va-safe-refactoring.md:13`).
- `agents/roles/dev.md:58` vẫn yêu cầu `tách hàm dài > 30 dòng`, mâu thuẫn với việc bỏ `MAX_FUNCTION_LINES` ở `code-craft-check.py`.

## 3. Kiểm 5 khẳng định trong `docs/research/toi-uu-agent-va-skill.md`

| # | Kết luận | Đối chiếu thực tế (`file:dòng`) |
|---|---|---|
| 1 | **Đúng** | `.claude/agents/{dev,reviewer,researcher}.md:4` chỉ có `Read, Glob, Edit, Write, Bash, ... SendMessage`, không có `Skill` hay `skills:`; `agents/roles/dev.md:34-45` bắt buộc tra và dùng skill (`ub-mode`, `codebase-design`, `xerj`). |
| 2 | **Đúng** | `agents/roles/dev.md:46` bắt dùng `xerj_def`/`xerj_search`, `AGENTS.md:26-28` cấm `grep`/`rg`/`find`/`cat`; nhưng `.claude/agents/dev.md:4-5` không có `mcp__*` trong `tools:` và cấm `Grep` ở `disallowedTools:`. |
| 3 | **Đúng (lệch chi tiết `to-spec`)** | `.agents/skills/{wayfinder,retro,to-tickets,to-spec}/SKILL.md:4` đều đặt `disable-model-invocation: true`. `agents/roles/lead.md:107,108,112,116` giao `wayfinder`, `retro`, `to-tickets` cho `lead`; riêng `to-spec` không nằm ở `lead.md` mà nằm ở `agents/roles/ba.md:33,41` và `product.md:22,28`. |
| 4 | **Đúng** | `.agents/skills/ub-mode/SKILL.md:6` ghi `Use when the user runs /ub-mode...`; dòng `148-152` bảo `Commit often... Push to the main line at the end`, trái `AGENTS.md:47` (cấm push `main`); `agents/roles/dev.md:44` đặt `ub-mode` là skill bắt buộc. |
| 5 | **Đúng** | `agents/roles/dev.md:57-58` và `agents/roles/lead.md:117` mô tả `ub-mode` là *Boy Scout Rule (80/20)* và `tách hàm dài > 30 dòng`; toàn văn `.agents/skills/ub-mode/SKILL.md:1-152` không hề có nội dung này. |
