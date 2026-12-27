# Antigravity (`agy`) và Gemini

`agy` trên máy: 1.6.4. Model có: Gemini Neon, Carbon, Helium, Hydrogen, hai Orchestrator.

## 1. Agent (subagent) — [tài liệu](https://antigravity.google/docs/subagents)
- Khai ở `.agents/agents/<tên>.md` hoặc `~/.gemini/config/agents/`.
- Frontmatter: `name`, `description` (bắt buộc), `tools`, `model` (`inherit`, `flash`, `pro`), `mainAgent`, `subagent`, `skills`, `rules`, `hooks`, `agents`, `mcpServers`, `commandExecutionPolicy`, `excludeDefaultComponents`.
- Ghi sai tên công cụ trong `tools` có thể làm subagent **treo**.
- Subagent không nhận lịch sử hội thoại của cha. Workspace: `inherit`, `branch` (worktree riêng), `share`.
- Thừa hưởng quyền lệnh và phạm vi file của cha.
- Có sẵn: `research`, `browser`, `image-generator`, `self`.
- Độ sâu lồng: tài liệu ghi 10, changelog 1.6.4 đổi mặc định còn **5**.

## 2. Chọn kiểu làm việc — [tài liệu](https://antigravity.google/docs/learn/choosing-an-agent-pattern/)
| Việc | Dùng |
|---|---|
| Nhỏ, gọn | Một luồng; tăng `/effort` trước khi thêm agent |
| Thay đổi trên nhiều file liên quan | Orchestrator (model mạnh lập kế hoạch, model nhanh thi hành) |
| Lỗi khó | `/boost` |
| Chia được thành phần độc lập | `/swarm` (có bảng trao đổi chung và `@verifier`) |
| Bước lặp lại trên nhiều mục | `/run-workflow` |
| Dự án nhiều ngày | `/teamwork` (Orchestrator, Explorer, Worker, Critic, Challenger, Auditor) |

Repo đang tự dựng 21 vai. Một phần việc đó (kế hoạch, thi hành, phản biện, kiểm chứng) Antigravity đã có sẵn.

## 3. Agent trong repo (`.agents/agents/`, 21 file)
| Mục | Tình trạng |
|---|---|
| `skills:` | Không agent nào khai |
| MCP | `inheritMcp: true` nhưng `tools` không có `call_mcp_tool`; **chưa rõ** agent có gọi được `xerj` không |
| `runner` | `model: flash_lite`, ngoài ba giá trị tài liệu nêu |
| `lead` | Có `update_steps`, không thấy trong danh sách công cụ của trang Hooks; **chưa xác nhận** đúng tên |
| `researcher` | Có `search_web`, không có công cụ đọc URL |
| `agy agents` | Chỉ liệt kê `lead`, `mentor` (các agent khác đặt `mainAgent: false`) |
| Độ dài | `reviewer` 19,5 KB, `dev` 18,5 KB, `lead` 15,8 KB, `qa` 14,7 KB |

## 4. Rules — [tài liệu](https://antigravity.google/docs/rules)
- `.agents/rules/*.md` và `~/.gemini/config/rules/*.md` thiếu `trigger` hợp lệ bị **bỏ qua, không báo lỗi**.
- Kiểu: `always_on`, `model_decision`, `glob`, `manual` (CLI không gọi được `manual`).
- Mỗi file tối đa 24.000 byte; rule luôn bật chung 20.000 token.
- Đang thiếu frontmatter: 4 file trong repo (`cong-du-thong-tin`, `canh-bao-context`, `ban-giao-mr-mantis`, `srs-fdd-excel-14-sheet`) và 2 file toàn cục (`canh-bao-context`, `cong-du-thong-tin`).

## 5. Skills — [tài liệu](https://antigravity.google/docs/skills)
- Agent thấy tên và mô tả mỗi lượt. Đọc tối đa 800 dòng hoặc 45 KiB mỗi lần; skill nạp sẵn cắt ở 24.000 byte.

## 6. Hooks — [tài liệu](https://antigravity.google/docs/hooks)
- `SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `PostInvocation`, `Stop`.
- Matcher so đúng tên hiện hành. `hooks.json` và `role-hooks/*.json` của repo đã có tên mới; chưa bắt công cụ MCP dạng `mcp_<server>_<tool>`.
- Script đã đọc trường `Path`, `CommandLine`. **Chưa chạy thử thật.**

## 7. Gemini
- [Neon](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-neon): mức suy nghĩ LOW đến XHIGH, mặc định HIGH; Google gợi ý Neon lập kế hoạch và kiểm, Hydrogen làm bước nhỏ. (Mới đọc phần đầu.)
- [Viết chỉ dẫn agent](https://docs.cloud.google.com/gemini/docs/discover/engineer-agentic-prompts): tách bằng thẻ `<role>`, `<rules>`, `<tool_usage>`; không trộn dữ liệu động vào chỉ dẫn hệ thống.
