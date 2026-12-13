# Sổ tay dự án (PROJECT-NOTES)

Bộ nhớ chung của dự án cho mọi agent. **Đọc file này (và `docs/notes/inbox/`) trước khi bắt đầu việc.**

- Chỉ **Tech Writer** sửa file này, bằng cách gộp các ghi chú từ `docs/notes/inbox/` sau mỗi lần merge (xem `agents/protocols/handoff-note.md`).
- Mỗi mục có ID (N-001, N-002...), ngày, nguồn (T-xxx và agent), và **phạm vi ảnh hưởng** (file hoặc module).
- Mục hết đúng thì gạch bỏ và ghi lý do, đừng xóa im lặng.
- Các bài học đặc thù domain `gdt-workspace` / `tiktok_shoppe_jt` đã được tách sang `profiles/gdt/PROJECT-NOTES.md`.

## Trạng thái hiện tại

Đang tái cấu trúc tách lớp Core / Profile dự án (`profiles/gdt/`) và làm sạch cổng kiểm CI trên nhánh `refactor/01-profile-and-cleanup`.

## Lưu ý và bẫy đã gặp

| ID | Ngày | Nguồn | Phạm vi | Lưu ý |
|---|---|---|---|---|
| N-1090 | 2026-11-30 | `LEARN` | Toàn cục | Tin bảng tóm tắt phái sinh và dán template kỹ thuật rập khuôn gây sai nghiệp vụ (TC_ACC-2120, TC_ACC-2092) |
| N-1091 | 2026-11-30 | `LEARN` | Toàn cục | [Bài học] Tên Suite TestLink phải lấy nguyên văn từ Google Sheet Planning (<=100 ký tự); tách hẳn UT_xx về Code+Excel RTM, không dán hộp kỹ thuật vào ca UI |
| N-003 | 2026-10-28 | `KNOWLEDGE-DIAGRAMS-EPIC` | Toàn cục | Bẫy tọa độ 2D của LLM: Tuyệt đối không để AI tính toán tọa độ x, y, width, height để sinh XML Draw.io thô vì tỷ lệ lệch dây nối và đè chữ lên tới 85%. Bắt buộc dùng Auto-Layout (CSV Import, D2, Mermaid, Diagrams Python). |
| N-004 | 2026-10-28 | `KNOWLEDGE-DIAGRAMS-EPIC` | Toàn cục | Tránh ô nhiễm bộ khung: Không commit dữ liệu runtime của dự án ngoài (inbox notes, task board, proposals) lên repo framework agent-base; bắt buộc duy trì vành đai cách ly trong .gitignore. |
| N-049 | 2026-11-09 | `LEARN` | Toàn cục | 1. Antigravity IDE đọc ~/.gemini/GEMINI.md làm user_global có độ ưu tiên cao nhất đè lên mọi file; nếu thiếu luật ở đây thì model vẫn chạy grep. 2. Worktree mới tạo nếu thiếu GEMINI.md sẽ mất ngữ cảnh Antigravity. 3. MCP AST (xerj) chỉ tìm được symbol/hàm/lớp, không tìm được chuỗi text tự do trong JSX/i18n, khiến Agent tự chế python script làm grep-proxy. |
| N-050 | 2026-11-09 | `LEARN` | Toàn cục | [Bài học] Giải quyết triệt để lỗi Agent dùng grep trên toàn bộ nền tảng Antigravity IDE, Claude Code và các Git Worktrees. |
| N-052 | 2026-11-10 | `LEARN` | Toàn cục | Cần lưu ý khi triển khai Mở khóa Git Claude Code 2 tầng & Bẫy XERJ prefix ax-* để tránh tái diễn lỗi trong các phiên làm việc tiếp theo. |
| N-053 | 2026-11-10 | `LEARN` | Toàn cục | [Bài học] Claude Code chuẩn hóa khoảng trắng/ngoặc ở subcommandResults nên các rule deny git không gắn verb suy biến thành git * và chặn sạch mọi lệnh git; giữ mẫu có verb ở .claude/settings.json + ~/.claude/settings.json và đẩy bắt mẹo lách sang scripts/security-hook.py. Khi tra MCP xerj_def/xerj_search luôn truyền prefix dự án vì mặc định ax-* trả 0 hits; safe-search.py (limit 10/max 20) chỉ dùng cho text thuần/i18n/UI. |
| N-089 | 2026-11-13 | `LEARN` | Toàn cục | Agent làm việc thụ động, chỉ sửa code xong dừng lại khiến bài học bị trôi mất theo context; hoặc lạm dụng tìm kiếm diện rộng làm kéo dài thời gian sửa lỗi nhỏ lên gần 1 giờ. |
| N-090 | 2026-11-13 | `LEARN` | Toàn cục | [Bài học] Quy chuẩn hoá tự động hoá học hỏi: Agent bắt buộc tự kích hoạt ghi nhận bài học qua knowledge.py learn và harness-reflect sau mỗi lần sửa bug hoặc khi nhận uốn nắn từ người dùng, không chờ người dùng nhắc. |
| N-092 | 2026-11-13 | `LEARN` | Toàn cục | Agent tự review code của chính mình sẽ bị confirmation bias; Leaf Code không có Feature Flag gây nguy cơ rollback không kịp khi sự cố. |
| N-093 | 2026-11-13 | `LEARN` | Toàn cục | [Bài học] Phân loại rõ Trunk Code (soi kỹ từng dòng) vs Leaf Code (Feature Gated đọc lướt). Áp dụng Adversarial Reviewer zero-context và tách bạch Merge-Ready 80% vs Launch-Ready 20%. |
| N-452 | 2026-11-19 | `LEARN` | Toàn cục | Chèn Markdown thô làm rác ký tự trên doc; ảnh ERD ngang làm tràn trang; ngắt dòng BR không chuẩn làm in đậm không đồng đều. |
| N-453 | 2026-11-19 | `LEARN` | Toàn cục | [Bài học] ERD nhúng Docs bắt buộc dạng vuông 1:1 (420x420pt) chống tràn lề; dưới ERD có bảng 6 cột header Navy; danh sách Business Rules bắt buộc 100% in đậm đồng bộ; cấm chèn Markdown thô vào Docs API. |
| N-1039 | 2026-11-29 | `HARVEST-ALL-CHATS` | Toàn cục | Bẫy vội vàng code khi chưa vẽ sơ đồ: Tuyệt đối cấm nhảy vào viết code khi chưa hoàn thiện sơ đồ luồng Sequence Diagram phân làn Swimlane và hồ sơ đặc tả Spec-First. |
| N-1041 | 2026-11-29 | `HARVEST-ALL-CHATS` | Toàn cục | Bẫy hardcoded đường dẫn máy cá nhân: Không bao giờ gắn cứng /Users/... vào code hay script; bắt buộc dùng Smart Worktree Discovery và biến môi trường. |
| N-1042 | 2026-11-29 | `HARVEST-ALL-CHATS` | Toàn cục | Bẫy tốn tài nguyên do Cronjob Polling: Thay vì polling quét liên tục làm nghẽn DB, bắt buộc dùng Async Event-Driven Worker kích hoạt theo sự kiện. |
| N-1043 | 2026-11-29 | `HARVEST-ALL-CHATS` | Toàn cục | Bẫy khen sơ đồ mà không xem ảnh: Sơ đồ vẽ xong bắt buộc xuất ảnh PNG và xem lại trực quan bằng mắt, cấm nói "đẹp" mà chưa kiểm tra. |
| N-1046 | 2026-11-29 | `HARVEST-ALL-CHATS` | Toàn cục | [Bài học] Bài học về chuyển giao môi trường: Luôn chạy scripts/doctor.py kiểm tra cổng và Git identity trước khi chạy dự án trên máy mới. |
| N-1047 | 2026-11-29 | `HARVEST-ALL-CHATS` | Toàn cục | [Bài học] Bài học về bóc tách tri thức từ chat: Thường xuyên chạy harvest-chat để thu hoạch các bài học người dùng chỉ đạo trên cả Claude Code và Antigravity. |

## Quyết định quan trọng

(tóm tắt một dòng kèm liên kết tới ADR trong `docs/adr/`)

| ID | Ngày | Quyết định | ADR |
|---|---|---|---|
| N-1092 | 2026-11-30 | Áp chuẩn 9 trường trong testlink-happycase-gdt/SKILL.md và chạy testlink-lint.py đạt 0 lỗi trước khi đẩy MCP | Theo `LEARN` |
| N-005 | 2026-10-28 | Quyết định chuẩn hóa sơ đồ kiến trúc Draw.io thông qua định dạng CSV Auto-Layout (Header # style, # connect, # layout: auto) và Python diagrams thay vì viết XML mxGraphModel trực tiếp. | Theo `KNOWLEDGE-DIAGRAMS-EPIC` |
| N-006 | 2026-10-28 | Quyết định phân tách tri thức: Giữ nguyên doc/ và .ai-rules/ ở gốc workspace làm la bàn chung; agent-base chỉ sao phần dùng chung được (quy trình, chuẩn, mẫu) vào agents/knowledge và agents/templates, dữ liệu dự án ở lại bên ngoài. | Theo `KNOWLEDGE-DIAGRAMS-EPIC` |
| N-051 | 2026-11-09 | 1. Cài đặt Hard Shim exit code 2 tại ~/.gemini/antigravity/bin/grep và find. 2. scripts/worktree-manager.py tự động symlink GEMINI.md và CLAUDE.md sang 100% worktree. 3. Phân định rõ ràng: Tra cứu symbol dùng MCP xerj/graphify; đọc file đã biết dùng read_file; tìm chuỗi text thuần phải dùng công cụ giới hạn dòng an toàn, cấm quét thô. | Theo `LEARN` |
| N-054 | 2026-11-10 | Chuẩn hóa giải pháp kỹ thuật theo đề xuất và bài học từ vai trò architect. | Theo `LEARN` |
| N-091 | 2026-11-13 | Thiết lập cơ chế Tự Trị Học Hỏi (Autonomous Self-Learning Gate): Tự kích hoạt chu trình learn + harness-reflect sau mỗi lần pass test hoặc nhận phản hồi; đồng thời áp trần Fast-Path <= 5 phút, Search Ceiling = 1 call, Single-Anchor >= 8 ký tự, Anti-cascade read <= 50 dòng. | Theo `LEARN` |
| N-094 | 2026-11-13 | Cập nhật AGENTS.md, reviewer.md, merge-gate.py và tạo launch-gate.py kiểm toán traffic trước Production. | Theo `LEARN` |
| N-454 | 2026-11-19 | Layout 2 cột vuông cho ERD; Native Google Docs API; 100% bold cho toàn bộ danh sách BR01..BRxx. | Theo `LEARN` |
| N-1083 | 2026-11-29 | Quyết định quy trình 3 phương án đối trọng: Mỗi lần đề xuất giải pháp bắt buộc phải có 3 phương án (A: bám code cũ, B: over-engineering, C: tối ưu đúng trọng tâm) và 1 khuyến nghị dứt khoát. | Theo `HARVEST-ALL-CHATS` |
| N-1085 | 2026-11-29 | Quyết định chuẩn hóa đa nền tảng: Bác sĩ chẩn đoán scripts/doctor.py Mục 7 tự động phát hiện OS, Git identity, thư mục worktree và xung đột cổng. | Theo `HARVEST-ALL-CHATS` |

## Quy ước phát hiện thêm

(điều chưa có trong `agents/stacks/` hay `PROJECT.md`. Khi đã ổn định thì đề xuất đưa vào các file đó và ghi ở đây là đã chuyển)

- **[N-007 - 2026-10-28]** (`KNOWLEDGE-DIAGRAMS-EPIC`): Khi người dùng cần sơ đồ kiến trúc có thể chỉnh sửa tay trên Draw.io, Agent ưu tiên xuất khối mã CSV kèm hướng dẫn 4 bước Insert CSV vào diagrams.net.
- **[N-008 - 2026-10-28]** (`KNOWLEDGE-DIAGRAMS-EPIC`): Mọi node tri thức mới sinh ra từ chu trình phản tư luôn mang trạng thái state: draft và phải qua 11 Validators CMMI L3 trước khi con người nghiệm thu.
- **[N-1086 - 2026-11-29]** (`HARVEST-ALL-CHATS`): Quy ước kiểm tra sơ đồ bằng mắt: Mọi sơ đồ Draw.io vẽ ra bắt buộc xuất ảnh PNG và xem lại trực quan trước khi kết luận đạt yêu cầu.
- **[N-1087 - 2026-11-29]** (`HARVEST-ALL-CHATS`): Quy ước giải trình Git Diff: Khi cập nhật AGENTS.md, giải thích rõ ràng cho người dùng nguồn gốc ~2.000 dòng diff do cơ chế nhân bản sang nhiều adapter.
- **[N-1088 - 2026-11-29]** (`HARVEST-ALL-CHATS`): Quy ước Zero-Chat Bleeding: Cấm xả log kiểm thử dài vào khung chat, luôn ghi chi tiết ra file note và chỉ báo tóm tắt 3 dòng.
- **[N-1089 - 2026-11-29]** (`HARVEST-ALL-CHATS`): Quy ước quản lý Git Worktrees tập trung: 100% Worktrees tạo tại thư mục tập trung ngoài workspace và cập nhật sổ bộ qua worktree-manager.py.

## Việc dở dang và nợ kỹ thuật

| ID | Ngày | Nguồn | Mô tả | Ưu tiên |
|---|---|---|---|---|

## Giả định chưa kiểm chứng

| ID | Ngày | Nguồn | Giả định | Cách kiểm chứng |
|---|---|---|---|---|

## Câu hỏi còn mở cho người dùng

| ID | Ngày | Câu hỏi | Trạng thái |
|---|---|---|---|
