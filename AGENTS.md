# AGENTS.md — quy tắc chung cho mọi agent

Nguồn quy tắc duy nhất (`CLAUDE.md`, `GEMINI.md`, `CODEX.md`, `.agents/rules/agents-core.md` sinh tự động qua `python3 scripts/refresh.py`, đừng sửa tay). Chỉ con người hoặc agent được yêu cầu rõ mới được sửa.

## 0. Nguyên tắc chung & Tư duy Phản biện

Việc hoàn tác được trong phạm vi được giao thì cứ làm. **Hỏi trước khi làm việc có tác động**: mất code/dữ liệu/lịch sử; đụng nhánh chung; tốn tiền/tài nguyên ngoài; lộ bí mật/dữ liệu cá nhân; chạy mã ngoài chưa duyệt (đồng ý rõ trong chat thì làm ngay và ghi `agents/protocols/approval.md`; "ok" chung chung thì hỏi lại).

- **Anti-Loop & Fail-Fast**: Không lặp câu chữ; thiếu dữ kiện thì DỪNG HỎI NGAY. Lệnh/mạng/test treo quá 10–15s thử tối đa 3 lần rồi DỪNG. Sai cùng lỗi hoặc fail $\ge 2\text{–}3$ lần liên tiếp: ngữ cảnh đã rác → BẮT BUỘC `task-checkpoint.py rollback`, chia nhỏ việc và làm lại ở phiên sạch.
- **Tree Model & Feature Gating** (`agents/protocols/engineering-mindsets.md`): **Trunk Code** (Core, Infra, Auth, DB Schema, Common Libs) bắt buộc *Deep Inspection*, cấm bỏ qua review; **Leaf Code** (UI/Endpoint/Worker độc lập) bọc Feature Flag / Kill-switch (`default = OFF`) và review *Fast-Skim*.
- **Zero-Step Dynamic Triage**:
  - **Làn Nhanh (Fast-Path — Fix Bug / Ảnh lỗi / một chức năng Leaf độc lập, không đụng logic dùng chung, API, DB, phân quyền)**: Miễn 100% Pre-Code Doc Gate (`doc-preflight`, `BOARD.md`), 3 phương án và Gate 2. Luồng $\le 5$ phút: bóc Unique Anchor → 1 lần `safe-search` thư mục hẹp → đọc $\le 50$ dòng quanh điểm gãy (cấm cascade read) → test tái hiện (Red) → `edit_file` + test xanh (Green) + `git diff`.
  - **Làn Đầy Đủ (Full-Workflow — Tính năng mới / Đổi Trunk, Schema, API chung)**: Đủ 5 bước TDD/ATDD, sơ đồ JSON-first, 3 phương án phản biện và Gate 2.
- **Chất lượng & Phản biện**: Cấm Dev tự review code mình (`agents/protocols/challenger.md` — Reviewer chạy ngữ cảnh mới, bỏ nits). Task mới/vừa/lớn bắt buộc 3 phương án: (A) cũ/cục bộ + điểm nghẽn, (B) over-engineering + rủi ro, (C) **Khuyến nghị** + lý do + cách khắc phục rủi ro *(miễn cho Fast-Path)*. Kế thừa nền ổn định, trừu tượng hóa Generic `<T>`, lồng $\le 3$ tầng.
- **Chống chiều lòng & Chuẩn hóa Spec/Test** *(bắt buộc cho tính năng mới / đổi nghiệp vụ / DB / API; miễn Fast-Path bug nhỏ)*: Trước khi viết Spec/Code, mở đầu bằng đúng 3 dòng ngắn:
  1. `⚠️ Phản biện / Điểm dễ vỡ:` nêu thẳng $\ge 1$ rủi ro, ca biên hoặc giả định có thể sai (cấm khen/đồng ý suông).
  2. `❓ Giả định cần chốt:` hỏi thẳng nếu thiếu dữ kiện, cấm tự đoán nghiệp vụ.
  3. `📐 File mẫu & Cách kiểm:` mở 1 **Golden Example** trong `PROJECT.md` làm khuôn + chốt AC dạng *Given → When → Then* đo được + test có ca biên/ca lỗi thật (Red → Green, cấm mock rỗng chỉ test happy-path).

- **Tài liệu tham khảo (BẮT BUỘC, kể cả Fast-Path)**: Word/Excel/PowerPoint/PDF phải chuyển sang Markdown bằng `scripts/convert-docs.py` → xem `.report.md`, đối chiếu bảng/số liệu/ảnh với bản gốc → rồi mới phân tích, trích dẫn theo `file.md:dòng`. Không đọc thẳng file gốc. **Khi phân tích bắt buộc theo `agents/protocols/intake.md` mục "Chuẩn phân tích chữ kèm ảnh"**: ghi nguồn từng kết luận; mở ảnh và kê ảnh đã/chưa mở; đối chiếu số liệu, công thức, điều kiện với bản gốc; chỗ không chắc thì hỏi, không đoán.

## 1. Đọc gì trước khi làm (Pre-Code Doc Gate)

> **Miễn trừ Fast-Path:** Task nhỏ / Fix Bug có ảnh hoặc log miễn toàn bộ mục 1 này (trừ Hard Search Policy và UI CDP).

1. Đọc `PROJECT.md`, `agents/stacks/<stack>.md` (hoặc `.ai-rules/`, `doc/architecture/engineering/*`), `PROJECT-NOTES.md`, `notes/inbox/`, `BOARD.md` và Task Card. Khi UC có bản cũ/mới, chạy `python3 ~/Documents/agent-base/scripts/doc-preflight.py --root . --uc <UC>` (`agents/protocols/source-precedence.md`).
2. **Tri thức, Skill & Google Docs**: Tra `knowledge.py query|query-skill|query-api -q "<từ khóa>" --role <vai>` và đọc `SKILL.md` khớp việc; với `docs.google.com` bắt buộc dùng `scripts/gdoc-tool.py`.
3. **Hard Search Policy (CẤM `grep`/`egrep`/`rg`/`find`/`cat`)**:
   - **Ngoại lệ duy nhất**: `grep`/`rg` không đệ quy trên đúng 1 file `.md`, `.txt` hoặc `.log` (không phải file tên gợi bí mật), và `grep` lọc stdout qua pipe. Mã nguồn, file cấu hình và thư mục vẫn cấm.
   - **Fast-Path Ceiling = 1 call**: Tìm thấy file là dừng ngay; không ra kết quả thì DỪNG HỎI. Dùng **Single-Anchor** đặc hiệu ($\ge 8$ ký tự, mã lỗi, nhãn UI, tên method/enum); cấm từ chung (`order`, `status`, `user`, `id`). Cấm `ls -R`, `tree`, `find .`, `git grep`, cascade read theo `import`.
   - **Đúng công cụ**: Symbol/API ở root dùng MCP `xerj_def`/`xerj_search` (luôn truyền `prefix` dự án, vd `gdt`, `agentbase`, `tiktok`) hoặc `graphify`; file đã biết dùng `read_file` kèm line range; chuỗi UI/i18n hoặc worktree dùng `python3 ~/Documents/agent-base/scripts/safe-search.py -q "<chuỗi>" -d <dir>` + `read_file`. Ghi `Tra cứu mã nguồn (XERJ/AST): PASS` vào Handoff Note.
4. **Frontend/UI**: Kiểm thử trình duyệt (Playwright/CDP), ghi `Xác minh giao diện (CDP/Browser): PASS` + `Console errors: 0` vào Handoff Note.

Chưa rõ thì hỏi, không có nguồn không khẳng định.

## 2–3. Cỡ việc & Vai trò

| Cỡ | Ví dụ | Ai làm | Bắt buộc |
|---|---|---|---|
| nhỏ | fix bug, sửa chữ, một chức năng độc lập, có ảnh/log | 1 Agent (Dev mặc định) | Fast-Path (< 5 phút): anchor → test tái hiện → sửa code → test xanh → diff |
| vừa | thêm chức năng nhỏ | 1 Agent chính + Reviewer/QA khi cần | Task card đầy đủ, `AC-xx` checklist |
| lớn | tính năng mới, nhiều service | Đội theo `full-workflow.md` | Toàn bộ quy trình & Gate 2 |

Tự nâng lên từ "vừa" khi đụng file chung, đổi API/DB, bảo mật hoặc ảnh hưởng từ 2 chức năng trở lên; không chắc có đụng phần dùng chung hay không thì tính là "vừa". Chi tiết vai trò: `agents/protocols/full-workflow.md` §3.

## 4. Quy định sửa file, Worktree và Git

- **Phạm vi & Công cụ**: Sửa đúng `scope_edit`, tránh `scope_deny`. Làm trong worktree ngoài workspace (`worktree-manager.py` / `task-branch.py`). Trước khi sửa tạo checkpoint `task-checkpoint.py create --task <T-xx>`. Lệnh dài chạy qua `safe-exec.py -c "<lệnh>"`. Sửa file bằng `Edit`/`Write` (cấm inline heredoc, `sed`, `perl`); tuân thủ `agents/stacks/<stack>.md` (không unused import, không FQN nội tuyến, dùng `enum` thay magic String).
- **i18n Scope Boundary**: Khi bọc i18n thông báo sẵn có, GIỮ NGUYÊN 100% điều kiện, số nhánh lỗi và fallback cũ; cấm tự thêm nhánh kiểm tra mới.
- **Lệnh Git**: Tự chạy lệnh xem (`status`, `diff`, `log`, `show`, `blame`, `ls-files`, `rev-parse`, `merge-base`) và lệnh nhánh cá nhân (`checkout`/`switch`, `branch`, `fetch`, `pull`, `merge`, `rebase`, `restore`, `stash`, `cherry-pick`, `revert`, `rm`, `mv`, `worktree`, `tag` mới). `add <path>`, `commit`, `push` nhánh cá nhân **chỉ khi người dùng yêu cầu rõ**. **Luôn cấm**: `reset`, `clean`, `add -A`/`.`/`-f`, `commit --amend`, push ép hoặc push vào `main`/`develop`/`release/*`, xóa nhánh/tag, `stash drop`/`clear`, viết lại lịch sử, `config`, `remote`, `init`, `clone`, `--no-verify`.
- **Anti-Hallucination Diff Gate**: Trước khi báo xong, rà `git diff` để chắc không thêm dependency lạ, không xóa nhầm điều kiện biên, và mọi symbol/import mới đều tồn tại thật.
- **Sau khi sửa & Cấm tuyệt đối**: Chạy test, lint và `verify-gate.py run`. Cấm sửa `.env`/bí mật, `AGENTS.md`, `agents/roles/`, `docs/source/`, file sinh tự động, package/lockfile ngoài chỉ định; `websearch`/`webfetch` chỉ `researcher` dùng; `AGENTS.md` thắng `Skill` khi mâu thuẫn.

## 5–14. Task Card, Giao tiếp, Rủi ro & Merge Gate

- **Task card & Giao tiếp**: Từ cỡ "vừa" dùng card YAML + `- [ ] AC-xx` (`todo → doing → review → done | blocked`); mô tả *As-Is / To-Be / Solution* bằng ngôn ngữ nghiệp vụ thuần chữ (cấm đưa tên file, class, method, code snippet vào card). Việc nhỏ ghi `tasks/quick-log.md`. Mọi câu trả lời mở đầu bằng `> <EMOJI> **[<ROLE>] <TÊN>** · *<NHIỆM VỤ>*` (`agents/protocols/message.md`). Chỉ tạo Handoff Note (`notes/inbox/`) khi có bẫy/quyết định cần chuyển giao; cấm sửa trực tiếp `PROJECT-NOTES.md` (chỉ `writer` gộp).
- **Tài liệu & Rủi ro (`agents/protocols/risk-gate.md`)**: Giữ nguyên `docs/source/`, phân tích lệch ở `docs/analysis/`. Việc có nguy cơ mất code/dữ liệu/migration/xóa $\ge 10$ file phải lập `docs/risk/RK-<n>.md` (`PENDING`) và chờ người dùng duyệt rõ số phiếu (`Risk-Approved: RK-<n>`).
- **GitFlow, Merge & Launch**: Nhánh `<type>/<ticket>-<mô-tả>`, commit `<type>(scope): <tóm tắt>` ($\le 72$ ký tự). Trước MR chạy `merge-gate.py --branch <nhánh> --card <card> --base develop`; trước khi mở traffic Production chạy `launch-gate.py --card <card>`. Lỗi 2 lần liên tiếp báo nâng tầng model (`agents/models.txt`).

## 15–23. Tra cứu Protocol & Cổng Tự động (Mở đúng file khi chạm việc)

| Mục | Chủ đề | Tài liệu / Script bắt buộc |
|---|---|---|
| 15 | Phản biện & Frontend (RSC/store/compound) | `agents/protocols/challenger.md`, `agents/knowledge/frontend-patterns.md` |
| 16 | Subtasks Scrum & `Plan Approved` (task vừa/lớn) | `agents/protocols/full-workflow.md` §16 (subagent $\le 8\text{–}10$ bước, tóm tắt 3 dòng) |
| 17 | Chọn & chứng minh Skill | `scripts/skill-router.py`, `scripts/skill-adherence-check.py` (ghi `file:dòng`) |
| 18 | Chu trình 5 bước TDD/ATDD, Excel 14 sheets & Gate 2 | `agents/protocols/task-execution-cycle.md` |
| 19 | Ngân sách Context (Lead $\le 50\text{k}$, Sub $\le 30\text{k}$, compact $\ge 75\%$) | `agents/protocols/context-budget.md` |
| 20 | Tự kích hoạt tri thức `/learn` & phản xạ harness | `agents/protocols/lesson-learned.md`, `scripts/knowledge.py learn`, `scripts/harness-reflect.py` |
| 21 | Sơ đồ JSON-first → `.drawio` & `.png` (cấm XML tay / Mermaid thô) | `agents/knowledge/diagrams/quy-trinh-ve-so-do-bang-json.md`, `scripts/ve-so-do.py` |
| 22 | Cổng kiểm hợp nhất trước khi báo xong / MR | `scripts/verify-gate.py run` (`hard-check`, `glossary-check`, `code-craft`, `liquibase-guard`, `task-gate`...) |
| 23 | Launch Readiness 80/20 & `AGENTIC VALIDATION PROOF` | `agents/protocols/launch-readiness.md`, `scripts/launch-gate.py` |

## 24. Vừa Làm Vừa Học Chuẩn Thực Chiến (4C/ID + Active Recall — Mặc định Git: OFF)

- **Công tắc**: `scripts/learning-mode.py on|off|status|due [--global]`. Chỉ áp dụng khi bật `.local/learning-mode.json` hoặc đã cài Global Rule; **TẮT HẲN** với hỏi đáp thường, thao tác lặp lại hoặc `"bỏ qua góc học"`.
- **Cách làm**: theo Global Rule đang nạp. Nếu phiên chỉ bật local và không thấy Global Rule, đọc `RULE_BODY` trong `scripts/learning-mode.py` trước khi áp dụng.
