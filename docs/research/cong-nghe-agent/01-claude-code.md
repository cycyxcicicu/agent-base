# Claude Code

Nguồn chi tiết kèm trích dẫn: `../toi-uu-agent-va-skill.md`. Kiểm lại độc lập: `../agy-kiem-lai.md`.

## Tài liệu nói gì
- CLAUDE.md dưới 200 dòng; `@import` không giảm token. [memory](https://code.claude.com/docs/en/memory)
- Skill: mô tả cắt ở 1.536 ký tự; ngân sách danh sách bằng 1% context; trường lạ bị bỏ qua im lặng; skill cá nhân đè skill dự án cùng tên. [skills](https://code.claude.com/docs/en/skills)
- Subagent: `tools` là danh sách cho phép. Bỏ `Skill` khỏi đó là chặn skill; MCP phải khai `mcp__server__*`; `skills:` nạp sẵn toàn văn. [sub-agents](https://code.claude.com/docs/en/sub-agents)
- MCP mặc định chỉ nạp tên công cụ. Luật cứng dùng hook hoặc deny rule. [costs](https://code.claude.com/docs/en/costs)
- `/doctor` và `/checkup` rà skill, MCP, CLAUDE.md thừa, hỏi trước khi sửa. [Boris Cherny](https://x.com/bcherny/status/2074997570317779038)

## Agent trong repo (`.claude/agents/`, 22 file)
| Mục | Tình trạng |
|---|---|
| Công cụ `Skill` | **Không agent nào có**, không agent nào khai `skills:` |
| MCP (`xerj`) | Không nằm trong `tools`, dù vai yêu cầu dùng (`dev`, `ai-eng`, `analyst`, `debt-hunter`, `researcher`) |
| Model | Phần lớn `sonnet`; `runner`, `agy` dùng `haiku` |
| Độ dài prompt | `reviewer` 20,6 KB, `dev` 19,4 KB, `qa` 15,7 KB, `architect` 14,2 KB |

## Chỗ khác đang lệch (theo báo cáo researcher)
- `lead` được giao skill đặt `disable-model-invocation: true` (`wayfinder`, `retro`, `to-tickets`).
- `ub-mode` bảo push lên `main`; vai mô tả nó có nội dung mà skill không có.
- Skill trùng tên ở `~/.claude/skills` đè bản dự án, nội dung khác.
- Khoảng 19 skill dùng `triggers:` (Claude Code bỏ qua); 2 file có thể hỏng YAML.

## Chưa kiểm
Chưa chạy `claude plugin validate`, `/doctor`, `/context`; chưa đo tỷ lệ kích hoạt skill.
