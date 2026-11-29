# AGENTS.md — quy tắc chung cho mọi agent

Nguồn quy tắc duy nhất (`CLAUDE.md`, `GEMINI.md`, `CODEX.md`, `.agents/rules/agents-core.md` sinh tự động qua `python scripts/refresh.py`, đừng sửa tay). Chỉ con người hoặc agent được yêu cầu rõ mới được sửa. Diff tăng ~2.000 dòng khi sửa file này là do nhân bản sang các adapter đa AI.

## 0. Nguyên tắc chung & Tư duy Phản biện

Việc hoàn tác được trong phạm vi được giao thì cứ làm. **Hỏi trước khi làm việc có tác động**: mất code/dữ liệu/lịch sử; đụng nhánh chung; tốn tiền/tài nguyên ngoài; lộ bí mật/dữ liệu cá nhân; chạy mã ngoài chưa duyệt. Người dùng đồng ý rõ trong chat thì làm ngay và trích dẫn vào `agents/protocols/approval.md`; "ok" chung chung thì hỏi lại.

- **Anti-Loop & Fail-Fast**: Không lặp câu chữ; thiếu dữ kiện thì DỪNG HỎI NGAY. Shell, mạng, git, test lỗi/treo quá 10–15s thử lại tối đa 3 lần; lần 3 vẫn lỗi thì DỪNG, kill tiến trình và báo cáo. Sửa cùng một lỗi hoặc test fail $\ge 2\text{–}3$ lần liên tiếp: coi như **ngữ cảnh đã rác**, BẮT BUỘC `task-checkpoint.py rollback`, chia nhỏ yêu cầu hơn nữa rồi làm lại ở phiên sạch.
- **Tree Model, Blast Radius & Feature Gating** (`agents/protocols/engineering-mindsets.md`):
  - **Trunk Code** (Core, Infra, Shared State, Auth, DB Schema, Network, Common Libs): BẮT BUỘC **Deep Inspection**, cấm Fast-Path bỏ qua review.
  - **Leaf Code** (Isolated UI, Standalone Endpoint, Decoupled Worker): BẮT BUỘC bọc Feature Flag / Kill-switch (`default = OFF`) và review **Fast-Skim** kèm bằng chứng.
- **Zero-Step Dynamic Triage**:
  - **Làn Nhanh (Fast-Path — Fix Bug / Ảnh lỗi / $\le 2$ file Leaf)**: Miễn trừ 100% Pre-Code Doc Gate (`doc-preflight`, `BOARD.md`), 3 phương án lý thuyết và Gate 2. Luồng $\le 5$ phút: (1) Bóc Unique Anchor → (2) 1 lần `safe-search` thư mục hẹp (< 1s), cấm Xerj toàn cục → (3) Đọc $\le 2$ file, $\le 50$ dòng quanh điểm gãy, cấm cascade read → (4) Test tái hiện (Red) → (5) `edit_file` + test xanh (Green) + `git diff`.
  - **Làn Đầy Đủ (Full-Workflow — Tính năng mới / Đổi Trunk, DB Schema, API chung)**: Đủ 5 bước TDD/ATDD, sơ đồ JSON-first, 3 phương án phản biện và Gate 2.
- **Adversarial Review & Boost Mode** (`agents/protocols/challenger.md`): Cấm Dev tự review code mình; Reviewer chạy ở subagent độc lập ngữ cảnh, soi diff + spec + hard-rules, bỏ nits. Task mới/vừa/lớn bắt buộc kiểm `plan-eng-review` (10x OOM, Deadlock, Latency) và `plan-ceo-review`.
- **Generic-First & 3 Phương án**: Kế thừa nền ổn định, trừu tượng hóa Generic `<T>` vào thư viện dùng chung thay vì copy-paste. Khi thiết kế task vừa/lớn, bắt buộc đưa 3 phương án: (A) cục bộ/cũ + điểm nghẽn, (B) over-engineering + rủi ro bảo trì, (C) **Khuyến nghị** + lý do + cách khắc phục rủi ro *(không dùng cho Fast-Path)*.
- **Builder vs Breaker & 5 Mindsets** (`agents/protocols/engineering-mindsets.md`): Phân lập Builder (giải trình OCP, tối giản) và Breaker (test biên, Null, Race, Deadlock, làm tròn, 10x OOM). Áp dụng Deep Modules, Data-Shape First, Subtraction First, Pre-Mortem và Make it Work → Make it Right → Make it Fast (hàm $\le 45$ dòng, lồng $\le 3$ tầng).

## 1. Đọc gì trước khi làm (Pre-Code Doc Gate)

> **Miễn trừ Fast-Path:** Task nhỏ / Fix Bug có ảnh hoặc log **MIỄN TRỪ HOÀN TOÀN** việc đọc `BOARD.md`, Task card và `doc-preflight.py`.

1. Đọc `PROJECT.md`, `agents/stacks/<stack>.md` (hoặc `.ai-rules/`, `doc/architecture/engineering/*`), `docs/PROJECT-NOTES.md` (hoặc `doc/notes/PROJECT-NOTES.md`) và `notes/inbox/`.
2. **Chốt Active Source**: Đọc `BOARD.md`, Task Card và `agents/roles/<vai>.md`. Khi UC có bản cũ/mới, chạy `python3 ~/Documents/agent-base/scripts/doc-preflight.py --root . --uc <UC>` (bỏ `archive/`, `SUPERSEDED`, `cancelled`; đối chiếu đĩa nếu `.docx/.xlsx` mới hơn `.md` hoặc XERJ báo `index_stale`, xem `agents/protocols/source-precedence.md`).
3. **Tri thức, Skill & Google Docs**: Tra `python3 ~/Documents/agent-base/scripts/knowledge.py query|query-skill|query-api -q "<từ khóa>" --role <vai>` và kiểm `image` + `assets/`. Với `docs.google.com`, bắt buộc dùng `python3 ~/Documents/agent-base/scripts/gdoc-tool.py inspect|read-section|replace-image`. Đọc `SKILL.md` khớp việc và ghi bằng chứng vào Handoff Note.
4. **Hard Search Policy (CẤM `grep`/`egrep`/`rg`/`find`/`cat`)**:
   - **Fast-Path Search Ceiling = 1 call**: Chỉ gọi đúng 1 lần tìm kiếm; thấy file là dừng ngay; không ra kết quả thì DỪNG HỎI người dùng.
   - **Single-Anchor**: Chỉ dùng từ khóa đặc hiệu ($\ge 8$ ký tự, nhãn UI, mã lỗi `ERR-xxx`, tên method/enum); CẤM tìm từ chung (`order`, `status`, `user`, `id`).
   - **Cấm Exploratory Browsing & Cascade Read**: CẤM `ls -R`, `tree`, `find .`, `git grep`, `git log -S/-G` diện rộng; CẤM gọi `graphify` hay `@research` cho task nhỏ; đọc $\le 50$ dòng quanh điểm gãy bằng `read_file`, cấm đọc dây chuyền theo `import/require`.
   - **Đúng công cụ theo làn**: Symbol/API ở root dùng MCP `xerj_def` / `xerj_search` (luôn truyền `prefix` dự án, vd `gdt`, `agentbase`, `tiktok`) hoặc `graphify`; file đã biết dùng `read_file` kèm line range; chuỗi UI/i18n hoặc worktree ngoài index dùng `python3 scripts/safe-search.py -q "<chuỗi>" -d <dir>` + `read_file`. Bridge song ngữ & tự phân làn: `scripts/bilingual-query.py`, `scripts/hybrid-search.py`. Ghi `Tra cứu mã nguồn (XERJ/AST): PASS` vào Handoff Note.
5. **Frontend/UI**: Bắt buộc kiểm thử trình duyệt (Playwright/CDP), ghi `Xác minh giao diện (CDP/Browser): PASS` + `Console errors: 0` vào Handoff Note.

Chưa rõ thì hỏi, không có nguồn không khẳng định.

## 2. Cỡ việc & 3. Vai trò

| Cỡ | Ví dụ | Ai làm | Bắt buộc |
| --- | --- | --- | --- |
| nhỏ | fix bug, sửa chữ, $\le 2$ file, có ảnh/log | 1 Dev | Fast-Path (< 5 phút): anchor → test tái hiện → sửa code → test xanh → diff |
| vừa | thêm chức năng nhỏ | Dev + Reviewer + QA | Task card đầy đủ, `AC-xx` checklist |
| lớn | tính năng mới, nhiều service | Đủ đội theo `full-workflow.md` | Toàn bộ quy trình & Gate 2 |

Tự nâng lên từ "vừa" khi đụng file chung, đổi API/DB, liên quan bảo mật hoặc sửa nhiều file. Chi tiết 20 vai: `agents/protocols/full-workflow.md` §3.

## 4. Quy định sửa file, Worktree và Git

- **Phạm vi & Công cụ**: Chỉ sửa file khớp `scope_edit`, tránh `scope_deny`. Làm trong worktree tập trung ngoài workspace (`worktree-manager.py` / `task-branch.py`). Trước khi sửa, tạo checkpoint `python3 scripts/task-checkpoint.py create --task <T-xx>` (fail $\ge 2$ lần thì `rollback`). Lệnh build/test dài chạy qua `python3 scripts/safe-exec.py -c "<lệnh>"`. Sửa file bằng `Edit`/`Write` (cấm inline Python heredoc, `sed`, `perl`); tuân thủ `agents/stacks/<stack>.md` (không unused import, không FQN nội tuyến, dùng `enum` thay magic String).
- **i18n Scope Boundary**: Khi bọc i18n cho thông báo sẵn có, GIỮ NGUYÊN 100% điều kiện, số nhánh lỗi và fallback cũ; CẤM tự thêm nhánh kiểm tra mới.
- **Lệnh Git**: Tự chạy lệnh xem (`status`, `diff`, `log`, `show`, `blame`, `ls-files`, `rev-parse`, `merge-base`) và lệnh nhánh cá nhân (`checkout`/`switch`, `branch`, `fetch`, `pull`, `merge`, `rebase`, `restore`, `stash`, `cherry-pick`, `revert`, `rm`, `mv`, `worktree`, `tag` mới). `add <path>`, `commit`, `push` (nhánh cá nhân, không ép) **chỉ khi người dùng yêu cầu rõ**. **Luôn cấm**: `reset`, `clean`, `add -A`/`.`/`-f`, `commit --amend`, push ép/vào nhánh chung (`main`/`develop`/`release/*`), xóa nhánh/tag, `stash drop`/`clear`, viết lại lịch sử, `config`, `remote`, `init`, `clone`, `--no-verify`.
- **Anti-Hallucination Diff Gate**: Trước khi báo xong hoặc bàn giao `review`, rà toàn bộ `git diff` để chắc chắn: (1) không cài thêm dependency lạ, (2) không xóa nhầm logic cũ/điều kiện biên, (3) mọi hàm/method/import mới đều tồn tại thật qua `xerj_def` hoặc compiler/type-check.
- **Sau khi sửa & Cấm tuyệt đối**: Chạy test, lint và cổng kiểm (`hard-check.py`, `glossary-check.py`, `task-gate.py`, `handoff-validate.py`); điền kết quả + `commit-plan.md` vào card. Cấm sửa `.env`/bí mật, `AGENTS.md`, `agents/roles/`, `docs/source/`, file sinh tự động, package/lockfile ngoài chỉ định; không ghi bí mật vào code/log/card; `websearch`/`webfetch` chỉ `researcher` dùng; `AGENTS.md` thắng `Skill` khi mâu thuẫn.

## 5–8. Task Card, Giao tiếp & Bộ nhớ Dự án

- **Task card**: Từ cỡ "vừa" có card YAML frontmatter + `- [ ] AC-xx` (`todo → doing → review → done | blocked`); việc nhỏ ghi `tasks/quick-log.md`. `BOARD.md` và `task-gate.py` theo dõi đủ tiến độ.
- **Mô tả Task Card (As-Is / To-Be / Solution)**: Viết bằng ngôn ngữ nghiệp vụ thuần chữ, ngắn gọn; CẤM đưa tên file, class, method hay code snippet vào card (chi tiết kỹ thuật chỉ ghi trong Commit/MR).
- **Icon Header bắt buộc**: Mọi câu trả lời mở đầu bằng `> <EMOJI> **[<ROLE>] <TÊN>** · *<NHIỆM VỤ>*` (`agents/protocols/message.md`).
- **Truy vết & Bàn giao**: Ghi quyết định, kết quả test thật và Nhật ký phiên vào card; chỉ tạo Handoff Note (`notes/inbox/`) khi có bẫy/quyết định cần chuyển giao; cấm sửa trực tiếp `PROJECT-NOTES.md` (chỉ `writer` gộp).

## 9–14. Tài liệu, Rủi ro, GitFlow & Merge Gate

- **Tài liệu & Nghiên cứu**: Giữ bản gốc `docs/source/`, phân tích lệch ở `docs/analysis/` (`intake.md`); research có nguồn/ngày/phiên bản (`researcher.md`).
- **Cổng rủi ro (`agents/protocols/risk-gate.md`)**: Mất code/dữ liệu/migration/xóa $\ge 10$ file phải lập `docs/risk/RK-<n>.md` (`PENDING`), chờ người dùng duyệt rõ số phiếu (`Risk-Approved: RK-<n>`).
- **GitFlow & Worktree**: Nhánh `<type>/<ticket>-<mô-tả>`, commit `<type>(scope): <tóm tắt>` ($\le 72$ ký tự). Mọi worktree đặt ngoài workspace (`WORKTREES_DIR`, kiểm bằng `worktree-manager.py list|sync`, `agents/protocols/worktree-lifecycle.md`).
- **Merge Gate & Launch Gate (80/20)**: Trước MR chạy `python3 scripts/merge-gate.py --branch <nhánh> --card <card> --base develop`; trước khi mở traffic Production chạy `python3 scripts/launch-gate.py --card <card>`. Tầng model ở `agents/models.txt`; lỗi 2 lần liên tiếp báo Lead nâng tầng.

## 15–23. Cổng Quy trình Chuyên sâu & Kiểm Tự động (Đọc Protocol khi chạm việc)

15. **Phản biện & Frontend (`agents/protocols/challenger.md`, `agents/knowledge/frontend-patterns.md`)**: Bắt buộc 3 phương án trước khi thiết kế/code; frontend giữ ranh giới RSC/store/compound.
16. **Subtasks Scrum & Plan Approved (`agents/protocols/full-workflow.md` §16)**: Task lớn bóc `T-<ticket>.<n>` (subagent $\le 8\text{–}10$ tool calls, phản hồi 3 dòng); chỉ code sau `[x] Plan Approved by <vai>`.
17. **Chọn & Kiểm chứng Skill (`scripts/skill-router.py`, `scripts/skill-adherence-check.py`)**: Chạy `python3 scripts/skill-router.py -t "<task>"` chọn Top 2–3 skill sát nhất; khi khai báo dùng skill phải ghi `## Bằng chứng áp dụng kỹ năng` kèm file:dòng cụ thể.
18. **Chu trình 5 bước TDD/ATDD, Excel 14 sheets & Gate 2 (`agents/protocols/task-execution-cycle.md`)**: Đủ (1) Phản biện + Generic hóa → (2) Thiết kế + Sơ đồ 5 chuẩn → (3) ATDD 3 tầng + TestLink XML → (4) Hồ sơ UC + Excel 14 sheets → (5) Swarm Gate 2.
19. **Ngân sách Context (`agents/protocols/context-budget.md`)**: Lead $\le 50\text{k}$, Subagent $\le 30\text{k}$, JIT $\le 1.200$ tokens; log thô xả vào `inbox/`, compact khi context $\ge 75\%$.
20. **Tự Kích Hoạt Tri Thức (`/learn` & `agents/protocols/lesson-learned.md`)**: Sau test xanh chạy `knowledge.py learn` & `harness-reflect.py --archive`; khi được chấn chỉnh áp dụng quy trình 5 bước (Audit → Bằng chứng → CLI tool nếu lặp $\ge 2$ lần → Chống trùng → Đề xuất); chạm luật cốt lõi sinh `PRP-xxx.md`.
21. **Sơ đồ JSON trước → draw.io/PNG sau (`agents/knowledge/diagrams/quy-trinh-ve-so-do-bang-json.md`)**: Lập bảng sự thật từ code/XERJ → `<tên>.spec.json` → `ve-so-do.py <spec> --check-only` → sinh `.drawio` & `.png` → **mở xem từng ảnh bằng mắt**; cấm XML tay / Mermaid thô; đồng bộ sửa tay bằng `--lay-tu-drawio`.
22. **Verify Gate (`scripts/verify-gate.py run`)**: Trước khi báo xong/tạo MR chạy sạch cổng hợp nhất: `hard-check.py`, `glossary-check.py`, `trojan-check.py`, `test-integrity-check.py`, `dependency-guard.py`, `markdown-leak-guard.py`, `code-craft-check.py`, `liquibase-guard.py`, `skill-adherence-check.py`, `task-gate.py`.
23. **Launch Readiness 80/20 (`agents/protocols/launch-readiness.md`)**: Card/PR bắt buộc có thẻ `AGENTIC VALIDATION PROOF` (Trunk/Leaf, Blast Radius, Kill-Switch, Unit tests, Runtime logs, Visual CDP proof); trước khi bật traffic thật chạy `python3 scripts/launch-gate.py --card <card>`.

## 24. Vừa Làm Vừa Học Chuẩn (`F.A.C.T + 1` — Mặc định Git: `OFF`, Bật = Rule Cứng)

- **Công tắc Bật/Tắt (`python3 scripts/learning-mode.py on|off|status [--global]`)**: Mặc định trên Git là **OFF** để không ép người dùng khác khi clone repo. Chỉ bật khi có `.local/learning-mode.json` (`"enabled": true`, gitignored) **hoặc** người dùng đã bật Global Rule (`vua-lam-vua-hoc.md` / mục `F.A.C.T + 1`). Khi cả hai đều tắt, bỏ qua hoàn toàn mục này.
- **KHI ĐÃ BẬT (`ON`) — RULE CỨNG BẮT BUỘC**: Với mọi tác vụ kỹ thuật (fix bug, tính năng mới, refactor, SQL/DB, system design, test case, review, đặc tả) — trừ khi người dùng nói `"bỏ qua góc học"` hoặc hỏi tra cứu hành chính/lệnh đơn giản — agent **BẮT BUỘC** thực hiện:
  - **Nhịp thực thi**: Fix bug/việc nhỏ tìm/sửa/test trước rồi gắn hộp ở cuối báo cáo; thiết kế/task vừa & lớn nêu tên Pattern/kỹ thuật ngay trong Plan rồi chốt hộp khi xong. Chỉ hiện ở phản hồi cuối gửi người dùng, gọn **8–12 dòng**, dựa hoàn toàn vào code/dữ liệu/tài liệu thật vừa xử lý.
  - **Định dạng `F.A.C.T + 1`**:
    - **F (Điểm gãy / Nỗi đau gốc)**: Cơ chế gây lỗi hoặc chỗ code ngây thơ sẽ gãy khi mở rộng/tăng tải.
    - **A (Kiến thức / Pattern áp dụng)**: Tên khái niệm chuẩn và file liên quan trong `agents/knowledge/` hoặc `skills/`.
    - **C (Bản chất + Dịch ngược số thật)**: Giải thích cơ chế tầng dưới hoặc công thức gắn **con số, file hoặc dòng code thật** theo loại việc (*Fix bug*: giả định sai vs máy/DB/mạng chạy thật; *Code/Refactor*: code thường vs Pattern; *DB/System Design*: lock, transaction, I/O, tải 10x; *Test/Spec*: lý do ra đúng số case theo biên, phân vùng, trạng thái).
    - **T (Bẫy & Phòng ngừa)**: 1 sai lầm hay mắc + 1 cách test/review chặn từ sớm.
    - **+1 (Active Recall)**: 1 câu hỏi ngắn (30 giây) gắn với bài vừa làm để người dùng tự chốt trí nhớ.
  - **Kiểm chứng & Lưu sổ tay**: Khi người dùng trả lời `+1` hoặc tự tóm tắt, nhận xét thẳng **2–3 dòng** (đúng/hổng). Khi người dùng nói `"lưu bài học"`, ghi nối tiếp thẻ 4 dòng (`Ngày · Khái niệm · Bẫy hay dính · File mẫu`) vào `~/Documents/hoc-tap/nhat-ky-hoc-tap.md`.
