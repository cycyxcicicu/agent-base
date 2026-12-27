# Điều chung cho mọi agent (tra ngày 2026-12-26)

Đọc theo thứ tự: file này → `01-claude-code.md` → `02-antigravity.md` → `03-can-sua.md`.

Nhãn: **[đo]** có số liệu · **[hãng]** tài liệu hoặc bài của nhà sản xuất · **[ý kiến]** kinh nghiệm cá nhân.

## File chỉ dẫn (AGENTS.md, CLAUDE.md, GEMINI.md)
- [đo] Không tự làm agent giải đúng nhiều hơn; một nghiên cứu thấy chi phí tăng hơn 20%. Chỉ dẫn được làm theo, phần mô tả tổng quan repo không giúp. [2602.11988](https://arxiv.org/abs/2602.11988), [2607.27250](https://arxiv.org/abs/2607.27250)
- [hãng] Ghi điều agent không tự đọc ra được: bẫy, lệnh kiểm, quyết định ngoài repo. Ngắn, làm mục lục. [OpenAI](https://openai.com/index/harness-engineering/), [Claude](https://code.claude.com/docs/en/best-practices)
- [ý kiến] Càng nhiều chỉ dẫn thì tuân thủ càng giảm đều; đừng bắt LLM làm việc của linter. [HumanLayer](https://www.humanlayer.dev/blog/writing-a-good-claude-md)

## Skill
- [đo] Thử trên Next.js 16: 56% ca skill không được gọi. Chỉ mục 8KB trong AGENTS.md đạt 100%, skill kèm lời dặn 79%. [Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)
- [hãng] `description` nói rõ làm gì và khi nào dùng; thân dưới 500 dòng; đo kích hoạt bằng khoảng 20 câu nên và không nên bật. [agentskills.io](https://agentskills.io/specification)

## Nhiều agent
- [đo] Lợi ích thường nhỏ, hay lỗi vì phối hợp. [2503.13657](https://arxiv.org/abs/2503.13657)
- [hãng] Lợi rõ khi tìm kiếm song song. [Anthropic](https://www.anthropic.com/research/multi-agent-research-system)
- [hãng] Chỉ một luồng được ghi; reviewer dùng ngữ cảnh sạch bắt trung bình 2 lỗi mỗi PR. [Cognition](https://cognition.com/blog/multi-agents-working)

## Cách ra lệnh cho model đời mới
- [hãng] Bỏ kiểu in hoa, "BẮT BUỘC"; nói lý do; giao mục tiêu thay vì kê từng bước. Claude Code bỏ hơn 80% system prompt mà không giảm điểm đánh giá code. [Thariq](https://x.com/trq212/status/2080710971228918066), [Boris Cherny](https://x.com/bcherny/status/2135821783450460597)
- [hãng] Luật không có ngoại lệ thì giao cho hook hoặc quyền, không dựa vào chữ.

## Chưa tra
Video và bài diễn thuyết; Codex, Cursor, Copilot chưa tra riêng; phần lớn trang chỉ đọc đoạn đầu.
