# Giao thức Vận hành Đa Tác tử Chuẩn Hóa (Multi-Agent Runtime Protocol)

Tài liệu này quy chuẩn hóa cách `agent-base` điều phối, phân quyền và nạp tri thức cho đội ngũ 21 vai trò trên cả **Claude Code** và **Google Antigravity (`agy`)**, chấm dứt tình trạng một phiên chính làm thay mọi vai hoặc bị chặn oan bởi các luật toàn cục quá chặt.

---

## 1. Kiến trúc Tách Lớp Quyền (Safety Floor vs Role Envelope)

Hệ thống tách biệt rạch ròi hai tầng kiểm soát:

| Tầng kiểm soát | Cơ chế thực thi | Phạm vi chịu trách nhiệm | Không bao giờ chặn |
|---|---|---|---|
| **Safety Floor (Toàn cục)** | `.claude/settings.json` (`permissions`) + `scripts/security-hook.py` | Chặn lệnh hủy diệt (`rm -rf /`, `find -delete`), phá lịch sử Git (`reset --hard`, `push --force` vào `main`/`develop`), lộ bí mật (`.env`, `~/.ssh`), RCE (`curl ... \| sh`). | Lệnh đọc, test runner (`pytest`, `unittest`, `mvn test`, `npm test`), pipe lọc log (`cmd \| grep`), `python3 -c` chỉ đọc, `.env.example`. |
| **Role Envelope (Theo vai)** | `ep-quyen-theo-vai.py --enforce` + `kiem-vung-tri-thuc.py --enforce` + `chan-khi-chua-doc-goi.py --enforce` | Ép phạm vi ghi (`edit_allow`/`edit_deny`), chế độ Bash (`readonly`/`full`) và vùng tri thức (`vung_doc`) đúng theo vai đang chạy. | Thao tác hợp lệ trong phạm vi vai, vùng dùng chung (`vung_chung: true`), đường dẫn mã nguồn ngoài `agents/knowledge/` khi tra cứu MCP. |

- **Vai điều phối phiên chính (`lead`):** Chỉ sửa metadata điều phối (`tasks/**`, `docs/notes/inbox/**`, `docs/risk/**`, `quick-log.md`), chạy lệnh chỉ đọc và script điều phối (`dieu-phoi.py`, `task-board.py`, `merge-gate.py`, `doc-preflight.py`). Khi chạm mã nguồn hoặc đặc tả, `lead` bị chặn cứng và được hướng dẫn ủy thác cho subagent chuyên trách.

---

## 2. Chuẩn Điều phối trên Claude Code

1. **Phiên chính (`.claude/settings.json`):**
   - `SessionStart`: chạy `scripts/session-map.py` cung cấp bản đồ vai và kỹ năng đầu phiên.
   - `UserPromptSubmit`: chạy `scripts/knowledge-hook.py` xuất JSON chuẩn `hookSpecificOutput.additionalContext` khi câu hỏi khớp chủ đề kỹ thuật/nghiệp vụ, và **im lặng tuyệt đối** với hội thoại thường ngày.
   - `PreToolUse`:
     - `Edit|Write|Bash`: chạy `ep-quyen-theo-vai.py --enforce --default-role dev` (nếu thiếu `agent_type` và `.local/role`, phiên chính là `dev` và làm thẳng; muốn chỉ điều phối thì ghi `lead` vào `.local/role`).
     - `Read|Grep|Glob|Bash|mcp__xerj__.*|mcp__graphify__.*`: chạy `kiem-vung-tri-thuc.py --warn-only`.
     - `Agent|SendMessage`: chạy `kiem-giao-viec.py` (mặc định chỉ cảnh báo; thêm `--enforce` để chặn bằng exit 2). Xem mục 5.4.
   - `SubagentStart` / `SubagentStop`: ghi nhận ngữ cảnh vai và kiểm bàn giao Micro-Summary khi subagent kết thúc.
   - `Stop`: chạy `scripts/verify-gate.py hook --root .`.
2. **Subagent chuyên trách (`.claude/agents/<vai>.md`):**
   - Khai báo tường minh `tools`, `disallowedTools`, `permissionMode`, `skills`, và khối `hooks.PreToolUse` với `--enforce`.
   - Các vai viết code/test/tài liệu kỹ thuật (`dev`, `qa`, `dba`, `ai-eng`, `data-eng`, `devops`, `mobile`, `architect`, `ba`) gắn thêm `chan-khi-chua-doc-goi.py --root . --enforce` cho `Edit|Write`.
   - Giao việc qua công cụ `Agent(subagent_type="<vai>", ...)` và phối hợp liên vai qua `SendMessage`.

---

## 3. Chuẩn Điều phối trên Google Antigravity (`agy`)

1. **Không trộn 21 persona vào 1 context tổng:** Sử dụng quy tắc điều phối gọn tại `.agents/rules/01-orchestration.md` thay cho việc nạp thụ động toàn bộ 21 file `role-*.md` vào phiên chính.
2. **Cô lập subagent bằng `define_subagent` + `invoke_subagent`:**
   - **Nhóm chỉ đọc / thẩm định / kiến trúc** (`architect`, `reviewer`, `analyst`, `security`, `sre`, `researcher`, `runner`, `model-tester`, `product`): `EnableWriteTools=false`, `Workspace="inherit"`.
   - **Nhóm thực thi ghi file / test / DB** (`dev`, `qa`, `dba`, `ba`, `designer`, `ai-eng`, `data-eng`, `devops`, `mobile`, `writer`, `debt-hunter`): `EnableWriteTools=true`, `Workspace="share"` (hoặc `"branch"` cho việc lớn chạy song song).
   - **Hook của Antigravity** (`.agents/hooks.json`, file nguồn viết tay, không có script sinh; dev không được sửa): `agent-base-role-guard` chạy `chuyen-hook-theo-cong-cu.py --engine antigravity --mode tiered` và thêm `--lock-policy` để chặn thật mọi vai sửa file chính sách (`policy_protected_paths`, kể cả `Bash` ghi file) trong khi mọi luật khác vẫn theo Tier 1/Tier 2 như cũ; không bật `--enforce` toàn cục. Người dùng gỡ khóa bằng `AGENT_BASE_POLICY_EDIT=1` cho phiên. Vai trong Antigravity lấy từ `--role`, rồi `.local/role_codex_active`, rồi `.local/role`, cuối cùng `unassigned_role`; việc payload `toolCall` có mang `agent_type`/`role` hay không chưa kiểm chứng được (mã chỉ đọc nếu có).
   - **Chưa có** giám sát giao việc cho `define_subagent`/`invoke_subagent`: `kiem-giao-viec.py` đọc payload kiểu Claude (`tool_name`, `subagent_type`, `session_id`), còn payload Antigravity chưa kiểm chứng được tên trường đích (`AgentName` trong mẫu `dieu-phoi.py` nhưng `Role`/`TypeName` trong bộ chuẩn hóa) và không có vai gọi, nên không đăng ký để khỏi giả lập.
3. **Chạy nhiều lane hàng loạt:** Dùng `scripts/agy-queue.py` kết hợp `scripts/agy-acp-bridge.py` (`--worktree`, `--allow-write`, `--apply`).
4. **Sinh kế hoạch điều phối đa nền tảng & tự ghim Task Card:**
   ```bash
   python3 scripts/dieu-phoi.py -t "<mô tả công việc>" --task T-XX --task-card tasks/T-XX.md
   ```
   Lệnh này tự động phân cỡ việc (`nho`/`vua`/`lon`), xuất đồng thời mẫu `Agent` (Claude Code) và `define_subagent`/`invoke_subagent` (Antigravity), đồng thời tự gọi `scripts/knowledge-hook.py --task-card` để ghim khối `## Gói tri thức và skill (tự sinh)`.

---

## 4. Nạp Tri thức Lũy tiến (Progressive Disclosure) & Miễn trừ Fast-Path

1. **3 tầng nạp lũy tiến:**
   - *Tầng 1 (Khởi động):* Chỉ nạp tên + `description` của các skill.
   - *Tầng 2 (Theo ngữ cảnh):* `knowledge-hook.py` kết hợp từ khóa song ngữ (`bilingual-query.py` + `agents/knowledge/synonyms.json`) đẩy con trỏ nhẹ `300–1.200` tokens kèm `scripts/lay-doan.py <file>:<dòng>`, giữ `0%` dương tính giả trên hội thoại thường ngày.
   - *Tầng 3 (Đọc đúng đoạn):* Subagent chỉ đọc đoạn cần thiết qua `lay-doan.py` hoặc `read_file` theo dải dòng.
2. **Quy tắc cổng `chan-khi-chua-doc-goi.py --enforce`:**
   - **Miễn trừ 100% Fast-Path:** Không bao giờ chặn sửa lỗi ad-hoc khi chưa có Task Card, không bám nhầm card `doing` cũ lệch `scope_edit`, không chặn file phi mã nguồn (`.md`, `.yaml`, `.yml`, `.json`, `.drawio`) và không chặn file kiểm thử (`tests/`, `*Test.java`, `test_*.py`, `*.spec.*`).
   - Chỉ chặn `Edit|Write` lên mã nguồn khi có Task Card đang hoạt động **và** card có khối `## Gói tri thức và skill (tự sinh)` nhưng agent chưa tra cứu gói đã ghim.

---

## 5. Phân vùng XERJ / Graphify & Luồng Hỏi Liên Vai

1. **Phạm vi dữ liệu theo vai (`.local/context/<role>.json`):**
   - `python3 scripts/build-knowledge-catalog.py` sinh đầy đủ 21 tệp `.local/context/<role>.json`, chứa `allowed_zones`, `allowed_globs`, `co_the_hoi` và `scoped_doc_refs` theo `agents/quyen-theo-vai.json` và `agents/vung-tri-thuc.json`.
2. **Kiểm tra độ tươi đồ thị Graphify:**
   - `python3 scripts/doctor.py` đối chiếu thời điểm `graphify-out/graph.json` với lịch sử `git HEAD`, cảnh báo số commit bị trễ và hướng dẫn chạy lại `graphify extract --code-only`.
3. **Luồng Hỏi Liên Vai khi chạm biên vùng tri thức (`kiem-vung-tri-thuc.py --enforce`):**
   - Áp dụng cho cả công cụ tệp (`Read`, `Grep`, `Glob`, `Bash`) lẫn MCP (`mcp__xerj__.*`, `mcp__graphify__.*`).
   - **Cho phép mặc định:** Vùng dùng chung (`vung_chung: true`), đường dẫn mã nguồn ngoài `agents/knowledge/`, hoặc tri thức nằm trong `vung_doc` của vai.
   - **Khi ngoài `vung_doc`:** Chặn thao tác đọc thẳng và trả kèm câu lệnh mẫu để hỏi vai chủ vùng:
     ```bash
     python3 scripts/hoi-vai.py --toi <vai_hien_hanh> --hoi <vai_chu_vung> --vung <ma_vung> --cau-hoi "<câu hỏi cụ thể>"
     ```
     Sau đó gửi `SendMessage` (Claude Code) hoặc `invoke_subagent` (Antigravity) tới `<vai_chu_vung>` (hoặc `lead` nếu không nằm trong `co_the_hoi`) để nhận kết luận ngắn có dẫn nguồn rồi mới tiếp tục công việc.
4. **Giao việc và hỏi giữa các vai (`co_the_giao`, `kiem-giao-viec.py`):**
   - `co_the_giao` trong `agents/quyen-theo-vai.json` liệt kê vai được giao việc (`Agent`): `lead` giao mọi vai (`"*"`); `architect` giao `dba`, `designer`; `reviewer` và `qa` giao `runner`; vai còn lại để rỗng và chỉ hỏi theo `co_the_hoi`.
   - Hook `kiem-giao-viec.py` đọc `subagent_type` (giao) hoặc `to` (hỏi), xác định vai gọi như `ep-quyen-theo-vai.py`, và cảnh báo hoặc chặn (`--enforce`, exit 2) khi trái danh sách. Vai có quyền giao một vai thì cũng được nhắn vai đó. Cấu hình hoặc stdin lỗi: cảnh báo, hoặc chặn khi `--enforce`.
   - Mỗi cặp (vai gọi, đích, task) chỉ hỏi tối đa 2 lượt mỗi phiên; lượt thứ 3 bị cảnh báo hoặc chặn. Chỉ `lead` (`co_the_giao` chứa `"*"`) được miễn giới hạn này; `architect`, `reviewer`, `qa` vẫn bị giới hạn kể cả với vai họ được giao. Thiếu `session_id` thì bộ đếm dùng chung một phiên rỗng và chỉ cảnh báo (ghi nhật ký), không bao giờ chặn lượt.
   - Đích không phải vai (`general-purpose`, mã agent) được ghi nhật ký và cho qua; `main` tính là `lead`.
   - Nhật ký `<thư mục trạng thái>/giao-viec.jsonl` (mặc định `.local/`, đã gitignore) chỉ có thời gian, vai gọi, đích, loại, quyết định, session, mã task; không có nội dung tin nhắn.
   - Rollout: chạy chế độ cảnh báo, xem nhật ký, rồi mới thêm `--enforce` vào `.claude/settings.json`.
