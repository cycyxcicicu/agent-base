---
id: Design:cong-ty-mau-srs-fdd-copilot-use-case01-playwrightcreateor
kind: Design
title: Sheet Use-Case01-PlaywrightCreateor trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet Use-Case01-PlaywrightCreateor srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet Use-Case01-PlaywrightCreateor của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet Use-Case01-PlaywrightCreateor

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Use-Case01-PlaywrightCreateor phần 1/19
- Quy tắc Supervisor Router Node: `Chat_bot_agent` đóng vai trò Supervisor, dùng Semantic Router để phân luồng người dùng: nếu hỏi cách làm/giá tiền/hướng dẫn thì gọi `User_manual_Agent`; nếu yêu cầu tạo video/làm ảnh/viết kịch bản thì gọi `Create_content_agent`; nếu là xã giao thì tự trả lời — "Chat_bot_agent (Supervisor) ... Router Node để phân loại" — (sheet Use-Case01-PlaywrightCreateor, ô I70).
- Tiêu chuẩn phân tích thông tin S.S.C.B: `Node-CheckContentType` phân tích yêu cầu tạo content theo 4 thành phần bắt buộc: `Subject` (chủ đề), `Style` (phong cách), `Context` (ngữ cảnh), `Background` (bối cảnh); trả về `is_enough` (true/false) cùng danh sách `missing_info` — "Node-CheckContentType phân tích thiếu thông tin (S.S.C.B: Subject, Style, Context, Background)" — (sheet Use-Case01-PlaywrightCreateor, ô H6).
- Quy tắc điều hướng phân loại Content Type:
  - Nếu thông tin chưa đủ: hỏi bổ sung qua chat và validate; nếu vẫn thiếu thì quay lại phân tích — "Nếu thiếu → thông báo + hỏi bổ sung ... Validate dữ liệu bổ sung" — (sheet Use-Case01-PlaywrightCreateor, ô H7).
  - Nếu đủ: phân loại vào 1 trong 12 loại chuẩn (sản phẩm, sự kiện, vui chơi, gia đình, quảng cáo, giáo dục, nghệ thuật, meme, infographic, logo, banner, custom) — "Nếu đủ → phân loại loại content (sản phẩm, sự kiện, vui chơi, gia đình, quảng cáo, giáo dục, nghệ thuật, meme, infographic, logo, banner, custom)" — (sheet Use-Case01-PlaywrightCreateor, ô H7, J11).
  - Ngoại lệ phân loại: Nếu loại không khớp danh sách chuẩn thì gán mặc định là `"custom"` và hỏi người dùng mô tả thêm — "Nếu loại content không khớp danh sách → default "custom" và hỏi user mô tả thêm" — (sheet Use-Case01-PlaywrightCreateor, ô I7).
- Quy trình tương tác Human-In-The-Loop (HITL) qua Form động:
  - `Node-NeededForm` sinh form JSON động với các trường bắt buộc/tùy chọn theo từng loại content; dừng luồng đợi người dùng điền qua cơ chế `interrupt_before` của LangGraph — "Node-NeededForm gen form dynamic ... Node: Generate_Form (Interrupt): Tạo JSON input_form gửi về client. Dừng luồng" — (sheet Use-Case01-PlaywrightCreateor, ô H8, I70).
  - Nếu người dùng không dùng form mà chỉ chat: hệ thống tự động parse chat để auto-fill form — "Nếu user không dùng form (chat only) → parse chat để auto-fill form" — (sheet Use-Case01-PlaywrightCreateor, ô I8).
  - Kiểm soát chất lượng dữ liệu form: LLM AI validate dữ liệu; nếu dữ liệu rác hoặc thiếu ý nghĩa thì mở lại form kèm hướng dẫn; nếu hợp lệ thì chuyển sang sinh kịch bản — "Validate dữ liệu form (LLM AI) ... Nếu thiếu/tồi → reopen form + hướng dẫn" — (sheet Use-Case01-PlaywrightCreateor, ô H8, D181).
- Tiêu chuẩn hoàn thiện kịch bản: `Node-BuildPlaywrightForming` sinh kịch bản chi tiết gồm tổng quan, ý tưởng, các thành phần, kèm search reference nếu cần; nếu người dùng từ chối (reject) thì quay lại bước 3.1 để chỉnh sửa thông tin — "Node-BuildPlaywrightForming gen kịch bản chi tiết ... User xác nhận kịch bản (OK → tiếp, reject → quay 3.1)" — (sheet Use-Case01-PlaywrightCreateor, ô H8, I8).
- Cơ chế chuyển giao Orchestrator: Sau khi người dùng xác nhận kịch bản, hệ thống thông báo "đang thực thi", kết thúc Orchestrator 1 (lập kế hoạch/kịch bản) và kích hoạt Orchestrator 2 (thực thi sinh nội dung) — "Notify "đang thực thi" → kết thúc Orchestrator 1, trigger Orchestrator 2 (thực thi gen content)" — (sheet Use-Case01-PlaywrightCreateor, ô H8, K6).
- Quy chuẩn xử lý lỗi, timeout và chống spam:
  - Session timeout: Quá 5 phút không tương tác, hệ thống tự động nạp state từ memory và phục hồi đúng vị trí `current_step` — "Session out >5 phút → load state từ memory, resume từ current_step" — (sheet Use-Case01-PlaywrightCreateor, ô J6).
  - Chống spam loop: Nếu người dùng lặp quá 10 turn hội thoại không xác định, lập tức đóng luồng với thông báo "Quá giới hạn, vui lòng liên hệ support" — "User spam loop (>10 turn) → end flow "Quá giới hạn, vui lòng liên hệ support"" — (sheet Use-Case01-PlaywrightCreateor, ô J6, J8).
  - Lỗi mạng/gọi LLM: Thử lại 3 lần với cơ chế giãn cách lùi lũy tiến (backoff) — "Network error (LLM call fail) → retry 3 lần với backoff" — (sheet Use-Case01-PlaywrightCreateor, ô J6, J7, J8).
  - Lỗi LLM parse: Tự động fallback với thông báo "Vui lòng mô tả rõ hơn" và retry tối đa 1 lần — "LLM parse fail → fallback "Vui lòng mô tả rõ hơn" + retry 1 lần" — (sheet Use-Case01-PlaywrightCreateor, ô J6, J8).
- Tiêu chuẩn lưu trữ trạng thái và Checkpointing:
  - Lưu trạng thái ngắn hạn trong Redis; nếu session dài hơn 5 turn thì lưu tóm tắt (summary) vào Qdrant — "State/session lưu short-term (Redis) ... Summary lưu long-term (Qdrant) nếu session >5 turn" — (sheet Use-Case01-PlaywrightCreateor, ô K6).
  - Dùng PostgreSQL/SQLite làm kho lưu trữ checkpoint vĩnh viễn cho LangGraph, đảm bảo Agent ghi nhớ chính xác node đang dừng khi người dùng quay lại — "LangGraph Persistence (Checkpointing) ... lưu lại "Checkpoint" vào Database (như SQLite hoặc Postgres)" — (sheet Use-Case01-PlaywrightCreateor, ô I70).
- Tiêu chuẩn SLA hiệu năng: Thời gian phản hồi của AI cho mỗi bước không vượt quá ngưỡng quy định, cụ thể phân loại intent/content < 5 giây — "Thời gian phản hồi của AI cho mỗi bước không vượt quá ngưỡng quy định (ví dụ: < 5s cho việc phân loại)" — (sheet Use-Case01-PlaywrightCreateor, ô D198).

### sheet Use-Case01-PlaywrightCreateor phần 2/19
- Tiêu chuẩn chỉ mục và truy vấn tin nhắn trong MongoDB (`chat_messages`):
  - Trường `timestamp` bắt buộc đánh chỉ mục giảm dần `Index (desc)` để tối ưu hóa phân trang cuộn vô hạn (lazy load/pagination) và hiển thị tin nhắn mới nhất — "Index (desc) – rất quan trọng" — (sheet Use-Case01-PlaywrightCreateor, ô I285).
  - Trường `session_id` kết hợp với `timestamp` tạo compound index để lấy toàn bộ luồng chat theo phiên — "Index (compound với timestamp)" — (sheet Use-Case01-PlaywrightCreateor, ô I281).
  - Trường `content` đánh Text Index phục vụ full-text search — "Text index (full-text)" — (sheet Use-Case01-PlaywrightCreateor, ô I284).
  - Trường `message_id` là Unique Index, kết hợp `reply_to_message_id` có index để dựng cây hội thoại dạng thread/reply chain — (sheet Use-Case01-PlaywrightCreateor, ô I282, I287).
- Quy chuẩn vai trò người gửi (`role`): Chấp nhận 4 vai trò chuẩn trong MongoDB: `"user"`, `"assistant"`, `"system"`, `"tool"` để phục vụ render giao diện và định dạng prompt cho LLM — (sheet Use-Case01-PlaywrightCreateor, ô E283).
- Cơ chế quản lý trạng thái động theo Topic (`chat_topics`):
  - Áp dụng kỹ thuật Schema Versioning thông qua trường `state_schema_version` (ví dụ: "v1.0", "v1.1") nhằm hỗ trợ việc nâng cấp và di trú dữ liệu (migration) khi cấu trúc state mở rộng — (sheet Use-Case01-PlaywrightCreateor, ô E296, H296).
  - Lưu trữ các trường trạng thái mở rộng đặc thù của từng chủ đề dưới dạng JSON linh hoạt qua trường `state_fields` (ví dụ: `{"image_params": {type: "object"}}`) — (sheet Use-Case01-PlaywrightCreateor, ô E297, H297).
- Quy tắc phân cấp tài khoản người dùng (`UserProfile`):
  - Trường `tier` bắt buộc phải có, nhận các giá trị: `free`, `pro`, `enterprise`; quyết định quyền hạn phân luồng model LLM (gọi model cao cấp cho gói trả phí cao) — (sheet Use-Case01-PlaywrightCreateor, ô E304, H304, I304).
  - Các trường sở thích (`preferred_tone`, `preferred_avatar_style`, `preferred_voice`, `brand_guidelines`) là tùy chọn (Optional), được dùng để cá nhân hóa prompt và đảm bảo tính nhất quán của nội dung đa phương tiện — (sheet Use-Case01-PlaywrightCreateor, ô H305–H308).
- Quy tắc hợp nhất dữ liệu ngữ cảnh (`AggregatedContext`):
  - Nguồn dữ liệu kết hợp từ nhập liệu người dùng và dữ liệu thu thập tự động (`url_scraped`, `scraped_data` từ link Shopee, web thương mại điện tử) để làm đầu vào cho quá trình sinh kịch bản/ảnh/video — (sheet Use-Case01-PlaywrightCreateor, ô E311–E313).
  - Đảm bảo tính nhất quán xuyên suốt thông qua `avatar_id`, `tone`, `voice_preference` và định hướng chiến dịch theo `target_audience`, `business_context`, `season_theme` — (sheet Use-Case01-PlaywrightCreateor, ô H314–H319).
- Tiêu chuẩn quản trị trạng thái trong LangGraph (`AgentState`):
  - Lịch sử tin nhắn được khai báo dưới dạng `Annotated[List[BaseMessage], add_messages]`, cho phép LangGraph tự động cộng dồn tin nhắn qua reducer `add_messages` sau mỗi turn xử lý và tự động inject vào context prompt — (sheet Use-Case01-PlaywrightCreateor, ô D322, E322, I322).
  - Khóa định danh phiên: `session_id` là trường bắt buộc (str), đóng vai trò khóa lưu trữ trạng thái ngắn hạn trong Redis (short-term memory key) — (sheet Use-Case01-PlaywrightCreateor, ô D324, H324, I324).

### sheet Use-Case01-PlaywrightCreateor phần 3/19
- Quy tắc điều phối 3 Agent (Router Agent Architecture):
  - Hệ thống gồm Router Agent (RA), Video Creator Agent (VCA) và User Guide Agent (UGA).
  - RA trực tiếp tiếp nhận câu hỏi của người dùng: nếu là chuyện phiếm thì tự trả lời bằng LLM; nếu liên quan nghiệp vụ video/kịch bản thì chuyển giao cho VCA; nếu hỏi hướng dẫn phần mềm thì chuyển giao cho UGA — "Bản chất đây là một Router Agent (tạm gọi là RA) ... tiếp nhận nội dung chat của người dùng , phân tích xem người dùng đang muốn hỏi gì" — (sheet Use-Case01-PlaywrightCreateor, ô B494).
- Tiêu chuẩn xác định session_id theo ngữ cảnh người dùng:
  - Khi người dùng đang ở trong một project: `session_id` bắt buộc lấy theo ID của project đó — "Khi người dùng vào một project nào đó để chat, --> session_id là id của project đó" — (sheet Use-Case01-PlaywrightCreateor, ô I341).
  - Khi người dùng ở trang chủ hoặc các màn hình chung: `session_id` được gán cố định là `"general"` để xử lý các câu hỏi chung về phần mềm — "Khi người dùng đứng ngoài trang chủ hay các trang ko thuộc project để chat, lấy session_id = general" — (sheet Use-Case01-PlaywrightCreateor, ô I341).
- Tiêu chuẩn sinh và gửi Custom Form (Human-In-The-Loop):
  - Cấu trúc form động từ Agent phát ra (`Node-NeededForm`) phải gồm `form_id`, `form_title`, danh sách `fields` (tuân thủ HTML input_type) và `routing_context` (chứa `orchestrator_id`, `current_agent`, `target_agent`, `session_id`, `state_key`) — (sheet Use-Case01-PlaywrightCreateor, ô I341).
  - Khi người dùng submit form: Client gửi payload cùng metadata điều hướng về chính endpoint `POST /chat/send` với action là `"form_submit"` để Router Agent chuyển thẳng đến Orchestrator tương ứng — (sheet Use-Case01-PlaywrightCreateor, ô I341, B494).
- Quy tắc đồng bộ đánh giá sao và Like / Dislike:
  - Đánh điểm từ 1 đến 3 sao: Tự động kích hoạt trạng thái Dislike — "từ 1 - 3 điểm: tự động bật dislike" — (sheet Use-Case01-PlaywrightCreateor, ô I474).
  - Đánh điểm từ 4 đến 5 sao: Tự động kích hoạt trạng thái Like — "cho 4 hay 5 điểm --> tự động bật like" — (sheet Use-Case01-PlaywrightCreateor, ô I474).
  - Người dùng bấm nút Like: Nếu chưa có điểm thì tự động set 5 điểm (bật sáng 5 sao); nếu đã có 4 hoặc 5 điểm thì bỏ qua — (sheet Use-Case01-PlaywrightCreateor, ô I474).
  - Người dùng bấm nút Dislike: Nếu chưa có điểm thì tự động chọn mức 3 điểm (bật sáng 3 sao) — (sheet Use-Case01-PlaywrightCreateor, ô I474).
- Tiêu chuẩn phân trang lịch sử chat (Chat History Pagination):
  - Phân trang dạng cuộn vô hạn (Scroll up/down); kết quả trả về chỉ gồm danh sách bản ghi `messages`, không chứa thông tin metadata phân trang truyền thống như tổng số bản ghi hay số trang — "Kết quả trả về chỉ có danh sách message, không bao gồm các thông tin cho pagging như: tổng số bản ghi, trang hiện tại, số bản ghi / trang" — (sheet Use-Case01-PlaywrightCreateor, ô I451).
- Tiêu chuẩn tải ngữ cảnh tin nhắn xung quanh (Context Window Messages):
  - Tải cố định 20 tin nhắn quanh tin chọn: Tin được chọn bắt buộc đứng ở vị trí thứ 10, gồm 9 tin cũ hơn đứng trước và 10 tin mới hơn đứng sau — "Hệ thống trả về 20 tin nhắ, với ID của tin được chọn đứng ở vị trí thứ 10. THêm 09 tin cũ hơn nó và 10 tin xuất hiện sau nó" — (sheet Use-Case01-PlaywrightCreateor, ô I463).
- Tiêu chuẩn định danh và vai trò (Role Mapping):
  - Mỗi tin nhắn trong hệ thống bắt buộc có trường `id` duy nhất làm khóa cho các thao tác vote, like, comment — (sheet Use-Case01-PlaywrightCreateor, ô I521).
  - Phân định rõ 3 loại role: `ai` (mô hình ngoài như OpenAI, Gemini, Grok), `user` hoặc `human` (người dùng nhập liệu), `assistant` (AI-Agent nội bộ của hệ thống) — (sheet Use-Case01-PlaywrightCreateor, ô J523).
- Quy trình upload và phân tích media trong chat:
  - File media sau khi upload thành công lên server phải được gọi ngay service chat upload để gửi mảng đường dẫn file gốc đầy đủ (`files`), tuyệt đối không gửi ảnh nén; hệ thống coi đây là tin nhắn media và trả về kết quả phân tích theo đúng cấu trúc message chuẩn — (sheet Use-Case01-PlaywrightCreateor, ô I341, I485).

### sheet Use-Case01-PlaywrightCreateor phần 4/19
- Quy trình tương tác Custom Form Bước 1 (Yêu cầu làm rõ thông tin):
  - Khi người dùng gửi yêu cầu ban đầu (ví dụ: tạo video quảng cáo), nếu AI Agent thấy thiếu dữ kiện, hệ thống phản hồi `status: "success"`, trường `reply` chứa lời nhắc điền biểu mẫu, đồng thời trả về một đối tượng `input_form` chứa danh sách trường cần thu thập — "Vui lòng hoàn thành biểu mẫu dưới đây để tôi có thể hỗ trợ bạn tốt nhất" — (sheet Use-Case01-PlaywrightCreateor, ô H560, B564).
- Cấu trúc định danh `input_form` của AI Agent:
  - Trường `id` của biểu mẫu được sinh theo quy tắc kết hợp: `inputForm_{orchestrator_id}_{current_step}_{next_step}_{timestamp}` — "inputForm_ContentCreatorOrchestrator_Dynamic_Form_Generator_Script_Drafting_20260806065354" — (sheet Use-Case01-PlaywrightCreateor, ô H560).
  - Điều phối trạng thái: `current_step` là `"Dynamic_Form_Generator"`, `next_step` là `"Script_Drafting"`, `orchestrator_id` là `"ContentCreatorOrchestrator"` — (sheet Use-Case01-PlaywrightCreateor, ô H560).
- Tiêu chuẩn trường nhập liệu trong biểu mẫu động (Dynamic Form Fields):
  - Mỗi field gồm các thuộc tính: `input_name`, `input_type` (tuân thủ HTML input types như `select`, `text`, `textarea`), `name`, `placeholder`, `required` (boolean bắt buộc), `group_id`, `readonly`, `user_input`, `options` (đối với select gồm mảng `label`, `value`), `rows`/`maxlength` (cho textarea) — "input_type: tuân thủ chuần input types của HTML" — (sheet Use-Case01-PlaywrightCreateor, ô J560, I560).
- Quy trình xử lý tại Client và BE cho Bước 2:
  - Tầng UI tự động validate kiểm tra toàn bộ các trường bắt buộc (`required: true`) trước khi submit lên API — "Tầng UI tự động kiểm tra các trường băt buộc nhập, đảm bảo user đã nhập đủ, sau đó gửi thông tin về API cho BE xử lý. BE truyền cho AI-Agent" — (sheet Use-Case01-PlaywrightCreateor, ô B567).
  - AI Agent xử lý form đã điền, sinh kịch bản chi tiết từng màn, sau đó lại đóng gói kịch bản thành một custom-form mới gửi về UI để người dùng xác nhận (confirm) — "AI Agent nhận form, sử dụng thông tin này tạo kịch bản cho video (chi tiết từng màn) . Sau đó cấu trúc lại kịch bản này thành một custom-form và gửi lại cho user confirm" — (sheet Use-Case01-PlaywrightCreateor, ô B567).
- Tiêu chuẩn định danh tin nhắn:
  - Trường `id` của message phản hồi (ví dụ: `6a742f82d628fa95e8566123`) là khóa duy nhất để thao tác vote/rate, like/dislike, comment sau này — (sheet Use-Case01-PlaywrightCreateor, ô I557).

### sheet Use-Case01-PlaywrightCreateor phần 5/19
- Cơ chế gửi biểu mẫu hoàn tất từ Client lên API (Form Submit Payload Structure):
  - Khi submit thông tin form động đã điền về endpoint `POST http://localhost:8000/chat/send`, client không gửi dạng key-value phẳng mà đóng gói toàn bộ đối tượng JSON của form vào trường `message`.
  - Giá trị người dùng nhập hoặc lựa chọn được ghi đè/gán trực tiếp vào thuộc tính `user_input` của từng đối tượng trường tương ứng trong mảng `fields` — (sheet Use-Case01-PlaywrightCreateor, ô B581).
- Tiêu chuẩn định danh và cấu trúc các field trong biểu mẫu gửi lên:
  - Mỗi field gồm `id` có tiền tố `field_` kèm hash duy nhất (ví dụ: `field_mục_đích_1ba5e16e`, `field_định_dạng_cdee5439`, `field_phong_cách_b7bd5fc1`, `field_đối_tượng_a0234554`, `field_nền_tảng_7938b801`, `field_giọng_điệu_89ef4cb1`, `field_tư_liệu_(assets)_4164582c`).
  - Đi kèm nhãn hiển thị (`label`), kiểu nhập liệu (`type`), gợi ý (`placeholder`), cờ bắt buộc (`required`), thuộc tính chỉ đọc (`readonly`), danh sách lựa chọn (`options`), và dữ liệu người dùng (`user_input`) — (sheet Use-Case01-PlaywrightCreateor, ô B581).
- Quy tắc bảo toàn Session và Orchestrator Context:
  - Cấu trúc gửi lên vẫn mang đầy đủ ngữ cảnh `orchestrator_id` (`ContentCreatorOrchestrator`), `current_step` (`Dynamic_Form_Generator`), `next_step` (`Script_Drafting`), `session_id`, `user_id` và `project_id` để BE và Router Agent điều phối chính xác đến Agent chuyên trách mà không làm mất phiên làm việc — (sheet Use-Case01-PlaywrightCreateor, ô B581).
- Tiêu chuẩn phản hồi (Response Pattern):
  - Các trường cốt lõi của tin nhắn (`status`, `reply`, `session_id`, `user_id`, `project_id`, `id`, `timestamp`, `role`) giữ nguyên cấu trúc chuẩn của service chat — (sheet Use-Case01-PlaywrightCreateor, ô B586:J594).

### sheet Use-Case01-PlaywrightCreateor phần 6/19
- Cấu trúc biểu mẫu xác nhận kịch bản chi tiết (Confirm Scenes Custom Form):
  - Khi AI Agent xử lý thông tin từ form Bước 1, Agent sẽ sinh ra một biểu mẫu phân cảnh chi tiết (`inputform_confirm_scenes_...`) chia làm 2 phần rõ rệt bằng `group_id`:
    1. **Thông tin chung của video (`ScriptScarfting_Video_Info_{timestamp}_{hash}`):** Gồm Tiêu đề phim (`movie_title`), Mô tả tổng hợp (`description` - tổng hợp lại 7 câu trả lời đã thu thập), Tổng thời gian của Video (`total_duration`). Tất cả đều để `readonly: true`.
    2. **Danh sách từng phân cảnh (`scene_id_{X}_{hash}_{timestamp}`):** Mỗi cảnh gồm 5 trường: Cảnh số (`scene number`, readonly), Thời lượng (`duration`, readonly), Mô tả hình ảnh (`visual`, readonly: false để người dùng sửa được), Âm thanh & Lời thoại (`audio`, readonly: false), Sắc thái (`tone`, readonly: false) — (sheet Use-Case01-PlaywrightCreateor, ô H595).
- Quy tắc phân quyền chỉnh sửa trên Form (Field-Level Readonly Control):
  - Các thông số cố định như số thứ tự cảnh, thời lượng cảnh, tổng thời lượng video được khóa (`readonly: true`).
  - Nội dung sáng tạo như hình ảnh (`visual`), âm thanh/lời thoại (`audio`), sắc thái (`tone`) được mở cho người dùng chỉnh sửa (`readonly: false`) nhằm phục vụ cơ chế Human-In-The-Loop hiệu chỉnh kịch bản trước khi tạo prompts — (sheet Use-Case01-PlaywrightCreateor, ô H595).
- Quy tắc phân bổ thời lượng kịch bản:
  - Tổng thời lượng của các cảnh phân bổ cộng lại bằng đúng tổng thời gian video (`total_duration = 60s`, gồm 5 cảnh: Scene 1: 10s, Scene 2: 15s, Scene 3: 15s, Scene 4: 10s, Scene 5: 10s; 10 + 15 + 15 + 10 + 10 = 60s) — (sheet Use-Case01-PlaywrightCreateor, ô H595).
- Tiêu chuẩn điều phối bước Orchestrator:
  - Form xác nhận chuyển trạng thái: `current_step: "Confirm_Form_Generator"`, `next_step: "Final_Publisher"` — (sheet Use-Case01-PlaywrightCreateor, ô H595).

### sheet Use-Case01-PlaywrightCreateor phần 7/19
- Quy tắc đa ngôn ngữ (Localization Key) trong phản hồi của Chatbot:
  - Ở Bước 2, trường `reply` trả về mã thông điệp i18n `"customForm.confirmForm.message.confirmScript"` thay vì chuỗi văn bản cứng, giúp phía Frontend tự động chuyển đổi sang ngôn ngữ phù hợp với người dùng — (sheet Use-Case01-PlaywrightCreateor, ô B599).
- Quy trình sinh Prompt đa phương tiện cho kịch bản (Bước 3 - Prompt Generation Workflow):
  - Sau khi người dùng xác nhận hoặc hiệu chỉnh xong nội dung kịch bản (hình ảnh, lời thoại, sắc thái), biểu mẫu xác nhận được submit lên API.
  - Tầng UI tự động kiểm tra validation các trường bắt buộc trước khi chuyển cho BE — (sheet Use-Case01-PlaywrightCreateor, ô B602).
  - AI Agent tiếp nhận kịch bản hoàn chỉnh và tạo cho mỗi màn (scene) một cặp câu lệnh sinh (prompts pair):
    1. **Prompt tạo ảnh:** Dùng để sinh hình ảnh khung hình chính (keyframe/image).
    2. **Prompt tạo video theo ảnh:** Dùng để sinh chuyển động video dựa trên hình ảnh đã tạo — "tạo cho mỗi màn (scene) trong kịch bản một cặp prompts: prompt tạo ảnh, prompt tạo video theo ảnh" — (sheet Use-Case01-PlaywrightCreateor, ô B602).
  - Kết quả danh sách các cặp prompt tiếp tục được AI Agent cấu trúc thành một custom-form mới gửi về UI để người dùng kiểm tra và xác nhận lần cuối — (sheet Use-Case01-PlaywrightCreateor, ô B602).
- Tái sử dụng Endpoint duy nhất cho toàn bộ chu trình Agentic Workflow:
  - Tất cả các bước từ chat phiếm, yêu cầu tạo nội dung (Bước 1), gửi thông tin bổ sung (Bước 2), xác nhận kịch bản (Bước 3) đều đi qua một endpoint duy nhất: `POST http://localhost:8000/chat/send` — (sheet Use-Case01-PlaywrightCreateor, ô D498, D534, D569, D604).

### sheet Use-Case01-PlaywrightCreateor phần 8/19
- Quy tắc định danh người dùng: `user_id` là trường bắt buộc (Mandatory: `O`), kiểu chuỗi (string), có tính năng xác định người dùng duy nhất trên hệ thống, khuyến cáo sử dụng Email — "id của người dùng, xác định user là duy nhất. Khuyến cáo dùng Email" — (sheet Use-Case01-PlaywrightCreateor, ô B607–I607).
- Quy tắc định danh phiên làm việc và dự án: `session_id` là trường bắt buộc (Mandatory: `O`), kiểu string, đại diện cho ID của dự án người dùng đang làm việc — "ID của dự án đang làm việc" — (sheet Use-Case01-PlaywrightCreateor, ô B608–I608).
- Quy tắc tên dự án: `project_id` là trường tuỳ chọn (không bắt buộc), dùng để lưu tên của dự án — "Tên của dự án (tuỳ chọn, không cần điền)" — (sheet Use-Case01-PlaywrightCreateor, ô B609–I609).
- Quy tắc nội dung tin nhắn gửi lên AI: `message` là trường bắt buộc (Mandatory: `O`), kiểu string trong bảng tham số, mô tả là nội dung chat do người dùng nhập vào — "nội dung chat do người dùng nhập vào" — (sheet Use-Case01-PlaywrightCreateor, ô B610–I610).
- Quy tắc chỉ định mô hình ngôn ngữ lớn (LLM Mode): `llm_mode` là trường tuỳ chọn (không bắt buộc), giá trị mẫu là `"chat"`, dùng để xác định tên model cần dùng; hiện tại UI chưa có cơ chế chọn model nên tạm thời bỏ qua — "tên model cần dùng", "chưa xây dựng cơ chế chọn model trên UI nên tạm thời bỏ qua" — (sheet Use-Case01-PlaywrightCreateor, ô B611–J611).
- Chuẩn hóa cấu trúc bảng đặc tả tham số API: Bảng gồm 8 cột chuẩn: `No`, `Param`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark` — (sheet Use-Case01-PlaywrightCreateor, ô B606–J606).

### sheet Use-Case01-PlaywrightCreateor phần 9/19
- Quy tắc gửi dữ liệu kịch bản xác nhận lên AI (Step 3 Submit Payload):
  - Biểu mẫu kịch bản phân cảnh sau khi được người dùng duyệt/chỉnh sửa sẽ được đưa trực tiếp vào thuộc tính `message` dưới dạng đối tượng JSON đầy đủ để gửi tới API `http://localhost:8000/chat/send` — (sheet Use-Case01-PlaywrightCreateor, ô B616).
  - Trạng thái điều phối: `orchestrator_id`: `"ContentCreatorOrchestrator"`, `current_step`: `"Confirm_Form_Generator"`, `next_step`: `"Final_Publisher"` — (sheet Use-Case01-PlaywrightCreateor, ô B616).
- Quy tắc phân định quyền chỉnh sửa trường dữ liệu (Field Editability Rules):
  - Các trường cố định do hệ thống tính toán: `movie_title`, `description`, `total_duration`, `scene number`, `duration` có thuộc tính `readonly: true` (người dùng không được sửa số cảnh và thời lượng) — (sheet Use-Case01-PlaywrightCreateor, ô B616).
  - Các trường nội dung phân cảnh cho phép người dùng biên tập: `visual` (Mô tả hình ảnh), `audio` (Âm thanh & Lời thoại), `tone` (Sắc thái) có thuộc tính `readonly: false` — (sheet Use-Case01-PlaywrightCreateor, ô B616).
- Quy tắc tổng thời lượng video:
  - Video mẫu có 5 phân cảnh với tổng thời lượng là 60 giây (Scene 1: 10s, Scene 2: 15s, Scene 3: 15s, Scene 4: 10s, Scene 5: 10s; tổng: 10 + 15 + 15 + 10 + 10 = 60s) — (sheet Use-Case01-PlaywrightCreateor, ô B616).
- Tiêu chuẩn phản hồi (Response Specification):
  - Dữ liệu phản hồi định dạng `JSON` — (sheet Use-Case01-PlaywrightCreateor, ô D620).
  - Thuộc tính `status`: kiểu String, bắt buộc (`Mandatory: O`), giá trị trả về `"success"` khi xử lý thành công — (sheet Use-Case01-PlaywrightCreateor, ô B622–I622).
  - Thuộc tính `reply`: kiểu String, bắt buộc (`Mandatory: O`), chứa nội dung phản hồi văn bản của LLM — (sheet Use-Case01-PlaywrightCreateor, ô B623–G623).

### sheet Use-Case01-PlaywrightCreateor phần 10/19
- Quy tắc định danh và quản lý tương tác tin nhắn (Message ID Standard):
  - Trường `id` là mã tin nhắn duy nhất kiểu String, bắt buộc (`Mandatory: O`). Mọi thao tác tương tác sau đó như vote/rate, like/dislike, thêm comment cho tin nhắn đều bắt buộc phải sử dụng mã `id` này để server xác định đúng bản ghi cần cập nhật — "Đây là mã của tin nhắn, mỗi tin nhắn có một mã duy nhất. Mọi thao tác vote/ rate, like/ dislike, thêm comment cho một tin nhắn trong service tương tác với tin nhắn, sẽ phải dùng giá trị ID này để server biết update cho dữ liệu nào" — (sheet Use-Case01-PlaywrightCreateor, ô B627–I627).
- Tiêu chuẩn phân loại vai trò tin nhắn (Message Roles Specification):
  - Trường `role` là trường bắt buộc kiểu String (`Mandatory: O`), chỉ định nguồn gốc phát sinh tin nhắn. Hệ thống quy định các vai trò cần xử lý khi lập trình:
    1. `ai`: Tin nhắn từ các mô hình nền tảng như Gemini, Grok, OpenAI...
    2. `user` hoặc `human`: Tin nhắn do người dùng nhập vào. Hệ thống có thể dùng 1 trong 2 giá trị này nên code cần hỗ trợ cả hai — "Có thể là 1 trong 2 giá trị user/ human. nên cần để ý khi code" — (sheet Use-Case01-PlaywrightCreateor, ô J629).
    3. `assistant`: Tin nhắn, phản hồi của AI-Agent nội bộ hệ thống.
    — (sheet Use-Case01-PlaywrightCreateor, ô B629–J629).
- Tiêu chuẩn mốc thời gian tin nhắn (Timestamp Standard):
  - Trường `timestamp` kiểu Date Time bắt buộc (`Mandatory: O`), lưu trữ thời điểm tin nhắn được tạo bởi user hoặc nhận về từ AI theo chuẩn ISO-8601 UTC kèm microsecond (`YYYY-MM-DDTHH:mm:ss.SSSSSSZ`) — (sheet Use-Case01-PlaywrightCreateor, ô B628–I628).
- Ràng buộc tài khoản người dùng và phiên dự án:
  - `user_id`: Bắt buộc (`Mandatory: O`), sử dụng email người dùng, yêu cầu một email chỉ gắn với duy nhất một tài khoản — "Tài khoản người dùng. Trong dự án này sử dụng email của ngừoi dùng, cần đảm bảo 1 email chi gắn với 1 tài khoản duy nhất" — (sheet Use-Case01-PlaywrightCreateor, ô B625–I625).
  - `session_id`: Bắt buộc (`Mandatory: O`), đại diện cho ID của Project người dùng đang làm việc — (sheet Use-Case01-PlaywrightCreateor, ô B624–I624).
  - `project_id`: Không bắt buộc, lưu tên dự án nhằm bổ sung thông tin hiển thị bên cạnh mã dự án — (sheet Use-Case01-PlaywrightCreateor, ô B626–I626).
- Quy tắc trả về biểu mẫu tùy biến (`input_form`):
  - Phản hồi chứa đối tượng `input_form` định dạng `JSON`, mang cấu trúc biểu mẫu chứa các prompt tạo hình ảnh và video cho từng phân cảnh — (sheet Use-Case01-PlaywrightCreateor, ô B630–E630).

### sheet Use-Case01-PlaywrightCreateor phần 11/19
- Quy tắc hoàn tất quy trình điều phối Agentic Workflow:
  - Đây là bước xử lý cuối cùng của bộ điều phối `ContentCreatorOrchestrator`: `current_step`: `"Final_Publisher"`, `next_step`: `"END"` — (sheet Use-Case01-PlaywrightCreateor, ô H630).
- Tiêu chuẩn cấu trúc Prompt tạo hình ảnh (Image Prompt Standard):
  - Mỗi phân cảnh có một trường `img_prompt_<N>` chứa câu lệnh chi tiết gồm:
    1. Tiêu đề phân cảnh: `- Scene <N>: <Tên chủ đề>`
    2. Câu lệnh sinh ảnh (`Prompt`): Chi tiết bố cục và góc máy (toàn cảnh, cận cảnh), chi tiết chủ thể (bàn tay chơi đàn guitar, khán giả, chữ nổi), bối cảnh không gian và ánh sáng (đèn vàng ấm áp, phòng trà cổ kính, ao cá nhỏ, hoa tươi), phong cách nghệ thuật (Việt Nam thập niên 1960, chững chạc, sâu lắng, lãng mạn), thiết bị chụp mô phỏng (`Shot with a Sony A7R IV`, độ phân giải `8k`).
    3. Negative Prompt (`Negative Prompt`): Liệt kê các yếu tố cần loại bỏ nhằm kiểm soát chất lượng hình ảnh (ví dụ: `Tránh chữ viết, biến dạng cơ thể`, `text, body deformities`, các yếu tố không phù hợp phong cách).
    — (sheet Use-Case01-PlaywrightCreateor, ô H630).
- Tiêu chuẩn cấu trúc Prompt tạo video theo hình ảnh (Video Prompt Standard - VAT Framework):
  - Mỗi phân cảnh có một trường `video_prompt_<N>` xác định kịch bản chuyển động video theo thời lượng từng cảnh (10s hoặc 15s), tuân thủ cấu trúc 3 phần chuẩn (VAT):
    1. **Visual (V):** Mô tả chuyển động camera (quay toàn cảnh từ trên cao xuống, zoom nhẹ, lia cận cảnh), hành động nhân vật, biến đổi ánh sáng và không gian.
    2. **Audio (A):** Mô tả âm nhạc nền (nhạc piano, giai điệu guitar nhạc Trịnh Công Sơn sâu lắng), âm thanh môi trường (tiếng nước chảy, tiếng vỗ tay), lời bình thoại (Voice-over) truyền cảm.
    3. **Tone & Pacing (T):** Cảm xúc chủ đạo (bình an, sâu lắng, trầm tư, cảm động, phấn khích, trang trọng) và nhịp độ chuyển cảnh (chậm rãi, mượt mà, sâu lắng).
    — (sheet Use-Case01-PlaywrightCreateor, ô H630).
- Quy tắc khóa form dữ liệu đầu ra hoàn thiện (Readonly Output Form):
  - Tất cả các trường trong form kết quả cuối cùng (`scene_number_<N>`, `img_prompt_<N>`, `video_prompt_<N>`) đều có thuộc tính `readonly: true`. Biểu mẫu này dùng để người dùng xem lại, xuất bản hoặc copy đưa sang các công cụ AI sinh ảnh/video chuyên dụng, không còn cho phép chỉnh sửa trực tiếp trên form — (sheet Use-Case01-PlaywrightCreateor, ô H630).
- Tiêu chuẩn đa ngôn ngữ cho form xuất bản:
  - Tiêu đề và mô tả của form sử dụng các mã định danh i18n: `title`: `"customForm.imgvideoprompts.title"`, `description`: `"customForm.imgvideoprompts.description"` — (sheet Use-Case01-PlaywrightCreateor, ô H630).

### sheet Use-Case01-PlaywrightCreateor phần 12/19
- Quy tắc đặc tả Custom Form trong phản hồi AI:
  - Custom form là cơ chế để AI yêu cầu người dùng cung cấp các dữ liệu đầu vào bắt buộc hoặc cần thiết phục vụ bước xử lý tiếp theo — (sheet Use-Case01-PlaywrightCreateor, ô I630).
  - Cấu trúc chuẩn của một trường thông tin nhập liệu trên UI bao gồm 4 thuộc tính:
    1. `input_name`: Tên trường dữ liệu, hiển thị trực tiếp trên giao diện người dùng (UI) — (sheet Use-Case01-PlaywrightCreateor, ô I630).
    2. `input_type`: Kiểu trường nhập liệu, bắt buộc tuân thủ đúng các kiểu dữ liệu của Web Form trong chuẩn HTML (`text`, `number`, `textarea`,...) — (sheet Use-Case01-PlaywrightCreateor, ô I630, J630).
    3. `input_example`: Dữ liệu ví dụ để người dùng tham khảo cách nhập, hoặc là dữ liệu do AI tự động đề xuất sẵn; người dùng được quyền thay đổi/hiệu chỉnh giá trị này trên UI — (sheet Use-Case01-PlaywrightCreateor, ô I630).
    4. `is_required`: Ràng buộc nhập liệu dạng boolean (`true` hoặc `false`). Nếu giá trị là `true` (`True`), giao diện UI bắt buộc phải kiểm tra (validate) và chặn không cho gửi nếu người dùng bỏ trống — (sheet Use-Case01-PlaywrightCreateor, ô I630).
- Tiêu chuẩn giao diện người dùng (UI Validation Standard):
  - Tầng UI chịu trách nhiệm tiền kiểm tra tính hợp lệ và bắt buộc của các trường có `is_required: true` trước khi đóng gói dữ liệu gửi về cho Back-end/AI-Agent — (sheet Use-Case01-PlaywrightCreateor, ô I630).
- Quy ước biểu mẫu API:
  - Mục `RESPONSE SAMPLE` (ô B633) là quy ước chuẩn để phân tách bảng mô tả schema với payload dữ liệu thực tế mẫu trả về từ server — (sheet Use-Case01-PlaywrightCreateor, ô B633).

### sheet Use-Case01-PlaywrightCreateor phần 13/19
- Quy tắc hoàn chỉnh cấu trúc phản hồi AI Chatbot (AI Chatbot Response Structure):
  - Khối phản hồi hoàn chỉnh bao bọc đối tượng nghiệp vụ `input_form` bằng các trường quản trị phiên tiêu chuẩn:
    - `status`: `"success"` — Trạng thái gọi API thành công — (sheet Use-Case01-PlaywrightCreateor, ô B634).
    - `reply`: `"customForm.confirmForm.message.confirmPrompt"` — Mã i18n key cho câu thông báo hệ thống hướng dẫn người dùng xác nhận biểu mẫu — (sheet Use-Case01-PlaywrightCreateor, ô B634).
    - `session_id`: `"20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"` — Định danh phiên làm việc gắn với dự án và tài khoản người dùng — (sheet Use-Case01-PlaywrightCreateor, ô B634).
    - `user_id`: `"nvphong.halo1262000@gmail.com"` — Định danh người dùng (sử dụng email) — (sheet Use-Case01-PlaywrightCreateor, ô B634).
    - `project_id`: `"Dự án Storyboard"` — Tên hiển thị của dự án — (sheet Use-Case01-PlaywrightCreateor, ô B634).
    - `id`: `"6a744027d628fa95e8566140"` — Mã định danh duy nhất của tin nhắn (message ID), bắt buộc dùng để tham chiếu khi tương tác vote, like/dislike hoặc comment — (sheet Use-Case01-PlaywrightCreateor, ô B634).
    - `timestamp`: `"2026-08-06T08:04:55.722824Z"` — Dấu thời gian theo chuẩn ISO 8601 UTC ghi nhận thời điểm tin nhắn phản hồi được tạo — (sheet Use-Case01-PlaywrightCreateor, ô B634).
    - `role`: `"ai"` — Định danh nguồn phát tin nhắn là AI — (sheet Use-Case01-PlaywrightCreateor, ô B634).
- Quy tắc kết thúc quy trình dàn dựng kịch bản (Content Creation Orchestration):
  - Biểu mẫu `inputForm_ContentCreatorOrchestrator_Final_Publisher_END_20260806080455` có `current_step`: `"Final_Publisher"`, `next_step`: `"END"`, biểu thị bước kết thúc thành công toàn bộ chuỗi Agentic Workflow tạo kịch bản video — (sheet Use-Case01-PlaywrightCreateor, ô B634).
- Tiêu chuẩn cấu trúc phân cảnh kịch bản và Prompt (VAT Framework & Image Specs):
  - Toàn bộ 5 phân cảnh (Scene 1 đến Scene 5) đều chứa bộ 3 trường: số thứ tự cảnh (`scene_number_<N>`), câu lệnh sinh ảnh (`img_prompt_<N>`), và câu lệnh sinh video (`video_prompt_<N>`).
  - Toàn bộ các trường đều được thiết lập `readonly: true`, biểu thị trạng thái xuất bản kết quả cuối cùng để người dùng sao chép hoặc kiểm tra, không trực tiếp sửa đổi trên form — (sheet Use-Case01-PlaywrightCreateor, ô B634).

### sheet Use-Case01-PlaywrightCreateor phần 14/19
- Quy trình hiệu chỉnh Prompt theo phân cảnh (Case 2 - Bước 4):
  - Bước 1: Người dùng mở custom-form nhận được từ Bước 3 (danh sách prompt cho từng cảnh), nhập yêu cầu điều chỉnh cho 1 cảnh cụ thể vào các trường cho phép nhập (`img_prompt_user_input_<N>`, `video_prompt_user_input_<N>`) — (sheet Use-Case01-PlaywrightCreateor, ô B636, B637).
  - Bước 2: Tầng UI tự động kiểm tra (validate) các trường bắt buộc (`required: true`), đảm bảo dữ liệu hợp lệ trước khi đóng gói gửi về API `/chat/send` (BE nhận và chuyển tiếp cho AI-Agent) — (sheet Use-Case01-PlaywrightCreateor, ô B637).
  - Bước 3: AI-Agent tiếp nhận form đã điền, phân tích nội dung góp ý của user để cập nhật lại câu prompt (ảnh và video) cho phân cảnh tương ứng — (sheet Use-Case01-PlaywrightCreateor, ô B637).
  - Bước 4: AI-Agent gửi lại response dưới dạng custom-form mới cho Frontend để người dùng xem và xác nhận kết quả cập nhật — (sheet Use-Case01-PlaywrightCreateor, ô B637).
- Quy tắc đóng gói dữ liệu trong tham số `message` của Request:
  - Khi người dùng submit một form chỉnh sửa, giá trị của tham số `message` không còn là chuỗi văn bản thông thường (như trong bảng Request Param mô tả) mà là **toàn bộ một JSON Object biểu diễn form** (`input_form`) chứa đầy đủ các trường cũ (`readonly: true`) cùng các trường người dùng vừa nhập bổ sung (`readonly: false`, kèm `user_input`) — (sheet Use-Case01-PlaywrightCreateor, ô B651).
- Quy tắc định danh và cấu trúc các trường chỉnh sửa Prompt:
  - Để hỗ trợ người dùng nhập ý kiến sửa prompt, form bổ sung các trường động có tiền tố `_user_input_`:
    - `img_prompt_user_input_<N>`: Trường nhập góp ý sửa prompt tạo hình ảnh cho Scene `<N>` (`readonly: false`, `required: true`).
    - `video_prompt_user_input_<N>`: Trường nhập góp ý sửa prompt tạo video cho Scene `<N>` (`readonly: false`, `required: true`).
    - Các trường nguyên bản `scene_number_<N>`, `img_prompt_<N>`, `video_prompt_<N>` vẫn được giữ nguyên với `readonly: true` để AI nắm được ngữ cảnh phân cảnh đang cần chỉnh sửa — (sheet Use-Case01-PlaywrightCreateor, ô B651, H665).
- Tiêu chuẩn quản lý vai trò tin nhắn (`role`):
  - Hệ thống ghi nhận 3 vai trò:
    - `ai`: Tin nhắn từ Chat Bot đối tác ngoài (Gemini, Grok, OpenAI,...).
    - `user` hoặc `human`: Tin nhắn do người dùng nhập vào. Tài liệu lưu ý lập trình viên: giá trị có thể là `user` hoặc `human`, cần xử lý tương thích khi code.
    - `assistant`: Tin nhắn, phản hồi nội bộ của AI-Agent.
    — (sheet Use-Case01-PlaywrightCreateor, ô J664).
- Quy chuẩn ID tin nhắn (`id`):
  - Mỗi tin nhắn trả về có một ID duy nhất. Mọi thao tác tương tác tin nhắn (vote/rate, like/dislike, comment) bắt buộc phải sử dụng ID này — (sheet Use-Case01-PlaywrightCreateor, ô I662).

### sheet Use-Case01-PlaywrightCreateor phần 15/19
- Quy tắc tải lịch sử hội thoại trên giao diện người dùng (Service 2 - Chat History Trigger Rules):
  - Hệ thống định nghĩa 3 thời điểm bắt buộc Frontend (FE) phải gọi API `/chat/history`:
    1. Khi người dùng vừa mở cửa sổ chat lần đầu tiên — (sheet Use-Case01-PlaywrightCreateor, ô B673).
    2. Khi cuộn xuống phía dưới: Khi vị trí hiển thị tiến gần đến những tin nhắn cuối (ngưỡng kích hoạt: còn 5 tin nhắn nữa là hết danh sách trên FE), FE tự động gọi service để tải thêm dữ liệu mới — (sheet Use-Case01-PlaywrightCreateor, ô B673).
    3. Khi cuộn lên trên cùng: Khi vị trí hiển thị tiến gần đến đầu danh sách tin nhắn cũ (ngưỡng kích hoạt: còn 5 tin nhắn nữa là chạm mốc lịch sử đã lưu trên FE), FE tự động gọi service để tải thêm dữ liệu cũ hơn — (sheet Use-Case01-PlaywrightCreateor, ô B673).
- Tiêu chuẩn phân trang và sắp xếp dữ liệu chat (Pagination & Ordering Standard):
  - Cơ chế phân trang:
    - Tham số `offset`: Xác định vị trí bản ghi bắt đầu truy vấn. Công thức: nếu hiển thị `N` tin nhắn/trang và đang ở trang thứ `P` thì `offset = (P - 1) * N` (ví dụ: 10 tin nhắn/trang, trang thứ 3 thì `offset = 30`). Nếu muốn lấy `N` tin nhắn gần nhất, thiết lập `offset = 0` — (sheet Use-Case01-PlaywrightCreateor, ô I681).
    - Tham số `limit` (trong bảng ghi nhầm `linit`): Số lượng tin nhắn muốn lấy trong một lần yêu cầu — (sheet Use-Case01-PlaywrightCreateor, ô H680, B685).
  - Quy tắc xử lý sắp xếp Back-end vs Front-end:
    - Cơ sở dữ liệu truy vấn theo chiều thời gian từ tin cũ nhất đến mới nhất.
    - Giao diện web hiển thị tin cũ nhất ở trên và tin mới nhất ở đáy cửa sổ chat.
    - Tài liệu quy định: "UI không cần làm gì, Back-end đã xử lý xong" — (sheet Use-Case01-PlaywrightCreateor, ô J681).
- Tiêu chuẩn cấu trúc tin nhắn lưu vết (Message Entity Schema Standard v1.0):
  - Toàn bộ tin nhắn trao đổi trong phiên (bao gồm cả câu chat thường và form tương tác hai chiều) được lưu trong mảng `messages` — (sheet Use-Case01-PlaywrightCreateor, ô I694).
  - Khi người dùng gửi form tương tác, toàn bộ nội dung form được chuyển thành chuỗi JSON và lưu vào trường `content` của message với `role: "human"` — (sheet Use-Case01-PlaywrightCreateor, ô H694).
  - Mỗi message lưu giữ siêu dữ liệu mở rộng (`metadata`) gồm số `tokens` tiêu tốn và đối tượng `feedback` (hỗ trợ `rating` từ 1-5, `type`: `like` hoặc `dislike`, `comment`, và dấu thời gian cập nhật `updated_at`) — (sheet Use-Case01-PlaywrightCreateor, ô I701:I707).
  - Trường `structure_version`: Xác định phiên bản cấu trúc tin nhắn (giá trị hiện tại là `"1.0"`) nhằm đảm bảo khả năng tương thích ngược khi lược đồ dữ liệu thay đổi trong tương lai — (sheet Use-Case01-PlaywrightCreateor, ô I708, J708).

### sheet Use-Case01-PlaywrightCreateor phần 16/19
- Quy tắc cấu trúc phản hồi lịch sử chat (`/chat/history`): Dữ liệu trả về ở cấp gốc gồm định danh trạng thái (`status: "success"`), định danh người dùng (`user_id`), định danh phiên làm việc (`session_id`), và một mảng danh sách tin nhắn (`messages`) theo thứ tự thời gian — (sheet Use-Case01-PlaywrightCreateor, ô B712).
- Quy tắc lưu trữ trạng thái tương tác Form động: Khi người dùng gửi phản hồi hoặc tinh chỉnh form (ví dụ Form nhập prompt ảnh và video), toàn bộ đối tượng form được serialize thành chuỗi JSON (stringified JSON) và lưu trực tiếp trong trường `content` của tin nhắn với vai trò `role: "human"` — (sheet Use-Case01-PlaywrightCreateor, ô B712).
- Quy tắc ghi nhận ngữ cảnh điều phối hệ thống qua `role: "tool"`: Các tin nhắn hệ thống ghi nhận ngữ cảnh điều phối (Orchestrator prompt) được gắn vai trò `role: "tool"`, bên trong chứa cấu trúc 4 phần chuẩn hóa: (1) Role, (2) Ngữ cảnh hệ thống, (3) Ngữ cảnh người dùng (gồm Long-term Context và Short-term Memory), và (4) Quy tắc điều phối — (sheet Use-Case01-PlaywrightCreateor, ô B712).
- Quy tắc phân loại ý định (Intent Routing Rules) của Điều phối viên AI cao cấp:
  1. `general_chat`: Áp dụng khi chào hỏi, hỏi thăm, tán gẫu, kiến thức chung không liên quan đến công cụ sáng tạo nội dung -> Hành động: Trả lời trực tiếp người dùng thân thiện vào trường `response` — (sheet Use-Case01-PlaywrightCreateor, ô B712).
  2. `specific_action`: Áp dụng khi yêu cầu tạo kịch bản (ảnh, video, blog), viết bài marketing, tạo hình ảnh/video -> Hành động: Phân loại vào mục này để hệ thống kích hoạt Workflow sáng tạo nội dung, để trống trường `response` — (sheet Use-Case01-PlaywrightCreateor, ô B712).
  3. `user_tutorial_question`: Áp dụng khi hỏi cách dùng phần mềm, giải thích tính năng, hướng dẫn quy trình (Tutorial), hỏi về chi phí (credit, USD, VNĐ, Won...) -> Hành động: Phân loại để hệ thống tra cứu tài liệu hướng dẫn, để trống trường `response` — (sheet Use-Case01-PlaywrightCreateor, ô B712).
- Tiêu chuẩn phản hồi bắt buộc của AI Điều phối: JSON trả về của LLM điều phối bắt buộc phải có đầy đủ 4 trường: `thought`, `intent`, `response`, `confidence_score` theo đúng mẫu `{format_instructions}` — (sheet Use-Case01-PlaywrightCreateor, ô B712).
- Tiêu chuẩn trường mở rộng metadata và phiên bản cấu trúc: Mọi bản ghi tin nhắn đều đính kèm `metadata` gồm `tokens` (mặc định bằng 0), `feedback` (mặc định null khi chưa đánh giá), và trường phiên bản `structure_version` cố định là `"1.0"` — (sheet Use-Case01-PlaywrightCreateor, ô B712).

### sheet Use-Case01-PlaywrightCreateor phần 17/19
- Quy trình tìm kiếm tin nhắn chat (Service 3): FE gửi yêu cầu `POST` tới endpoint `http://127.0.0.1:8000/chat/search` với các thông tin bắt buộc gồm `user_id`, `session_id`, `query`, và `linit` (limit); kết quả trả về là một mảng các tin nhắn khớp với từ khóa tìm kiếm — (sheet Use-Case01-PlaywrightCreateor, ô B714, D716, D717, B719-B722).
- Tiêu chuẩn điểm số ngữ nghĩa `score`: Thể hiện tỷ lệ khớp ngữ nghĩa giữa câu truy vấn và nội dung tin nhắn; tính năng này chưa có trong phiên bản hiện tại và sẽ được bổ sung sau — (sheet Use-Case01-PlaywrightCreateor, ô I739, J739).
- Quy chuẩn định danh các vai trò (Roles) trong lịch sử chat:
  - `ai`: Tin nhắn từ các dịch vụ Chat Bot như Gemini, Grok, OpenAI... — (sheet Use-Case01-PlaywrightCreateor, ô J736).
  - `user` hoặc `human`: Tin nhắn do người dùng nhập vào. Khi lập trình xử lý Backend/Frontend bắt buộc phải hỗ trợ cả hai giá trị `user` và `human` — (sheet Use-Case01-PlaywrightCreateor, ô J736).
  - `assistant`: Tin nhắn và phản hồi từ AI-Agent nội bộ hệ thống — (sheet Use-Case01-PlaywrightCreateor, ô J736).
- Quy trình tải ngữ cảnh xung quanh tin nhắn (Service 4): Khi người dùng nhấp chọn một tin nhắn từ danh sách kết quả tìm kiếm, FE gửi yêu cầu `GET` tới `http://127.0.0.1:8000/chat/interaction/context/<message_id>` để tải tập tin nhắn liền trước và liền sau làm ngữ cảnh — (sheet Use-Case01-PlaywrightCreateor, ô B747, D749, D750).
- Tiêu chuẩn phân bố và số lượng tin nhắn ngữ cảnh mặc định: Lấy 9 tin nhắn tạo ngay trước (`get_before = 9`) + 1 tin nhắn được chọn + 10 tin nhắn tạo ngay sau (`get_after = 10`), tổng cộng là 20 tin nhắn, trong đó tin nhắn được chọn nằm chính xác ở vị trí thứ 10 — (sheet Use-Case01-PlaywrightCreateor, ô J755, I768).
- Tham số điều khiển hiển thị tin nhắn trung tâm: Tham số `include_current` (kiểu Boolean, mặc định `True`) quy định việc có hay không bao gồm chính tin nhắn có `message_id` ở giữa danh sách kết quả trả về — (sheet Use-Case01-PlaywrightCreateor, ô E757, H757, I757).
- Quy tắc định danh tin nhắn duy nhất: Mỗi tin nhắn bắt buộc có một mã duy nhất (`message_id` / `_id`); mọi thao tác tương tác như vote, rate, like/dislike, comment đều bắt buộc sử dụng ID này để hệ thống cập nhật đúng bản ghi — (sheet Use-Case01-PlaywrightCreateor, ô I734, I752).

### sheet Use-Case01-PlaywrightCreateor phần 18/19
- Quy tắc xử lý nghiệp vụ đánh giá phản hồi AI (Rating & Feedback Logic):
  - Khi người dùng chấm điểm 4 hoặc 5 sao mà không chọn nút like/dislike -> Hệ thống tự động thiết lập `feedback_type = "like"` — (sheet Use-Case01-PlaywrightCreateor, ô J796).
  - Khi người dùng chấm điểm từ 3 sao trở xuống -> Hệ thống tự động thiết lập `feedback_type = "dislike"` — (sheet Use-Case01-PlaywrightCreateor, ô J796).
  - Khi người dùng chỉ bấm Like mà không chọn số sao -> Hệ thống mặc định gán `rating = 5` — (sheet Use-Case01-PlaywrightCreateor, ô J797).
  - Khi người dùng chỉ bấm Dislike mà không chọn số sao -> Hệ thống mặc định gán `rating = 3` — (sheet Use-Case01-PlaywrightCreateor, ô J797).
  - Trường hợp người dùng vừa bấm like/dislike vừa chấm điểm: Like tương đương mức 4 - 5 điểm; Dislike tương đương mức 1 - 3 điểm — (sheet Use-Case01-PlaywrightCreateor, ô J796).
- Tiêu chuẩn chỉ số chất lượng phi chức năng:
  - Hiệu năng (Performance): Thời gian tải trang bắt buộc dưới 2 giây; hệ thống phải chịu tải tối thiểu 1.000 yêu cầu đăng nhập trên mỗi phút — (sheet Use-Case01-PlaywrightCreateor, ô D818).
  - Bảo mật (Security): Mật khẩu người dùng bắt buộc được mã hóa có thêm muối (Salt password), có cơ chế phòng chống tấn công SQL Injection và Brute-force — (sheet Use-Case01-PlaywrightCreateor, ô D819, K866).
  - Khả năng sử dụng (Usability): Giao diện trực quan, thân thiện; toàn bộ thông báo lỗi phải rõ ràng, dễ hiểu — (sheet Use-Case01-PlaywrightCreateor, ô D820).
- Quy trình đánh giá tác động và phân loại rủi ro thay đổi mã nguồn:
  - Rà soát toàn bộ Source Code của Frontend (FE) và Backend (BE), lập danh sách đầy đủ tất cả cấu phần kích hoạt code cũ và cấu phần mới phát sinh — (sheet Use-Case01-PlaywrightCreateor, ô C828-C833).
  - Phân loại rủi ro trên 5 nhóm cấu phần: `Source code` (Có thay đổi), `Library` (Có thay đổi), `Config/Environments` (Không thay đổi), `Assets` (Không thay đổi), `Infrastructure` (Không thay đổi) — (sheet Use-Case01-PlaywrightCreateor, ô C844-D848).
- Tiêu chuẩn phân tầng kiến trúc công nghệ hệ thống:
  - Phân tải (Load Balancer): Thiết bị phần cứng F5 phân bổ lưu lượng truy cập tới server/service — (sheet Use-Case01-PlaywrightCreateor, ô E853, G853).
  - Ứng dụng Web (WebApps): Xây dựng trên nền NodeJS kết hợp ReactJS / VueJS / Angular, Jquery, JS MQTT và thư viện SocketJS / WebSocket client — (sheet Use-Case01-PlaywrightCreateor, ô E854-E858).
  - Dịch vụ trung gian tin nhắn (Brokers): Sử dụng giao thức MQTT để publish tin nhắn tới client và giao diện web — (sheet Use-Case01-PlaywrightCreateor, ô E859, D859).
  - Máy chủ dịch vụ Web (WAS): Sử dụng kiến trúc Microservice với Python (Flask / FastAPI), hỗ trợ Rest API, JSON, SSL, HTTPS, WebSocket, Solr, Lucene Search, OAuth2, JWT — (sheet Use-Case01-PlaywrightCreateor, ô E860-E865, G860, G865).
  - Xác thực & Phân quyền (Authen & Security): Áp dụng chuẩn OAuth2, kiểm tra quyền truy cập tài nguyên, sử dụng cặp khóa công khai / bí mật để sinh và xác thực JSON Web Token (JWT), salt password — (sheet Use-Case01-PlaywrightCreateor, ô D866, G866, I866, K866).
  - Quản lý nhật ký (Logging & Log Analyze): Thu thập toàn bộ file log từ Web server, WAS server, Batch jobs server tập trung về FTP server, lưu trữ database và Elasticsearch; sử dụng Elasticsearch để phân tích, phát hiện nguy cơ tấn công, crawling dữ liệu, lỗi bất thường — (sheet Use-Case01-PlaywrightCreateor, ô D869, G870, G872, D873, G873).
  - Hàng đợi tin nhắn (Message Queue): Sử dụng RabbitMQ xếp hàng dữ liệu chờ xử lý (ví dụ kiểm duyệt nội dung bài viết, bình luận trước khi gửi thông báo tới người dùng) chuyển sang Jobs server — (sheet Use-Case01-PlaywrightCreateor, ô D874, E874, G874).

### sheet Use-Case01-PlaywrightCreateor phần 19/19
- Tiêu chuẩn tầng xử lý hàng loạt và tác vụ ngầm (Batch Jobs Processing Layer):
  - Máy chủ Batch Job được thiết kế để xử lý dữ liệu trước khi lưu trữ lâu dài vào bộ lưu trữ (storage) hoặc công bố (publish) tới người dùng cuối — (sheet Use-Case01-PlaywrightCreateor, ô D875).
  - Triển khai bằng ShellScript (xây dựng job chạy trực tiếp trên hệ điều hành theo lịch trình schedule hoặc kích hoạt theo thời gian thực dựa trên cơ chế lắng nghe sự kiện event listening) và Spring Batch — (sheet Use-Case01-PlaywrightCreateor, ô E875, G875, E876).
- Tiêu chuẩn kiến trúc lưu trữ dữ liệu chuyên sâu (Hot Articles Storage Layer):
  - Tầng dữ liệu bài viết thu thập từ các nguồn (Store article collected from sources) áp dụng mô hình lưu trữ đa hình (Polyglot Persistence):
    1. Oracle: Đóng vai trò Data Warehouse lưu trữ tập trung dữ liệu có cấu trúc — (sheet Use-Case01-PlaywrightCreateor, ô E877, G877).
    2. MongoDB: Lưu trữ dữ liệu bán cấu trúc (Semi-structured data) cho cơ sở dữ liệu dạng tài liệu (document database) — (sheet Use-Case01-PlaywrightCreateor, ô E878, G878).
    3. Redis: Bộ nhớ đệm tốc độ cao (in-memory caching) — (sheet Use-Case01-PlaywrightCreateor, ô E879).
    4. Hạ tầng dữ liệu lớn BigData (gồm HDFS, HBase, Hive, Spark): Lưu trữ và phân tích xử lý dữ liệu quy mô lớn — (sheet Use-Case01-PlaywrightCreateor, ô E880, G880).
- Tiêu chuẩn giám sát và quản lý dịch vụ (Discovery and Monitoring Layer):
  - Quản lý định danh dịch vụ (service alias), giám sát trạng thái sức khỏe của hệ thống máy chủ, máy chủ ứng dụng (WAS) và các tiến trình tác vụ (jobs) — (sheet Use-Case01-PlaywrightCreateor, ô D881).
  - Sử dụng ArgoCD (trong tài liệu ghi `AgoCD`) để quản lý kết nối và trạng thái của server, service, job; kết hợp AWS CloudWatch, ShellScript giám sát hệ thống và kết nối quản trị bảo mật SSH — (sheet Use-Case01-PlaywrightCreateor, ô E881-E884, G881).
- Tiêu chuẩn danh mục gói phần mềm cần cài đặt:
  - Hệ thống yêu cầu cài đặt 6 gói hạ tầng cốt lõi: ELK (Elasticsearch, Logstash, Kibana), Socket (giao tiếp thời gian thực), S3 Connection (kết nối lưu trữ đám mây đối tượng), Logstash, Kibana, và thư viện Logger chuyên dụng — (sheet Use-Case01-PlaywrightCreateor, ô D888-D893).

### hình của sheet Use-Case01-PlaywrightCreateor (1-6)
- Quy tắc lặp Transaction 1: Chạy lại transaction này cho đến khi xác định được loại content người dùng muốn tạo là gì — (hình Use_Case01_PlaywrightCreateor_01.png)
- Quy tắc cấu trúc kết quả xác nhận của AI: ChatBotAI trả về đối tượng cấu trúc `{ is_enough: true/ false; ask_more: nội dung cần hỏi thêm }` — (hình Use_Case01_PlaywrightCreateor_01.png)
- Quy tắc sinh form nhập liệu tự động: AI tự động tạo form gồm thông tin yêu cầu (bắt buộc, tuỳ chọn), tự động điền sẵn thông tin người dùng đã nhập ứng với từng trường, và tự sinh các input chưa có dữ liệu — (hình Use_Case01_PlaywrightCreateor_01.png)
- Quy tắc lặp Transaction 3: Thực hiện lại cho đến khi các thông tin đầy đủ và có ý nghĩa rõ ràng cho việc tạo content — (hình Use_Case01_PlaywrightCreateor_01.png)
- Quy tắc rẽ nhánh kiểm tra dữ liệu form: Nếu không đạt, chạy theo nhánh 3.10 phản hồi kết quả verify; nếu đạt, chạy nhánh 4 yêu cầu tạo kịch bản — (hình Use_Case01_PlaywrightCreateor_01.png)
- Quy tắc lặp Transaction 4: Thực hiện lại bước này đến khi hoàn thành nếu user đề nghị sửa kịch bản — (hình Use_Case01_PlaywrightCreateor_01.png)
- Quy tắc điều hướng Orchestrator: Nếu không có thông tin xác nhận orchestrator cụ thể, ChatUI chuyển vào Chat_Bot-Agent phân tích; chat đơn giản trả markdown; yêu cầu content hoặc hướng dẫn sử dụng điều hướng sang Content_Creator-Agent hoặc User_manual_Agent — (hình Use_Case01_PlaywrightCreateor_02.png)
- Quy tắc kiểm tra yêu cầu kịch bản: LLM phân tích nội dung, trả về Is Enough (Tru/Fale); nếu thiếu thì DynamicFormGenerator tạo form JSON Required Data cho user bổ sung; nếu đủ thì sang ScriptDrafting — (hình Use_Case01_PlaywrightCreateor_02.png)
- Quy tắc chấm điểm và chọn kịch bản: Dùng ApproveScalePrompt; không có điểm số thì xem như score = 0; điểm lớn hơn 3 thì pass scale và đưa vào BestScripting; kịch bản thứ 2 mặc định chuyển qua kịch bản tốt nhất sau 2 lần hoặc chọn kịch bản có điểm cao hơn — (hình Use_Case01_PlaywrightCreateor_03.png)
- Quy tắc chuyển giao kịch bản hoàn tất: Khi nhấn "sử dụng", kịch bản được dùng để tạo scenes; đồng thời đóng toàn bộ cửa sổ chat, không cho phép chat thêm trong dự án này nữa, bật icon [v] xác nhận duyệt kịch bản — (hình Use_Case01_PlaywrightCreateor_05.png)
- Quy tắc xử lý khi người dùng nhấn "sửa" kịch bản: Cho phép user tự sửa nội dung kịch bản trong các ô text, đồng thời UI tự gọi service cập nhật feedback dislike cho kịch bản để hệ thống lưu ngữ cảnh cải thiện — (hình Use_Case01_PlaywrightCreateor_05.png)
- Quy tắc phân trang lịch sử chat: API `/chat/history` phân trang bằng cơ chế cuộn scroll up/down, chỉ trả về danh sách message, không bao gồm metadata paging (tổng số bản ghi, trang hiện tại, số bản ghi/trang) — (hình Use_Case01_PlaywrightCreateor_05.png, Use_Case01_PlaywrightCreateor_06.png)
- Quy tắc lấy ngữ cảnh tin nhắn: API `/chat/interaction/context?<message_id>` trả về đúng 20 tin nhắn, trong đó tin được chọn đứng ở vị trí thứ 10 (gồm 9 tin cũ hơn và 10 tin xuất hiện sau nó) — (hình Use_Case01_PlaywrightCreateor_06.png)
- Quy tắc đồng bộ sao rating và like/dislike: Đánh 1-3 sao tự động bật dislike; đánh 4-5 sao tự động bật like; bấm like khi chưa có điểm thì gán 5 sao; bấm dislike khi chưa có điểm thì gán 3 sao — (hình Use_Case01_PlaywrightCreateor_05.png, Use_Case01_PlaywrightCreateor_06.png)

---

## Biểu mẫu, cột, trường, ID

### sheet Use-Case01-PlaywrightCreateor phần 1/19
- Bảng đặc tả Use-Case (ô B4:N8):
  - `TT` (`1.0`), `Tên Use-Case`, `Mô tả`, `Tên tác nhân chính`, `Tên tác nhân phụ`, `Tiền điều kiện`, `Luồng chính`, `Luồng thay thế`, `Luồng ngoại lệ`, `Điều kiện sau khi hoàn thành`, `Mức độ cần thiết`, `Mức độ của UC`, `Phân loại`.
- Định danh và phân loại:
  - User Story ID: `US_01` (Story Points: `13`).
  - Tiêu chí chấp nhận: `AC 1` đến `AC 6`.
  - Tiêu chí sẵn sàng / hoàn thành: `DoR` (4 hạng mục), `DoD` (5 hạng mục).
  - 12 loại content chuẩn: `Sản phẩm`, `Sự kiện`, `Vui chơi/Giải trí`, `Gia đình`, `Quảng cáo`, `Giáo dục`, `Nghệ thuật`, `Meme/Hài hước`, `Infographic`, `Logo/Branding`, `Banner`, `Custom/Khác`.
- Bảng cơ sở dữ liệu `chat_sessions` (MongoDB, ô C264:I276):
  - `_id` (ObjectId, PK)
  - `user_id` (String, Index compound)
  - `session_id` (String, Unique compound index)
  - `topic_name` (String, Text search index)
  - `topic_type` (String, Index)
  - `created_at` (ISODate, Index desc)
  - `updated_at` (ISODate, Index desc)
  - `last_message_snippet` (String, max 100)
  - `message_count` (Int32)
  - `is_pinned` (Boolean, Index)
  - `state_schema_version` (String)
  - `custom_state_fields` (Object JSON)
- Bảng cơ sở dữ liệu `chat_messages` (MongoDB, ô C278:E281):
  - `_id` (ObjectId, PK)
  - `user_id` (String, Compound index)
  - `session_id` (String)

### sheet Use-Case01-PlaywrightCreateor phần 2/19
- Bảng `chat_messages` (MongoDB, ô C281:I289):
  - `session_id` (String)
  - `message_id` (String)
  - `role` (String: "user", "assistant", "system", "tool")
  - `content` (String)
  - `timestamp` (ISODate)
  - `metadata` (Object JSON: tool_calls, tokens, response_metadata, attachments...)
  - `reply_to_message_id` (String, optional)
  - `is_edited` (Boolean)
  - `edited_at` (ISODate, optional)
- Bảng `chat_topics` (MongoDB, ô C291:I300):
  - `_id` (ObjectId)
  - `user_id` (String)
  - `session_id` (String)
  - `topic_name` (String)
  - `state_schema_version` (String)
  - `state_fields` (Object JSON)
  - `pinned` (Boolean)
  - `created_at` (ISODate)
  - `last_active_at` (ISODate)
- Pydantic Model `UserProfile` (ô C302:I308):
  - `user_id` (str, Mandatory)
  - `tier` (str, Mandatory: free, pro, enterprise)
  - `preferred_tone` (Optional[str])
  - `preferred_avatar_style` (Optional[str])
  - `preferred_voice` (Optional[str])
  - `brand_guidelines` (Optional[Dict[str, Any]])
- Pydantic Model `AggregatedContext` (ô C310:I319):
  - `product_description` (Optional[str])
  - `url_scraped` (Optional[str])
  - `scraped_data` (Optional[Dict[str, Any]])
  - `avatar_id` (Optional[str])
  - `tone` (Optional[str])
  - `voice_preference` (Optional[str])
  - `target_audience` (Optional[str])
  - `business_context` (Optional[str])
  - `season_theme` (Optional[str])
- Pydantic Model `AgentState` (3 trường đầu, ô C321:I324):
  - `messages` (Annotated[List[BaseMessage], add_messages])
  - `user_id` (str, Mandatory)
  - `session_id` (str, Mandatory)

### sheet Use-Case01-PlaywrightCreateor phần 3/19
- Bảng schema Pydantic `AgentState` (các trường 4.0 đến 15.0, ô C325:I336):
  - `profile` (Optional[UserProfile])
  - `context` (AggregatedContext)
  - `current_step` (Optional[str])
  - `intent` (Optional[str])
  - `plan` (Optional[List[str]])
  - `intermediate_results` (Dict[str, Any])
  - `is_consistent` (bool)
  - `last_output` (Optional[str])
  - `error` (Optional[str])
  - `feedback_history` (Dict[str, float])
  - `created_at` (datetime)
  - `updated_at` (datetime)
- Cấu trúc JSON Dynamic Input Form (Node-NeededForm-001):
  - `node_id`, `status`, `data.form_id`, `data.form_title`, `data.fields` (`id`, `type`, `label`, `placeholder`, `validation`, `options`, `default`), `data.routing_context` (`orchestrator_id`, `current_agent`, `target_agent`, `session_id`, `state_key`).
- Cấu trúc JSON Form Submit:
  - `action`, `timestamp`, `context.orchestrator_id`, `context.session_id`, `context.form_id`, `context.next_step`, `payload`.
- Cấu trúc API Service 1 - Chat với AI-Agent (Case 1: POST /chat/send):
  - Request: `user_id` (Mandatory), `session_id` (Mandatory), `project_id` (Optional), `message` (Mandatory), `llm_mode` (Optional).
  - Response: `status` (Mandatory), `reply` (Mandatory), `session_id` (Mandatory), `user_id` (Mandatory), `project_id` (Optional), `id` (Mandatory), `timestamp` (Mandatory), `role` (Mandatory: `ai`, `user`/`human`, `assistant`), `input_form` (Optional).

### sheet Use-Case01-PlaywrightCreateor phần 4/19
- Bảng tham số Request `POST http://localhost:8000/chat/send` (Bước 1 và Bước 2):
  - `user_id` (string, Mandatory O): email duy nhất của người dùng.
  - `session_id` (string, Mandatory O): ID dự án / phiên làm việc.
  - `project_id` (string, Optional): Tên của dự án.
  - `message` (string, Mandatory O): Nội dung chat người dùng nhập.
  - `llm_mode` (string, Optional): Tên model LLM (tạm bỏ qua trên UI).
- Bảng trường Response `POST http://localhost:8000/chat/send` (Bước 1):
  - `status` (String, Mandatory O, ví dụ: "success").
  - `reply` (String, Mandatory O).
  - `session_id` (String, Mandatory O).
  - `user_id` (String, Mandatory O).
  - `project_id` (String, Optional).
  - `id` (String, Mandatory O).
  - `timestamp` (Date Time, Mandatory O).
  - `role` (String, Mandatory O: `ai`, `user`/`human`, `assistant`).
  - `input_form` (JSON, Optional).
- Các trường của đối tượng `input_form`:
  - `id`, `title`, `description`, `user_id`, `session_id`, `orchestrator_id`, `current_step`, `next_step`, `fields`, `actions`.
- Các trường của từng phần tử trong `fields`:
  - `input_name`, `input_type`, `name`, `placeholder`, `required`, `group_id`, `readonly`, `user_input`, `options` (`label`, `value`), `value`, `rows`, `maxlength`.

### sheet Use-Case01-PlaywrightCreateor phần 5/19
- Bảng trường Request Payload của Bước 2 (`POST http://localhost:8000/chat/send`):
  - `user_id`: email người dùng (`nvphong.halo1262000@gmail.com`).
  - `session_id`: mã phiên/dự án (`20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001`).
  - `project_id`: tên dự án (`Dự án Storyboard`).
  - `message`: đối tượng JSON biểu diễn biểu mẫu đã điền gồm các thuộc tính:
    - `id` (`inputForm_ContentCreatorOrchestrator_Requirement_Analyzer_Conditonal_Check_20260423035528`).
    - `title` (`Chat.CustomForm.RequiredFields.Title`).
    - `description`, `user_id`, `session_id`, `orchestrator_id`, `current_step`, `next_step`, `fields`, `actions`.
    - Danh sách 7 trường trong `fields`:
      1. `field_mục_đích_1ba5e16e` (Mục đích, type select, required true, user_input: " Quảng cáo và truyền thông cho sự kiện âm nhạc sắp tới; Đây là buổi nhạc các tình khúc của Nhạc sỹ Trịnh Công Sơn .").
      2. `field_định_dạng_cdee5439` (Định dạng, type select, required true, user_input: "Video ngắn (Short-form video) thời lượng 60 giây.").
      3. `field_phong_cách_b7bd5fc1` (Phong cách, type select, required true, user_input: "chững trạc, sâu lắng, nhẹ nhàng với nhiều hiệu ứng chuyển cảnh yên bình, bình an...").
      4. `field_đối_tượng_a0234554` (Đối tượng, type text, required true, user_input: "Giởi trẻ yêu nhạc Trình, không nhiều lằm, những người độ tuổi ngoài 30.").
      5. `field_nền_tảng_7938b801` (Nền tảng, type text, required true, user_input: "TikTok và Facebook Reels.").
      6. `field_giọng_điệu_89ef4cb1` (Giọng điệu, type select, required true, user_input: "Nhẹ nhàng, sâu lắng, chín chắn, bình an và đầy yêu thương.").
      7. `field_tư_liệu_(assets)_4164582c` (Tư liệu (Assets), type textarea, required false, rows 4, user_input: "Buổi hòa nhạc mang tên: Tình khúc Trinh Công Sơn; Diễn ra tại Phòng trà Trịnh Ca.").
  - `llm_mode`: chế độ mô hình (`chat`).
- Bảng trường Response Field:
  - `status`, `reply`, `session_id`, `user_id`, `project_id`, `id`, `timestamp`, `role`, `input_form`.

### sheet Use-Case01-PlaywrightCreateor phần 6/19
- Bảng trường Response Field: Hoàn thiện trường số 9.0 `input_form` (JSON).
- Cấu trúc JSON `input_form` xác nhận phân cảnh (Confirm Form):
  - `id`: `inputform_confirm_scenes_ContentCreatorOrchestrator_Confirm_Form_Generator_Final_Publisher_20260806080405`.
  - `title`, `description`: "Tình Khúc Trịnh Công Sơn - Hòa Nhạc Trịnh Ca".
  - `user_id`: "nvphong.halo1262000@gmail.com".
  - `session_id`: "20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001".
  - `orchestrator_id`: "ContentCreatorOrchestrator".
  - `current_step`: "Confirm_Form_Generator".
  - `next_step`: "Final_Publisher".
  - `fields`: Danh sách các trường được nhóm theo `group_id`:
    - Group thông tin chung `ScriptScarfting_Video_Info_1786003445_68a27cef`:
      - `movie_title` (type text, readonly: true)
      - `description` (type textarea, rows 8, readonly: true)
      - `total_duration` (type text, readonly: true, value "60")
    - 5 Group phân cảnh từ Scene 1 đến Scene 5 (`scene_id_1_68a27cef_1786003445` đến `scene_id_5_68a27cef_1786003445`):
      - `scene number` (type number, min 1.0, max 15.0, step 1.0, readonly: true)
      - `duration` (type number, min 5.0, max 60.0, step 1.0, readonly: true)
      - `visual` (type textarea, rows 3, readonly: false)
      - `audio` (type textarea, rows 2, readonly: false)
      - `tone` (type textarea, rows 2, readonly: false)

### sheet Use-Case01-PlaywrightCreateor phần 7/19
- Khối JSON Response Sample hoàn chỉnh của Bước 2 (`POST http://localhost:8000/chat/send`):
  - `status`: `"success"`.
  - `reply`: `"customForm.confirmForm.message.confirmScript"`.
  - `session_id`: `"20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`.
  - `user_id`: `"nvphong.halo1262000@gmail.com"`.
  - `project_id`: `"Dự án Storyboard"`.
  - `id`: `"6a743ff5d628fa95e856613c"`.
  - `timestamp`: `"2026-08-06T08:04:05.378783Z"`.
  - `role`: `"ai"`.
  - `input_form`: Đối tượng form kịch bản phân cảnh (`inputform_confirm_scenes_ContentCreatorOrchestrator_Confirm_Form_Generator_Final_Publisher_20260806080405`).
- Thông tin khởi đầu Bước 3:
  - Pathname: `http://localhost:8000/chat/send`.
  - Method: `POST`.

### sheet Use-Case01-PlaywrightCreateor phần 8/19
- Bảng tham số yêu cầu (Request Parameters):
  - Cột `No`: Số thứ tự tham số (1.0 đến 7.0).
  - Cột `Param`: Tên tham số (`user_id`, `session_id`, `project_id`, `message`, `llm_mode`).
  - Cột `Type`: Kiểu dữ liệu (`string`).
  - Cột `Duplicate`: Cho phép trùng lặp hay không (để trống).
  - Cột `Mandatory`: Bắt buộc nhập (`O` đối với `user_id`, `session_id`, `message`; để trống đối với `project_id`, `llm_mode`).
  - Cột `Sample value`: Giá trị mẫu (`nvphong.halo1262000@gmail.com`, `20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001`, `Thông tin về phòng Trà`, nội dung text mô tả tạo video 1 phút nhạc Trịnh Công Sơn, `chat`).
  - Cột `Description`: Mô tả ý nghĩa tham số.
  - Cột `Remark`: Ghi chú bổ sung (ghi chú cho `llm_mode`).
- Hàng số 6.0 (B612) và 7.0 (B613): Hàng trống được chừa sẵn trong bảng đặc tả.
- Ô B615: Nhãn phân đoạn `REQUEST SAMPLE`.

### sheet Use-Case01-PlaywrightCreateor phần 9/19
- Khối JSON Request mẫu ở B616:
  - `user_id`: `"nvphong.halo1262000@gmail.com"`
  - `session_id`: `"20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`
  - `project_id`: `"Dự án Storyboard"`
  - `llm_mode`: `"chat"`
  - `message`: Đối tượng Form kịch bản ID `inputform_confirm_scenes_ContentCreatorOrchestrator_Confirm_Form_Generator_Final_Publisher_20260428173102`
    - Nhóm thông tin chung: `ScriptScarfting_Video_Info_1777397462_4c5006cc` (`movie_title_1777397462_4c5006cc`, `product_description_1777397462_4c5006cc`, `total_duration_1777397462_4c5006cc`)
    - Nhóm phân cảnh: `scene_id_1_4c5006cc_1777397462` đến `scene_id_5_4c5006cc_1777397462` (mỗi nhóm gồm các trường: `_number`, `_duration`, `_visual`, `_audio`, `_tone`)
- Bảng Response Fields:
  - Cột: `No`, `Item New`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`.
  - Hàng 1.0: `status` (String, Mandatory `O`, Sample: `success`).
  - Hàng 2.0: `reply` (String, Mandatory `O`).

### sheet Use-Case01-PlaywrightCreateor phần 10/19
- Bảng Response Fields (hàng 2.0 đến 9.0):
  - `reply`: String, Mandatory `O`, mẫu text giới thiệu phòng trà Trịnh Ca.
  - `session_id`: String, Mandatory `O`, mẫu `20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`.
  - `user_id`: String, Mandatory `O`, mẫu `nvphong.halo1262000@gmail.com`.
  - `project_id`: String, không bắt buộc, mẫu `Thông tin về phòng Trà`.
  - `id`: String, Mandatory `O`, mẫu `69b7627a314b8384a9c410be`.
  - `timestamp`: Date Time, Mandatory `O`, mẫu `2026-03-16T01:52:58.413788Z`.
  - `role`: String, Mandatory `O`, mẫu `ai`.
  - `input_form`: JSON, đối tượng chứa danh sách prompt sinh ảnh/video.

### sheet Use-Case01-PlaywrightCreateor phần 11/19
- Đối tượng Form ID: `inputForm_ContentCreatorOrchestrator_Final_Publisher_END_20260806080455`.
- Cấu trúc các trường trong mảng `fields`:
  - Scene 1 (Group ID `Prompts_For_IMG_Video_1786003495_5b5ba019`):
    - `scene_number_1`: số thứ tự cảnh = `"1"` (readonly: true).
    - `img_prompt_1`: Prompt tạo ảnh Scene 1 (readonly: true).
    - `video_prompt_1`: Prompt tạo video 10 giây Scene 1 (readonly: true).
  - Scene 2 (Group ID `Prompts_For_IMG_Video_1786003495_a479f731`):
    - `scene_number_2`: số thứ tự cảnh = `"2"` (readonly: true).
    - `img_prompt_2`: Prompt tạo ảnh Scene 2 bằng tiếng Anh (readonly: true).
    - `video_prompt_2`: Prompt tạo video 15 giây Scene 2 (readonly: true).
  - Scene 3 (Group ID `Prompts_For_IMG_Video_1786003495_492b05ba`):
    - `scene_number_3`: số thứ tự cảnh = `"3"` (readonly: true).
    - `img_prompt_3`: Prompt tạo ảnh Scene 3 (readonly: true).
    - `video_prompt_3`: Prompt tạo video 15 giây Scene 3 (readonly: true).
  - Scene 4 (Group ID `Prompts_For_IMG_Video_1786003495_190e177c`):
    - `scene_number_4`: số thứ tự cảnh = `"4"` (readonly: true).
    - `img_prompt_4`: Prompt tạo ảnh Scene 4 (readonly: true).
    - `video_prompt_4`: Prompt tạo video 10 giây Scene 4 (readonly: true).
  - Scene 5 (Group ID `Prompts_For_IMG_Video_1786003495_cd0a9184`):
    - `scene_number_5`: số thứ tự cảnh = `"5"` (readonly: true).
    - `img_prompt_5`: Prompt tạo ảnh Scene 5 (readonly: true).
    - `video_prompt_5`: Prompt tạo video 10 giây Scene 5 (readonly: true).

### sheet Use-Case01-PlaywrightCreateor phần 12/19
- Bảng đặc tả RESPONSE FIELD (dòng 9.0 tiếp nối và dòng 10.0):
  - Dòng 9.0: Trường `input_form` (chi tiết ở các phần trước), tại đây cung cấp 2 cột:
    - Cột I (Description): Đặc tả 4 trường con cấu thành dòng nhập liệu: `input_name`, `input_type`, `input_example`, `is_required`.
    - Cột J (Remark): Ghi chú chuẩn hóa kỹ thuật cho `input_type` theo HTML Web Form.
  - Dòng 10.0 (ô B631): Chỉ có số thứ tự `10.0`, các cột còn lại không có dữ liệu.
- Khối phân cách: `RESPONSE SAMPLE` (ô B633).

### sheet Use-Case01-PlaywrightCreateor phần 13/19
- Khối quản trị gốc (Root Payload Metadata):
  - `status`: `"success"`
  - `reply`: `"customForm.confirmForm.message.confirmPrompt"`
  - `session_id`: `"20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`
  - `user_id`: `"nvphong.halo1262000@gmail.com"`
  - `project_id`: `"Dự án Storyboard"`
  - `id`: `"6a744027d628fa95e8566140"`
  - `timestamp`: `"2026-08-06T08:04:55.722824Z"`
  - `role`: `"ai"`
- Khối `input_form`:
  - `id`: `"inputForm_ContentCreatorOrchestrator_Final_Publisher_END_20260806080455"`
  - `title`: `"customForm.imgvideoprompts.title"`
  - `description`: `"customForm.imgvideoprompts.description"`
  - `user_id`: `"nvphong.halo1262000@gmail.com"`
  - `session_id`: `"20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`
  - `orchestrator_id`: `"ContentCreatorOrchestrator"`
  - `current_step`: `"Final_Publisher"`
  - `next_step`: `"END"`
  - `fields`: 15 phần tử (3 trường cho mỗi phân cảnh):
    - Scene 1 (`group_id`: `Prompts_For_IMG_Video_1786003495_5b5ba019`): `scene_number_1`, `img_prompt_1`, `video_prompt_1`.
    - Scene 2 (`group_id`: `Prompts_For_IMG_Video_1786003495_a479f731`): `scene_number_2`, `img_prompt_2`, `video_prompt_2`.
    - Scene 3 (`group_id`: `Prompts_For_IMG_Video_1786003495_492b05ba`): `scene_number_3`, `img_prompt_3`, `video_prompt_3`.
    - Scene 4 (`group_id`: `Prompts_For_IMG_Video_1786003495_190e177c`): `scene_number_4`, `img_prompt_4`, `video_prompt_4`.
    - Scene 5 (`group_id`: `Prompts_For_IMG_Video_1786003495_cd0a9184`): `scene_number_5`, `img_prompt_5`, `video_prompt_5`.
  - `actions`: `null`

### sheet Use-Case01-PlaywrightCreateor phần 14/19
- API Endpoint: `http://localhost:8000/chat/send` (POST).
- Bảng REQUEST PARAM:
  - Cột: `No` (B), `Param` (C), `Type` (E), `Duplicate` (F), `Mandatory` (G), `Sample value` (H), `Description` (I), `Remark` (J).
  - Các tham số: `user_id` (O), `session_id` (O), `project_id`, `message` (O), `llm_mode`.
- Request Payload (khối `message` dạng Object):
  - ID Form: `inputForm_ContentCreatorOrchestrator_Final_Publisher_END_20260513064811`.
  - Cấu trúc `fields` của Scene 1 trong Request (`group_id`: `Prompts_For_IMG_Video_1778654891_1e1ba481`):
    - `scene_number_1`: text, readonly=true, user_input="1".
    - `img_prompt_1`: text, readonly=true, chứa prompt ảnh cũ.
    - `video_prompt_1`: text, readonly=true, chứa prompt video cũ.
    - `img_prompt_user_input_1`: text, readonly=false, user_input="Ảnh cần thêm một số nét hoài cổ...".
    - `video_prompt_user_input_1`: text, readonly=false, user_input="Video cần thêm một số nét hoài cổ...".
- Bảng RESPONSE FIELD:
  - Cột: `No` (B), `Item New` (C), `Type` (E), `Duplicate` (F), `Mandatory` (G), `Sample value` (H), `Description` (I), `Remark` (J).
  - Các trường: `status` (O), `reply` (O), `session_id` (O), `user_id` (O), `project_id`, `id` (O), `timestamp` (O), `role` (O), `input_form`, Dòng 10.0 (trống).
- Phản hồi mẫu trường `input_form` (ô H665):
  - Chứa prompt ảnh và video của Scene 1 đã được AI cập nhật bổ sung theo yêu cầu của user.

### sheet Use-Case01-PlaywrightCreateor phần 15/19
- Khối JSON phản hồi Case 2 - Bước 4 (ô B669):
  - Định danh phiên & dự án: `session_id`, `user_id`, `project_id`.
  - Message ID: `6a744033d628fa95e8566146`.
  - Form ID: `inputForm_ContentCreatorOrchestrator_Final_Publisher_END_20260513064811`.
  - Group ID phân cảnh: `Prompts_For_IMG_Video_1778654891_1e1ba481`.
- Service 2 API Endpoint:
  - PATHNAME: `http://127.0.0.1:8000/chat/history` (Method: GET).
- Bảng REQUEST PARAM (Service 2):
  - Cột: `No` (B), `Param` (C), `Type` (E), `Duplicate` (F), `Mandatory` (G), `Sample value` (H), `Description` (I), `Remark` (J).
  - Tham số: `user_id` (O), `session_id` (O), `linit` (O, lỗi chính tả của `limit`), `offset`, Dòng 5.0 (trống).
- Bảng RESPONSE FIELD (Service 2):
  - Cột: `No` (B), `Item New` (C), `Type` (E), `Duplicate` (F), `Mandatory` (G), `Sample value` (H), `Description` (I), `Remark` (J).
  - Các trường: `status` (O), `user_id` (O), `session_id` (O), `messages` (O), `messages.id` (O), `messages.user_id`, `messages.session_id`, `messages.role` (O), `messages.content` (O), `messages.timestamp` (O), `messages.metadata`, `messages.metadata.token`, `messages.metadata.feedback`, `messages.metadata.feedback.rating`, `messages.metadata.feedback.type`, `messages.metadata.feedback.comment`, `messages.metadata.feedback.updated_at`, `structure_version`.
- Cấu trúc mẫu bản ghi trong `messages` (ô H694):
  - Khóa chính: `_id: "6a74402dd628fa95e8566141"`.
  - `role`: `"human"`.
  - `content`: Chuỗi stringified JSON của `input_form`.
  - `metadata`: `{"tokens": 0, "feedback": null}`.
  - `structure_version`: `"1.0"`.

### sheet Use-Case01-PlaywrightCreateor phần 16/19
- Các trường ở cấp gốc của phản hồi (Root Response Payload):
  - `status`: Trạng thái xử lý (`"success"`).
  - `user_id`: Định danh người dùng (`"nvphong.halo1262000@gmail.com"`).
  - `session_id`: Định danh phiên làm việc (`"20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`).
  - `messages`: Mảng các đối tượng tin nhắn.
- Các trường của đối tượng tin nhắn trong `messages`:
  - `_id`: Khóa chính duy nhất của tin nhắn (các giá trị thực tế: `6a74402dd628fa95e8566141`, `6a74402ed628fa95e8566142`, `6a744030d628fa95e8566143`).
  - `user_id`: Định danh người dùng.
  - `session_id`: Định danh phiên làm việc.
  - `role`: Vai trò tin nhắn (`"human"`, `"tool"`).
  - `content`: Nội dung tin nhắn (chuỗi text hoặc chuỗi escaped JSON).
  - `message`: Giá trị null.
  - `timestamp`: Thời điểm tạo tin nhắn chuẩn ISO-8601 (`"2026-08-06T08:05:01.629000"`, `"2026-08-06T08:05:02.432000"`).
  - `metadata`: Đối tượng JSON mở rộng chứa `tokens: 0`, `feedback: null`.
  - `structure_version`: Phiên bản cấu trúc tin nhắn (`"1.0"`).
- Cấu trúc biểu mẫu nhúng bên trong trường `content` của message `role: "human"`:
  - Form ID: `inputForm_ContentCreatorOrchestrator_Final_Publisher_END_20260513064811`.
  - Title: `customForm.imgvideoprompts.title`.
  - Description: `customForm.imgvideoprompts.description`.
  - Định danh người dùng và phiên trong form: `user_id: "test_chatting_user_20260428_03"`, `session_id: "test_chatting_session_20260428_03"`.
  - Định danh điều phối: `orchestrator_id: "ContentCreatorOrchestrator"`.
  - Tiến trình bước: `current_step: "Final_Publisher"`, `next_step: "END"`.
  - Nhóm trường phân cảnh: `group_id: "Prompts_For_IMG_Video_1778654891_1e1ba481"`.
  - Danh sách các trường dữ liệu (`fields`):
    - `prompt_video_img_1778654891_1e1ba481`: Tên `scene_number_1`, nhãn `"Scene"`, loại `"text"`, readonly: `true`, giá trị `"1"`.
    - `img_prompt_1778654891_1e1ba481`: Tên `img_prompt_1`, nhãn `"Scene"`, loại `"text"`, readonly: `true`, chứa prompt ảnh chi tiết máy ảnh Sony A7R IV và negative prompt.
    - `video_prompt_1778654891_1e1ba481`: Tên `video_prompt_1`, nhãn `"Scene"`, loại `"text"`, readonly: `true`, chứa kịch bản video 10 giây gồm Visual (V), Audio (A), Tone & Pacing (T).
    - `img_prompt_user_input_1`: Tên và nhãn `img_prompt_user_input_1`, loại `"text"`, readonly: `false`, giá trị nhập từ người dùng ("Ảnh cần thêm một số nét hoài cổ...").
    - `video_prompt_user_input_1`: Tên và nhãn `video_prompt_user_input_1`, loại `"text"`, readonly: `false`, giá trị nhập từ người dùng ("Video cần thêm một số nét hoài cổ...").
  - `actions`: `null`.

### sheet Use-Case01-PlaywrightCreateor phần 17/19
- Bảng REQUEST PARAM Service 3 (ô B718:J725):
  - Cột: `No`, `Param`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`.
  - Tham số: `user_id` (O), `session_id` (O), `query` (O), `linit` (O, lỗi chính tả của limit), `offset`.
- Bảng RESPONSE FIELD Service 3 (ô B733:J742):
  - Cột: `No`, `Item New`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`.
  - Trường: `message_id` (O), `session_id` (O), `role` (O), `content` (O), `timestamp` (O), `score`.
- Bảng REQUEST PARAM Service 4 (ô B751:J757):
  - Cột: `No`, `Param`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`.
  - Tham số: `message_id` (O), `user_id` (O), `session_id` (O), `get_before`, `get_after`, `include_current`.
- Bảng RESPONSE FIELD Service 4 (ô B765:E778):
  - Cột: `No`, `Item New`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`.
  - Trường: `status` (O), `center_message_id` (O), `messages` (O), `messages.id` (O), `messages.user_id` (O), `messages.session_id` (O), `messages.role` (O), `messages.content` (O), `messages.timestamp` (O), `messages.metadata`, `messages.metadata.token`, `messages.metadata.feedback`, `messages.metadata.feedback.rating`.
- Định danh mẫu thực tế:
  - `user_id`: `nvphong.halo1262000@gmail.com`.
  - `session_id`: `20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001`.
  - `message_id`: `69b7627a314b8384a9c410be`, `69b393c96df467aa9e49dc46`, `6a744033d628fa95e8566146`, `69b39abb6df467aa9e49dc4a`.

### sheet Use-Case01-PlaywrightCreateor phần 18/19
- Bảng REQUEST PARAM (Service 5 - ô B793:J798):
  - Cột: `No`, `Param`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`.
  - Tham số: `message_id` (O), `user_id` (O), `rating` (O), `feedback_type`, `comment`.
- Bảng RESPONSE FIELD (Service 5 - ô B806:E808):
  - Cột: `No`, `Item New`, `Type`, `Duplicate`, `Mandatory`, `Sample value`, `Description`, `Remark`.
  - Trường: `status`, `message`.
- Bảng Yêu cầu phi chức năng (ô B816:E824):
  - Cột: `TT`, `Yêu cầu`, `Mô tả`, `Giải pháp`.
- Bảng Các cấu phần kích hoạt code (ô B836:E839):
  - Cột: `STT`, `Các cấu phần kích hoạt code`, `Mô tả`, `Cấu phần thay đổi do yêu cầu phát triển?`.
- Bảng Xác định các loại cấu phần thay đổi (ô B843:H848):
  - Cột: `STT`, `Phạm vi`, `Thay đổi`, `Mô tả`, `Ghi chú/`.
- Bảng Công nghệ sử dụng (ô B852:K875):
  - Cột: `No`, `Layer`, `Description`, `Technical/ Framework/ Device`, `Explain`, `Description`, `Best practice`.
- Định danh và mẫu dữ liệu:
  - `message_id`: `69b0f0f507853ca5a1f86921`, `6a757d4ed628fa95e856614a`.
  - `user_id`: `nvphong.halo1262000@gmail.com`.
  - `center_message_id`: `69b393c96df467aa9e49dc46`.

### sheet Use-Case01-PlaywrightCreateor phần 19/19
- Bảng Công nghệ sử dụng (tiếp nối từ ô B875 đến G884):
  - Cột: `No`, `Layer`, `Description`, `Technical/ Framework/ Device`, `Explain`, `Description`, `Best practice`.
  - Các Layer: 10.0 `Jobs`, 11.0 `Hot Articles`, 12.0 `Discovery and monitoring`.
- Bảng Các gói cần cài đặt (từ ô B887 đến E893):
  - Cột: `No` (B), `Service/ Function - No` (C), `Gói gần cài đặt` (D, lỗi chính tả của `Gói cần cài đặt`), `Mô tả/ Hướng dẫn/ File cài đặt` (E).
  - Danh mục: 1.0 `ELK`, 2.0 `Socket`, 3.0 `S3 Connection`, 4.0 `Logstash`, 5.0 `Kibana`, 6.0 `Logger`.

### hình của sheet Use-Case01-PlaywrightCreateor (1-6)
- **Các bảng cơ sở dữ liệu MongoDB**:
  - `User`: `User_ID`, `Email`.
  - `chat_topics`: `ID/ UUID` (FK), `User_ID`, `session_id`, `topic_name`, `state_schema_version`, `state_fields` (JSON), `is_actived` (Boolean), `metadata` (JSONB), `created_at`, `updated_at`, `deactived_at`, `last_active_at`.
  - `chat_search_index`: `ID` (bigint), `Topic_ID`, `role` (user, system, assistant, tool), `content`, `state_snapshot` (JSONB), `created_at` (timeStamp).
  - `chat_message`: `ID` (bigint), `Topic_ID`, `user_id`, `session_id`, `role`, `content`, `created_at`, `metadata` (JSON), `reply_to_message_id`, `is_edited` (boolean), `edited_at` (isodate).
  - `chat_session`: `id` (objectId), `user_id`, `session_id`, `topic_id`, `topic_type`, `created_ad` [sic] (isodate), `updated_at` (isodate), `last_message_snippet`, `message_count` (int32), `is_snipped` (Boolean), `state_schema_version`, `custom_state_felds` [sic] (JSON).
- **Lớp dữ liệu State và Schemas**:
  - `AgentState`: `created_at`, `updated_at`, `message_id`, `profile`, `context`, `error`, `analyzer`, `messages`, `feedback_history`, `user_id`, `session_id`, `current_page`, `orchestrator_name`, `current_step`, `next_step`, `last_orchestrator_name`, `last_current_step`, `last_next_step`, `last_user_question`, `message_sent_to_llm`, `last_output`, `last_output_at`, `first_script`, `second_script`, `chosen_script`.
  - `UserProfile`: `user_id`, `tier` (`free, pro, enterprise`), `preferred_tone`, `preferred_avatar_style`, `preferred_voice`, `brand_guidelines`.
  - `AggregatedContext`: `product_description`, `url_scraped`, `scraped_data`, `avatar_id`, `required_data`, `tone`, `voice_preference`, `target_audience`, `business_context`, `season_theme`.
  - `AnalyzerResult`: `is_pass`, `custom_form_type`, `pass_response`, `false_response`, `false_request_to_user`, `intent`, `is_consistent`, `plan`, `intermediate_results`.
  - `VideoScriptModel`: `title`, `total_duration`, `scenes`, `score`, `strengths`, `weaknesses`, `feedback_top_improvement`, `version`, `is_best_version`.
  - `VideoScene`: `scene_number`, `duration`, `visual`, `audio`, `tone`.
  - `CustomForm`: `id`, `title`, `description`, `user_id`, `session_id`, `orchestrator_id`, `current_step`, `next_step`, `fields`, `actions`.
  - `HTMLCustomInputField` & `BaseInputField`: `id`, `label`, `type`, `placeholder`, `required`, `group_id`, `readonly`, `user_input`, `max_length`, `rows`.
- **Biểu mẫu giao diện Chat**:
  - `Thông tin bổ sung`: ô text nhập `Họ và tên (*)` (bắt buộc), ô text nhập `Số lượng khách (*)` (bắt buộc), upload file ảnh sản phẩm (có nút xóa preview `[X]`), ô chọn ngày `Ngày đặt` (date picker `dd/mm/yyyy`), nút bấm `Bỏ qua và tạo`, `Xác nhận`.
  - `Xác nhận kịch bản`: danh sách màn (`Màn 1 (6s)` đến `Màn 5 (6s)`), các ô text area nhập nội dung từng màn, nút `Sửa`, `Sử dụng`.
  - `Mô tả từng màn`: các trường `Câu prompt tạo ảnh cho màn N`, `Câu prompt tạo Video cho màn N`, nút `Sửa`, `Sử dụng`.

---

## Liên kết

### sheet Use-Case01-PlaywrightCreateor phần 1/19
- Liên kết với sheet `UserStories`: Ánh xạ trực tiếp từ các mã kịch bản có liên kết `Use-Case01-PlaywrightCreateor` (US/UC-1.2, US/UC-5.6, US/UC-7.1, US/UC-7.4...).
- Liên kết nội bộ sheet `Use-Case01-PlaywrightCreateor`: Bảng `chat_messages` bắt đầu tại dòng 278 được tiếp nối sang phần 2/19 (c015).
- Liên kết giữa các Orchestrator: Orchestrator 1 (tạo kịch bản) bàn giao dữ liệu và kích hoạt Orchestrator 2 (thực thi sản xuất video/hình ảnh).
- Liên kết hạ tầng cơ sở dữ liệu:
  - MongoDB: Lưu trữ `chat_sessions` và `chat_messages`.
  - Redis: Lưu trữ short-term memory cho từng session.
  - PostgreSQL / SQLite: Lưu trữ Checkpointing của LangGraph.
  - ChromaDB / FAISS / Qdrant: Lưu trữ Vector DB phục vụ Semantic Router và RAG.

### sheet Use-Case01-PlaywrightCreateor phần 2/19
- Liên kết với phần 1/19 (c014): Nhận tiếp nối cấu trúc bảng `chat_messages` bắt đầu từ dòng 278 (các trường `_id`, `user_id`).
- Liên kết với phần 3/19 (c016): Bàn giao tiếp nối model `AgentState` từ trường số 4 (`profile`) đến trường số 15 (`updated_at`) tại dòng 325.
- Liên kết với hạ tầng kỹ thuật:
  - MongoDB: Lưu trữ persistent 3 collections `chat_sessions`, `chat_messages`, `chat_topics`.
  - Redis: Sử dụng `session_id` làm khóa phân vùng lưu trữ short-term memory của `AgentState`.
  - LangGraph Framework: Sử dụng các kiểu dữ liệu `BaseMessage`, `add_messages` để quản lý state đồ thị luồng xử lý.

### sheet Use-Case01-PlaywrightCreateor phần 3/19
- Liên kết với phần 2/19 (c015): Nhận tiếp nối cấu trúc model `AgentState` từ dòng 325 (các trường từ số 4 `profile` đến số 15 `updated_at`).
- Liên kết với phần 4/19 (c017): Tiếp nối thông tin chi tiết bảng tham số của Case 2 Custom Form (bắt đầu tại dòng 534) sang phần 4/19.
- Liên kết endpoint API:
  - `http://localhost:8000/chat/send`: Xử lý cả tin nhắn văn bản trực tiếp (Case 1) và tiếp nhận submit dynamic form (Case 2).
  - `http://127.0.0.1:8000/chat/history`: Phục vụ Service 2 (Chat History) và Service 4 (lấy n tin nhắn quanh tin chọn).
  - `http://127.0.0.1:8000/chat/interaction/feedback`: Phục vụ Service 5 (Feedback vote, like/dislike, comment).
- Liên kết kiến trúc đa Agent: Phân công trách nhiệm giữa mô hình nền tảng bên ngoài (OpenAI, Gemini, Grok) và 3 Agent nội bộ (RA, VCA, UGA).

### sheet Use-Case01-PlaywrightCreateor phần 4/19
- Liên kết với phần 3/19 (c016): Tiếp nối từ dòng 534 (khởi đầu định nghĩa Pathname của Bước 1 Case 2).
- Liên kết với phần 5/19 (c018): Chuyển tiếp Request Sample của Bước 2 từ ô B580 sang ô B581.
- Liên kết điều phối luồng Orchestrator:
  - `orchestrator_id`: `ContentCreatorOrchestrator`.
  - Luồng chuyển tiếp từ bước tạo form động (`Dynamic_Form_Generator`) sang bước phác thảo kịch bản (`Script_Drafting`).

### sheet Use-Case01-PlaywrightCreateor phần 5/19
- Liên kết với phần 4/19 (c017): Tiếp nhận phần mở đầu của Bước 2 (B566–B580) để cung cấp payload mẫu thực tế (B581).
- Liên kết với phần 6/19 (c019): Chuyển tiếp giá trị mẫu chi tiết của trường `input_form` trong Response Field (tại ô H595, I595, J595).
- Khác biệt giữa đặc tả param ở c017 và sample thực tế ở c018:
  - Tại bảng tham số c017 (ô C575), `message` được khai báo là `string`. Nhưng ở c018 (ô B581), `message` là một đối tượng `JSON` chứa form hoàn chỉnh.

### sheet Use-Case01-PlaywrightCreateor phần 6/19
- Liên kết với phần 5/19 (c018): Tiếp nối trường số 9 `input_form` bị cắt ngang tại ô E595 của c018.
- Liên kết với phần 7/19 (c020): Chuyển tiếp khối dữ liệu Response Sample hoàn chỉnh (B599) sau tiêu đề tại ô B598.
- Liên kết nghiệp vụ với Bước 1: Trường `description` tổng hợp lại toàn bộ dữ liệu 7 câu hỏi đã thu thập từ form ở Bước 1 và Bước 2.

### sheet Use-Case01-PlaywrightCreateor phần 7/19
- Liên kết với phần 6/19 (c019): Nhận khối dữ liệu JSON của Response Sample tiếp nối ngay sau ô B598.
- Liên kết với phần 8/19 (c021): Chuyển tiếp định nghĩa bảng tham số Request Parameters của Bước 3 bắt đầu từ ô B606 sang phần 8/19.
- Liên kết chuỗi nghiệp vụ Video Creator:
  - Bước 1 (c016, c017): Thu thập yêu cầu tổng quan qua biểu mẫu thông tin đầu vào.
  - Bước 2 (c017, c018, c019, c020): Sinh và xác nhận kịch bản chi tiết từng phân cảnh (Confirm Scenes).
  - Bước 3 (c020, c021): Sinh các cặp prompt tạo ảnh và prompt tạo video cho từng phân cảnh.

### sheet Use-Case01-PlaywrightCreateor phần 8/19
- Liên kết với phần 7/19 (c020): Tiếp nối trực tiếp phần khai báo Method POST và Pathname `http://localhost:8000/chat/send` của Bước 3 tại các ô B601–D605.
- Liên kết với phần 9/19 (c022): Nhãn `REQUEST SAMPLE` ở B615 mở đầu cho khối JSON Request Sample chi tiết ở ô B616 và các trường phản hồi (Response Field).
- Liên kết cấu trúc schema API: Tái sử dụng cùng bộ schema tham số của API Chat (`/chat/send`) đã dùng ở Bước 1 (c016) và Bước 2 (c018).

### sheet Use-Case01-PlaywrightCreateor phần 9/19
- Liên kết với phần 8/19 (c021): Là nội dung chi tiết cụ thể hóa nhãn `REQUEST SAMPLE` tại ô B615.
- Liên kết với phần 10/19 (c023): Bảng Response Fields tiếp tục các thuộc tính từ hàng 2.0 (`reply`) đến hàng 9.0 (`input_form`) tại các ô H623–E630.
- Liên kết chuyển bước trong kịch bản: Dữ liệu gửi lên là kết quả người dùng chỉnh sửa biểu mẫu kịch bản do Bước 2 sinh ra (`Confirm_Form_Generator` chuyển tiếp sang `Final_Publisher`).

### sheet Use-Case01-PlaywrightCreateor phần 10/19
- Liên kết với phần 9/19 (c022): Tiếp nối dòng 2.0 `reply` từ ô C623 sang các thuộc tính chi tiết tại H623, I623.
- Liên kết với phần 11/19 (c024): Ô H630 ở dòng 9.0 chứa toàn bộ nội dung đối tượng JSON `input_form` nằm ở phần 11/19.
- Liên kết với Service 3 (Tương tác với tin nhắn): Trường `id` ở ô C627 được dùng làm khóa chính truyền sang các API vote, like/dislike, comment tin nhắn (`http://127.0.0.1:8000/chat/interaction/...`).

### sheet Use-Case01-PlaywrightCreateor phần 11/19
- Liên kết với phần 10/19 (c023): Khối JSON này là giá trị chi tiết cụ thể hóa cho thuộc tính `input_form` tại dòng 9.0 (ô H630) trong bảng Response Fields.
- Liên kết chuỗi nghiệp vụ Use Case 1 (PlaywrightCreator):
  - Bước 1 (c016–c017): Thu thập thông tin ban đầu về video qua biểu mẫu người dùng nhập.
  - Bước 2 (c017–c020): AI sinh kịch bản chi tiết 5 phân cảnh, người dùng chỉnh sửa và xác nhận kịch bản.
  - Bước 3 (c020–c024): AI tạo danh sách Prompt tạo ảnh và Prompt tạo video cho từng phân cảnh, kết thúc chu trình điều phối (`Final_Publisher` -> `END`).
- Liên kết với phần 12/19 (c025): Chuyển tiếp sang các nội dung tiếp theo trong tài liệu (như API lịch sử chat `/chat/history`).

### sheet Use-Case01-PlaywrightCreateor phần 12/19
- Liên kết với phần 10/19 (c023) và phần 11/19 (c024): Ô I630 và J630 là phần diễn giải (Description và Remark) của dòng số 9.0 (`input_form`) trong bảng RESPONSE FIELD cho bước ii.2.2 - Case 2 - Bước 3. Phần 11/19 (c024) chứa giá trị mẫu thực tế (ô H630) của trường này.
- Liên kết với phần 13/19 (c026): Ô B633 `RESPONSE SAMPLE` dẫn nhập trực tiếp sang ô B634 chứa toàn bộ JSON phản hồi mẫu đầy đủ của Bước 3.
- Liên kết với phần 14/19 (c027): Quy tắc validate form ở ô I630 được áp dụng trực tiếp tại kịch bản Case 2 - Bước 4: "Tầng UI tự động kiểm tra các trường băt buộc nhập, đảm bảo user đã nhập đủ, sau đó gửi thông tin về API cho BE xử lý".

### sheet Use-Case01-PlaywrightCreateor phần 13/19
- Liên kết với phần 11/19 (c024): Khối `input_form` trong ô B634 chính là đối tượng đã được trích xuất chi tiết tại ô H630 của c024, nhưng ở c026 được đặt trong ngữ cảnh đầy đủ của response payload (`status`, `reply`, `session_id`, `user_id`, `project_id`, `id`, `timestamp`, `role`).
- Liên kết với phần 12/19 (c025): Ô B633 `RESPONSE SAMPLE` tại c025 là nhãn tiêu đề dẫn vào nội dung ô B634 này.
- Liên kết với phần 14/19 (c027): Là căn cứ dữ liệu để người dùng thực hiện bước tiếp theo `ii.2.4 - Case 2 - Bước 4`: Người dùng đọc custom-form này, điền yêu cầu hiệu chỉnh prompt vào một phân cảnh nào đó rồi gửi lại cho hệ thống.

### sheet Use-Case01-PlaywrightCreateor phần 14/19
- Liên kết với phần 11/19 (c024) và phần 13/19 (c026): Bước 4 này là bước tiếp nối trực tiếp khi người dùng muốn sửa prompt nhận được từ Bước 3 (c024/c026).
- Liên kết với phần 15/19 (c028): Ô B668 `RESPONSE SAMPLE` dẫn vào khối JSON phản hồi hoàn chỉnh ở ô B669 của phần c028.
- Liên kết nội bộ API: Sử dụng chung endpoint `http://localhost:8000/chat/send` (Method POST) với các bước trước, nhưng cấu trúc dữ liệu gửi lên trong trường `message` được đa hình hóa (polymorphic) thành dạng JSON form object thay vì string thông thường.

### sheet Use-Case01-PlaywrightCreateor phần 15/19
- Liên kết với phần 14/19 (c027): Ô B669 cung cấp toàn bộ payload phản hồi hoàn chỉnh cho kịch bản Case 2 - Bước 4 được đặc tả tại c027.
- Liên kết với phần 16/19 (c029): Ô B711 `RESPONSE SAMPLE` là tiêu đề dẫn nhập trực tiếp vào khối dữ liệu mẫu phản hồi đầy đủ của Service 2 (lịch sử chat) nằm ở phần c029.
- Liên kết liên dịch vụ:
  - Dữ liệu lịch sử truy vấn qua Service 2 (`/chat/history`) phản ánh toàn bộ tiến trình tương tác người dùng đã thực hiện qua Service 1 (`/chat/send`), bao gồm cả cấu trúc form chỉnh sửa prompt ở Bước 4 được lưu dưới dạng chuỗi JSON trong trường `content`.

### sheet Use-Case01-PlaywrightCreateor phần 16/19
- Liên kết với phần 15/19 (c028): Ô B712 là dữ liệu mẫu chi tiết đi liền sau nhãn tiêu đề `RESPONSE SAMPLE` tại ô B711 của `Service 2 - lấy Chat Historical - Lịch sử chat của user theo dự án đang làm việc`.
- Liên kết với phần 17/19 (c030): Ô B712 là nội dung cuối cùng của Service 2; ngay phía sau ô B712 là mục `(iv). Service 3 - Search nội dung trong các đoạn chat của user và AI` tại các ô A714, B714.
- Liên kết liên dịch vụ: Cung cấp bằng chứng thực tế về cách hệ thống lưu trữ dữ liệu lịch sử chat gồm cả tin nhắn do người dùng nhập (`human`), kết quả xử lý form, và các bước trung gian của hệ thống điều phối đa chuyên gia (`tool`).

### sheet Use-Case01-PlaywrightCreateor phần 17/19
- Liên kết với phần 16/19 (c029): Ô A714/B714 tiếp nối ngay sau khối dữ liệu JSON mẫu của Service 2 ở ô B712.
- Liên kết với phần 18/19 (c031): Bảng RESPONSE FIELD của Service 4 tại dòng 3.7.2.1 (`rating`) được tiếp diễn sang hàng 779 của c031 với các trường `type`, `comment`, `updated_at`, `structure_version` và RESPONSE SAMPLE hoàn chỉnh.
- Liên kết liên dịch vụ: Service 3 và Service 4 kết hợp chặt chẽ: Service 3 tìm kiếm các tin nhắn khớp từ khóa, trả về danh sách `message_id`; người dùng chọn một kết quả thì Service 4 sử dụng chính `message_id` đó để tái tạo ngữ cảnh hội thoại xung quanh.

### sheet Use-Case01-PlaywrightCreateor phần 18/19
- Liên kết với phần 17/19 (c030): Hàng 779 tiếp nhận và hoàn thiện các trường metadata còn dang dở của bảng RESPONSE FIELD Service 4 từ ô C778 ở c030.
- Liên kết với phần 19/19 (c032): Dòng 10.0 `Jobs` tại ô B875/C875 là điểm kết thúc của c031 và được tiếp tục mở rộng mô tả công nghệ sang c032.
- Liên kết dữ liệu liên dịch vụ: Service 5 tương tác trực tiếp bằng `message_id` được sinh ra từ Service 1 (`/chat/send`), Service 2 (`/chat/history`), hoặc Service 3 (`/chat/search`).

### sheet Use-Case01-PlaywrightCreateor phần 19/19
- Liên kết với phần 18/19 (c031): Tiếp nối bảng `11.0.a Công nghệ sử dụng` từ dòng 10.0 `Jobs` đang dang dở ở c031.
- Liên kết toàn sheet: Hàng 893 là hàng dữ liệu cuối cùng của toàn bộ sheet `Use-Case01-PlaywrightCreateor` (vùng A1:CP893). Hoàn tất toàn bộ tài liệu đặc tả SRS/FDD cho Use Case này.
- Liên kết kiến trúc tổng thể: Các thành phần công nghệ và gói cài đặt tại phần này (ShellScript/Spring Batch, Polyglot Database, ArgoCD, CloudWatch, ELK, S3 Connection) cung cấp nền tảng hạ tầng vận hành hoàn chỉnh cho các module Copilot, Chat tương tác, Trình sinh nội dung bằng Playwright và Điều phối Agent.

### hình của sheet Use-Case01-PlaywrightCreateor (1-6)
- Liên kết với sheet `20210620` về tài khoản người dùng (`User`, `UserProfile`).
- Liên kết ID phiên làm việc `session_id` giữa `chat_session`, `chat_topics`, `chat_message` và `AgentState`.
- Liên kết ID người dùng `user_id` / `User_ID` giữa `User`, `chat_topics`, `chat_session`, `chat_message` và `UserProfile`.
- Liên kết `Topic_ID` giữa `chat_topics`, `chat_message` và `chat_search_index`.
- Liên kết kịch bản hoàn tất (`chosen_script` / `<FinalPublisher>`) sang hệ thống `BE - Services` mở trang tạo content ngoài cửa sổ chat.

---

## Chỗ chưa rõ

### sheet Use-Case01-PlaywrightCreateor phần 1/19
- Metadata sheet có 6 ảnh (`ảnh 6`), tuy nhiên thư mục đầu vào không có file ảnh đi kèm ("không có ảnh"), do đó không xem được hình ảnh gốc của các sơ đồ Sequence Diagram (ô C10), Activities Diagram (ô C69), Data Flow Diagram (ô C120) và Wireframe/Mockup giao diện chat; chỉ trích xuất được phần văn bản đặc tả tương ứng trong các ô Excel (như J10, J11, I70).
- Các cột L4 (`Mức độ cần thiết`), M4 (`Mức độ của UC`), N4 (`Phân loại`) ở dòng 6 để trống trong file Excel.
- Dòng 281 của bảng `chat_messages` bị ngắt (các trường tiếp theo nằm ở phần 2/19 c015).

### sheet Use-Case01-PlaywrightCreateor phần 2/19
- Không có hình ảnh đính kèm trong phạm vi trích xuất.
- Ô I319 ghi "Optiona" (nguyên văn trong tài liệu gốc bị thiếu ký tự 'l' của từ "Optional").
- Cấu trúc model `AgentState` bị ngắt ở dòng 324 (chỉ chứa 3 trường đầu, các trường từ 4 đến 15 tiếp tục ở phần 3/19 c016).

### sheet Use-Case01-PlaywrightCreateor phần 3/19
- Sheet chứa 6 ảnh trong metadata nhưng không có file ảnh đi kèm trong thư mục đầu vào ("không có ảnh"), do đó không xem được hình vẽ sơ đồ luồng tại ô I341 ("Các quy tác hoặt động như hình vẽ bên cạnh") và giao diện cửa sổ quản lý Agents (ô C429).
- Trường `llm_mode` trong Request của Service 1 có ghi chú: "chưa xây dựng cơ chế chọn model trên UI nên tạm thời bỏ qua" (ô J505).
- Service chat upload files ghi rõ tính năng phân tích ảnh chưa hoàn thành: "do liên quan đến một Agent phân tích ảnh , hiện tai chưa hoàn thành, đội UI Dev tự định nghĩa các tham số và cấu trúc json mon muốn" (ô I341).
- Sự không đồng nhất giá trị trường `role` cho người dùng: Ghi chú ghi "Có thể là 1 trong 2 giá trị user/ human. nên cần để ý khi code" (ô J523).
- Dòng 534 là dòng kết thúc của phần 3/19 (chỉ mới nêu `PATHNAME` của Case 2 Bước 1), bảng chi tiết Request/Response của Case 2 nằm ở phần tiếp theo (c017).
- Ô I336 ghi "Auto U" (nguyên văn tài liệu gốc bị cắt ngắn chữ "Auto UTC").

### sheet Use-Case01-PlaywrightCreateor phần 4/19
- Không có file ảnh đi kèm ("không có ảnh") trong gói dữ liệu đầu vào.
- Trường `llm_mode` có ghi chú "chưa xây dựng cơ chế chọn model trên UI nên tạm thời bỏ qua" (ô J541, J576).
- Trong bảng tham số Request của Bước 2 (ô C575), trường `message` được khai báo kiểu `string` với ví dụ là text chat ban đầu, nhưng trong mẫu Request Sample thực tế tại ô B581 (ở phần tiếp theo), `message` lại là một đối tượng JSON biểu diễn form đã điền dữ liệu (`user_input`). Đây là điểm không nhất quán giữa bảng mô tả tham số và payload thực tế cần kiểm chứng khi implement.
- Ô I554 có giá trị mẫu `session_id` bị thừa một dấu nháy kép ở cuối: `20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"` (nguyên văn tài liệu).
- Ô B566 ghi tiêu đề là "ii.2.2 - Case 2 - Bước 2: Người dùng điền thông tin vào custom-form của bước (ii.2.1 - Case 1)" (nguyên văn tài liệu ghi "Case 1" thay vì "Bước 1").
- Trong bảng Response Field ô J559 ghi: "Có 2 roles: - ai: ... - user/ human: ... - assistant: ..." (ghi "Có 2 roles" nhưng liệt kê 3 gạch đầu dòng).
- Trong mô tả của ô I560 nhắc đến trường `input_example` và `is_required`, nhưng trong JSON thực tế tại ô H560 lại đặt tên trường là `placeholder` và `required`.

### sheet Use-Case01-PlaywrightCreateor phần 5/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Lệnh curl mẫu tại ô B583 bị để trống phần body (`-d ' '`), chưa kiểm chứng được lệnh curl hoàn chỉnh của bước này.
- Trường `id` của form trong Request Sample (ô B581) mang tên `inputForm_ContentCreatorOrchestrator_Requirement_Analyzer_Conditonal_Check_20260423035528`, có sự sai khác về hậu tố tên bước so với Response ở Bước 1 (`inputForm_ContentCreatorOrchestrator_Dynamic_Form_Generator_Script_Drafting_20260806065354`).
- Tên các trường và nội dung nhập trong ô B581 có một số lỗi chính tả nguyên văn từ tài liệu: "chững trạc", "Giởi trẻ yêu nhạc Trình, không nhiều lằm", "Tình khúc Trinh Công Sơn".
- Ô J594 ghi: "Có 2 roles: - ai: ... - user/ human: ... - assistant: ..." (ghi 2 roles nhưng liệt kê 3 gạch đầu dòng).
- Phần trích xuất 5/19 bị cắt ngang tại ô E595 (trường số 9 `input_form`), nội dung giá trị mẫu của trường này nằm ở phần tiếp theo (c019).

### sheet Use-Case01-PlaywrightCreateor phần 6/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Tên nhóm thông tin video có lỗi chính tả trong ID: `ScriptScarfting_Video_Info_1786003445_68a27cef` (chữ "Scarfting" có thể là lỗi gõ từ "Drafting").
- Trường số 2 trong mảng fields (description) có `id: "..."` và `label: "..."` thay vì một định danh rõ ràng.
- Trong ô I595, tài liệu tiếp tục dùng tên trường mô tả cũ (`input_name`, `input_type`, `input_example`, `is_required`) trong khi cấu trúc JSON thực tế dùng `label`, `type`, `placeholder`, `required`, `name`.
- Phần 6/19 kết thúc ở tiêu đề RESPONSE SAMPLE (B598), toàn bộ chuỗi JSON mẫu phản hồi nằm ở phần 7/19 (c020).

### sheet Use-Case01-PlaywrightCreateor phần 7/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Tiêu đề mục B601 ghi nguyên văn: "ii.2.3 - Case 2 - Bước 3: Người dùng điền thông tin vào custom-form của bước (ii.2.2 - Case 2) để bổ sung thông tin..." (ghi nhầm "(ii.2.2 - Case 2)" thay vì "(ii.2.2 - Bước 2)").
- Trong kịch bản ô B602 có lỗi chính tả nguyên văn: "băt buộc nhập", "ngườii dùng".
- Phần 7/19 kết thúc tại ô D605 (Method: POST), bảng chi tiết tham số Request của Bước 3 bắt đầu từ dòng 606 nằm ở phần 8/19 (c021).

### sheet Use-Case01-PlaywrightCreateor phần 8/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Dòng 6.0 (ô B612) và dòng 7.0 (ô B613) chỉ có số thứ tự mà không có tên tham số hay giá trị nào (hàng trống trong bảng mẫu của file Excel gốc).
- Bảng tham số khai báo kiểu của `message` là `string`, tuy nhiên ở Request Sample ngay ô kế tiếp (B616 ở c022) `message` là một đối tượng JSON (Object) phức tạp chứa `input_form` chứ không phải chuỗi thuần — điểm mâu thuẫn giữa bảng schema và JSON payload thực tế cần lưu ý khi lập trình.
- Lỗi chính tả nguyên văn trong tài liệu: "đam nhạc" (thay vì "đêm nhạc" hoặc "âm nhạc") tại ô H610.

### sheet Use-Case01-PlaywrightCreateor phần 9/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Trong đối tượng `message` ở ô B616, `user_id` và `session_id` ở cấp ngoài là `nvphong.halo1262000@gmail.com` và `20260311_nvphong...` nhưng bên trong object `message` lại ghi `user_id`: `"test_chatting_user_20260428_03"` và `session_id`: `"test_chatting_session_20260428_03"` (dữ liệu mock test chưa đồng bộ giữa hai cấp).
- Lệnh cURL mẫu ở ô B618 để trống nội dung payload trong tham số `-d '...'`.
- Lỗi chính tả nguyên văn trong nội dung mô tả video (H616): "đam nhạc", "chững trạc", "Giởi trẻ yêu nhạc Trình, không nhiều lằm", "Tình khúc Trinh Công Sơn".

### sheet Use-Case01-PlaywrightCreateor phần 10/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Ở ô J629, phần mô tả mở đầu ghi "Có 2 roles:" nhưng bên dưới lại liệt kê 3 gạch đầu dòng (`ai`, `user/ human`, `assistant`) — không nhất quán giữa số lượng nêu ra và danh sách thực tế.
- Giá trị mẫu `session_id` ở ô H624 có dấu ngoặc kép thừa ở cuối chuỗi: `20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`.
- Lỗi chính tả nguyên văn trong tài liệu: "OpentAI" (thay vì "OpenAI") tại ô I623; "ngừoi dùng", "chi gắn" tại ô I625; "đc tạo" tại ô I628.

### sheet Use-Case01-PlaywrightCreateor phần 11/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Ở các trường Scene 2, 3, 4, 5, tiêu đề prompt tạo ảnh trong văn bản mẫu đều ghi là `- Scene 1: ...` (ví dụ ở `img_prompt_2` ghi `- Scene 1: Nghệ sĩ và cây đàn`, ở `img_prompt_3` ghi `- Scene 1: Khán Giả Đắm Chìm Trong Âm Nhạc`, ở `img_prompt_4` ghi `- Scene 1: Cảm xúc sân khấu`, ở `img_prompt_5` ghi `- Scene 1: Chữ nổi...`) do sao chép từ template mẫu sinh ra mà chưa đánh số lại theo đúng thứ tự phân cảnh 2, 3, 4, 5.
- Ngôn ngữ của `img_prompt_2` được viết hoàn toàn bằng tiếng Anh trong khi các prompt khác viết bằng tiếng Việt xen lẫn thuật ngữ tiếng Anh.
- Tất cả các trường trong mảng `fields` đều dùng chung `id: "Scene"` và `label: "Scene"`, phân biệt nhau bằng trường `name`.

### sheet Use-Case01-PlaywrightCreateor phần 12/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Dòng `10.0` ở ô B631 chỉ có giá trị số thứ tự mà hoàn toàn không có tên trường, kiểu dữ liệu hay mô tả (để trống C631:J631). Chưa kiểm chứng được đây là trường dự kiến bị bỏ dở hay dòng rác của bảng tính.
- Trong ô I630, từ khóa được viết là "Custorm form" (sai chính tả tiếng Anh từ "Custom form").
- Trong ô I630, tên các thuộc tính được liệt kê theo dạng `input_name`, `input_type`, `input_example`, `is_required`, trong khi trong payload thực tế ở ô H630 (c024) và B634 (c026) các trường lại được đặt tên là `name`, `type`, `placeholder` (hoặc `user_input`), `required`. Đây là sự không nhất quán giữa tài liệu mô tả khái niệm và cấu trúc payload JSON thực tế.

### sheet Use-Case01-PlaywrightCreateor phần 13/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Tương tự như trong c024, phần tiêu đề prompt sinh ảnh (`img_prompt_<N>`) từ Scene 2 đến Scene 5 trong chuỗi JSON đều bị ghi nhầm là `- Scene 1: ...` (ví dụ `img_prompt_2` ghi `- Scene 1: Nghệ sĩ và cây đàn`, `img_prompt_3` ghi `- Scene 1: Khán Giả Đắm Chìm Trong Âm Nhạc`...).
- Dấu thời gian `timestamp` trong payload ghi nhận là `2026-08-06T08:04:55.722824Z`, khớp với timestamp trên ID của form `inputForm_..._20260806080455`, nhưng lệch tháng so với `session_id` (`20260311...`).
- Trường `actions` mang giá trị `null`, cho thấy các hành động chuyển tiếp được điều khiển qua giao diện chat hoặc form submit mặc định thay vì danh sách action buttons động.

### sheet Use-Case01-PlaywrightCreateor phần 14/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Bảng REQUEST PARAM mô tả kiểu dữ liệu của `message` là `string` (ô E645) và mẫu là câu chat tiếng Việt (ô H645), nhưng trong REQUEST SAMPLE (ô B651) trường `message` lại là một JSON Object phức tạp chứa form. Đây là sự mâu thuẫn về kiểu dữ liệu (chưa kiểm chứng xem BE thực tế nhận JSON Object hay nhận stringified JSON).
- Tiêu đề mục B636 ghi: `...trong custom-form của bước (ii.2.3 - Case 3)...`, nhưng trong ngoặc kịch bản ô B637 lại ghi `...AI gửi về theo ( ii.2.2 - Case 2 - Bước 3)`. Có sự nhầm lẫn giữa đánh số Case/Bước trong tiêu đề gốc.
- Ô B653: Khối lệnh CURL `curl -X POST ... -d '...'` bị bỏ trống toàn bộ phần payload `-d` (chỉ có các ký tự xuống dòng).
- Giá trị mẫu `session_id` ở ô H659 bị thừa dấu ngoặc kép ở cuối (`20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001"`).
- Từ ngữ trong tài liệu có một số lỗi chính tả nguyên bản: `băt buộc`, `repsonse`, `ngườii`, `đam nhạc`, `OpentAI`, `Custorm form`, `sâu nắng`, `sáu sắc`.

### sheet Use-Case01-PlaywrightCreateor phần 15/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Tên tham số tại ô C680 ghi là `linit` (sai chính tả tiếng Anh từ `limit`), nhưng trong URL mẫu tại ô B685 và câu lệnh curl tại B687 lại viết đúng là `limit=20`. Cần lưu ý khi tích hợp hệ thống kiểm tra phía Backend đang hỗ trợ `limit` hay `linit`.
- Mô tả tại ô I680 ghi: "Hiện tại chưa có chế độ phân trang cho chức năng tìm kiếm...", và ô J680 ghi: "chức năng phân trang sẽ bổ sung thêm sau", nhưng ngay ở ô C681 và mẫu B685 lại thiết kế sẵn tham số `offset` và giải thích cơ chế phân trang rất chi tiết.
- Trong bảng Response Field dòng 4.1 ghi tên trường là `id`, nhưng trong đối tượng JSON mẫu thực tế ở ô H694 trường khóa chính lại có tên là `_id` (chuẩn MongoDB).
- Trong bảng Response Field dòng 4.7.1 ghi tên trường là `token` (số ít), nhưng trong JSON mẫu ô H694 lại đặt là `tokens` (số nhiều).
- Trường `comment` trong feedback được ghi chú tại ô J706: "Hiện tại chưa triển khai chức năng này, tạm thời không dùng đến".
- Một số từ ngữ viết sai chính tả nguyên bản: `linit`, `cửa sổ chát`, `đẻ`, `mesage`, `Nêu` (Nếu).

### sheet Use-Case01-PlaywrightCreateor phần 16/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Chuỗi JSON trong ô B712 bị cắt cụt ở cuối tin nhắn thứ 3 (`_id: 6a744030d628fa95e8566143`) ngay tại đoạn `2. **Cảnh 2:** Cận cảnh nghệ sĩ chơi guitar, khán giả chăm chú lắng nghe, nhạc nền là tiếng guitar và giọng h` và không có dấu đóng mảng `]` hoặc đóng ngoặc nhọn `}` (chưa kiểm chứng, nguyên nhân do vượt quá giới hạn độ dài ký tự của một ô trong Excel hoặc lỗi trích xuất văn bản từ file gốc).
- Sự không đồng nhất về định danh: Ở cấp gốc của JSON, `user_id` là `nvphong.halo1262000@gmail.com` và `session_id` là `20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001`, nhưng bên trong chuỗi form nhúng tại trường `content` của message 1 lại mang giá trị `test_chatting_user_20260428_03` và `test_chatting_session_20260428_03`.
- Các từ ngữ viết sai chính tả nguyên bản trong prompt điều phối hệ thống: `conent` (content), `môt tả` (mô tả), `avtar` (avatar), `quản bá` (quảng bá), `cửa sửa` (cửa sổ), `bài viêt` (bài viết), `sáu sắc` (sâu sắc), `sâu nắng` (sâu lắng), `gíúp` (giúp), `thôn gtin` (thông tin), `Câu trà lời` (Câu trả lời).

### sheet Use-Case01-PlaywrightCreateor phần 17/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Sai sót địa chỉ URL và Hyperlink tại ô D716: Text hiển thị trong ô là `ttp://127.0.0.1:8000/chat/search` (thiếu chữ cái "h" ở đầu), nhưng Hyperlink gắn ngầm trong ô lại trỏ sang `http://localhost:8000/chat/send`.
- Sai chính tả tham số tại ô C722: Tên tham số ghi là `linit`, tuy nhiên trong Request Sample B728 và Curl B730 lại dùng tên chuẩn là `limit`. Cần lưu ý khi tích hợp hệ thống.
- Thừa dấu ngoặc kép trong giá trị mẫu: Tại ô H735 và ô H754, giá trị mẫu của `session_id` bị thừa một dấu ngoặc kép ở cuối (`...PJT00001"`).
- Mâu thuẫn số lượng roles tại ô J736: Dòng mô tả ghi "Có 2 roles:" nhưng ngay bên dưới lại liệt kê 3 gạch đầu dòng (`ai`, `user/ human`, `assistant`).
- Mâu thuẫn tên trường ID tại Service 4: Tại ô C769 ghi tên trường là `id`, nhưng trong đối tượng JSON mẫu tại ô H769 lại đặt là `_id` (chuẩn định danh của MongoDB).
- Bảng RESPONSE FIELD của Service 4 bị chia cắt ở cuối phần 17 (dừng ở hàng 778) và tiếp tục ở phần 18.
- Lỗi gõ tiếng Việt nguyên bản: `kêt quả` (kết quả), `ngữ nghiã` (ngữ nghĩa), `Nêu` (Nếu), `tryền` (truyền), `đc` (được).

### sheet Use-Case01-PlaywrightCreateor phần 18/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Sai lỗi chính tả nguyên bản trong tài liệu gốc:
  - Ô J796: `không chọng` -> không chọn.
  - Ô B811: Trong JSON mẫu phản hồi của Service 5, tên khóa trạng thái bị thừa khoảng trắng phía trước: `" status":"success"`.
  - Ô D819: `Brute-forc` -> thiếu chữ cái `e` (Brute-force).
  - Ô E860, E866, E867: Ghi là `Flash` thay vì `Flask` (framework Flask của Python).
  - Ô E862, E863: Ghi sai tên công nghệ tìm kiếm thành `Sorl` và `Lucense Search` (thay vì Apache Solr và Lucene Search).
  - Ô I866: Ghi là `Tokent` thay vì `Token`.
  - Ô D873: Ghi là `attach` thay vì `attack`.
- Bảng `Yêu cầu phi chức năng`: Các mục từ 4.0 đến 7.0 (`Mã hoá dữ liệu`, `Xác thực giao dịch`, `Ngăn chặn đánh lừa giao dịch`, `Lưu nhật ký hệ thống`) hoàn toàn bị để trống nội dung ở hai cột Mô tả và Giải pháp.
- Bảng `Các cấu phần kích hoạt code`: Dòng 1.0 thiếu cột Mô tả; dòng 3.0 và 4.0 để trống toàn bộ nội dung.
- Dòng 10.0 `Jobs` của bảng Công nghệ sử dụng bị cắt ngang giữa chừng ở cuối hàng 875, chuyển sang phần 19/19.

### sheet Use-Case01-PlaywrightCreateor phần 19/19
- Không có file ảnh đi kèm ("không có ảnh") trong tài liệu đầu vào.
- Sai lỗi chính tả nguyên bản trong tài liệu gốc:
  - Ô E881: Ghi là `AgoCD` thay vì `ArgoCD`.
  - Ô E883: Ghi là `SchellScript` thay vì `ShellScript`.
  - Ô G880: Ghi là `analy data` thay vì `analyze data`.
  - Ô D887: Tiêu đề cột ghi là `Gói gần cài đặt` thay vì `Gói cần cài đặt`.
- Bảng `Các gói cần cài đặt`: Các ô trong cột `Service/ Function - No` (ngoại trừ dòng 1.0 có giá trị `Logger`) và toàn bộ cột `Mô tả/ Hướng dẫn/ File cài đặt` (cột E) đều bị để trống, chưa có thông tin chi tiết hoặc file đính kèm.

### hình của sheet Use-Case01-PlaywrightCreateor (1-6)
- Đã mở xem đầy đủ và rõ ràng cả 6 ảnh: `Use_Case01_PlaywrightCreateor_01.png` đến `06.png`. Không có ảnh nào không xem được.
- Các lỗi chính tả/gõ phím trong tài liệu gốc cần lưu ý:
  - Hình 1: `Validat dữ liệu` (thiếu e), `Ngwofi dùng xác nhận` (lỗi gõ phím tiếng Việt của từ "Người"), `Lấy AgentSate` (thiếu s).
  - Hình 2: `Is Enough: Tru/ Fale` (viết tắt True/ False).
  - Hình 3: `xử lý LLN` (viết nhầm LLM thành LLN), `Orchestrator can được thực hiện` (viết nhầm can / cần), `Orchestrator đan được sử dụng` (viết nhầm đan / đang).
  - Hình 4: `created_ad` (viết nhầm created_at), `custom_state_felds` (viết nhầm fields), `is_actived` (viết nhầm is_active / activated).
  - Hình 5: `Scrool up` (nhầm Scroll), `Group fiels` (nhầm fields), `hệ thống đang phân hồi` (phản hồi), `prompts bản được dùng` (kịch bản / bản nháp).
  - Hình 6: `pagging` (paging).
- Chỗ chưa kiểm chứng: Logic chọn kịch bản ở Hình 3 ghi "sau 2 lần hoặc kịch bản có điểm cao hơn" — chưa có mã nguồn backend đối chiếu để xác định số lần lặp tối đa là 2 hay được cấu hình động.
