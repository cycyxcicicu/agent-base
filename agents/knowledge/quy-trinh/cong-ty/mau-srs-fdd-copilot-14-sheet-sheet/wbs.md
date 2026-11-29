---
id: Design:cong-ty-mau-srs-fdd-copilot-wbs
kind: Design
title: Sheet WBS trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet WBS srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet WBS của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet WBS

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet WBS phần 1/2
- Quy tắc nền tảng BaseComponent và EventBus: Phải tạo `BaseComponent` (abstract, ép override `init`/`render`/`destroy`, method `on()` dùng chung) và `EventBus` (Pub/Sub singleton) trước tiên vì là nền tảng bắt buộc trước khi có component nào khác; phải chạy test qua `node --test js/` đạt 100% xanh trước khi component khác dùng đến — (sheet WBS, ô I5, K5, L5).
- Tiêu chuẩn nhúng Script và giao diện Widget: Script nhúng được vào bất kỳ trang nào (cùng hoặc khác domain/server). Vị trí mặc định là icon hình tròn cố định (`position: fixed`) góc dưới bên phải màn hình. Kích thước popup mặc định 360x600px desktop, full-screen (100vw x 100vh) khi màn hình < 480px. Animation đóng/mở 200-300ms (scale/fade), không giật layout. Toàn bộ UI render trong Shadow DOM riêng để chống xung đột CSS 2 chiều — (sheet WBS, ô I6, K6).
- Quy tắc lưu trạng thái UI và bộ nhớ cục bộ: Trạng thái đóng/mở popup lưu qua `utils/storage.js` key `chatwidget_ui_state` để F5 vẫn giữ trạng thái gần nhất (mặc định: đóng) — (sheet WBS, ô K6).
- Quy tắc kiến trúc gọi API: Mọi thao tác gọi API phải đi qua `ChatEngine` → `EventBus`, cấm tuyệt đối component gọi fetch trực tiếp — (sheet WBS, ô K8).
- Quy tắc tải lịch sử chat lần đầu (Task 3): Mở popup gọi `GET /chat/history` với `limit=20`, `offset=0`. `user_id` và `session_id` được hard-code cho PoC (`nvphong.halo1262000@gmail.com` và `20260311_nvphong.halo1262000@gmail.com_CreateAIStoryBoard_PJT00001`), lưu vào `js/config.js` (cấm tạo file `constant.js` mới). Lưu 20 tin nhắn vào localStorage key `chatapp_cache_{session_id}` (cache chỉ để hiển thị, server luôn là nguồn sự thật) — (sheet WBS, ô I8).
- Tiêu chuẩn bố cục cửa sổ chat: Vùng nhập liệu (input area) chiếm tối thiểu 25% chiều cao cửa sổ chat ở trạng thái mặc định 1 dòng chữ; không bao giờ bị biến mất khi nạp tin nhắn; header và input area luôn cố định hiển thị — (sheet WBS, ô I8).
- Quy tắc cuộn lần đầu: Lần đầu load cuộn từ từ xuống cuối danh sách (tin mới nhất), tốc độ cuộn (pixel/s) cấu hình trong `config.js` — (sheet WBS, ô I8).
- Phân biệt Service lịch sử lần đầu và Service cuộn: Service cuộn lịch sử lên/xuống là "Service 4 - Load (n) messages chung quanh message được người dùng click chọn...", khác hoàn toàn service load lịch sử lần đầu của Task 3 — (sheet WBS, ô L8, I9).
- Quy tắc quản lý bộ nhớ đệm Infinite Scroll (Task 4): Giới hạn tối đa 100 tin nhắn trong localStorage (cấu hình trong `config.js`). Cuộn XUỐNG: còn ≤5 tin thì lấy thêm tin mới, nếu vượt 100 tin thì xoá bớt tin CŨ NHẤT (đầu danh sách). Cuộn LÊN: còn ≤5 tin thì lấy thêm 20 tin cũ, nếu vượt 100 tin thì xoá bớt tin MỚI NHẤT (cuối danh sách) để ưu tiên vùng tin cũ đang xem. Nếu user cuộn ngược lại thì nạp lại từ server — (sheet WBS, ô I9, K9).
- Quy tắc Throttle khi cuộn: Throttle tính độc lập theo từng chiều (lên/xuống riêng). Nếu lần gọi gần nhất cùng chiều chưa quá 30 giây thì không gọi lại server. Bổ sung cờ `hasMoreOlder`/`hasMoreNewer` để dừng hẳn việc gọi server khi đã hết dữ liệu ở chiều đó — (sheet WBS, ô I9).
- Quy tắc gửi tin nhắn và xử lý phản hồi thông thường (Task 5, Case 1): Validate text không rỗng, không gửi khi đang chờ phản hồi. Render optimistic UI bubble user ngay lập tức, disable input và bật typing indicator (`Loading.show()`). Gọi `POST /chat/send`. Nhận response thì tắt indicator, render bubble AI bằng markdown (`marked`) và mermaid (`mermaid.js`) load qua CDN (ảnh hưởng bundle <100KB gzip). Không hỗ trợ streaming SSE ở task này — (sheet WBS, ô I11).
- Cơ chế Retry và báo lỗi gửi tin: Lỗi timeout hoặc 500 retry tối đa 3 lần với exponential backoff 1s/2s/4s (có sẵn trong `BaseApiClient._request()`). Nếu vẫn lỗi, publish sự kiện `app:error` hiển thị component `Toast` kèm nút 'Thử lại' — (sheet WBS, ô K11).
- Quy tắc xử lý CustomForm (Task 6, Case 2): Khi `input_form` khác null, render `CustomInputForm` ngay dưới bubble reply AI. Hỗ trợ 24 loại `input_type`, gom field cùng `group_id` vào một `<fieldset>` hình chữ nhật bo viền solid, góc hơi cong. Khi submit: validate FE tối thiểu (`required`, `min`, `max`, `accept`), gán dữ liệu vào `user_input`, gửi NGUYÊN object `input_form` làm trường `message` của một request `POST /chat/send` MỚI (không có endpoint submit riêng). Form sau khi submit phải bị khoá lại, không cho submit lại, chuyển thành dạng câu trả lời của user và không còn nút submit — (sheet WBS, ô I12, K12, L12).
- Quy tắc hiển thị lại CustomForm từ lịch sử (Task 7): Khi tải lịch sử, nếu bubble AI có `input_form`: nếu tin nhắn human liền sau là câu trả lời -> ẩn bubble gốc của AI, hiển thị `CustomOutputForm` (read-only, disabled toàn bộ, không có nút actions/submit) trong bubble user. Nếu không có câu trả lời liền sau -> hiển thị `CustomInputForm` mở cho phép điền và submit. Nếu có nhiều form chưa trả lời cùng lúc trong lịch sử -> chỉ form MỚI NHẤT được mở, các form cũ hơn tự động khoá — (sheet WBS, ô I13).

### sheet WBS phần 2/2
- Quy tắc đánh giá phản hồi AI (Task 8.0): Trên mỗi bubble AI hiển thị 5 sao và nút like/dislike. Ánh xạ rating ↔ feedback_type: 4-5 sao tự động bật like, ≤3 sao tự động bật dislike; bấm Like mà không chọn sao thì mặc định 5 điểm; bấm Dislike thì mặc định 3 điểm. Sau đó gọi `POST /chat/interaction/feedback`. Phản hồi thành công hiển thị Toast thông báo 'Cảm ơn bạn đã đánh giá!'. Người dùng được phép sửa lại đánh giá trong cùng một lượt xem — (sheet WBS, ô I14, K14).
- Quy tắc tìm kiếm lịch sử chat (Task 9.0): Người dùng mở `SearchPanel`, nhập từ khoá và Enter → gọi `POST /chat/search` với `user_id`, `session_id`, `query`, `limit`. Kết quả gồm `message_id`, `role`, `content`, `timestamp` hiển thị trong popup riêng cạnh cửa sổ chat — (sheet WBS, ô I16).
- Quy tắc điều hướng đến tin nhắn từ kết quả tìm kiếm và quản lý cache (Task 10.0): Click 1 kết quả trong `SearchPanel` → gọi `GET /chat/interaction/context/{message_id}` với `get_before=4`, `get_after=15`, `include_current=true` (lấy đúng 20 tin: 4 trước + 1 hiện tại + 15 sau). So sánh theo `_id` với cache hiện tại: nếu có trùng lặp thì gộp lại và loại trùng, cắt bớt để tổng ≤100 tin; nếu không trùng ID nào thì xoá sạch toàn bộ cache hiện tại và nạp đúng 20 tin mới này — (sheet WBS, ô I17).
- Quy tắc đóng giao diện tìm kiếm (Task 11.0): Nút 'Done'/đóng trên `SearchPanel` chỉ ẩn popup tìm kiếm, giữ nguyên trạng thái hiển thị và cache của lịch sử chat, giữ nguyên text đã nhập trong ô tìm kiếm. Nếu bấm nút `( x )` ở cuối ô tìm kiếm thì xoá nội dung text và xoá toàn bộ kết quả tìm kiếm khỏi popup — (sheet WBS, ô I18).
- Quy tắc upload và đính kèm file (Task 12.0): Kéo-thả hoặc chọn file trực tiếp tại khung nhập chat (không qua customform). Mỗi file gọi `POST /files/upload` (multipart/form-data) để lấy 2 URL: file đầy đủ và thumbnail. Chỉ chấp nhận các định dạng ảnh, video, text, văn bản theo danh sách cấu hình trong `config.js`. Hiển thị thumbnail (với ảnh/video) hoặc tên file ở phía trên ô text, cho phép xoá hoặc thêm file trước khi gửi. Khi bấm Gửi: tự tạo một custom-form input gửi về chat service chứa các input text có giá trị là URL do service upload trả về — (sheet WBS, ô I20).
- Tiêu chuẩn hiển thị Media do AI trả lời (Task 13.0): Response AI chứa ảnh hoặc video sẽ trả về dưới dạng customform (chứa thumbnail ảnh, video) hiển thị qua component `ImagesDisplay` hoặc `VideoPlayer` ngay trong bubble chat. Đây là custom-form hiển thị (không phải input form phục vụ human-in-the-loop) nên khi nạp lại lịch sử chat vẫn luôn hiển thị — (sheet WBS, ô I21).
- Khi click: cuộn xuống cuối, gọi "Service 2 - lấy Chat Historical..." lấy 20 tin mới nhất, rồi merge với localStorage như mô tả ở task 4. Nguyên văn ô I22 ghi "tin mới nhất và 19 tin sau nó"; về ngữ nghĩa kỹ thuật phải là 19 tin trước đó (lỗi diễn đạt của nguồn).

## Biểu mẫu, cột, trường, ID

### sheet WBS phần 1/2
- Bảng tính WBS gồm các cột từ A đến R:
  - Cột A – E: `Layer` (1.0, 2.0, 3.0, 4.0, 5.0) — Đánh dấu phân cấp bằng ký tự `x` (ô nhập).
  - Cột F: `isTask` — Đánh dấu `x` nếu dòng là task thực thi (ô nhập).
  - Cột G: `STT` — Mã định danh phân cấp (I, I.1, 1.0, 2.0, I.2, 3.0, 4.0, I.3, 5.0, 6.0, 7.0, 8.0) (ô nhập).
  - Cột H: `Nhóm chức năng` — Tiêu đề nhóm hoặc tên tính năng (ô nhập).
  - Cột I: `Task` — Mô tả chi tiết yêu cầu kỹ thuật và các bước thực hiện (ô nhập).
  - Cột J: `Ước lượng (ManHours/ USP/ UCP)` — Giá trị số giờ công ước lượng: 4.0, 6.0, 8.0, 5.0, 6.0, 10.0, 5.0 (ô nhập).
  - Cột K: `Notes / Assumptions` — Ghi chú, giả định kiến trúc, điều kiện phụ thuộc (ô nhập).
  - Cột L: `Mục tiêu / Kết quả mong đợi` — Tiêu chí nghiệm thu (DoD), ràng buộc kết quả (ô nhập).
  - Cột M: `Liên kết Component_Detail_Design` — Tham chiếu tài liệu thiết kế chi tiết (ô nhập).
  - Cột N: `User-Story/ Use-Case` — Giá trị: `Use-Case01-PlaywrightCreateor` (ô nhập).
  - Cột O: `Liên kết Function_RTM (No.)` — Danh sách mã trỏ sang sheet Function_RTM: `#1.1, #1.2`, `#2.1, #2.2, #2.3, #2.4, #2.5`, `#3.1, #3.2, #3.3, #3.4, #3.5, #3.6, #3.7, #3.8`, `#4.1, #4.2, #4.3, #4.4, #4.5`, `#5.1, #5.2, #5.3, #5.4, #5.5, #5.6, #5.7, #5.8`, `#6.1, #6.2, #6.3`, `#7.1` (ô nhập).
  - Cột P: `Trạng thái (Chưa bắt đầu/Đang làm/Chờ xác nhận/Hoàn thành/Chặn)` — Giá trị thực tế: `Hoàn thành` (ô nhập).
  - Cột Q: `Người duyệt` — Giá trị thực tế: `Ha Mai` (ô nhập).
  - Cột R: `Ngày duyệt` — Giá trị thực tế: `2026-08-18 00:00:00` (ô nhập).
- Dropdown/Data Validation: Không có.
- Hyperlink: Không có.
- Công thức: Không có công thức trong phần này, toàn bộ là ô nhập trực tiếp.

### sheet WBS phần 2/2
- Bảng tính WBS gồm các cột từ A đến R:
  - Cột A – E: `Layer` (1.0, 2.0, 3.0, 4.0, 5.0) — Đánh dấu phân cấp bằng ký tự `x` (ô nhập).
  - Cột F: `isTask` — Đánh dấu `x` nếu là task (ô nhập).
  - Cột G: `STT` — Mã định danh phân cấp (I.4, 9.0, 10.0, 11.0, I.5, 12.0, 13.0, 14.0) (ô nhập).
  - Cột H: `Nhóm chức năng` — Tên nhóm hoặc tên chức năng (ô nhập).
  - Cột I: `Task` — Mô tả chi tiết kỹ thuật thực hiện task (ô nhập).
  - Cột J: `Ước lượng (ManHours/ USP/ UCP)` — Giá trị số giờ công ước lượng: 4.0, 5,0, 4,0, 1,0, 8,0, 5,0; riêng Task 14.0 để trống (ô nhập).
  - Cột K: `Notes / Assumptions` — Ghi chú kỹ thuật (ô nhập).
  - Cột L: `Mục tiêu / Kết quả mong đợi` — Để trống ở các dòng trong phần này.
  - Cột M: `Liên kết Component_Detail_Design` — Tham chiếu tài liệu đặc tả (ô nhập).
  - Cột N: `User-Story/ Use-Case` — Giá trị: `Use-Case01-PlaywrightCreateor` (ô nhập).
  - Cột O: `Liên kết Function_RTM (No.)` — Giá trị: `#8.1, #8.2, #8.3, #8.4, #8.5` (ở dòng 14); các dòng từ 16 đến 22 để trống (ô nhập).
  - Cột P: `Trạng thái (Chưa bắt đầu/Đang làm/Chờ xác nhận/Hoàn thành/Chặn)` — Giá trị: `Hoàn thành` ở dòng 14; các dòng 16 đến 22 để trống (ô nhập).
  - Cột Q: `Người duyệt` — Giá trị: `Ha Mai` cho tất cả các dòng task 8.0 đến 14.0 (ô nhập).
  - Cột R: `Ngày duyệt` — Giá trị: `2026-08-18 00:00:00` cho tất cả các dòng task 8.0 đến 14.0 (ô nhập).
- Dropdown/Data Validation: Không có.
- Hyperlink: Không có.
- Công thức: Không có công thức, toàn bộ là ô nhập trực tiếp.

## Liên kết

### sheet WBS phần 1/2
- Liên kết sang sheet `Function_RTM`:
  - WBS Task 1.0 (ô O5) trỏ tới Function_RTM No. `#1.1, #1.2`
  - WBS Task 2.0 (ô O6) trỏ tới Function_RTM No. `#2.1, #2.2, #2.3, #2.4, #2.5`
  - WBS Task 3.0 (ô O8) trỏ tới Function_RTM No. `#3.1, #3.2, #3.3, #3.4, #3.5, #3.6, #3.7, #3.8`
  - WBS Task 4.0 (ô O9) trỏ tới Function_RTM No. `#4.1, #4.2, #4.3, #4.4, #4.5`
  - WBS Task 5.0 (ô O11) trỏ tới Function_RTM No. `#5.1, #5.2, #5.3, #5.4, #5.5, #5.6, #5.7, #5.8`
  - WBS Task 6.0 (ô O12) trỏ tới Function_RTM No. `#6.1, #6.2, #6.3`
  - WBS Task 7.0 (ô O13) trỏ tới Function_RTM No. `#7.1`
- Liên kết sang sheet `Use-Case01-PlaywrightCreateor`: Cột N của tất cả các task đều liên kết đến sheet `Use-Case01-PlaywrightCreateor` (các mục 8.a mock-up, Service 4 load context xung quanh tin nhắn, Case 2 Human-in-the-loop các bước ii.2.1 đến ii.2.4).
- Liên kết tài liệu thiết kế (cột M):
  - `ARCHITECTURE.md`: mục 1 (cấu trúc thư mục), mục 2 (layer), mục 3.1 & 3.2 (BaseComponent, BaseApiClient), mục 4 (class diagram EventBus, WidgetShell), mục 6 (bảng quyết định), mục 7 (EventBus pub/sub topics).
  - `WIDGET_EMBED.md`: mục 2 (trạng thái UI, kích thước 360x600 desktop, full-screen mobile <480px), mục 3 (config), mục 4 (embed snippet), mục 5 (<100KB gzip), mục 6 (Shadow DOM), mục 8, mục 9 (window.ChatWidget).
  - `API_SPEC.md`: §1 (POST /chat/send Case 1 & Case 2), §2 (GET /chat/history limit/offset), §4 (Service 4 lấy tin quanh mốc), §12 (SSE streaming).
  - `CHATBOT_BEHAVIOR.md`: mục 1 (luồng mở popup lần đầu), mục 2 (luồng gửi tin), mục 5 (typing indicator), mục 6 (cache localStorage), mục 7 (retry backoff), mục 8 (scroll behavior & throttle).
  - `COMPONENT_CONTRACT.md`: mục 3.1 (MessageRenderer, renderMarkdown, cấu trúc HTML bubble), mục 3.2 (CustomInputForm), mục 3.3 (CustomOutputForm), mục 3.5 (Toast), mục 3.6 (WidgetShell).
  - `CUSTOM_VIEW_SPEC.md`: mục 2 (schema form), mục 3 & 8 (24 input_type), mục 7 (hành vi submit).
  - `PROJECT.md`: mục 1 & 5 (route server, demoApp), mục 3 (quy định cache 100 tin, server là single source of truth).
  - `EXAMPLES.md`: Dữ liệu mẫu user_id và session_id.
  - `DauMucTaiLieuCanLam`: STT=1.

### sheet WBS phần 2/2
- Liên kết sang sheet `Function_RTM`:
  - Dòng 14 (Task 8.0, ô O14) trỏ tới Function_RTM No. `#8.1, #8.2, #8.3, #8.4, #8.5`.
  - Các task từ 9.0 đến 14.0 trong phần này cột O để trống.
- Liên kết sang sheet `Use-Case01-PlaywrightCreateor`: Tất cả các task đều ghi nhận liên kết tại cột N; Task 13 tham chiếu Service 1 Case 2 Human Inloop; Task 14 tham chiếu Service 2 (lấy 20 tin nhắn lịch sử mới nhất); Task 10 tham chiếu logic gộp cache từ Task 4 và Service 4.
- Liên kết tài liệu thiết kế (cột M):
  - `API_SPEC.md`: §3 (POST /chat/search), §4 (GET /chat/interaction/context/{message_id}), §5 (POST /chat/interaction/feedback), §6 (POST /chat/upload), §10 (POST /files/upload).
  - `COMPONENT_CONTRACT.md`: mục 3.1 (chat__feedback HTML output), mục 3.2 (mẫu HTML preview file), mục 3.5 (Toast), mục 3.7 (SearchPanel, search-panel__done).
  - `CHATBOT_BEHAVIOR.md`: mục 9 (Search & Context jump, nạp/xoá cache).
  - `ARCHITECTURE.md`: mục 1/4 (ImagesDisplay, VideoPlayer).
  - `PROJECT.md`: mục 5 (quy ước mock khi BE chưa có).
  - `EXAMPLES.md`: §5 (câu trả lời mẫu feedback 'Cảm ơn bạn đã đánh giá!').

## Chỗ chưa rõ

### sheet WBS phần 1/2
- Không có ảnh đi kèm trong sheet/phần này.
- Ô I6 nhắc đến tham khảo file `docs/imgs/workingAreaWithChatIcon.png` và `docs/imgs/chatWindow.png`: Đây là đường dẫn file ảnh nội bộ được ghi trong text của file excel, không đính kèm trực tiếp trong sheet markdown này (chưa kiểm chứng sự tồn tại của file vật lý này).
- Dòng 12 (Task 6.0 ô I12): Có ghi chú "xem cảnh báo CHƯA CHỐT ở cột F" về việc form đa màn/scene hay chỉ form phẳng fields[] (chưa kiểm chứng nội dung cảnh báo chi tiết ở cột F do cột F trong trích xuất chỉ hiển thị dấu 'x').
- Dòng 13 (Task 7.0 ô P13): Cột Trạng thái (P13) để trống, chưa điền trạng thái (khác với các task 1-6 đã ghi "Hoàn thành").
- Dòng 14 (Task 8.0): Trong phần 1/2 này mới chỉ xuất hiện các ô F14 (`x`), G14 (`8.0`), H14 (`Đánh giá câu trả lời AI (sao + like/dislike)`), toàn bộ nội dung chi tiết của task này nằm ở phần 2/2 (c006).
- Lỗi chính tả nguyên văn từ tài liệu gốc được giữ nguyên: `Subtassk`, `Tốc độc hạy xuống`, `phân header`, `phân. nhập liệu`, `custormform`, `custorm form`, `hổ sung`, `ngwofi dùng`, `hiểnthij`, `bản gì đầu (kéo lên)`, `ké xuống`, `nắm đc`.

### sheet WBS phần 2/2
- Không có ảnh đi kèm trong sheet/phần này.
- Task 14.0 (dòng 22): Cột J (Ước lượng) để trống, không có số giờ công ước lượng như các task khác.
- Task 9.0 đến 14.0 (dòng 16, 17, 18, 20, 21, 22): Cột O (Liên kết Function_RTM) và Cột P (Trạng thái) đều để trống, mặc dù Cột Q (Người duyệt: Ha Mai) và Cột R (Ngày duyệt: 2026-08-18) đã được điền.
- Dòng 20 (Task 12.0 ô I20): Có câu ghi chú gửi cho AI: "Service này (giả lập, Claude tạo một service example để chạy POC nhé)" cho thấy đây là ghi chú prompt trực tiếp từ người giao việc cho Claude trước đây.
- Lỗi chính tả nguyên văn từ tài liệu gốc được giữ nguyên: `Flick vào nút ( x )`, `xử lý thèm sự kiện`, `Url đến file đày đủ`, `thumnail`, `cáu hình`, `thèm các input`, `Cầu trả lời`, `repsonse`, `customfrom`, `thumnail của image`, `custorm form`, `custorm-form`, `tin nhắn mơi nhất`, `nút kéo xuống này dì`.
