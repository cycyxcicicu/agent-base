# Kế Hoạch Tổng Thể Nâng Cấp `agent-base`: Quyền, Script, Skill/Harness, Viết Tài Liệu, Vẽ Sơ Đồ & MCP

> **Phương án đã chốt:** **Phương án C** — Nâng cấp gọn nhẹ theo **6 đợt** đúng thứ tự nhân quả, **không đập đi sửa lại** cấu trúc đang chạy, giữ nguyên 100% tương thích với 5 dự án con.  
> **Nguồn đối soát:** Phân tích song song độc lập **Antigravity × Claude CLI** (`run_id: 20261227-020943-c4c9`, `sonnet`, `$0.67`, chế độ chỉ đọc) + kiểm đếm trực tiếp trên repo `agent-base`.

---

## 0. Nguyên tắc "Nâng cấp gọn, không đập đi làm lại" & Cơ chế phối hợp Claude CLI

1. **Một nguồn chân lý (Single Source of Truth):** Mọi thay đổi chỉ sửa tại nguồn gốc (`agents/quyen-theo-vai.json`, `agents/tool-catalog.json`, `stacks/`, `profiles/`, `.claude/rules/`, `scripts/`) → chạy `scripts/sync-adapters.py` để sinh đồng bộ, sau đó đẩy sang 5 dự án con bằng 1 lệnh (dự kiến mở rộng `agent_core/cli.py`: `ab sync projects`, đọc `projects.local.json` + `.agentbase/project.json`, **không** ghi đè `settings.local.json`).
2. **Không dời 110+ file trong `scripts/`** để không làm gãy đường dẫn hook đang cắm ở các dự án con (`${AGENT_BASE_DIR}/scripts/...`).
3. **2 điểm chốt bắt buộc có Claude CLI (`claude-runner.py --permission-mode plan`, chỉ đọc):**
   - **Mốc A (Trước khi sửa Trunk/Hook/Rule):** Đẩy danh sách file + thay đổi dự kiến cho Claude CLI phản biện thiết kế và dò rủi ro hồi quy trước khi viết code.
   - **Mốc B (Sau khi sửa xong & unittest xanh):** Gọi Claude CLI review `git diff` độc lập trước khi đóng mỗi đợt.
4. **Mọi thay đổi nới quyền phải đi kèm test đối kháng** (*ca phải chặn / ca phải qua*) trong `tests/test_adversarial_defense.py`, và tạo checkpoint bằng `scripts/task-checkpoint.py create` trước mỗi đợt.
5. **Research-First (Tra cứu chuẩn trước khi chốt quy trình/kiến trúc):** Khi thiết kế quy trình mới, gặp công nghệ lạ hoặc nâng cấp chuẩn kỹ thuật, giao subagent `researcher` (dùng `deep-research` / `xerj-hub` / tài liệu chính chủ) lập brief có trích dẫn trong `docs/research/`, đối soát với Claude CLI rồi mới chuẩn hóa vào `agents/knowledge/` và `.claude/rules/` — tránh tự chế quy trình theo cảm tính.

---

## 1. Đợt 1 — Sửa lỗi đo tri thức (`session_id=""`) & Nới lỏng quyền an toàn *(Ưu tiên cao nhất)*

> **Lý do làm đầu tiên:** Tuyệt đối **không** bật chặn cứng (`--mode tiered`) trước khi sửa xong lỗi `session_id=""`, nếu không hệ thống sẽ chặn oan cả khi agent đã đọc đủ tài liệu.

### 1.1 Sửa lỗi `session_id=""` ở `PostToolUse` & tách log unit test
- **Bằng chứng đo được:** Trong `.local/knowledge-usage.jsonl` (28 phiên, 429 mục đẩy), các bản ghi `post_read` / `post_skill` đều có `session_id=""` → khớp 0/429 mục, đồng thời log unit test đang ghi lẫn vào `.local/knowledge-usage.jsonl`.
- **File liên quan:** `scripts/chan-khi-chua-doc-goi.py` (dòng 377, 385, 772), `tests/test_chan_khi_chua_doc_goi.py`.
- **Checklist:**
  - [ ] Tái hiện thực tế khi gọi `Read` / `Skill` để kiểm tra payload `PostToolUse` truyền `session_id` hay `conversationId` ở key nào.
  - [x] Đồng bộ fallback `CLAUDE_CODE_SESSION_ID` giữa `UserPromptSubmit` (`knowledge-hook.py`), `PreToolUse` và `PostToolUse` (`chan-khi-chua-doc-goi.py`).
  - [x] Tách log của toàn bộ unit test sang `tmp_path` để `.local/knowledge-usage.jsonl` chỉ phản ánh phiên chạy thật.
- **AC:** Đọc 1 `SKILL.md` trong phiên thật → `.local/knowledge-usage.jsonl` ghi nhận `session_id` khác rỗng và khớp đúng với phiên đẩy tri thức.

### 1.2 Sửa glob deny `*rm *` gây chặn oan
- **Bằng chứng đo được:** Các mẫu `'*&&*rm *'`, `'*;*rm *'`, `'*|*rm *'` trong `scripts/sync-adapters.py` (dòng 139) → sinh ra `.claude/settings.json` (dòng 597–599) bắt nhầm cả các chuỗi bình thường chứa `confirm `, `perform `, `platform `, `transform `.
- **File liên quan:** `scripts/sync-adapters.py` (dòng 139), `.claude/settings.json` (sinh tự động), `scripts/security-hook.py`, `tests/test_adversarial_defense.py`.
- **Checklist:**
  - [x] Loại bỏ glob chuỗi con quá rộng ở `sync-adapters.py`; kiểm tra token lệnh độc lập trong `security-hook.py` (chỉ chặn `rm` khi đứng sau `;`, `&&`, `||`, `|` hoặc đầu lệnh).
  - [x] Chạy `python3 scripts/sync-adapters.py` cập nhật lại `.claude/settings.json`.
- **AC:** Lệnh chứa `confirm `, `perform `, `platform ` đi qua sạch; lệnh `echo a && rm -rf /tmp/x`, `ls; rm -f a` vẫn bị chặn cứng.

### 1.3 Nới lệnh chỉ-đọc an toàn & giữ cứng ranh giới bảo mật
- **Bằng chứng đo được:** Trong phiên chỉ đọc vừa qua, Claude CLI bị chặn 2 lần oan với `rg` trên 1 file đã biết và `python3 -c` chỉ đọc JSON.
- **File liên quan:** `scripts/security-hook.py`, `tests/test_adversarial_defense.py`.
- **Checklist:**
  - [x] Cho phép `rg` trên **1 file cụ thể không đệ quy** (cùng logic allowlist như `_is_safe_single_doc_grep`, vẫn chặn `.env*`, `-r`/`-rn` và quét cả thư mục).
  - [ ] Mở có kiểm soát cho `python3 -c` chỉ đọc JSON/text (chặn các từ khóa ghi/hệ thống/bí mật như `open(..., 'w')`, `unlink`, `rmtree`, `subprocess`, `os.system`, `.env`), hoặc chuẩn hóa dùng `jq` (đã có trong `base_read_allow`).
  - [ ] **Giữ cứng tuyệt đối (KHÔNG nới):** đọc `.env*`/bí mật, `rm -rf`, `DROP`, `git reset --hard`, `git push --force`, push nhánh chung (`main`/`develop`/`release/*`), `add/commit/push` vẫn `ask`, file chính sách và hook.
- **AC:** Đủ test đối kháng cho cả ca được phép và ca cấm.

### 1.4 Mở quyền tạo/sửa script riêng ở dự án con
- **Bằng chứng đo được:** `scripts/ep-quyen-theo-vai.py` (dòng 183–186) áp `downstream_edit_deny` từ `agents/quyen-theo-vai.json`, trong đó có `scripts/**`, khiến dev ở dự án con không tạo/sửa được script riêng của chính dự án đó.
- **File liên quan:** `scripts/ep-quyen-theo-vai.py` (dòng 183–186), `agents/quyen-theo-vai.json`, `agents/manifest.txt`.
- **Checklist:**
  - [x] Khi chạy ngoài hub `agent-base`, chỉ chặn sửa các file **thuộc danh sách hub đồng bộ sang** (đối chiếu `agents/manifest.txt` hoặc `.agent-base.json` `files`), thay vì chặn toàn bộ `scripts/**`.
  - [x] Cho phép `dev` ở dự án con tạo mới và chỉnh sửa script cục bộ của chính dự án con.
- **AC:** Ở dự án con, sửa `scripts/verify-gate.py` (file của hub) bị chặn, nhưng tạo/sửa `scripts/dong-bo-du-lieu.py` (file riêng dự án) được phép.

---

## 2. Đợt 2 — Script tự khám phá & Kích hoạt Skill / Harness đang "đắp chiếu"

### 2.1 Quy chuẩn 4 nơi đặt code/script lặp lại (không dời 110+ file cũ)
| Loại tác vụ / code | Nơi đặt chuẩn | Ghi chú |
|---|---|---|
| Script CLI dùng chung cho mọi dự án | `agent-base/scripts/` | Giữ nguyên 110+ file hiện có, không di chuyển |
| Script CLI riêng của 1 dự án cụ thể | `<du-an>/scripts/` | Không đưa về hub nếu mang nghiệp vụ riêng |
| Công cụ nhiều file / độc lập | `agent-base/tools/<nhom>/` | Đã tách sẵn `media/`, `diagrams/`, `evals/`, `dashboard/`, `qa/` |
| Logic Python dùng để `import` | `agent_core/<module>/` | Dùng chung cho `scripts/` và `tests/` |

### 2.2 Hợp nhất (`merge`) `tool-catalog.json` giữa hub và dự án con + resolve đường dẫn
- **Bằng chứng đo được:** `scripts/knowledge-hook.py` (dòng 404) dùng `next(...)` nên lấy `project_root/agents/tool-catalog.json` **HOẶC** `hub_root/agents/tool-catalog.json`. Dự án con tạo catalog riêng sẽ mất sạch 29 tool của hub; đồng thời `command_template` dạng `scripts/...` khi chạy ở dự án con cần trỏ đúng về `${AGENT_BASE_DIR}/scripts/...` nếu là tool của hub.
- **File liên quan:** `scripts/knowledge-hook.py` (dòng 404), `agents/tool-catalog.json`, `tests/test_do_goi_y.py`.
- **Checklist:**
  - [x] Sửa `knowledge-hook.py` để **gộp (merge)** `tool-catalog.json` của hub và dự án con (theo `id`, dự án con được quyền bổ sung hoặc ghi đè theo `id`).
  - [x] Tự động resolve đường dẫn chạy lệnh trong `command_template` cho tool thuộc hub khi đang đứng ở dự án con.
- **AC:** Dự án con có `agents/tool-catalog.json` riêng vẫn nhận được đầy đủ 29 tool của hub + tool riêng của dự án khi hook gợi ý.

### 2.3 Quy chuẩn đăng ký & test ratchet cho script mới
- **File liên quan:** `scripts/chinh-sach-check.py` (dòng 372), `agents/tool-catalog.json`.
- **Checklist:**
  - [ ] Giữ `tool-catalog.json` gọn (~25–40 công cụ mặt tiền hay dùng lại, không nhồi toàn bộ script nội bộ để tránh làm nhiễu gợi ý).
  - [ ] Bổ sung kiểm tra dạng *ratchet*: bất kỳ script CLI mới nào thêm vào `scripts/` sau mốc này phải có mục tương ứng trong `agents/tool-catalog.json` hoặc được khai báo rõ trong danh sách `internal` / helper.

### 2.4 Giải bài toán 56 Skill & Harness "tải về nhưng không dùng"
- **Bằng chứng đo được trực tiếp trên repo:**
  - `56/56` skill đã có trong `agents/bi-danh-skill.json`, `47/56` đã gán vào `agents/quyen-theo-vai.json`, nhưng **`0/56` được nối vào `.claude/rules/`**.
  - Trong 60 transcript Claude Code: 4.350 lượt gọi tool nhưng chỉ có `4` lần gọi `Skill` và `17` lần đọc `SKILL.md` — skill có hay đến mấy nhưng không gắn vào ngữ cảnh đường dẫn/tool thì agent sẽ bỏ qua.
- **Checklist phân tầng & kích hoạt (không cài thêm harness mới, chỉ khép vòng lặp cái đã có):**
  - [ ] Phân 56 skill thành **3 tầng rõ ràng**:
    1. **Tầng 1 — Core Active (~12–15 skill thực chiến):** Gắn trực tiếp vào `.claude/rules/` (path-scoped) và MCP Skill Guard để **tự ép kích hoạt đúng ngữ cảnh** không cần nhắc (`humanizer` + `in-your-own-words` khi sửa `docs/`, `springboot-patterns` + `jpa-patterns` khi sửa Java, `liquibase-gdt` khi sửa changelog, `testlink-qa-writing` khi gọi MCP TestLink, `systematic-debugging` khi debug...).
    2. **Tầng 2 — On-Demand:** Giữ trong `knowledge-hook.py` và `bi-danh-skill.json`, chỉ gợi ý khi trúng từ khóa mạnh.
    3. **Tầng 3 — Dormant / Tham khảo:** Các skill ít đụng hoặc đặc thù hẹp, tách khỏi bộ định tuyến mặc định để giảm nhiễu gợi ý.
  - [ ] Khép vòng lặp cho các **Harness đã có sẵn** trong repo ở đúng 3 điểm chạm (không tạo thêm framework rời):
    1. *Trước khi sửa:* `task-checkpoint.py` + `doc-preflight.py`.
    2. *Trong khi làm / Khi sai lặp $\ge 2$ lần:* `chan-khi-chua-doc-goi.py` + `harness-reflect.py`.
    3. *Trước khi báo xong:* `verify-gate.py run` + `evals/` (`do-chon-dung.py`).
- **AC:** Tầng 1 được nối vào `.claude/rules/` và kiểm chứng qua `evals/` không làm tăng nhiễu gợi ý.

---

## 3. Đợt 3 — Research-First, TDD (Test-First), Debug Lỗi Gốc & Ép Áp Dụng Pattern Chuẩn

> **Vấn đề hiện tại:** AI thường nhảy thẳng vào code hoặc chỉ viết 1–2 test happy-path; khi gặp lỗi hay vá triệu chứng; còn các Design Pattern & Engineering Pattern chuẩn (`Deep Module`, `Strategy`, `DTO tách Entity`, `@Transactional`, `Idempotency`...) nằm rời trong skill/doc nên không được ép áp dụng vào code thật.

### 3.1 Quy trình TDD chuẩn (Viết đủ test case trước rồi mới code)
- **Bắt buộc liệt kê & viết đủ 4 nhóm test case trước khi viết code sản phẩm** *(áp dụng cho tính năng mới, API/DB, logic nghiệp vụ)*:
  1. **Happy path:** Luồng chính chạy đúng kỳ vọng.
  2. **Ca biên (Boundary):** Đầu vào rỗng, `0`, giá trị tối đa, `null`, dữ liệu trùng lặp.
  3. **Ca lỗi / Ngoại lệ (Error & Auth):** Đầu vào sai định dạng, thiếu quyền, timeout/lỗi phụ thuộc ngoài.
  4. **Bất biến / Hồi quy (Invariant):** Tính idempotent, không phá hành vi cũ, kiểm soát race/concurrency (nếu có).
- **Vòng lặp Red → Green → Refactor:** Chạy test thấy **RED** đúng lý do thiếu logic → viết code tối giản để **GREEN** → refactor sạch → chạy `verify-gate.py run`. **Cấm** viết mock rỗng chỉ để test happy-path cho qua.

### 3.2 Quy trình Xử lý Lỗi & Sửa Bug chuẩn (`systematic-debugging` — Root-Cause First)
- **4 bước bắt buộc khi gặp lỗi:**
  1. **Tái hiện bằng test nhỏ nhất (Red):** Viết 1 regression test tái hiện đúng lỗi trước khi sửa bất kỳ dòng code sản phẩm nào.
  2. **Cô lập & truy nguyên nhân gốc:** Đọc stacktrace/log thật, cô lập 1 biến, truy *5 Whys* — **cấm** vá triệu chứng hoặc đoán mò.
  3. **Sửa đúng gốc & kiểm hồi quy (Green):** Test tái hiện xanh + toàn bộ test liên quan xanh.
  4. **Cơ chế chống vòng lặp (Fail-Fast):** Sai cùng lỗi $\ge 2$ lần liên tiếp → dừng ngay, chạy `task-checkpoint.py rollback`, gọi `harness-reflect.py` rút bài học rồi làm lại ở phiên sạch.

### 3.3 Ép áp dụng Design Pattern & Engineering Pattern chuẩn vào code thật
- **Checklist triển khai:**
  - [x] **Tạo `.claude/rules/tdd-debug-patterns.md`** *(path-scoped cho `src/**`, `scripts/**`, `agent_core/**`, `tests/**`)* gắn trực tiếp các skill cốt lõi (`springboot-tdd`, `test-value`, `systematic-debugging`, `codebase-design`, `springboot-patterns`, `jpa-patterns`, `api-design`).
  - [x] **Design Check 5 dòng trước khi code:** Với tính năng mới/vừa, bắt buộc chốt rõ chọn pattern nào (Deep Module, Guard Clause, Strategy/Factory, DTO tách Entity, `@Transactional(readOnly=true)`, Expand-Contract migration, Idempotency...) và lý do; cấm over-engineering cho bài toán đơn giản.
  - [x] **Gắn Pattern & Test Checklist vào Mốc B (Claude CLI / `reviewer`):** Khi review `git diff`, bắt buộc kiểm tra: (1) có test ca biên & ca lỗi viết trước không, (2) không god-function > 45 dòng / lồng > 3 tầng, (3) không N+1 query / magic string, (4) đúng pattern đã chốt.
- **AC:** Có `.claude/rules/tdd-debug-patterns.md` tự nạp khi sửa code/test; mọi thay đổi tính năng mới hoặc fix bug đều có bằng chứng Red → Green và Design Check.

---

## 4. Đợt 4 — Chuẩn hóa Viết Tài Liệu (Khử văn phong AI, đúng chất kỹ thuật/nghiệp vụ)

### Chẩn đoán gốc rễ vì sao tài liệu AI viết "chưa đạt dù đã có mẫu"
1. **Mẫu hiện tại chỉ khóa *mục lục*, không khóa *giọng văn*:** `agents/templates/srs-*` định nghĩa các đề mục, nhưng không có ví dụ mẫu (Golden Example) về cách hành văn súc tích, không sáo rỗng.
2. **2 skill viết hay nhất đang bị "đắp chiếu":** `in-your-own-words` (Diátaxis + Grounding + Cite-or-Abstain) và `humanizer` (lọc văn phong AI: bỏ mở bài sáo rỗng, câu bị động, rule-of-three máy móc, từ đệm) **chưa được nối vào `.claude/rules/`** khi chạm file tài liệu.
3. **AI viết 1 lượt (1-pass):** Vừa đọc code vừa viết thẳng ra kết quả nên hay bị văn phong báo cáo chung chung thay vì chắt lọc thực tế.

### Checklist thực hiện (nhanh gọn, dùng lại skill có sẵn)
- [x] **Tạo `.claude/rules/doc-writing.md`** *(path-scoped cho `docs/**/*.md`, `doc/**/*.md`, `**/*.md` tài liệu nghiệp vụ/kỹ thuật)* ép quy trình **2 lượt bắt buộc**:
  - *Lượt 1 — Grounding (`in-your-own-words`):* Mọi khẳng định về luồng nghiệp vụ/API/DB phải gắn với nguồn thật (file/dòng/tài liệu gốc), cấm suy diễn điền chỗ trống (*Cite-or-Abstain*).
  - *Lượt 2 — Khử văn AI (`humanizer`):* Xóa bỏ câu mở đầu/kết luận hoa mỹ, bỏ liệt kê 3 vế máy móc, chuyển sang câu chủ động ngắn gọn, dùng đúng thuật ngữ Domain Glossary.
- [x] **Tạo `agents/templates/golden-examples/`** gồm 2 mẫu chuẩn gọn (~1 trang mỗi mẫu) do bạn duyệt:
  - 1 mẫu **SRS / Đặc tả nghiệp vụ tiếng Việt** chuẩn giọng văn dự án.
  - 1 mẫu **Tài liệu kỹ thuật / ADR** chuẩn súc tích.
- [ ] **Không tải thêm kho tri thức đại trà:** Kho tri thức hiện có (`agents/knowledge/` — 291 file) đã rất đầy đủ; chỉ bổ sung thêm khi gặp 1 domain/công nghệ cụ thể còn thiếu hẳn tài liệu chuẩn.
- **AC:** Khi agent tạo/sửa file trong `docs/` hoặc `doc/`, `.claude/rules/doc-writing.md` tự nạp và buộc đối chiếu Golden Example + lọc `humanizer` trước khi hoàn tất.

---

## 5. Đợt 5 — Nâng cấp chất lượng Vẽ Sơ Đồ (Chống đè đường nối, vẽ chuẩn như người vẽ)

### Bằng chứng đo trực tiếp trên `scripts/ve-so-do.py` (1.739 dòng)
Kết quả quét thực tế giải thích chính xác vì sao sơ đồ sinh ra hay bị **dây đè lên nhau và cắt ngang hộp**:
- `exitX / entryX`: chỉ có **1 chỗ** (dòng 248) → nhiều cạnh cùng xuất phát hoặc cùng đi vào một hộp bị chụm vào cùng một điểm.
- `edgeStyle=orthogonal`: chỉ có **1 chỗ** (dòng 253).
- `waypoint = 0`, `collision = 0` → **chưa có bộ tính điểm gãy (`mxPoint` waypoints) tránh vật cản và tách làn dây song song**.
- `kiem-bo-so-do = 0`, `archify = 0` → `ve-so-do.py` **chưa tự động gọi** `tools/diagrams/kiem-bo-so-do.py` để kiểm tra đè/lệch sau khi xuất `.drawio`/`.png`.

### Checklist 4 nâng cấp cốt lõi cho bộ vẽ sơ đồ
- [x] **5.1 Phân bổ cổng nối (Port Allocation):** Khi một node có nhiều cạnh đi ra hoặc đi vào cùng 1 cạnh, tự động rải đều `exitX/exitY` và `entryX/entryY` (`0.25`, `0.5`, `0.75`...) theo thứ tự tọa độ node đích/nguồn để **không bao giờ chụm nhiều mũi tên vào 1 điểm**.
- [x] **5.2 Định tuyến tránh vật cản & tách làn dây (Obstacle-Aware Waypoints + Channel Spacing):**
  - Tính mảng `mxPoint` waypoints đi theo "hành lang trống" (gutter) giữa các hàng/cột thay vì để draw.io tự bẻ dây đâm xuyên qua hộp khác.
  - Khi nhiều dây đi song song trên cùng một hành lang, lệch tọa độ mỗi dây `12–16px` để tách biệt hoàn toàn, không chồng khít lên nhau.
  - Cân chỉnh tọa độ nhãn trên dây (`edgeLabel`) nằm ở đoạn thẳng dài nhất, không đè lên node hay dây khác.
- [ ] **5.3 Chuẩn thẩm mỹ & phân tách sơ đồ:**
  - Giới hạn mật độ: tối đa `10–12` node mỗi sơ đồ (nếu lớn hơn thì tách sơ đồ tổng quan + sơ đồ chi tiết); giữ khoảng thở giữa các node tối thiểu `48–64px`.
  - Chọn đúng công cụ theo mục đích: dùng `ve-so-do.py` (`.drawio` + `.png`) khi cần mở chỉnh tay trên draw.io; dùng `archify` / `diagram-design` (đã có sẵn trong repo) cho sơ đồ kiến trúc/sequence HTML-SVG trình bày đẹp.
- [ ] **5.4 Khép vòng Visual QA bắt buộc:**
  - Tích hợp `ve-so-do.py` tự gọi bước kiểm tra của `tools/diagrams/kiem-bo-so-do.py` ngay sau khi sinh `.drawio`/`.png` (cảnh báo/fail nếu phát hiện node chồng lấn, chữ tràn hộp hoặc dây cắt hộp).
  - Quy định bắt buộc trong `.claude/rules/diagrams-json-first.md`: sau khi xuất `.png`, agent **phải mở ảnh `.png` bằng `read_file` để kiểm tra bằng mắt** trước khi báo xong cho người dùng.
- **AC:** Sơ đồ nhiều nhánh (vd 8–10 node, nhiều cạnh chéo) sau khi sinh qua `ve-so-do.py` không có cạnh chụm cổng, không có dây cắt ngang hộp, `kiem-bo-so-do.py` báo đạt và ảnh `.png` mở ra nhìn rõ ràng như người vẽ.

---

## 6. Đợt 6 — Tối ưu MCP (Song song & Code Mode) + Đồng bộ 5 dự án + Bật `--mode tiered` có điều kiện

### 6.1 Tối ưu gọi MCP theo 3 lớp thực chiến (không đi vòng làm mất bảo mật)
- **Giới hạn đã xác minh:** Script chạy qua Bash trong Claude Code **không gọi ngược được MCP tool của harness**. Tuyệt đối không viết script Bash gọi thẳng REST API/DB để đi vòng qua MCP cho thao tác **ghi**, vì sẽ làm mất MCP skill guard và quyền theo tool.
- **Checklist:**
  - [ ] **Lớp 1 (Dùng ngay):** Chuẩn hóa hướng dẫn gọi nhiều MCP tool độc lập **song song trong 1 turn**; ưu tiên `xerj_batch_search` và lọc DOM bằng `evaluate_script`.
  - [x] **Lớp 2 (Code Mode trên Antigravity):** Tạo 1 template workflow Python mẫu dùng `run_workflow` (`parallel` + `call_tool`) để tổng hợp dữ liệu **chỉ đọc** từ nhiều nguồn (DB + TestLink + Mantis + code) và lọc gọn trước khi trả về model.
  - [ ] **Lớp 3 (MCP Server tự chủ):** Bổ sung tool gộp & lọc trường trả về ngay trong `tools/testlink-mcp` (vd: lấy nhiều test case trong 1 lần gọi, chỉ trả trường cần thiết).

### 6.2 Lệnh đồng bộ 1 chạm sang các dự án con (`ab sync projects`)
- **Checklist:**
  - [x] Bổ sung subcommand trong `agent_core/cli.py` (hoặc script đồng bộ đọc `projects.local.json` + `<project>/.agentbase/project.json`) để đẩy cập nhật `.claude/rules/` mới (`doc-writing.md`, `diagrams-json-first.md`, stack rules, profile rules) sang toàn bộ dự án đã đăng ký mà **không** đụng `settings.local.json` hay `.env*`.

### 6.3 Bật `--mode tiered` có điều kiện *(chỉ làm sau khi Đợt 1 chạy ổn)*
- **Điều kiện tiên quyết:** Theo dõi `.local/knowledge-usage.jsonl` qua vài phiên thật (khuyến nghị 1 tuần sử dụng) sau Đợt 1, xác nhận `session_id` ghi nhận đúng 100% và tỷ lệ chặn oan = `0%`.
- **File liên quan:** `scripts/sync-adapters.py`, `.claude/settings.json` (dòng 928), `scripts/chan-khi-chua-doc-goi.py`.
- **Checklist:**
  - [ ] Thêm `--mode tiered` vào cấu hình hook `chan-khi-chua-doc-goi.py` trong `sync-adapters.py` và đồng bộ lại `.claude/settings.json` để kích hoạt ép đọc theo `trunk_paths` và `skills_bat_buoc` của vai.
  - [ ] Rà soát bổ sung MCP skill guard cho các thao tác ghi rủi ro cao khác (`report_tc_result`, tạo/sửa suite TestLink, ghi Mantis) nếu cần.

---

## 7. Thứ tự thực thi & Bộ lệnh kiểm chứng chuẩn

| Thứ tự | Đợt | Trọng tâm | Điều kiện qua cổng |
|---|---|---|---|
| 1 | **Đợt 1** | Sửa `session_id=""`, sửa glob `*rm *`, nới lệnh đọc an toàn, mở `scripts/` riêng ở dự án con | `unittest` xanh + test đối kháng quyền + `session_id` ghi thật khác rỗng |
| 2 | **Đợt 2** | Quy chuẩn 4 nơi đặt script, merge `tool-catalog.json`, ratchet script mới, phân 3 tầng 56 skill & nối Core Active vào `.claude/rules/` | `do-chon-dung.py` không tụt + `check-skills.py` `0 problem` |
| 3 | **Đợt 3** | Research-First + TDD (viết đủ 4 nhóm test case trước) + `systematic-debugging` (Red → Root Cause → Green) + ép Pattern chuẩn | Có `.claude/rules/tdd-debug-patterns.md` + checklist Mốc B đạt |
| 4 | **Đợt 4** | `.claude/rules/doc-writing.md` (ép `in-your-own-words` + `humanizer`) + `agents/templates/golden-examples/` | Có Golden Example được duyệt + rule tự nạp khi chạm `docs/` |
| 5 | **Đợt 5** | Nâng cấp `ve-so-do.py` (Port Allocation + Waypoints tránh hộp + Channel Spacing + tự chạy `kiem-bo-so-do.py`) | Sơ đồ mẫu 8–10 node không đè dây/cắt hộp + đọc mắt `.png` đạt |
| 6 | **Đợt 6** | MCP 3 lớp (song song + `run_workflow` + batch `testlink-mcp`) + `ab sync projects` + bật `--mode tiered` (khi log Đợt 1 sạch) | Đồng bộ xanh sang 5 dự án con + toàn bộ suite test đạt |

### Bộ lệnh kiểm chứng chạy sau mỗi đợt
```bash
python3 scripts/sync-adapters.py --check
python3 scripts/check-skills.py
python3 scripts/do-chon-dung.py
python3 -m unittest discover -s tests
git status --short
```
- **Ngưỡng đạt:** `sync-adapters.py --check` báo `OK`, `check-skills.py` báo `0 problem(s)`, `do-chon-dung.py` giữ nguyên/tăng tỷ lệ trúng, `unittest` đạt `Failures=0, Errors=0`.
