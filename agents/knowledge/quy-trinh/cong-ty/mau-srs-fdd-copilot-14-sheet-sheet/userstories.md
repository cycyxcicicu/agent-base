---
id: Design:cong-ty-mau-srs-fdd-copilot-userstories
kind: Design
title: Sheet UserStories trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet UserStories srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet UserStories của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet UserStories

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet UserStories phần 1/3
- Quy tắc phân chia năng lực Brain vs Pilot — Bên thứ 3 (The Brain: Grok/Gemini/OpenAI) nắm 70–95% năng lực NLP, reasoning, intent parsing; Team phát triển (The Pilot) nắm 50–70% execution, state management, tool calling, validation, và UI sync — (sheet UserStories, ô E2:H2, E10:H10, E16:H16, E22:H22)
- Quy tắc điều chỉnh giọng văn (Tone Adjustment) — Chỉ cập nhật phần Script kịch bản, tuyệt đối không làm thay đổi các Asset đã tạo trước đó; đồng bộ dữ liệu giữa UI Components (AI Space, AI OneTake) — (sheet UserStories, ô E5:G5)
- Quy tắc xử lý mơ hồ (Ambiguity Resolution) — Phát hiện yêu cầu chung chung thì đưa ra đúng 3 gợi ý; khi user chọn gợi ý cụ thể thì kích hoạt form thu thập dữ liệu tương ứng — (sheet UserStories, ô E8:G8)
- Quy tắc tổng hợp đa phương tiện (Cross-modal Synthesis) — Kết hợp OCR từ hình ảnh và Voice-to-Text từ âm thanh để tạo một kịch bản duy nhất đúng tone và đủ dữ liệu — (sheet UserStories, ô E9:G9)
- Tiêu chuẩn phản hồi hội thoại làm rõ — Hệ thống chỉ hỏi đúng 2–3 câu làm rõ (không hỏi lặp, không hỏi thừa); context phải giữ xuyên suốt multi-turn; thời gian phản hồi mỗi lượt <4 giây — (sheet UserStories, ô I12, I13)
- Quy tắc biên kịch tuân thủ luật chơi (Constraint-Based Scripting) — Pilot tiêm các quy tắc cứng vào prompt (ví dụ: "Video không quá 90 từ", "CTA ở giây 25", "Không dùng từ cấm TikTok") kết hợp dữ liệu cá nhân hóa (Personalization từ Repo 6) — (sheet UserStories, ô E14:G14)
- Quy tắc quản lý phiên bản phân cảnh (Interactive Storyboard Confirmation) — Lưu cả phiên bản cũ và mới của kịch bản, thực hiện Schema Sync JSON để các Workers (Repo 3) chỉ cập nhật đúng Asset bị thay đổi — (sheet UserStories, ô E15:G15)
- Quy tắc mỏ neo nhân vật và giọng đọc (Consistency Anchor) — Truy xuất ID Avatar và bộ thông số giọng nói (Voice ID, Pitch, Rate) từ User Profile Store (Repo 6) tiêm vào kịch bản; lưu "Seed" kịch bản để tái lập nhất quán — (sheet UserStories, ô G18)
- Tiêu chuẩn xử lý dữ liệu đầu vào — Nhận diện OCR <5 giây; hỗ trợ tối đa 10 ảnh hoặc 2000 ký tự text trong một lần gửi bộ dữ liệu có sẵn — (sheet UserStories, ô I20, I21)
- Quy trình kích hoạt Form nhập liệu gián đoạn (Human-in-the-loop Tool Calling) — Brain phát lệnh `trigger_form(type="product_specs")`, Pilot gửi tín hiệu qua WebSocket (Repo 2 -> Repo 1) mở Modal trên FE, tạm dừng luồng tư duy AI cho tới khi nhận Event `Form_Submitted` — (sheet UserStories, ô E26:G26)
- Tiêu chuẩn phê duyệt kịch bản (Confirmation Logic) — Để tránh lãng phí chi phí API và GPU render, Pilot bắt buộc hiển thị nút "Phê duyệt kịch bản" kèm Preview; Brain chỉ lặp refine khi user bấm sửa — (sheet UserStories, ô E27:G27)
- Tiêu chuẩn Scrape sản phẩm — Scrape Playwright qua link URL hoàn thành <8 giây, tự động lọc sạch thông tin cá nhân/nhạy cảm — (sheet UserStories, ô I25)
- Tiêu chuẩn kịch bản AIDA — Tuân thủ 4 phần (Attention, Interest, Desire, Action), gợi ý subtitle mẫu cho từng phần; nếu thiếu template chỉ định thì tự động fallback về template mặc định — (sheet UserStories, ô G24, I24)

### sheet UserStories phần 2/3
- Quy tắc kiểm soát tính nhất quán Avatar (Avatar Consistency) — Pull `avatar_id` và style từ Shared State, tiêm cứng vào template prompt; hệ thống tự động kiểm tra đối soát ảnh/video output, nếu sai tự động kích hoạt tạo lại (regenerate) hoặc fallback — (sheet UserStories, ô G31, I31)
- Tiêu chuẩn duy trì văn phong và giọng đọc (Tone & Voiceover Consistency) — Kịch bản/subtitle phải nhất quán tone (vui tươi, gần gũi), kiểm định qua LLM critic/rule-based, SLA refine tone <10 giây; Voiceover dùng chuẩn tốc độ ~140–160 từ/phút, giữ cố định accent giữa các đoạn chia nhỏ — (sheet UserStories, ô G32:I33)
- Quy tắc bảo toàn thông điệp cốt lõi khi tinh chỉnh (Refinement Message Anchor) — Dù refine kịch bản nhiều lần, Pilot tiêm quy tắc cứng giữ nguyên thông điệp chính từ Shared State, tự động so sánh similarity để tránh lệch lạc tư tưởng — (sheet UserStories, ô G34, I34)
- Quy trình cá nhân hóa đa tầng (Multi-tier Personalization) — Tự động truy xuất Tag hồ sơ (`industry`, `target_audience`, `style`) từ Repo 6 tiêm vào prompt; truy vấn ngữ nghĩa (Semantic Search qua RAG) từ Vector DB (Repo 9) cho các tài liệu riêng (PDF cẩm nang) hoặc chiến dịch cũ để khôi phục trạng thái làm việc — (sheet UserStories, ô G35, G38, G39, G40)
- Tiêu chuẩn an toàn và kiểm duyệt hai lớp (Two-stage Guardrails & Local Culture) — Pre-process Filter quét từ khóa nhạy cảm trước khi gửi tới Brain; Post-process Evaluation dùng model nhỏ ở Repo 5 quét kết quả cuối; bổ sung lớp kiểm duyệt văn hóa địa phương (kiêng kỵ Tết tại VN) — (sheet UserStories, ô G42, G45, G46, I46)
- Quy tắc giám sát và chuyển đổi dự phòng (Observability & Fail-over) — Gắn mã định danh Trace ID cho từng hành động để phân tách lỗi kịch bản (Brain) hay lỗi render (Worker Repo 3); giám sát CloudWatch AWS, nếu API OpenAI bị trễ (latency cao) thì Pilot tự động chuyển sang Gemini — (sheet UserStories, ô G43)
- Quy chuẩn tối ưu chi phí và chống lạm dụng (Cost Routing & Rate Limiting) — Áp dụng Complexity Scoring: điều hướng yêu cầu đơn giản về model rẻ hoặc model local; giới hạn tần suất dựa trên Redis: tối đa 10 request/phút cho Free tier và 50 request/phút cho Pro tier — (sheet UserStories, ô G44, G47)
- Chuẩn giao diện thời gian thực (Real-time UX & Streaming) — Refine văn bản hiển thị streaming từng phần (qua Vercel AI SDK), không để khoảng trống chờ quá 5 giây; thông báo lỗi thân thiện kèm nút "Thử lại" giữ nguyên state cũ — (sheet UserStories, ô G49, I49, G50, I50)
- Quy trình thông báo tác vụ nền (Background Task Orchestration) — Tác vụ nặng kéo dài 2–3 phút được theo dõi bằng Task ID; phát cảnh báo đa kênh (Push Notification, biểu tượng thanh công cụ) kèm link S3 xem thử (Preview) — (sheet UserStories, ô G51)
- Tiêu chuẩn minh bạch hoạt động AI (Agent Transparency & Content Package) — Hiển thị chuỗi trạng thái động "AI đang làm gì" (Đang đọc website -> Tìm kiếm phong cách -> Biên soạn kịch bản); kết quả trả về đóng gói đầy đủ Card/Box gồm kịch bản, ảnh thật và hashtags — (sheet UserStories, ô G52, G53)
- Cơ chế quản lý bộ nhớ ngắn hạn và dài hạn (Memory Tiering):
  - Long-term Memory: Lưu trữ User Profile và sở thích phủ định (negative preferences) trong Vector DB (Repo 9); thời gian nạp bộ nhớ khi user quay lại sau 24h <3 giây — (sheet UserStories, ô G54, I55, G56)
  - Short-term Memory: Lưu snapshot điểm nút quan trọng vào Redis; áp dụng Window Sliding và Brain Summarize khi vượt quá context window — (sheet UserStories, ô E57, G57)
  - Fact-checking & Entity Memory: Lưu trữ sự thật vào Knowledge Graph/Table riêng; Pilot đối chiếu xác minh thực thể (như tên chức danh, giám đốc) trước khi xuất kịch bản — (sheet UserStories, ô E58, G58)

### sheet UserStories phần 3/3
- Quy tắc xóa bộ nhớ có chọn lọc (Selective Forgetting): Khi người dùng yêu cầu quên thông tin về dự án (ví dụ dự án đã hủy), hệ thống bắt buộc kích hoạt cơ chế xóa dữ liệu tương ứng trong Vector DB và tất cả các bản tóm tắt (summaries) liên quan — "Memory Cleansing: Thực hiện lệnh xóa dữ liệu trong Vector DB và các bản tóm tắt liên quan đến dự án X" — (sheet UserStories, ô G59).
- Tiêu chuẩn bảo mật cô lập dữ liệu đã xóa: Mô hình AI/Agent bên thứ 3 không được phép duy trì khả năng truy cập hoặc gợi ý bất kỳ thông tin nào liên quan đến dự án đã bị xóa — "Sẽ không còn khả năng truy cập hay gợi ý bất cứ điều gì liên quan đến dự án đã xóa" — (sheet UserStories, ô E59).
- Quy chuẩn vòng đời dữ liệu tạm thời và nhạy cảm (TTL): Bắt buộc thiết lập cơ chế tự hủy (Time-to-Live) cho các thông tin tạm thời hoặc dữ liệu nhạy cảm theo quy định bảo mật — "TTL (Time-to-Live): Thiết lập cơ chế tự hủy cho các thông tin tạm thời hoặc thông tin nhạy cảm để tuân thủ quy định bảo mật (Link sang mục 7)" — (sheet UserStories, ô G59).

## Biểu mẫu, cột, trường, ID

### sheet UserStories phần 1/3
- Bảng ma trận đặc tả User Stories / Use Cases:
  - Cột A: `STT` — Mã phân nhóm chức năng cấp 1 (`1.0`, `2.0`, `3.0`, `4.0`, `5.0`).
  - Cột B: `Link Use-Case` — Liên kết mã Use Case chi tiết (`Use-Case01-PlaywrightCreateor`).
  - Cột C: `Chức năng chính của hệ thống (theo diagram) và các use-cases/ user stories cơ bản` — Mã User Story / Use Case (`US/UC-1.1` đến `US/UC-5.3`) và tên chức năng chính.
  - Cột D: Kịch bản tương tác người dùng / Mô tả tình huống (User Story Scenario / Description).
  - Cột E: `AI-Agent bên thứ 3 (Grok/Gemini/OpenAI) đảm nhiệm gì?` (Vai trò The Brain).
  - Cột F: `Tỷ lệ % do bên thứ 3` (dạng tỷ lệ phần trăm `70–80%` hoặc số thập phân `0.5`, `0.7`, `0.85`, v.v.).
  - Cột G: `AI-Agent tự phát triển (team) đảm nhiệm gì?` (Vai trò The Pilot).
  - Cột H: `Tỷ lệ % tự phát triển` (dạng tỷ lệ phần trăm `20–30%` hoặc số thập phân `0.5`, `0.3`, `0.15`, v.v.).
  - Cột I: `Ghi chú cho MVP` — Chứa tiêu chí chấp nhận (Acceptance Criteria), ngưỡng SLA thời gian và chỉ số kiểm thử.
  - Trường dữ liệu kỹ thuật và tham số:
    - Tool call: `trigger_form(type="product_specs")`
    - Event: `Form_Submitted`
    - Cấu trúc kịch bản: `AIDA` (Attention, Interest, Desire, Action)
    - Metadata avatar/voice: `avatar_id`, `Voice ID`, `Pitch`, `Rate`, `Seed`
    - Hyperlink: Ô D3 liên kết tới `http://toktak.ai/`

### sheet UserStories phần 2/3
- Bảng ma trận đặc tả User Stories / Use Cases:
  - Cột A: `STT` — Mã phân nhóm chức năng (`6.0`, `7.0`, `8.0`, `9.0`).
  - Cột B: `Link Use-Case` — Liên kết mã Use Case chi tiết (`Use-Case01-PlaywrightCreateor`).
  - Cột C: `Chức năng chính của hệ thống (theo diagram) và các use-cases/ user stories cơ bản` — Mã User Story / Use Case (`US/UC-5.3` đến `US/UC-9.5`).
  - Cột D: Kịch bản tương tác người dùng / Mô tả tình huống (User Story Scenario / Description).
  - Cột E: `AI-Agent bên thứ 3 (Grok/Gemini/OpenAI) đảm nhiệm gì?` (Vai trò The Brain).
  - Cột F: `Tỷ lệ % do bên thứ 3` (các giá trị thập phân `0.5`, `0.6`, `0.7`, `0.0`, `0.3`, `0.4`, hoặc dải phần trăm `20–30%`, `0–10%`, `60–70%`).
  - Cột G: `AI-Agent tự phát triển (team) đảm nhiệm gì?` (Vai trò The Pilot).
  - Cột H: `Tỷ lệ % tự phát triển` (các giá trị thập phân `1.0`, `0.7`, `0.9`, `0.6`, hoặc dải phần trăm `70–80%`, `90–100%`, `30–40%`).
  - Cột I: `Ghi chú cho MVP` — Chứa tiêu chí nghiệm thu SLA, tốc độ đọc, tỷ lệ lỗi, cơ chế fallback.
  - Các tham số, trường dữ liệu kỹ thuật:
    - User Profile Tags: `industry: fashion`, `target_audience: Gen Z`, `style: streetwear`
    - Thông số Voiceover: giọng nữ miền Bắc, tốc độ `140–160 từ/phút`, `accent`
    - Rate Limit thresholds: `10 req/phút` (Free), `50 req/phút` (Pro)
    - Định danh kiểm thử & tracing: `Trace ID`, `Task ID`
    - Công nghệ lưu trữ & streaming: `Redis`, `Vector DB`, `ELK`, `CloudWatch (AWS)`, `S3`, `Vercel AI SDK`, `WebSocket`

### sheet UserStories phần 3/3
- Trường chức năng và kịch bản:
  - Tên kịch bản: `"Quên có chọn lọc và Bảo mật trí nhớ" (Selective Forgetting & Privacy)` (ô D59).
  - Đối tượng dữ liệu: `dự án X` (ô D59, G59).
  - Cơ chế kỹ thuật:
    - `Memory Cleansing` (Xóa trong Vector DB và bản tóm tắt) (ô G59).
    - `TTL (Time-to-Live)` (Cơ chế tự hủy dữ liệu tạm thời/nhạy cảm) (ô G59).
- Cấu trúc cột sheet UserStories tại dòng 59:
  - Cột D: Mô tả kịch bản người dùng (nhập liệu text).
  - Cột E: Trách nhiệm AI-Agent bên thứ 3 (nhập liệu text).
  - Cột G: Trách nhiệm AI-Agent tự phát triển (nhập liệu text).
  - Các cột A, B, C, F, H, I ở dòng 59 không có dữ liệu tại phần trích xuất 3/3 (mã `US/UC-9.5` nằm tại ô C59 cuối phần 2/3).

## Liên kết

### sheet UserStories phần 1/3
- Liên kết trong workbook:
  - Sheet `Actors_Peronas`: Tương ứng với các vai trò User, AI-Agent-Service (The Pilot), AI-Generator-Services (The Brain), Memory-Storage-System (Redis/Vector DB), Business-Services/ Functions (Workers/Lambda).
  - Sheet `UserStories` phần 2/3 (c012): Tiếp nối nội dung từ dòng 31 (US/UC-5.3) đến hết nhóm 9.0.
- Liên kết mã nguồn và kiến trúc theo phân hệ (Repo):
  - `Repo 1`: Giao diện người dùng Web/Mobile (AI Space, AI OneTake, Modal Form, Chat UI).
  - `Repo 2`: Gateway / Backend giao tiếp WebSocket với Repo 1.
  - `Repo 3`: Workers nội bộ render hình ảnh, video thực tế (Dall-E, Stable Diffusion, Lambda render).
  - `Repo 5 hoặc 9`: Công cụ phân tích hình ảnh (Image Analysis), bộ lọc an toàn Evaluator.
  - `Repo 6`: Hệ thống lưu trữ hồ sơ người dùng (User Profile Store, Brand Voice, State Schema, Personalization).
  - `Repo 9`: Cơ sở dữ liệu Vector DB lưu trữ dữ liệu kiến thức, tài liệu tương tự.
- Liên kết website bên ngoài:
  - `http://toktak.ai/` (liên kết tại ô D3).

### sheet UserStories phần 2/3
- Liên kết trong workbook:
  - Sheet `UserStories` phần 1/3 (c011): Kết nối liền mạch nhóm 5.0 (C31: US/UC-5.3 được định nghĩa ở c011 và chi tiết hóa ở c012).
  - Sheet `UserStories` phần 3/3 (c013): Tiếp nối chi tiết của US/UC-9.5 từ dòng 59 trở đi.
  - Sheet `Actors_Peronas`: Tham chiếu 5 vai trò chính của hệ thống.
- Liên kết hệ thống phần mềm và hạ tầng (Repo & Cloud):
  - `Repo 1`: Giao diện người dùng Web/Mobile (AI Space, hiển thị Card/Box gói nội dung, cập nhật trạng thái động).
  - `Repo 2`: Gateway backend điều phối WebSocket và streaming.
  - `Repo 3`: Workers nội bộ render video/audio (Job tracking, Task ID).
  - `Repo 5`: Model nhỏ guardrails phục vụ lọc an toàn và kiểm duyệt nội dung văn hóa địa phương.
  - `Repo 6`: User Profile Store lưu trữ tag sở thích người dùng, Brand Voice, và metadata phong cách.
  - `Repo 9`: Vector Database lưu trữ vector embeddings cho RAG, tài liệu tải lên (PDF cẩm nang bán hàng), và long-term memory.
  - Hệ thống hạ tầng: AWS CloudWatch (giám sát độ trễ API, failover OpenAI -> Gemini), ELK Stack (ghi log phân tích và kiểm toán vi phạm), AWS S3 (lưu trữ media và sinh Smart Link).

### sheet UserStories phần 3/3
- Liên kết với sheet `UserStories` phần 2/3 (c012): Tiếp nối dòng 59 (mã định danh `US/UC-9.5` nằm tại ô C59 ở cuối phần c012 thuộc nhóm 9.0 Quản trị bộ nhớ).
- Liên kết nội bộ sheet `UserStories`: Tham chiếu `Link sang mục 7` tại ô G59 trỏ tới mục 7.0 "Observability, Security & Payment Routing" (dòng 41–47) liên quan đến bảo mật dữ liệu, PII masking và kiểm soát rủi ro.
- Liên kết hệ thống hạ tầng: Liên kết tới `Vector DB` (tương ứng Repo 9 lưu trữ vector embedding / long-term memory).

## Chỗ chưa rõ

### sheet UserStories phần 1/3
- Không có hình ảnh đính kèm trong sheet.
- Dòng 31 bị ngắt ở cuối file c011 (chỉ có mã US/UC-5.3 tại ô C31, toàn bộ nội dung kịch bản D31 đến I31 nằm ở c012).
- Các dòng US/UC-1.6, US/UC-1.7, US/UC-4.4, US/UC-4.5 không có giá trị tỷ lệ phần trăm phân chia tại các cột F và H trong file gốc.
- Các liên kết Use Case cụ thể tại cột B chỉ ghi `Use-Case01-PlaywrightCreateor` cho một số dòng, các dòng khác để trống chưa điền mã Use Case chi tiết.

### sheet UserStories phần 2/3
- Không có hình ảnh đính kèm trong sheet.
- Cột B (`Link Use-Case`) chỉ ghi `Use-Case01-PlaywrightCreateor` ở một số dòng (dòng 34, 42, 45, 49, 50, 51, 52, 53, 57), các dòng còn lại để trống.
- Cột I (`Ghi chú cho MVP`) ở các dòng 37, 38, 39, 40, 42, 43, 44, 47, 51, 52, 53, 54, 57, 58 để trống (không có ghi chú riêng).
- Dòng 59 bị ngắt ở cuối file c012 (chỉ có mã `US/UC-9.5` tại ô C59, nội dung chi tiết nằm ở file c013 phần 3/3).
- Cột F và H ở dòng US/UC-7.3 và US/UC-8.3, US/UC-8.4, US/UC-8.5 không có dữ liệu tỷ lệ phân chia phần trăm giữa bên thứ 3 và team trong file gốc.

### sheet UserStories phần 3/3
- Không có hình ảnh đính kèm (sheet UserStories có metadata ảnh: 0).
- Các cột F59 (tỷ lệ % bên thứ 3), H59 (tỷ lệ % tự phát triển) và I59 (ghi chú cho MVP) để trống trong file gốc.
- Ô C59 nằm ở file c012, file c013 chỉ chứa các ô D59, E59, G59.
