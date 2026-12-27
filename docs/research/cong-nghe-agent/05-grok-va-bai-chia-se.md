# Grok, và bài chia sẻ của người làm thật

## Grok
Theo [hướng dẫn của Flavio Copes](https://flaviocopes.com/grok-build/) (cập nhật 23/12/2026): Cursor đổi tên thành **Grok Build** ngày 30/11/2026, gồm app và lệnh `grok`. **Grok Bot** là sản phẩm khác: "đồng nghiệp" AI chạy liên tục trên máy đám mây riêng. (Nguồn bên thứ ba, mới đọc phần đầu.)

Tài liệu chính thức trên GitHub của `xai-org/grok-build`:

| Mục | Grok Build |
|---|---|
| [File chỉ dẫn](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/12-project-rules.md) | Nạp **mọi** file khớp: `AGENTS.md`, `CLAUDE.md`…; cả `.claude/rules/`, `~/.claude/`, `.cursor/rules/`. File sâu hơn thắng. Cần tin cậy thư mục |
| [Skill](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/08-skills.md) | `.grok/`, `.agents/`, `.claude/`, `.cursor/skills`; trùng tên thì theo thứ tự ưu tiên |
| [Subagent](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/16-subagents.md) | Ngữ cảnh riêng, trả về bản tóm tắt; có sẵn `general-purpose`, `explore`, `plan`; thêm "persona" |

**Hệ quả cho repo (suy luận, chưa thử):** nếu mở bằng Grok, `AGENTS.md` và `CLAUDE.md` (bản sao của nhau) sẽ cùng được nạp, tốn gấp đôi.

## Bài chia sẻ
- [HumanLayer, "Getting AI to work in complex codebases"](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md) (có bản nói ở Y Combinator):
  - Chia **nghiên cứu → kế hoạch → cài đặt**, giữa các bước nén kết quả ra file rồi mở ngữ cảnh mới.
  - Giữ ngữ cảnh ở mức 40–60%.
  - Subagent để kiểm soát ngữ cảnh, không phải để đóng vai.
  - Người duyệt tập trung vào nghiên cứu và kế hoạch.
  - Thứ tự tệ của ngữ cảnh: thông tin sai, rồi thiếu, rồi nhiễu.
- [Simon Willison, Agentic Engineering Patterns](https://simonwillison.net/guides/agentic-engineering-patterns/): TDD đỏ/xanh, chạy test trước, cho agent tự thử bằng trình duyệt, subagent để khám phá. (Mới xem mục lục.)
- [Anthropic, viết công cụ cho agent](https://www.anthropic.com/research/writing-tools-for-agents): chọn ít công cụ đúng việc, trả về gọn và có nghĩa, đo bằng bộ task thật.

## Thêm từ `agy` (đã mở lại để kiểm)
- [đo] [Google DeepMind, MIT và cộng sự](https://arxiv.org/abs/2512.08296), 260 cấu hình: nhiều agent **tăng tới 80,8%** ở việc chia song song được, **giảm tới 70%** ở việc phải làm tuần tự.
- [đo] [Lulla và cộng sự](https://arxiv.org/abs/2601.20404), 124 PR: có `AGENTS.md` thì thời gian giữa (median) giảm 28,64%, token đầu ra giảm 16,58%. Nghiên cứu khác ([2602.11988](https://arxiv.org/abs/2602.11988)) lại thấy tốn thêm hơn 20% mà không đúng hơn. Phải tự đo.
- [đo] [Cursor](https://cursor.com/blog/improved-token-efficiency): chuyển mô tả công cụ ít dùng sang nạp khi cần, giảm 60% phần đó (7.793 → 3.119 token).

## Độ tin của các file `agy-*.md`
| Chỗ | Ghi chú |
|---|---|
| Phiên bản `agy` | File ghi CLI mới nhất 1.5.30 theo trang của hãng (mở lại thấy đúng như vậy), nhưng máy này chạy **1.6.4**. Lấy máy làm chuẩn |
| Grok Build | `agy` không mở được trang hãng, dựa vào tóm tắt tìm kiếm và thiếu `.agents/skills`, `.claude/skills`. Dùng bảng ở trên |
| Đoạn ghi "qua tóm tắt search_web" | Chưa ai mở trang gốc |
| Phần còn lại | Tôi chỉ kiểm vài link, chưa kiểm hết |

Đọc chi tiết: `agy-1-cong-cu.md` (6 công cụ), `agy-2-so-do.md`, `agy-3-bai-chia-se.md` (hội nghị, tranh luận).
