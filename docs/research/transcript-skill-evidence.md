# Bằng chứng thực nghiệm về gọi Skill, đọc `SKILL.md` và lỗi Subagent từ 60 transcript Claude Code

Ngày: 2026-12-26        Người viết: researcher        Xem lại vào: 2027-03-26

## Câu hỏi
Trong các phiên Claude Code gần đây của `agent-base` và `gdt-workspace`, agent đã gọi công cụ `Skill`, đọc trực tiếp `SKILL.md`, gặp lỗi phân quyền ở subagent, và bỏ qua skill phù hợp với tần suất và nguyên nhân cụ thể nào?

## Kết luận ngắn
Trên **60 transcript `.jsonl` gần nhất** (`2026-12-01` đến `2026-12-26`, tổng **4.350 tool calls**), công cụ `Skill` chỉ được gọi **4 lần (`0,09%`)** — toàn bộ ở main session (`0/537` ở subagent). Nguyên nhân gốc không phải mô hình "lười" đơn thuần, mà là chuỗi lỗi cấu hình có bằng chứng trực tiếp trong log: allowlist `tools:` của subagent bỏ sót `Skill` và `mcp__xerj__*` (mới được vá trong working tree ngày `2026-12-26 22:04`), `skill_listing` phình lên ~29 KB (~200+ skill) khiến mô tả skill dự án bị cắt cụt còn 2–3 từ, skill toàn cục tại `~/.claude/skills/` đè skill dự án (`archify`), và 5 skill (trong đó có `wayfinder` bắt buộc của `lead`) đặt `disable-model-invocation: true`.

---

## Phạm vi mẫu & Phương pháp đo
- **Nguồn dữ liệu (chỉ đọc):**
  - `~/.claude/projects/-Users-ducnvh-Documents-agent-base/`: **29 file `.jsonl`** (`7` main + `22` subagent, từ `2026-12-01 14:36` đến `2026-12-26 22:20`).
  - `~/.claude/projects/-Users-ducnvh-Documents-gdt-workspace/`: **31 file `.jsonl`** (`28` main + `3` subagent, từ `2026-12-01` đến `2026-12-26 22:19`; lưu ý các file cũ hơn trong thư mục này bị chạm `mtime` đồng loạt về `Dec 18 14:29`, nên đã lọc theo timestamp thực tế bên trong JSONL).
  - **Tổng mẫu chính:** **60 file `.jsonl`** (`35` main, `25` subagent; `59` file có tool call và `1` file không có tool call là `19ee4940-7571-4d33-aa95-d14e68e21e14.jsonl`).
  - **Dữ liệu bổ trợ ngoài `N = 60`:** Phiên `fb398129-5305-49de-ab07-d68c7684dbfb.jsonl` (`2026-12-01 09:04`) và các subagent của nó trong `agent-base` được trích riêng làm bằng chứng bổ trợ cho lỗi `mcp__xerj__*` ở subagent, không gộp vào mẫu số `4.350`.

---

## 1. Tổng số Tool Calls vs số lần gọi `Skill`

| Chỉ số (`N = 60` file) | Tổng | Main (`isSidechain: false`) | Subagent (`isSidechain: true`) | `agent-base` (29 file) | `gdt-workspace` (31 file) |
|---|---:|---:|---:|---:|---:|
| **Tổng tool calls** | **4.350** | **3.813** (`87,66%`) | **537** (`12,34%`) | **1.110** (`582` main / `528` sub) | **3.240** (`3.231` main / `9` sub) |
| **Gọi tool `Skill`** | **4** (`0,09%`) | **4** (`0,10%`) | **0** (`0,00%`) | **1** | **3** |
| **Gọi `mcp__xerj__*`** | **8** (`0,18%`) | **8** | **0** (`0,00%`) | **0** | **8** |
| **Gọi `Agent` (spawn subagent)** | **29** | — | — | — | — |

### Danh sách toàn bộ 4 lần gọi `Skill` (kèm `filename:line`)
1. `.../agent-base/97613c5c-2fe6-444c-a20f-e16153bcd10e.jsonl:1206` — Main session, `skill: "claude-in-chrome"` (nạp `bundled:claude-in-chrome` thành công ở dòng `1210`).
2. `.../gdt-workspace/4eee8c5e-20ff-4779-900d-e135e042d5be.jsonl:29` — Main session, `skill: "skilltester"` (nạp `/Users/ducnvh/.claude/skills/skilltester` thành công ở dòng `31`).
3. `.../gdt-workspace/4eee8c5e-20ff-4779-900d-e135e042d5be.jsonl:3799` — Main session, `skill: "archify"` (**nạp nhầm bản toàn cục** `/Users/ducnvh/.claude/skills/archify` ở dòng `3801` thay vì skill vẽ sơ đồ của workspace).
4. `.../gdt-workspace/1f44d276-60b5-42db-923c-d63bcdaf0ae8.jsonl:386` — Main session, `skill: "testlink-qa-writing"` (nạp `worktrees/ws-acct-frontend-uc04-generic/.claude/skills/testlink-qa-writing` thành công ở dòng `388`).

---

## 2. Số lần `Read` trực tiếp `SKILL.md` (Main session vs Subagent)

- **Tổng số lần `Read` file `SKILL.md`:** **17 lần** trên **13 skill khác nhau** — **100% nằm trong `agent-base`**, **0 lần trong `gdt-workspace`**.
  - *(Loại trừ 1 lần `Read` `docs/research/toi-uu-agent-va-skill.md` ở `97613c5c...:1960` và 2 lần `Write`/`Edit` file `SKILL.md` tại `97613c5c...:4310` và `agent-ae5e63bc5c790f4b2.jsonl:58` vì đây là thao tác sửa/tạo skill, không phải đọc để thực thi).*
- **Phân bổ Main vs Subagent:**
  - **Main session (`5` lần — 1 phiên kiểm toán framework):**
    - `97613c5c-2fe6-444c-a20f-e16153bcd10e.jsonl:2221` — `/Users/ducnvh/Documents/agent-base/profiles/gdt/skills/ve-so-do-gdt/SKILL.md`
    - `97613c5c-2fe6-444c-a20f-e16153bcd10e.jsonl:2647` — `/Users/ducnvh/Documents/agent-base/.agents/skills/ub-mode/SKILL.md`
    - `97613c5c-2fe6-444c-a20f-e16153bcd10e.jsonl:2649` — `/Users/ducnvh/Documents/agent-base/.claude/skills/ub-mode/SKILL.md`
    - `97613c5c-2fe6-444c-a20f-e16153bcd10e.jsonl:3364` — `/Users/ducnvh/Documents/skill/repos/archify/archify/SKILL.md`
    - `97613c5c-2fe6-444c-a20f-e16153bcd10e.jsonl:4116` — `/Users/ducnvh/Documents/agent-base/.agents/skills/claude-orchestrator/SKILL.md`
  - **Subagent (`12` lần — qua 4 subagent, đều phục vụ kiểm toán/gỡ lỗi test framework):**
    - `97613c5c.../subagents/agent-ab628ebcedaea22b2.jsonl` (`researcher`, `isSidechain: true`): `:131` `systematic-debugging/SKILL.md`, `:133` `subagent-driven-development/SKILL.md`, `:135` `docker-patterns/SKILL.md`, `:137` `ub-mode/SKILL.md`, `:162` `ub-mode/SKILL.md` (**5 lần**).
    - `240c539d.../subagents/agent-a2ff422446d716164.jsonl` (`runner`, `isSidechain: true`): `:194` `ship-gdt/SKILL.md`, `:227` `testlink-qa-writing/SKILL.md`, `:246` `mentor-hoc-tap/SKILL.md` (**3 lần**).
    - `240c539d.../subagents/agent-ac6082b2c7f5a2abf.jsonl` (`dev`, `isSidechain: true`): `:60` `ship-gdt/SKILL.md`, `:61` `mentor-hoc-tap/SKILL.md`, `:84` `/Users/ducnvh/Documents/skill/humanizer/SKILL.md` (**3 lần**).
    - `44bdc817.../subagents/agent-ae5e63bc5c790f4b2.jsonl` (`dev`, `isSidechain: true`): `:51` `ship-gdt/SKILL.md` (**1 lần**, đọc trước khi sửa tên `/ship` -> `/ship-gdt` ở `:58`).

---

## 3. Lỗi và tắc nghẽn ở Subagent khi cần `Skill` hoặc `mcp__xerj__*`

Bằng chứng `toolLimits` ghi trực tiếp trong các transcript subagent trước thời điểm `2026-12-26 22:04` cho thấy **toàn bộ subagent tùy chỉnh đều bị cắt khỏi danh sách tool `Skill` và `mcp__xerj__*`**:

1. **Allowlist `toolLimits` của subagent thiếu `Skill` và `mcp__xerj__*`:**
   - Vai `dev` (`97613c5c.../subagents/agent-ac63264107a255b6f.jsonl`, `agent-af71311e83a942153.jsonl`, `0eb230f0.../agent-a5e8b30c410aedebb.jsonl`, `240c539d.../agent-a6c67985e5e27b1a1.jsonl:322`):
     `tools: ["Read","Glob","Edit","Write","Bash","SendMessage"]`, `disallowedTools: ["Grep","WebFetch","WebSearch"]`.
   - Vai `reviewer` (`0eb230f0.../subagents/agent-a724661496e50ef99.jsonl`, `agent-ae2725616abadb490.jsonl`):
     `tools: ["Read","Glob","Edit","Write","Bash","SendMessage"]`, `disallowedTools: ["Grep","WebFetch","WebSearch"]`.
   - Vai `runner` (`97613c5c.../subagents/agent-a0383560424bd73e1.jsonl`, `240c539d.../agent-a2ff422446d716164.jsonl`):
     `tools: ["Read","Glob","Bash","SendMessage"]`, `disallowedTools: ["Grep","Edit","Write","WebFetch","WebSearch"]`.
   - Vai `researcher` (`97613c5c.../subagents/agent-ab628ebcedaea22b2.jsonl`, `gdt-workspace/2698cc23.../subagents/agent-a4284a067ac778e73.jsonl`):
     `tools: ["Read","Glob","Edit","Write","Bash","WebFetch","WebSearch","SendMessage"]`, `disallowedTools: ["Grep"]`.
   - Nguyên nhân gốc ở tầng cấu hình: `agents/quyen-theo-vai.json` chỉ khai báo `Read,Glob,Edit,Write,Bash` (và `WebFetch,WebSearch` cho `researcher`), không có `Skill` hay `mcp__xerj__*`. Chỉ đến `2026-12-26 22:04` (thay đổi chưa commit trong `scripts/sync-adapters.py:700`), `sync-adapters.py` mới bổ sung `tools += ['Skill', 'mcp__xerj__xerj_search', 'mcp__xerj__xerj_def', 'mcp__xerj__xerj_map']` vào `.claude/agents/*.md` ở cả `agent-base` và `gdt-workspace`.

2. **Vòng lặp kẹt cứng giữa `security-hook.py` và thiếu `mcp__xerj__*`:**
   - Trong `240c539d.../subagents/agent-a6c67985e5e27b1a1.jsonl:33` và `:106` (`dev`), hook `security-hook.py` chặn `grep` với thông báo `-> BẮT BUỘC dùng MCP xerj_def, xerj_search`. Khi subagent cố gọi `xerj_search_placeholder_skip` ở dòng `:323`, Claude Code trả lỗi ở `:324`: `<tool_use_error>Error: No such tool available: xerj_search_placeholder_skip</tool_use_error>`.
   - Xác nhận lặp lại ở dữ liệu bổ trợ (`fb398129` ngày `2026-12-01`):
     - `fb398129.../subagents/agent-a660e6b13255815d0.jsonl:44` (chặn `git grep`) → `:54` lỗi `<tool_use_error>Error: No such tool available: mcp__xerj__xerj_search</tool_use_error>`.
     - `fb398129.../subagents/agent-a80208d6384269604.jsonl:21` (chặn `grep`) → `:37` lỗi `<tool_use_error>Error: No such tool available: xerj_search</tool_use_error>`.
     - `fb398129.../subagents/agent-aade765120351335f.jsonl:29` (chặn `grep`) → `:105` lỗi `<tool_use_error>Error: No such tool available: xerj_search</tool_use_error>`.

3. **Subagent bị chặn `Skill` phải tự đọc thủ công `SKILL.md` hoặc bỏ qua hoàn toàn:**
   - `97613c5c.../subagents/agent-ab628ebcedaea22b2.jsonl` (`researcher`) không có `Skill` trong `toolLimits`, nên phải gọi `Read` 5 lần trực tiếp lên `.agents/skills/*/SKILL.md` (`:131`, `:133`, `:135`, `:137`, `:162`).
   - `240c539d.../subagents/agent-ac6082b2c7f5a2abf.jsonl` (`dev`) tương tự, gọi `Read` 3 lần lên `SKILL.md` (`:60`, `:61`, `:84`).
   - Ngoài ra còn có **48+ lỗi hook vai/chính sách** ở subagent khi `runner`/`reviewer`/`researcher` bị `ep-quyen-theo-vai.py` chặn lệnh Bash ngoài whitelist (`0eb230f0.../agent-a724661496e50ef99.jsonl:44,49,61,72,83,162`, `97613c5c.../agent-ab628ebcedaea22b2.jsonl:68,93,95,97,99,110,112`, `efe90e7e.../agent-aff3e8289a05a965c.jsonl:18,30`).

---

## 4. Tác vụ khớp Skill sẵn có nhưng bị bỏ qua & Bằng chứng nguyên nhân

### Bảng các phiên khớp skill rõ rệt nhưng bỏ qua

| Nhóm việc & Skill tương ứng | Phiên & Vị trí (`filename:line`) | Việc agent đã làm thay vì gọi Skill | Bằng chứng nguyên nhân gốc |
|---|---|---|---|
| **Liquibase / DB Migration** (`liquibase-gdt`, `database-migrations`, `postgres-patterns`) | `14242bdc-f3e1-42c4-b62f-58522173f0bb.jsonl:332, 702, 3085, 3969, 4547` (`614` tools, `0` Skill); `1cd87df0-4ee6-41f1-9ae7-05a0d4816488.jsonl:594, 597, 600` (`118` tools, `0` Skill) | Sửa `changelog-v1.yaml`, `db.changelog-master.yaml`, viết `11.ecom-menu-order.sql`, `13.ecom-menu.sql`, `20261214.01-order-count-covering-indexes.sql`, phân tích index bảng `order` | Trong `skill_listing` của `14242bdc` (`:1130`, `:2133`, `:3132`) tổng dung lượng lên tới `29.120–29.469` ký tự (~200+ skill từ `~/.claude/skills/` + plugin `small-business:*`, `sales:*`, `legal:*`, `finance:*`...), ép mô tả `liquibase-gdt` thành `"Viết changeset…"` (`b8da36c1...:17`) và `database-migrations` thành `"Safe, reversible…"` (`14242bdc...:2133`). Global `~/.claude/skills/database-migrations` và `postgres-patterns` trùng tên với bản repo. |
| **TestLink & Chrome** (`testlink-happycase-gdt`, `testlink-qa-writing`, `claude-in-chrome`) | `b8da36c1-d116-4796-a436-e3ac865b5700.jsonl:59-111, 159-189, 403` (`44` tools, `0` Skill) | Gọi trực tiếp `mcp__testlink__*` (9 lần) và `ToolSearch` -> `mcp__claude-in-chrome__*` (17 lần) | (1) `gdt-workspace/.claude/skills/` chỉ có `testlink-happycase-gdt`, **không có `testlink-qa-writing`** (chỉ có trong worktree `ws-acct-frontend-uc04-generic`); (2) `b8da36c1...:17` cho thấy `testlink-happycase-gdt` bị cắt còn `"Viết test case,…"`; (3) `claude-in-chrome` ghi rõ `"Always invoke BEFORE attempting to use any mcp__claude-in-chrome__* tools"` nhưng model bỏ qua để gọi thẳng `ToolSearch`. |
| **Vẽ sơ đồ** (`ve-so-do-gdt`, `archify`, `diagram-design`) | `4eee8c5e-20ff-4779-900d-e135e042d5be.jsonl:3582, 3799-3801, 4523, 8818` (`1.251` tools) | Vẽ hàng loạt `UC-03-*.drawio/.png`, `MAN-*.png`, `HT-*.png`; chỉ gọi `Skill("archify")` 1 lần ở `:3799`, không gọi `ve-so-do-gdt` hay `diagram-design` | **Global shadowing:** `4eee8c5e...:3801` chứng minh `Skill("archify")` nạp `/Users/ducnvh/.claude/skills/archify` (HTML diagram compiler) thay vì bản repo (`.claude/skills/archify`, vốn khai báo `triggers:` nhưng bị Claude Code bỏ qua). Trên `b8da36c1...:17` cũng ghi nhận mô tả của bản global `archify` chiếm tới ~650 ký tự trong khi `ve-so-do-gdt` nằm cuối danh sách. |
| **REST API / Spring Boot** (`api-design`, `springboot-patterns`, `springboot-tdd`, `jpa-patterns`) | `141c864e-8590-4e57-9900-06cd8da26d5a.jsonl:914-952` (`139` tools, `0` Skill); `14242bdc...:869-901, 1581-1638` | Sửa `CheckTrungController.java`, `BlackListHnlController.java`, `OrderSourceController.java`, `OrderSpecifications.java`, `OrderAllocationControllerTest.java` | Cả 4 skill đều có symlink trùng tên trong `~/.claude/skills/` (`api-design`, `springboot-patterns`, `springboot-tdd`, `jpa-patterns` đều trỏ về `/Users/ducnvh/Documents/skill/*`) và bị cắt mô tả trong `skill_listing` thành `"REST API design…"`, `"Spring Boot…"`, `"Test-driven…"` (`b8da36c1...:17`). `java-coding-standards` chỉ tồn tại ở `~/.claude/skills/`, không có trong `.agents/skills/`. |
| **Gỡ lỗi hệ thống** (`systematic-debugging`, `investigate`, `diagnosing-bugs`) | `08ba3692-35e4-4606-b977-d4b898ba5f56.jsonl:10-217` (`18` tools); `0d283137-b178-467c-9d1b-3988a092b6b5.jsonl:10-113` (`8` tools); `039cc3e6-1606-4e4e-8762-e38bd7c62e28.jsonl:10-906` (`93` tools); `db55b6fc-a048-467a-a6d1-0be593fb2b32.jsonl:3-179` (`69` tools) | Phân tích stacktrace `JntExportBatchWorker`, `ObservationFilterChainDecorator`, lỗi phân quyền IAM, lỗi mapping `sortingCode` trực tiếp bằng `Bash`/`Read`/DB MCP | `systematic-debugging` bị cắt còn `"Use when encount…"`; `investigate` bị cắt còn `"Systematic root…"` (`b8da36c1...:17`); `~/.claude/skills/diagnosing-bugs` trùng vai trò bị cắt còn `"Diagnosis loop…"`. Model chọn điều tra thẳng (model skipping) thay vì gọi `Skill`. |
| **Lập kế hoạch Lead** (`wayfinder`) | `b8da36c1...:8`, `14242bdc...:7`, `141c864e...:9`, `08ba3692...:8`, `19ee4940...:8` | `SessionStart` tiêm bắt buộc `Skills bắt buộc: in-your-own-words, wayfinder` cho vai `lead` | `wayfinder/SKILL.md:4` (cả bản `.agents/skills/` lẫn `~/.claude/skills/wayfinder/SKILL.md:4`) đặt **`disable-model-invocation: true`**, khiến Claude Code loại hoàn toàn `wayfinder` khỏi `skill_listing` (`b8da36c1...:17` không có mục `wayfinder`). Tương tự với `retro`, `to-spec`, `to-tickets`, `i-have-adhd`. |

### Tổng hợp 5 nguyên nhân gốc đã kiểm chứng
1. **Allowlist subagent thiếu `Skill` và `mcp__xerj__*` (đã sửa một phần ngày 26/12/2026):** `agents/quyen-theo-vai.json` không khai báo `Skill` hay `mcp__xerj__*`, nên trước `22:04 26/12` mọi subagent trong `.claude/agents/*.md` bị tước 2 nhóm công cụ này (`toolLimits` trong JSONL xác nhận `0/537` subagent tool call dùng `Skill` hoặc `mcp__xerj__*`).
2. **Skill listing phình to (~29 KB) làm cắt cụt mô tả skill dự án:** Sự có mặt của ~50 skill toàn cục + >150 skill plugin (`small-business`, `sales`, `legal`, `finance`, `bio-research`, `human-resources`, `marketing`...) đẩy `skill_listing` lên `29.120–29.624` ký tự (`14242bdc...:1130`, `97613c5c...:1315`), khiến Claude Code cắt mô tả các skill cốt lõi như `liquibase-gdt`, `api-design`, `springboot-patterns`, `systematic-debugging`, `testlink-happycase-gdt` xuống còn 2–3 từ (`…`).
3. **Global skill shadowing tại `~/.claude/skills/`:** Các symlink cá nhân (từ `~/Documents/skill/`) trùng tên và ghi đè bản dự án — được chứng minh trực tiếp khi `Skill("archify")` ở `4eee8c5e...:3801` nạp `/Users/ducnvh/.claude/skills/archify` (đã được dời vào `~/.claude/skills/.trash/` lúc `2026-12-26 12:24`). Hàng loạt skill khác (`api-design`, `database-migrations`, `diagram-design`, `jpa-patterns`, `postgres-patterns`, `springboot-patterns`, `springboot-tdd`, `verification-loop`...) vẫn đang có symlink trong `~/.claude/skills/`.
4. **`disable-model-invocation: true` và `triggers:` không tương thích cơ chế Claude Code:** 5 skill (`i-have-adhd`, `retro`, `to-spec`, `to-tickets`, `wayfinder`) đặt `disable-model-invocation: true`, làm biến mất khỏi `skill_listing` ngay cả khi `SessionStart` bắt `lead` phải dùng `wayfinder`. Ít nhất 9 skill (`archify`, `archify-review`, `browse`, `careful`, `claude-orchestrator`, `codebase-map`, `cso`, `devex-review`, `feature-map`) khai báo `triggers:` trong frontmatter, nhưng Claude Code không dựa vào trường này mà chỉ phát `skill_listing` dựa trên `description`.
5. **Model bỏ qua skill khi có tool trực tiếp (model skipping) & thiếu cài đặt ở `.claude/settings.json`:** Ngay cả khi mô tả không bị cắt (`claude-in-chrome` ở `b8da36c1...:17` ghi rõ `"Always invoke BEFORE attempting to use any mcp__claude-in-chrome__* tools"`), model vẫn gọi thẳng `ToolSearch` + MCP (`b8da36c1...:159-189`, `4eee8c5e` dùng chrome-in-chrome nhiều lượt). Đồng thời cả `agent-base/.claude/settings.json` lẫn `gdt-workspace/.claude/settings.json` đều chưa đưa `"Skill"` vào `permissions.allow`.

## Chưa xác minh
- Không kiểm chứng `scripts/sync-adapters.py` mới sửa ở `22:04 26/12` khi chạy thật trên subagent Claude Code sau thời điểm thu thập log (`22:20 26/12`), vì các transcript mới nhất đều phát sinh trước thay đổi này.
- Không kiểm tra nội dung các file `.jsonl` cũ hơn trong `gdt-workspace` thuộc tháng 8–11/2026 (dù `mtime` là `Dec 18 14:29`).
- Không đọc nội dung các thư mục trong `~/.claude/skills/.trash/` để tránh giả định chi tiết đã bị xóa.

## Nguồn
- Transcripts trong `~/.claude/projects/-Users-ducnvh-Documents-agent-base/*.jsonl` và `*/subagents/*.jsonl` (`29` file mẫu chính + `fb398129` bổ trợ) — đọc ngày 2026-12-26.
- Transcripts trong `~/.claude/projects/-Users-ducnvh-Documents-gdt-workspace/*.jsonl` và `*/subagents/*.jsonl` (`31` file mẫu chính) — đọc ngày 2026-12-26.
- Cấu hình repo & global tại thời điểm đọc (2026-12-26): `.claude/agents/*.md`, `agents/quyen-theo-vai.json`, `scripts/sync-adapters.py`, `.claude/settings.json`, `gdt-workspace/.claude/settings.json`, `.agents/skills/*/SKILL.md`, `profiles/gdt/skills/*/SKILL.md`, `~/.claude/skills/`.
