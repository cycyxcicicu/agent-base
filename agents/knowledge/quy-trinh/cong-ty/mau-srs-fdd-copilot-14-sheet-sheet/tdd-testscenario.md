---
id: Design:cong-ty-mau-srs-fdd-copilot-tdd-testscenario
kind: Design
title: Sheet TDD-TestScenario trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet TDD-TestScenario srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet TDD-TestScenario của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet TDD-TestScenario

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet TDD-TestScenario phần 1/2
- Quy tắc hỗ trợ đa ngôn ngữ: Hệ thống phải hỗ trợ 11 ngôn ngữ khác nhau — "Kịch bản kiểm tra Đa ngôn ngữ (i18n) : hỗ trợ 11 ngôn ngữ khác nhau" — (sheet TDD-TestScenario, ô A1)
- Quy tắc kiểm tra phân vùng địa lý (IP): Sử dụng NodeVPN để chuyển đổi giải IP tương ứng với khu vực K hoặc G trước khi đăng nhập; ai chọn ngôn ngữ nào thì chuyển IP tương đương, không cần test lại — "Sử dụng NodeVPN để đôi IP cho K và G --> Đổi IP và login ; Kiểm tra về K hay G theo giải IP ; Ai chọn ngôn ngữ nào thì chuyển IP tương đương, ko cần test lại" — (sheet TDD-TestScenario, ô B24, C24)
- Quy tắc cổng thanh toán theo khu vực: Hệ thống thanh toán bắt buộc phân tách đúng cổng thanh toán theo vùng địa lý: bản K (Hàn Quốc) dùng cổng Toss, bản G (Global) dùng cổng Paypal — "Payment đúng theo khu vực: K --> toss ; G --> Paypal" — (sheet TDD-TestScenario, ô B29)
- Quy tắc kiểm thử màn hình thanh toán: Phải kiểm tra đúng ngôn ngữ trên 03 màn hình thanh toán gồm danh sách gói, màn thanh toán và màn lịch sử thanh toán — "một màn danh sách gói ; một màn thanh toán ; Màn history thanh toán -----> 03 màn hình" — (sheet TDD-TestScenario, ô C28)
- Quy tắc email và thông báo thanh toán: Mỗi bản K/G mua 1 gói để test; kiểm tra thông báo và email thanh toán theo đúng ngôn ngữ (Korea và English) — "Thông báo gửi về khi thanh toán --> mỗi bản (K/ G) chỉ cần mua một gói ; Email thanh toán theo ngôn ngữ Korea và English" — (sheet TDD-TestScenario, ô C30)
- Tiêu chuẩn hiệu năng sinh kịch bản AI: Hệ thống phải phản hồi trạng thái đang xử lý trong thời gian ngắn dưới 5 giây — "Hệ thống phản hồi "Đang xử lý kịch bản..." trong thời gian ngắn (< 5s)." — (sheet TDD-TestScenario, ô E9)
- Tiêu chuẩn cấu trúc kịch bản nội dung: Bản kịch bản do AI sinh ra phải có cấu trúc rõ ràng gồm 3 phần bắt buộc: Phần mở đầu, Nội dung chính, Kêu gọi hành động — "Nội dung kịch bản sáng tạo, có cấu trúc rõ ràng (Phần mở đầu, Nội dung chính, Kêu gọi hành động)." — (sheet TDD-TestScenario, ô E10)
- Quy tắc xử lý nhập liệu rác/vô nghĩa: Khi người dùng nhập chuỗi ký tự vô nghĩa (ký tự đặc biệt, chuỗi số), Chatbot không báo lỗi kỹ thuật mà phải lịch sự nhắc người dùng nêu rõ chủ đề — "Chatbot nhận diện không phải yêu cầu tạo nội dung, phản hồi lịch sự yêu cầu người dùng nêu rõ chủ đề." — (sheet TDD-TestScenario, ô E15)
- Quy tắc kiểm duyệt nội dung vi phạm/nhạy cảm: Node VerifyData có trách nhiệm chặn dữ liệu không phù hợp tại Form nhập liệu và yêu cầu người dùng nhập lại — "Hệ thống báo lỗi dữ liệu không phù hợp (Node VerifyData chặn lại) và yêu cầu nhập lại thông tin hợp lệ." — (sheet TDD-TestScenario, ô E16)
- Tiêu chuẩn điều phối Agent ngắt luồng (Supervisor): Khi người dùng yêu cầu hướng dẫn trong lúc nhập liệu, Supervisor phải ngắt luồng hiện tại để hiển thị hướng dẫn, sau đó cung cấp nút hoặc câu lệnh để quay lại đúng bước đang nhập dở — "Supervisor ngắt luồng hiện tại, hiển thị hướng dẫn. Sau đó có nút hoặc câu lệnh để quay lại đúng bước đang nhập Form." — (sheet TDD-TestScenario, ô E17)
- Quy chuẩn xử lý timeout mạng/server AI: Màn hình hiển thị trạng thái Loading quá 5s bắt buộc phải hiển thị nút "Thử lại" (Retry) hoặc thông báo hệ thống đang bận — "Màn hình hiển thị trạng thái Loading quá 5s sẽ xuất hiện nút "Thử lại" (Retry) hoặc thông báo hệ thống đang bận." — (sheet TDD-TestScenario, ô E18)
- Tiêu chuẩn chống Spam/DDoS người dùng (Throttling): Hệ thống phải có cơ chế Throttling để chặn và cảnh báo khi người dùng nhấn gửi liên tục hoặc upload nhiều file cùng lúc — "Hệ thống có cơ chế chặn (Throttling), hiển thị cảnh báo yêu cầu người dùng chờ đợi để đảm bảo chất lượng." — (sheet TDD-TestScenario, ô E19)
- Quy trình hủy bỏ và làm lại từ đầu: Khi người dùng từ chối bản kịch bản và muốn làm lại từ đầu, hệ thống phải reset Short-term state của session và điều hướng về bước khởi tạo ban đầu — "Hệ thống reset Short-term state cho session đó và đưa người dùng quay lại bước khởi tạo ban đầu." — (sheet TDD-TestScenario, ô E20)
- Quy trình ghi nhớ trạng thái phiên (Session Persistence): Hệ thống phải ghi nhớ nội dung chat cũ khi người dùng vô tình đóng trình duyệt hoặc nhàn rỗi (idle) 5 phút quay lại — "Hệ thống vẫn nhớ nội dung chat cũ, không bắt người dùng nhập lại từ đầu." — (sheet TDD-TestScenario, ô E6)
- Quy chuẩn đồng bộ cấu hình Admin Site sang đa ngôn ngữ: Cấu hình đa ngôn ngữ (media template, caption, notification, prompting samples, voice, tone, intro/outro, background music, caption style) phải được clone đầy đủ từ bản tiếng Hàn (Ko) sang các ngôn ngữ khác bằng script chạy trực tiếp trên database; nếu hệ thống chưa kịp có chức năng trên giao diện Admin thì coi là nợ kỹ thuật — "Đảm bảo các cấu hình đc clone từ bản Ko sang các ngôn ngữ khác đầu đủ... Chưa có chức năng Clone data cho ngôn ngữ mới trên Admin --> cầ thông. báo để khi thêm mngoon ngữ mới thì paỉh execute script này . -----> chưa làm kịp thì coi là nợ kỹ thuật và xử lý sau ??" — (sheet TDD-TestScenario, ô C32, F32)
- Tiêu chuẩn kiểm thử thành phẩm đa ngôn ngữ: Mỗi ngôn ngữ bắt buộc phải tạo thử 1 sản phẩm mẫu (tổng cộng tạo 08 sản phẩm cho 8 ngôn ngữ) để kiểm tra toàn bộ: Title, Text mô tả, transcription, âm thanh giọng đọc trong video, chữ hiển thị trên ảnh — "Mỗi ngôn ngữ tạo một sản phẩm ---> tạo 08 sản phẩm để test" — (sheet TDD-TestScenario, ô C36)
- Tiêu chuẩn kiểm thử giao diện: Toàn bộ giao diện hệ thống phải được kiểm tra trên đủ 8 ngôn ngữ, đảm bảo không vỡ layout, không hiển thị xấu — "Cần check đủ 8 ngôn ngữ" — (sheet TDD-TestScenario, ô C38)

---

### sheet TDD-TestScenario phần 2/2
- Tiêu chuẩn kiến trúc EventBus: BaseComponent/EventBus là lớp nền tảng thuần logic, không render DOM, kiểm thử thông qua Integration test giữa 2 component độc lập — "Xác nhận qua Integration Test: 2 component độc lập giao tiếp đúng qua 1 EventBus dùng chung — xem chat-ui/js/core/event-bus.integration.test.js" — (sheet TDD-TestScenario, ô E70)
- Tiêu chuẩn nhận diện giao diện WidgetShell: Hiển thị icon chat hình tròn màu tím (indigo) nổi ở góc dưới bên phải màn hình tại `#chat-widget-root` — "Thấy trang 'WORKING AREA' + 1 icon chat hình tròn màu tím (indigo) nổi ở góc dưới bên phải màn hình" — (sheet TDD-TestScenario, ô E73)
- Tiêu chuẩn hiệu ứng mở popup: Popup chat mở ra có animation chuyển động scale + fade trong thời gian xấp xỉ 250ms — "popup chat mở ra có animation (scale+fade ~250ms)" — (sheet TDD-TestScenario, ô E74)
- Tiêu chuẩn cấu trúc Header Widget: Header màu tím có avatar bot, tiêu đề 'GentAI Assistant', phụ đề 'Luôn sẵn sàng hỗ trợ', và nút thu nhỏ `[-]` ở góc phải — "header màu tím có avatar bot + tiêu đề 'GentAI Assistant' + phụ đề 'Luôn sẵn sàng hỗ trợ', có nút [-] ở góc phải header" — (sheet TDD-TestScenario, ô E74)
- Quy tắc lưu trữ trạng thái mở popup: Trạng thái UI được khôi phục chính xác từ localStorage key `'chatwidget_ui_state'` sau khi reload (F5) trang — "Popup vẫn mở đúng trạng thái trước khi F5 (khôi phục từ localStorage key 'chatwidget_ui_state')" — (sheet TDD-TestScenario, ô E76)
- Tiêu chuẩn lọc dữ liệu lịch sử chat: Hệ thống gọi `GET /chat/history` và tự động lọc bỏ các tin nhắn có `role` lạ, hiển thị đúng bubble (avatar, nội dung, giờ) và tự cuộn mượt xuống cuối — "gọi GET /chat/history — backend thật trả lịch sử, hiển thị đúng bubble (avatar+nội dung+giờ), tin nhắn role lạ bị lọc bỏ, tự cuộn mượt xuống cuối" — (sheet TDD-TestScenario, ô E80)
- Tiêu chuẩn xử lý lỗi mất kết nối ban đầu: Khi không có backend hoặc mất kết nối, giao diện không được vỡ, phải hiển thị empty state lỗi gọn gàng và không crash JS — "KHÔNG vỡ layout, hiện thông báo lỗi gọn gàng trong vùng lịch sử, không crash JS" — (sheet TDD-TestScenario, ô E81)
- Tiêu chuẩn tỷ lệ vùng nhập liệu: Vùng nhập liệu (textarea + nút gửi) luôn cố định ở dưới cùng và chiếm tối thiểu 25% chiều cao popup — "Vùng nhập liệu (textarea + nút gửi) luôn hiển thị ở dưới cùng, chiếm tối thiểu 25% chiều cao popup" — (sheet TDD-TestScenario, ô E82)
- Quy chuẩn cuộn tải lịch sử 2 chiều (Infinite scroll): 
  - Cuộn lên đầu: Gọi `GET /chat/interaction/context/{message_id}` (Service 4) với `get_before=20`, nạp bubble tin cũ vào đầu danh sách, bù chính xác `scrollTop` theo chiều cao vừa chèn để màn hình không bị giật/nhảy vị trí quan sát — "gọi GET /chat/interaction/context/{message_id} (Service 4, backend thật) với get_before=20, nạp thêm bubble tin cũ hơn vào ĐẦU danh sách, vị trí đang xem KHÔNG bị giật/nhảy (bù đúng scrollTop theo chiều cao vừa chèn)" — (sheet TDD-TestScenario, ô E86)
  - Cuộn xuống đáy: Gọi Service 4 với `get_after=20`, nạp tin mới hơn vào cuối danh sách, nếu đang ở gần đáy thì tự động cuộn tiếp xuống cuối, đảm bảo không trùng lặp `data-message-id` — "gọi Service 4 với get_after=20 để lấy tin mới hơn (nếu có), nạp thêm vào CUỐI danh sách; nếu đang ở gần đáy thì tự cuộn tiếp xuống cuối" — (sheet TDD-TestScenario, ô E87)
- Quy tắc chống kích hoạt cuộn nhầm (cờ autoScrolling): Trong lúc animation tự cuộn xuống đáy khi mở popup đang chạy, không được kích hoạt hàm `loadOlder()`; phải set cờ `dataset.autoScrolling = "true"` trong `message-renderer.js` — "KHÔNG gọi loadOlder() nhầm trong lúc animation đang chạy qua vùng gần đỉnh (bug thật đã phát hiện + sửa qua Playwright — xem cờ dataset.autoScrolling)" — (sheet TDD-TestScenario, ô E88, A89)
- Tiêu chuẩn Optimistic UI khi gửi tin nhắn: Bubble của người dùng phải hiển thị ngay lập tức, input chuyển disable kèm typing indicator 3 chấm nhảy; sau khi có kết quả từ `POST /chat/send`, parse Markdown render ra HTML (`**bold**` thành `<strong>`), input enable trở lại và tự động nhận focus — "Bubble user hiện NGAY (optimistic UI), input bị disable + hiện typing indicator (3 chấm nhảy), gọi POST /chat/send... bubble AI hiện với markdown đã parse... input enable lại + focus" — (sheet TDD-TestScenario, ô E92)
- Quy chuẩn thử lại khi gửi tin nhắn thất bại: Sau 3 lần tự động retry thất bại, hiển thị Toast lỗi kèm nút "Thử lại"; khi bấm nút "Thử lại", hệ thống phải gửi lại chính xác nội dung văn bản cũ mà không bắt người dùng nhập lại — "Toast hiện "Không gửi được tin nhắn. Vui lòng thử lại." kèm nút "Thử lại"; bấm "Thử lại" -> gửi lại ĐÚNG nội dung cũ (không cần gõ lại)" — (sheet TDD-TestScenario, ô E93)
- Tiêu chuẩn render biểu đồ Mermaid: Khi phản hồi AI chứa code block ````mermaid`, hệ thống phải render thành biểu đồ SVG hoàn chỉnh, tuyệt đối không hiển thị mã nguồn thô — "Code block được thay bằng diagram SVG thật (không hiện code thô)" — (sheet TDD-TestScenario, ô E94)
- Quy chuẩn hiển thị Dynamic Form (Case 2): Khi AI yêu cầu thêm thông tin, `CustomInputForm` hiển thị ngay dưới bubble phản hồi với các trường tương ứng từ backend — "form CustomInputForm hiện ra ngay dưới bubble reply với đúng các field theo response thật" — (sheet TDD-TestScenario, ô E98)
- Quy tắc xác thực Form bắt buộc: Nếu thiếu trường bắt buộc, hiển thị lỗi inline dưới từng trường còn thiếu, không được gửi request `/chat/send` và giữ nguyên trạng thái cho chỉnh sửa — "Hiện lỗi inline dưới từng field còn thiếu, KHÔNG gọi /chat/send, form vẫn có thể chỉnh sửa" — (sheet TDD-TestScenario, ô E99)
- Quy trình khoá Form sau submit: Ngay khi nhấn Gửi hợp lệ, form phải chuyển ngay thành `custom-output-form` dạng read-only (input bị disable, ẩn toàn bộ nút submit); chấp nhận thời gian chờ backend gọi LLM sinh kịch bản từ 15-25 giây (timeout E2E thiết lập 30s) — "Form khoá lại NGAY (custom-output-form, không còn nút bấm, input disabled hiện đúng giá trị đã điền); sau khi backend xử lý xong (có thể mất 15-25s vì gọi LLM sinh kịch bản) -> bubble AI mới + (nếu còn bước tiếp theo) form kế tiếp hiện ra" — (sheet TDD-TestScenario, ô E100)
- Quy chuẩn định dạng dữ liệu payload form gửi backend: Trường `message` trong request gửi backend bắt buộc phải được chuyển thành chuỗi JSON (`JSON.stringify()`) thay vì truyền object thô nhằm tránh lỗi HTTP 422 Unprocessable Entity — "backend trả lỗi 422 "Input should be a valid string" khi gửi input_form dạng object thô cho message... đã sửa ChatEngine JSON.stringify() object trước khi gửi" — (sheet TDD-TestScenario, ô A101)
- Quy tắc đánh giá phản hồi AI (Feedback):
  - Dưới mỗi bubble phản hồi AI có 5 sao (chưa tô màu) + nút Like 👍/Dislike 👎 + thời gian gửi — (sheet TDD-TestScenario, ô E104).
  - Bấm sao lập tức tô màu vàng (filled), tự động gửi `POST /chat/interaction/feedback` với `rating` tương ứng và `feedback_type=like`; thành công hiển thị Toast xanh "Cảm ơn bạn đã đánh giá!", không có nút "Thử lại" — (sheet TDD-TestScenario, ô E105).
  - Bấm nút Dislike: sao tự động chuyển về 3 (mặc định của Dislike), nút Dislike active, nút Like tắt, gửi request với `rating=3`, `feedback_type=dislike` — (sheet TDD-TestScenario, ô E106).
  - Khi lỗi mạng lúc đánh giá: hiển thị Toast đỏ "Không gửi được đánh giá. Vui lòng thử lại." nhưng KHÔNG kèm nút "Thử lại" (vì bấm lại nút đánh giá tương đương thử lại) — (sheet TDD-TestScenario, ô E107).
  - Khôi phục trạng thái đánh giá: Khi tải lại trang (F5), trạng thái sao/like/dislike phải được phục hồi đúng từ `metadata.feedback` trả về từ server — (sheet TDD-TestScenario, ô E108).
- Quy chuẩn hiển thị nút Retry của Toast: Nút "Thử lại" của Toast chỉ được hiển thị khi Toast có thuộc tính `type="error"`, không được hiển thị cho các thông báo dạng khác — "toast.js trước đó LUÔN hiện nút "Thử lại" bất kể type... đã sửa để nút này CHỈ hiện với type="error"" — (sheet TDD-TestScenario, ô A109)
- Quy chuẩn smoke-test thực tế dự án: Tuân thủ quy định `PROJECT.md §5`, không tự động gọi API thật khi đang code nếu chưa được xác nhận; kịch bản Playwright E2E chạy phối hợp giữa frontend local (`node server.js` cổng 8080) và backend thật (`localhost:8000`) — (sheet TDD-TestScenario, ô A77, A109)

---

## Biểu mẫu, cột, trường, ID

### sheet TDD-TestScenario phần 1/2
### 1. Bảng Kịch bản kiểm thử (Test Scenario - Happy Path & Edge Cases)
- **Cột No** (cột A): Số thứ tự bước kiểm thử dạng số thập phân (`1.0`, `2.0`, ... `7.0`). Riêng bảng Edge Cases ô No để trống.
- **Cột Thứ tự luồng** (cột B): Nhãn chỉ định bước thực hiện (`Bước 1` đến `Bước 7`).
- **Cột Test Case ID** (cột C): Mã định danh trường hợp kiểm thử liên kết sang sheet Test Cases. Các ID xuất hiện:
  - Happy Path: `HP_01`, `HP_02`, `HP_03`, `HP_04`, `HP_05`, `HP_06`.
  - Edge Cases: `EC_01`, `EC_02`, `EC_03`, `EC_04`, `EC_05`, `EC_06`.
  - *Lưu ý*: `EC_05` và `EC_02` được đan xen kiểm thử ngay trong kịch bản luồng Happy Path (bước 2 và bước 4); mã `HP_05` xuất hiện cả ở bước 7 (nhấn sử dụng kịch bản) lẫn bước 6 của kịch bản xử lý lỗi (làm lại kịch bản từ đầu).
- **Cột Hành động của người dùng (UAT Tester)** (cột D): Mô tả chi tiết hành động hoặc dữ liệu thử nghiệm của người kiểm thử.
- **Cột Kết quả mong đợi (User Perspective)** (cột E): Kết quả hành vi hệ thống phản hồi dưới góc nhìn người dùng cuối.

### 2. Bảng Phân công & Ước lượng kiểm thử (Test planing and Assignment)
- **Cột No** (cột A): Mã phân cấp mục kiểm thử (dạng số nguyên, số thập phân hoặc chữ cái: `1.0`, `2.0`, `A`, `6.0`, `6,1`, `6,2`, `6,3`, `B`, `3.0`, `4.0`, `5.0`, `5,1`, `5,2`, `C`, `7.0`, `a`, `b`, `1.0`, `1,1`, `1,2`, `0-1`, `2.0`, `2,1`, `2,2`, `2,3`, `3.0`, `3,1`, `3,2`, `3,3`, `3,4`, `4.0`, `5.0`, `6.0`, `7.0`, `8.0`, `9.0`, `9,1`, `9,2`, `9,3`, `10.0`).
- **Cột Module** (cột B): Tên phân hệ hoặc màn hình chức năng kiểm thử.
- **Cột Note** (cột C): Yêu cầu kiểm thử nghiệp vụ, phạm vi test.
- **Cột Estimate** (cột D): Điểm ước lượng effort (các giá trị số: `0.0`, `1.0`, `6,4`, `8,00`, `0,25`, `2.0`, `0,5`).
- **Cột Assign** (cột E): Nhân sự được phân công phụ trách (`All`, danh sách cá nhân).
- **Cột Note** (cột F): Ghi chú bổ sung về kỹ thuật, lỗi crawl, phân chia logic flow và task kiểm tra cơ sở dữ liệu.

---

### sheet TDD-TestScenario phần 2/2
### Các cột trong biểu mẫu kịch bản kiểm thử (Task 1 đến Task 8)
- **Cột No** (cột A): Thứ tự bước test dạng số thập phân (`1.0`, `2.0`, `3.0`, `4.0`, `5.0`).
- **Cột Thứ tự luồng** (cột B): Tên bước và tham chiếu luồng nghiệp vụ (`Bước 1`, `Bước 2`, `Bước 3`, `Bước 4`, `Bước 5`, kèm ghi chú luồng con như `Bước 1 (ii.2.1)`, `Bước 3 (ii.2.2)`).
- **Cột Test Case ID** (cột C): Mã định danh liên kết sang sheet `TDD_TestCases`. Danh sách các ID xuất hiện:
  - Task 1: `UT_11 / UT_12 / Integration`
  - Task 2: `UT_19`, `UT_20`, `UT_15`
  - Task 3: `UT_48`, `EC_19`, `UT_57`
  - Task 4: `UT_63`, `UT_66`, `EC_30`
  - Task 5: `UT_87`, `UT_88`, `UT_95`
  - Task 6: `UT_123`, `UT_118`, `UT_124`
  - Task 8: `UT_129`, `UT_131`, `EC_56`, `UT_132`
- **Cột Hành động của người dùng (UAT Tester)** (cột D): Hành động tương tác trực tiếp của tester trên giao diện hoặc môi trường giả lập.
- **Cột Kết quả mong đợi (User Perspective)** (cột E): Trạng thái hiển thị, thông báo và hành vi hệ thống mong đợi.
- **Cột Playwright action()** (cột F): Đoạn mã thực thi hành động bằng Playwright API (ví dụ: `page.goto()`, `page.locator().click()`, `page.keyboard.press('Enter')`, `page.reload()`, `body.evaluate(...)`).
- **Cột Playwright assertion()** (cột G): Đoạn mã xác nhận kiểm thử Playwright (ví dụ: `expect(...).toBeVisible()`, `expect(...).toHaveClass(...)`, `expect(...).not.toHaveCount(...)`).

---

## Liên kết

### sheet TDD-TestScenario phần 1/2
- **Sheet `TDD_TestCases`**: Các mã định danh kiểm thử `HP_01`, `HP_02`, `HP_03`, `HP_04`, `HP_05`, `HP_06` và `EC_01`, `EC_02`, `EC_03`, `EC_04`, `EC_05`, `EC_06` tại cột C trỏ trực tiếp đến cột B (`ID testcase`) của sheet `TDD_TestCases` để xem chi tiết các bước (Step) và tiêu chí chấp nhận (AC).
- **Kiến trúc luồng xử lý Agent**: Các thành phần điều phối `Supervisor` và `Node VerifyData` liên kết trực tiếp tới các node xử lý của đồ thị điều phối (LangGraph).
- **Cơ sở dữ liệu & Kịch bản Clone Data**: Cột F ô 32 liên kết trực tiếp tới `Script để Clone Data của Bảo` để nhân bản dữ liệu cấu hình danh mục (voice, background...) trên DB cho các ngôn ngữ mới.
- **Phân công đội ngũ dự án**:
  - Vẽ Logic Flow: Hương + Hà.
  - Test logic tạo AI Image, Video, Blog: Hương, phối hợp với Việt, Hiền, Phong Vũ.
  - Phụ trách Admin Site: Thu Hà, Mr. Mo, Thu.
  - Test giao diện đa ngôn ngữ: Phong, Thư, Thu, Hương, Thu Hà, Hiền, Việt, Sơn, Minh, Đông.

---

### sheet TDD-TestScenario phần 2/2
- **Sheet `TDD_TestCases`**: Liên kết thông qua các mã Test Case ID tại cột C:
  - Task 1: `UT_11`, `UT_12`.
  - Task 2: `UT_15`, `UT_19`, `UT_20`.
  - Task 3: `UT_48`, `EC_19`, `UT_57`.
  - Task 4: `UT_63`, `UT_66`, `EC_30`.
  - Task 5: `UT_87`, `UT_88`, `UT_95`.
  - Task 6: `UT_118`, `UT_123`, `UT_124`.
  - Task 8: `UT_129`, `UT_131`, `EC_56`, `UT_132`.
- **Sheet `Use-Case01-PlaywrightCreateor`**: Dòng 531 đến 700 mô tả chi tiết ca sử dụng ii.2.1 và ii.2.2 cho CustomInputForm.
- **Tài liệu đặc tả kỹ thuật và kiến trúc**:
  - `chat-ui/js/core/event-bus.integration.test.js` (kiểm thử tích hợp EventBus).
  - `COMPONENT_CONTRACT.md` (mục 3.5 về quy chuẩn Toast, mục 3.8 về hiển thị danh sách kịch bản nhiều scene).
  - `API_SPEC.md` và `CUSTOM_VIEW_SPEC.md` (đặc tả API và view cho form payload).
  - `PROJECT.md §5` (quy tắc không tự gọi API backend thật khi lập trình).
  - `Risk_Register` / `RISK-02` (theo dõi rủi ro lỗi 500 ngẫu nhiên tại Service 4 khi gọi get_after=20).
- **Mã nguồn hệ thống**:
  - `message-renderer.js` và `widget-shell.js` (cờ `dataset.autoScrolling`).
  - `toast.js` (sửa điều kiện hiển thị nút "Thử lại" cho riêng type="error").
  - `ChatEngine` (xử lý `JSON.stringify()` dữ liệu form trước khi gửi).

---

## Chỗ chưa rõ

### sheet TDD-TestScenario phần 1/2
- **Hình ảnh đi kèm**: Không có hình ảnh nào trong phần này (đúng với ghi chú của file gốc).
- **Chưa rõ & chưa kiểm chứng trong tài liệu gốc**:
  - **Sự không nhất quán về số lượng ngôn ngữ**: Tiêu đề ô A1 ghi rõ "hỗ trợ 11 ngôn ngữ khác nhau", nhưng tại các mục kế hoạch kiểm thử thực tế (ô C36, C38) lại chỉ định "tạo 08 sản phẩm để test" và "Cần check đủ 8 ngôn ngữ". Tài liệu không liệt kê danh sách cụ thể của 11 ngôn ngữ hoặc 8 ngôn ngữ này (ngoài tiếng Hàn, tiếng Anh, tiếng Việt được đề cập rải rác).
  - **Ký hiệu K và G**: Mặc dù ngữ cảnh ngầm định K là Korea và G là Global (thể hiện qua Toss/Paypal), tài liệu không có định nghĩa hoặc chú giải chính thức cho hai chữ cái viết tắt này.
  - **Đánh số tiêu đề trùng lặp**: Cả hai phần tiếp theo đều mang số La Mã `II.` ("II. Test Scenario: 'Xử lý khi người dùng nhập liệu rác và lỗi hệ thống'" tại A13 và "II. Test planing and Assignment" tại A22).
  - **Phân công nhân sự chưa rõ ràng**: Ô E32 ghi "Thu Hà / Mr. Mo / Thu / Thuw ?????", tài liệu gốc để ngỏ dấu hỏi chấm ("?????"), chưa chốt chính xác ai phụ trách.
  - **Đánh số dòng No ở bảng Test planning bị trùng và lộn xộn**: Số `10.0` xuất hiện 3 lần liên tiếp tại các dòng A64, A65, A66 (cho các mục Upload SNS và Social Channel Management). Mục `6.0` xuất hiện 2 lần (dòng 27 cho Payment gói theo ngôn ngữ và dòng 56 cho Payment chung).
  - **Đơn vị của cột Estimate**: Các giá trị ước lượng (`6,4`, `8,00`, `0,25`, `1.0`...) không ghi rõ đơn vị tính là giờ làm việc (hours), ngày làm việc (man-days) hay story points.
  - **Các lỗi chính tả nguyên bản trong tài liệu gốc**: `đôi IP` (đổi IP), `preconditioinal`, `Mesage`, `AI Genertor`, `Captioon style`, `Ănt heo` (ăn theo), `captioin`, `descriptioin`, `conlien đầy đủ` (clone đầy đủ), `băng query`, `cầ thông. báo`, `paỉh execute script`.

### sheet TDD-TestScenario phần 2/2
- **Hình ảnh đi kèm**: Không có hình ảnh nào trong phần này (đúng với ghi chú của file gốc).
- **Chưa rõ & chưa kiểm chứng trong tài liệu gốc**:
  - **Lỗi ngẫu nhiên Backend RISK-02 (chưa giải quyết triệt để)**: Ô A95 và A101 ghi nhận backend thật trả lỗi 500 ngẫu nhiên khi gọi `GET /chat/interaction/context/{message_id}` (Service 4) với tham số `get_after=20` lúc mở popup chat. Rủi ro này mới được ghi nhận vào `Risk_Register` và chưa có phương án xử lý dứt điểm từ phía backend.
  - **Đặc tả Component chưa chốt**: Ô A101 ghi nhận `COMPONENT_CONTRACT.md` mục 3.8 chưa chốt phương án hiển thị form danh sách kịch bản nhiều scene (hiện tại hiển thị generic, chưa gom nhóm theo từng scene).
  - **Kịch bản tự động hóa Task 8 chưa chạy E2E**: Ô A109 ghi rõ Task 8 chưa được smoke-test bằng Playwright tự động với backend thật (các ô F và G từ dòng 104 đến 108 đều để trống trong file gốc), chỉ mới được kiểm tra bằng tay qua server local (`node server.js`) và soát mã nguồn `toast.js`.
  - **Kịch bản tự động hóa Task 2 chưa hoàn thiện bộ khung chính thức**: Ô A77 ghi chú dự án chưa cài Playwright/harness E2E tự động chính thức, các đoạn mã trong cột F và G ở Task 2 chỉ mang tính chất tham khảo, thực tế phải smoke-test bằng tay.
