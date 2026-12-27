# Tối ưu bộ khung coding agent: file chỉ dẫn, skill, subagent, MCP, hook, prompt

Ngày: 2026-12-26        Người viết: researcher        Xem lại vào: 2027-03-26

Ký hiệu: **[CT]** nguồn chính thức nói (trích tiếng Anh). **[SL]** suy luận của người viết. (*) trích qua công cụ tóm tắt trang, chưa đối chiếu nguyên văn toàn trang.

## Câu hỏi
Cách chuẩn hiện hành để viết và tối ưu AGENTS.md/CLAUDE.md, Agent Skills, subagent, MCP/hook và prompt cho mô hình đời mới; repo agent-base đang lệch ở đâu.

## Kết luận ngắn
Nguyên nhân chính khiến agent không dùng skill và tri thức là cấu hình, chưa phải thiếu chỉ dẫn: subagent bị tước công cụ `Skill` và MCP trong khi vai lại bắt dùng; một số frontmatter không được Claude Code đọc; luật giữa các file mâu thuẫn. Thêm chữ "BẮT BUỘC" không sửa được các lỗi này.

## 1. File chỉ dẫn gốc
- [CT] "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence"; `@import` không giảm ngữ cảnh; nên viết kiểm được ("Run `npm test`"); hai chỉ dẫn trái nhau thì "Claude may pick one arbitrarily". `/doctor prompt-audit` quét luật cũ, tham chiếu chết, mâu thuẫn. https://code.claude.com/docs/en/memory
- [CT] "Only write down what Claude can't find by reading the repo". Nên ghi: lệnh test/lint, chỗ code gây hiểu nhầm, quyết định ngoài repo, điều đã phải sửa hai lần. Không tả kiến trúc, cây thư mục. https://code.claude.com/docs/en/best-practices
- [CT] Quy trình nhiều bước hoặc chỉ liên quan một phần thì chuyển sang skill hoặc `.claude/rules/` có `paths:` (hai URL trên).
- [CT](*) AGENTS.md là Markdown tự do (build, test, convention, bảo mật); file gần nhất thắng; không quy định độ dài. https://agents.md/
- [CT](*) Codex ngừng nạp khi tổng vượt `project_doc_max_bytes`, mặc định 32 KiB. https://learn.chatgpt.com/docs/agent-configuration/agents-md

## 2. Agent Skills
- [CT] `name` tối đa 64 ký tự, chữ thường/số/gạch nối, trùng tên thư mục; `description` tối đa 1024 ký tự, nói làm gì và khi nào dùng. Thân dưới 500 dòng, khuyến nghị dưới 5000 token; tham chiếu sâu một cấp; kiểm bằng `skills-ref validate`. https://agentskills.io/specification
- [CT] Viết `description` ngôi thứ ba, có từ khóa; file tham chiếu trên 100 dòng có mục lục; script cho việc tất định, ghi rõ "chạy" hay "đọc"; mức tự do theo độ mong manh của việc; làm eval trước khi viết dài. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- [CT] Claude Code: `description` + `when_to_use` cắt ở 1.536 ký tự; ngân sách danh sách skill bằng 1% context window, tràn thì bỏ mô tả của skill ít dùng nhất trước; chỉnh bằng `skillListingBudgetFraction`, `skillOverrides: "name-only"`; xem `/doctor`, `/context`, `/skill-doctor`. Trường lạ bị bỏ qua im lặng; YAML hỏng thì nạp thân với metadata rỗng; `claude plugin validate .claude/skills`. Trùng tên: "personal over project". Sau compaction giữ 5.000 token đầu mỗi skill, tổng 25.000. https://code.claude.com/docs/en/skills
- [CT](*) Codex: danh sách skill tối đa 2% context (hoặc 8.000 ký tự), rút mô tả trước. https://learn.chatgpt.com/docs/build-skills
- [CT](*) Gemini CLI: mô tả cụ thể, có trigger; thân gọn, tham chiếu ở `references/`; script cho việc tất định. https://geminicli.com/docs/cli/skills-best-practices/
- [CT] Đo kích hoạt: khoảng 20 câu (8-10 nên bật, 8-10 không nên, ưu tiên câu gần giống), mỗi câu chạy 3 lần, ngưỡng 0,5, chia train/validation 60/40, khoảng 5 vòng. Agent thường không tra skill cho việc một bước tự làm được. https://agentskills.io/skill-creation/optimizing-descriptions
- [CT] So chạy có/không skill trong phiên mới; `skill-creator` tự động hóa; plugin có `claude plugin eval`. https://code.claude.com/docs/en/skills

## 3. Subagent
- [CT] Đáng tách: chạy song song, giữ output dài ngoài phiên chính, reviewer chưa thấy cách viết, giới hạn công cụ. "Handing the same task to a subagent doesn't make the answer any better." https://code.claude.com/docs/en/best-practices
- [CT](*) Đa agent tốn 3-10 lần token; chia theo vai (người viết, người test, người review) thường phản tác dụng, nên chia theo ranh giới ngữ cảnh; ngoại lệ tốt là agent kiểm chứng. https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them
- [CT] Agent teams ở plan mode tốn khoảng 7 lần token. https://code.claude.com/docs/en/costs
- [CT](*) `tools` là allowlist; bỏ `Skill` khỏi đó là chặn hẳn skill; `skills:` nạp sẵn toàn văn; MCP phải khai `mcp__server__*`; `model` mặc định theo phiên cha, việc đơn giản dùng `haiku`. https://code.claude.com/docs/en/sub-agents

## 4. MCP, ngân sách ngữ cảnh, hook
- [CT] MCP tool mặc định deferred: chỉ tên tool và hướng dẫn server vào context. CLI (`gh`...) vẫn rẻ hơn; tắt server không dùng; CLAUDE.md dưới 200 dòng; hook lọc output test. https://code.claude.com/docs/en/costs
- [CT] Output MCP mặc định tối đa 25.000 token. https://code.claude.com/docs/en/mcp
- [CT](*) "smallest set of high-signal tokens", bộ tool tối thiểu, nạp just-in-time. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- [CT] Chỉ dẫn chữ không được cưỡng chế; luật không ngoại lệ dùng hook hoặc deny rule; hook kiểu `prompt`/`agent` không tất định; "If you ever find yourself at forty of them, most are probably preferences"; `Stop` hook để ép chạy kiểm tra. https://code.claude.com/docs/en/best-practices

## 5. Prompt cho mô hình đời mới
- [CT] "Where you might have said 'CRITICAL: You MUST use this tool when...', you can use more normal prompting"; nói lý do; nói nên làm gì thay vì cấm; "Prefer general instructions over prescriptive steps"; theo dõi việc lạm dụng subagent. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- [CT] Chữ in hoa làm mô hình áp luật quá tay; bị bỏ sót thì rút ngắn file hoặc chuyển thành hook. https://code.claude.com/docs/en/best-practices

## Đối chiếu repo (chỉ đọc)

| # | Mức | Chỗ lệch | Bằng chứng |
|---|---|---|---|
| 1 | Cao | Subagent không có `Skill`, không có `skills:`, nhưng vai bắt dùng skill | `.claude/agents/dev.md:4`, `reviewer.md:4`, `researcher.md:4`; `agents/roles/dev.md:33-45` |
| 2 | Cao | Bắt dùng `xerj_def`/`xerj_search` nhưng allowlist không có `mcp__*`; đồng thời cấm grep | `agents/roles/dev.md:46`, `AGENTS.md:26-28`, `.claude/agents/dev.md:4-5`. Phiên researcher này cũng không có tool MCP hay `Skill` |
| 3 | Cao | `wayfinder`, `retro`, `to-tickets`, `to-spec` đặt `disable-model-invocation: true` nhưng lead được giao dùng | `.agents/skills/{wayfinder,retro,to-tickets}/SKILL.md` frontmatter; `agents/roles/lead.md:107,112,116` |
| 4 | Cao | `ub-mode` bảo "Commit often... Push to the main line", trái luật git, lại là skill bắt buộc của dev; mô tả chỉ bật khi gõ `/ub-mode` | `.agents/skills/ub-mode/SKILL.md:6,148-152`; `AGENTS.md:47`; `agents/roles/dev.md:44` |
| 5 | Cao | Vai mô tả `ub-mode` là Boy Scout 80/20, hàm > 30 dòng; skill không hề có nội dung đó | `agents/roles/dev.md:57-64`, `lead.md:117`; toàn bộ `ub-mode/SKILL.md` |
| 6 | Cao | Ngưỡng cũ còn nguyên và lệch nhau: ≤2 file, 45 dòng, 30 dòng, 50 dòng diff. CLAUDE.md toàn cục nói phân làn không đếm file | `AGENTS.md:12,14,37`; `dev.md:58,119,122`; `lead.md:146` |
| 7 | Cao | Fast-Path miễn đọc, dev lại "BẮT BUỘC 100%" tra skill trước mọi lần sửa file | `AGENTS.md:12,22`; `dev.md:34-42` |
| 8 | Cao | Bản cá nhân `~/.claude/skills` (trỏ `~/Documents/skill`) đè bản dự án cùng tên, nội dung khác (byte): archify 15749/7812, diagram-design 30799/23366, open-code-review 12632/7207, to-tickets 5812/4933 | `wc -c` hai nơi |
| 9 | Vừa | Khoảng 19 skill dùng `triggers:`, Claude Code bỏ qua | ví dụ `.agents/skills/{investigate,browse,xerj,qa-web,cso}/SKILL.md` frontmatter |
| 10 | Vừa | `description` không quote có `: ` nên nhiều khả năng YAML hỏng | `.agents/skills/sparc-methodology/SKILL.md:3`, `mentor-hoc-tap/SKILL.md:3` (chưa chạy validator) |
| 11 | Vừa | Dev được khuyên skill không có trong dự án (`java-coding-standards`, `coding-standards`; chỉ có ở bản cá nhân); lead/dev liệt kê 11-20 skill nên không còn là tín hiệu | `dev.md:45,47,49-68`; `lead.md:107-118` |
| 12 | Vừa | Số skill lớn (50 trong `.agents/skills`, thêm skill cá nhân và plugin) so với ngân sách 1% | [SL] riêng mô tả dự án ước 3.000 token; kiểm bằng `/doctor` |
| 13 | Vừa | `deep-research` cần MCP firecrawl/exa mà researcher không có | `.agents/skills/deep-research/SKILL.md:3`; `.claude/agents/researcher.md:4` |
| 14 | Vừa | `docker-patterns` 559 dòng, `api-design` 524 dòng, vượt 500, không tách `references/` | `wc -l` |
| 15 | Vừa | Chỉ dẫn gốc nạp mỗi phiên khoảng 26 KB (toàn cục 11,6 + dự án 14,4), dòng rất dài và nhiều CẤM/BẮT BUỘC; mục học tập lặp ở cả hai | `AGENTS.md:26-29,47,71-74`; `CLAUDE.md` |
| 16 | Vừa | Khoảng 550 deny rule và 60 ask rule, nhiều mẫu trùng | `.claude/settings.json:220-839` |
| 17 | Thấp | CLAUDE.md nói subagent có `Grep`, adapter lại cấm; header ghi `sync-adapters.ps1`, CLAUDE.md ghi `.py` | `CLAUDE.md:83,85`; `.claude/agents/dev.md:5,24` |
| 18 | Vừa | Quy trình chia theo vai nhiều bước (lead, dev, reviewer, QA, Gate 2), 21 adapter vai | `lead.md:133,146`; `.claude/agents/` |

## Kết quả thử nhanh
Không thử đo tỷ lệ kích hoạt: vai này chỉ được đọc. Repo đã có `scripts/skill-eval.py` (chấm chất lượng đầu ra theo rubric, đọc 30 dòng đầu không thấy đo trigger) và `evals/`.

## Rủi ro
Nguồn là tài liệu sống, hành vi Claude Code đổi theo phiên bản (trang skills nhắc tới v2.1.328). Nới allowlist tool làm tăng quyền của subagent, cần người dùng duyệt.

## Khuyến nghị (chờ người dùng duyệt)
Ba hướng:
- A. Chỉ sửa câu chữ vai và skill. Rẻ, nhưng lỗi #1, #2, #8 vẫn còn.
- B. Viết lại toàn bộ khung và cắt đa agent. Rủi ro vỡ hook, gate, test.
- C (khuyến nghị). Theo thứ tự: (1) thêm `Skill` và `mcp__xerj__*` vào adapter qua `sync-adapters`, hoặc dùng `skills:` cho 1-2 skill cốt lõi mỗi vai; (2) sửa/bỏ `ub-mode`, thống nhất một bộ ngưỡng; (3) gỡ bản trùng ở `~/.claude/skills`, sửa YAML, gộp `triggers` vào `description`; (4) rút AGENTS.md, rồi đo bằng bộ 20 câu cho 5 skill quan trọng trước và sau. Rủi ro: tăng token nạp sẵn và vỡ test adapter; khắc phục: làm từng vai, chạy test, so `/context`.

## Chưa xác minh
- Chưa chạy `claude plugin validate`, `/doctor`, `/context`, `/skill-doctor`.
- Chưa đọc hết phần cuối trang skills, sub-agents (khoảng 10-14 nghìn ký tự) và mục tool search của trang MCP.
- Chưa kiểm cách Codex, Antigravity, Kilo đọc các frontmatter trên; `triggers` có thể được công cụ khác dùng.
- Chưa kiểm `crapper`/`dryer`/`mutator` mà `ub-mode` nhắc có cài hay không.
- Chỉ đọc mẫu vài SKILL.md (frontmatter thì đọc 7 dòng đầu cả 50).

## Nguồn
Các liên kết ghi tại từng mục, đọc ngày 2026-12-26. Tất cả là chính thức (Anthropic, agentskills.io, agents.md, OpenAI, Gemini CLI).
