---
id: Design:cong-ty-mau-srs-fdd-copilot-tdd-testcases
kind: Design
title: Sheet TDD_TestCases trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet TDD_TestCases srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet TDD_TestCases của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet TDD_TestCases

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet TDD_TestCases phần 1/5
- Quy tắc nhận diện ý định phân loại nội dung: Node `CheckContentType` phải phân loại câu chat thô của người dùng thành đúng loại nội dung (ví dụ: "Sản phẩm/Quảng cáo") — "Node CheckContentType phải hoạt động" — (sheet TDD_TestCases, ô I3)
- Quy tắc sinh Dynamic Form theo JSON: Node `NeededForm` sinh cấu trúc JSON chuẩn cung cấp cho giao diện hiển thị form nhập liệu động phù hợp với loại nội dung — "Node NeededForm sinh JSON chuẩn cho UI" — (sheet TDD_TestCases, ô I4)
- Quy trình xác thực form nhập liệu (Transaction 3): Dữ liệu form nhập liệu phải được kiểm tra tính hợp lệ trước khi đóng form và chuyển sang xử lý kịch bản — "Transaction 3 trong Sequence Diagram" — (sheet TDD_TestCases, ô I5)
- Tiêu chuẩn hiệu suất sinh kịch bản (DoD): Thời gian xử lý sinh kịch bản chi tiết của hệ thống phải đạt dưới 5 giây theo tiêu chuẩn Definition of Done (DoD) — "Đáp ứng tiêu chuẩn hiệu suất DoD (< 5s)" — (sheet TDD_TestCases, ô I6, ô E6)
- Quy tắc chuyển đổi trạng thái bộ nhớ: Sau khi người dùng xác nhận sử dụng kịch bản, hệ thống phải chuyển kịch bản từ bộ nhớ ngắn hạn (Short-term memory) sang bộ nhớ dài hạn (Long-term memory) — "Chuyển trạng thái từ Short-term sang Long-term memory" — (sheet TDD_TestCases, ô I7)
- Tiêu chuẩn điều phối ngắt quãng luồng Agent: Khả năng ngắt quãng luồng để hỏi thông tin trợ giúp rồi khôi phục lại bước đang nhập form được đảm bảo bằng cơ chế Persistence của LangGraph — "Kiểm tra tính năng Persistence của LangGraph" — (sheet TDD_TestCases, ô I8)
- Quy tắc xử lý ngoại lệ phân tích JSON từ LLM: Khi AI không thể parse câu chat vô nghĩa thành JSON cấu trúc dữ liệu, hệ thống không được báo lỗi mã nguồn mà phải phản hồi lịch sự hỏi lại chủ đề — "Hệ thống không báo lỗi code. Hiển thị thông báo: "Xin lỗi, tôi chưa hiểu ý bạn, bạn muốn tạo nội dung về chủ đề gì?"" — (sheet TDD_TestCases, ô F10)
- Quy tắc chặn dữ liệu rỗng tại Form: Không cho phép gửi dữ liệu rỗng về Server nếu để trống trường bắt buộc có dấu `(*)`; Node `ValidateData` chịu trách nhiệm validate — "Kiểm tra logic Validation của Node ValidateData" — (sheet TDD_TestCases, ô I11)
- Quy tắc xử lý sự cố mạng / LLM Timeout: Khi timeout vượt quá 5s hoặc mất mạng, hệ thống hiển thị thông báo bận và cung cấp nút "Retry" — "Hiển thị thông báo: "Hệ thống đang bận, vui lòng thử lại sau" và cho phép người dùng nhấn "Retry"" — (sheet TDD_TestCases, ô F12)
- Tiêu chuẩn ngăn chặn lặp Spam (Throttling): Hệ thống phải chặn tạm thời khi người dùng gửi liên tiếp quá 10 yêu cầu trong thời gian ngắn — "Gửi liên tiếp > 10 yêu cầu trong thời gian ngắn... Bạn đã gửi quá giới hạn, vui lòng đợi trong giây lát" — (sheet TDD_TestCases, ô E13, F13)
- Quy chuẩn khôi phục phiên (Checkpointing): Hệ thống tự động nạp lại trạng thái từ Short-term memory (Redis/SQL) qua tính năng Checkpointing của LangGraph khi phiên làm việc bị treo quá 5 phút — "Kiểm tra tính năng Checkpointing của LangGraph" — (sheet TDD_TestCases, ô I14)
- Quy chuẩn lọc nội dung vi phạm chính sách: Dữ liệu người dùng nhập vi phạm chính sách hoặc rác được lọc và ngăn chặn bởi Node `ValidateDataFromAIForm` và Node `VerifyData` — "Node ValidateDataFromAIForm đóng vai trò lọc" — (sheet TDD_TestCases, ô I15)
- Tiêu chuẩn Unit Test phân loại nội dung: Hàm logic phải trả về object có cấu trúc `{type: '...', category: '...'}` từ chuỗi prompt đầu vào — "Trả về Object {type: 'image', category: 'event'}" — (sheet TDD_TestCases, ô F17)
- Quy chuẩn Unit Test lưu và nạp trạng thái: Hàm `save_state` và `load_state` phải tương tác chính xác với MongoDB/Postgres theo đúng `session_id` thông qua `memory_handler` và `DB Adapter` — "Bản ghi được tạo mới trong MongoDB/Postgres với đúng session_id" — (sheet TDD_TestCases, ô F19, F20, I19, I20)
- Tiêu chuẩn bảo mật API: Yêu cầu gọi `/chat/send` bắt buộc phải kèm `SessionID` hoặc `Token`, nếu thiếu phải trả về mã lỗi `401 Unauthorized` — "Gọi /chat/send mà không có SessionID hoặc Token... Trả về lỗi 401 Unauthorized" — (sheet TDD_TestCases, ô E23, F23)
- Tiêu chuẩn thiết kế trừu tượng BaseComponent:
  - Lớp trừu tượng `BaseComponent` không cho phép khởi tạo trực tiếp qua `new`, phải ném `TypeError` có chứa từ khóa 'trừu tượng' bằng cơ chế `new.target` — "ARCHITECTURE.md §3.2 (new.target check)" — (sheet TDD_TestCases, ô F25, I25)
  - Các phương thức trừu tượng `init()`, `render()`, `destroy()` bắt buộc phải được override ở lớp con, nếu chưa override thì khi gọi phải ném `Error` chứa tên class và thông báo 'chưa implement &lt;method&gt;' — "ARCHITECTURE.md §3.2" — (sheet TDD_TestCases, ô F26, I26)
  - Phương thức `on()` trên component phải đăng ký handler thông qua instance `EventBus` dùng chung và lưu vào danh sách nội bộ `this._handlers` — "Handler được gọi đúng payload, lưu lại trong this._handlers" — (sheet TDD_TestCases, ô F28)
- Tiêu chuẩn thiết kế EventBus (Pub/Sub):
  - Hỗ trợ cơ chế publish-subscribe (`on` / `emit`) truyền payload chuẩn xác — (sheet TDD_TestCases, ô F29).
  - Khi `emit` một event không có bất kỳ subscriber/handler nào đăng ký, hệ thống không được ném ngoại lệ (throw error) — "emit('khong:ai:nghe', {})... Không ném lỗi" — (sheet TDD_TestCases, ô E30, F30)

---

### sheet TDD_TestCases phần 2/5
- Tiêu chuẩn gỡ bỏ sự kiện EventBus (`off`): Khi gỡ bỏ một handler qua `EventBus.off()`, handler đó chỉ được phép chạy trước thời điểm gỡ bỏ, tuyệt đối không được kích hoạt sau khi đã off — "Handler chỉ được gọi 1 lần (trước khi off)." — (sheet TDD_TestCases, ô F31)
- Tiêu chuẩn an toàn khi gỡ bỏ sự kiện: Lệnh `EventBus.off()` với handler chưa từng đăng ký không được ném ngoại lệ làm gián đoạn luồng thực thi — "Đảm bảo an toàn khi gỡ nhầm... Không ném lỗi." — (sheet TDD_TestCases, ô D32, F32)
- Tiêu chuẩn thứ tự kích hoạt handler của EventBus: Khi có nhiều handler cùng đăng ký lắng nghe một event, tất cả các handler bắt buộc phải được thực thi đầy đủ và theo đúng thứ tự đăng ký (FIFO) — "Đảm bảo tất cả handler đều được gọi đúng thứ tự đăng ký... Cả 2 handler được gọi, đúng thứ tự đăng ký." — (sheet TDD_TestCases, ô D33, F33)
- Quy chuẩn module lưu trữ cục bộ (`storage.js`):
  - Phương thức `set()` và `get()` phải tự động serialize và parse dữ liệu JSON (ví dụ lưu `'expanded'` đọc ra đúng chuỗi sau parse) — "Trả về đúng 'expanded' (đã JSON.parse)." — (sheet TDD_TestCases, ô F35)
  - Khi truy xuất key chưa từng tồn tại, `storage.get()` phải trả về giá trị `null` — "Trả về null khi không có dữ liệu." — (sheet TDD_TestCases, ô D36, F36)
  - Phương thức `storage.remove()` phải xóa hoàn toàn key khỏi kho lưu trữ, lệnh `get()` tiếp theo phải trả về `null` — "Trả về null." — (sheet TDD_TestCases, ô F37)
  - Xử lý ngoại lệ môi trường riêng tư (Safari Private Browsing): Khi `localStorage.getItem()` ném `SecurityError`, wrapper bắt buộc phải nuốt lỗi an toàn và trả về `null` thay vì để lỗi văng ra ngoài làm sập ứng dụng — "Không được throw ra ngoài khi localStorage bị chặn... Không throw, trả về null." — (sheet TDD_TestCases, ô D38, F38)
  - Xử lý ngoại lệ tràn bộ nhớ (Quota Exceeded): Khi `localStorage.setItem()` ném `QuotaExceededError`, wrapper không được ném lỗi ra ngoài — "Không được throw ra ngoài khi ghi thất bại (quota...)... Không throw." — (sheet TDD_TestCases, ô D39, F39)
- Quy chuẩn phân giải cấu hình Widget (`config.js - resolveConfig`):
  - Giá trị cấu hình mặc định: Khi không truyền bất kỳ tham số nào, cấu hình mặc định phải là: vị trí `position = 'bottom-right'`, màu chủ đạo `themeColor = '#4F46E5'`, và chỉ số `zIndex = 999999` theo đúng đặc tả tài liệu `WIDGET_EMBED.md mục 3` — "position='bottom-right', themeColor='#4F46E5', zIndex=999999." — (sheet TDD_TestCases, ô F40)
  - Thứ tự ưu tiên cấu hình (1 > 2 > 3): Cấu hình truyền qua đối tượng Javascript toàn cục `windowConfig` có độ ưu tiên cao nhất (#1), ghi đè cấu hình dataset HTML `datasetConfig` (độ ưu tiên #2) và cấu hình mặc định `DEFAULTS` (độ ưu tiên #3) — "windowConfig override mặc định... Đảm bảo đúng thứ tự ưu tiên 1 > 2 > 3." — (sheet TDD_TestCases, ô C41, D43, F43)
  - An toàn cấu hình rỗng: Truyền `dataset` rỗng không được làm thay đổi hoặc ghi đè các giá trị mặc định của `DEFAULTS` — "An toàn khi dataset không có field hợp lệ... Vẫn giữ nguyên DEFAULTS." — (sheet TDD_TestCases, ô D44, F44)
- Quy chuẩn xác định trạng thái ban đầu của WidgetShell (`resolveInitialState`):
  - Khôi phục trạng thái hợp lệ: Nếu localStorage lưu chuỗi `'expanded'`, widget phải khởi tạo ở trạng thái mở rộng `'expanded'` — "Khôi phục đúng trạng thái đã lưu... Trả về 'expanded'." — (sheet TDD_TestCases, ô D45, F45)
  - Mặc định khi chưa có dữ liệu: Nếu chưa từng lưu trạng thái (`null` hoặc `undefined`), widget mặc định khởi tạo ở trạng thái thu gọn `'collapsed'` — "Mặc định an toàn khi chưa có state... Trả về 'collapsed'." — (sheet TDD_TestCases, ô D46, F46)
  - Fallback an toàn khi dữ liệu lỗi: Nếu dữ liệu trong localStorage bị hỏng hoặc chứa chuỗi rác (`'garbage'`), hệ thống phải fallback về trạng thái an toàn `'collapsed'` — "An toàn khi localStorage bị sửa tay/hỏng dữ liệu... Fallback 'collapsed'." — (sheet TDD_TestCases, ô D47, F47)
- Quy chuẩn neo vị trí giao diện WidgetShell (`buildRootStyle`):
  - Vị trí góc dưới bên phải (`bottom-right`): áp dụng style neo theo cạnh `right` — "Dùng cạnh 'right'." — (sheet TDD_TestCases, ô F48)
  - Vị trí góc dưới bên trái (`bottom-left`): áp dụng style neo theo cạnh `left` — "Dùng cạnh 'left'." — (sheet TDD_TestCases, ô F49)
- Tiêu chuẩn tạo khung hiển thị WidgetShell (`buildMarkup`):
  - Khi trạng thái là `collapsed`, popup phải chứa class điều khiển ẩn `cwgt-popup--hidden` — "Đảm bảo popup ẩn đúng class khi collapsed... Có class cwgt-popup--hidden." — (sheet TDD_TestCases, ô D50, F50)
  - Khi trạng thái là `expanded`, popup phải chứa class điều khiển hiện `cwgt-popup--visible` — "Đảm bảo popup hiện đúng class khi expanded... Có class cwgt-popup--visible." — (sheet TDD_TestCases, ô D51, F51)
  - Tiêu đề (title) và phụ đề (subtitle) của header phải được chèn chính xác từ cấu hình đã giải quyết — "Đảm bảo header hiển thị đúng nội dung config." — (sheet TDD_TestCases, ô D52)

---

### sheet TDD_TestCases phần 3/5
- Tiêu chuẩn render header WidgetShell: Phương thức `buildMarkup({title:'X', subtitle:'Y'}, state)` phải chèn chính xác tiêu đề 'X' và phụ đề 'Y' vào khung hiển thị HTML — "Markup chứa 'X' và 'Y'." — (sheet TDD_TestCases, ô F52).
- Tiêu chuẩn cơ chế thử lại và giãn cách số mũ (`BaseApiClient._request()`):
  - Quy luật giãn cách số mũ (exponential backoff) phải tuân thủ đúng các mốc thời gian: 1s, 2s, 4s — "Backoff đúng 1s/2s/4s (exponential)" — (sheet TDD_TestCases, ô F54).
  - Phân biệt mã lỗi HTTP: Gặp lỗi HTTP 400 thì TUYỆT ĐỐI KHÔNG retry; chỉ retry với các lỗi hợp lệ (như HTTP 500 hoặc mất mạng); khi hết số lần retry cho phép thì bắt buộc phải ném ngoại lệ (throw) — "HTTP 400 KHÔNG retry; hết retry thì throw." — (sheet TDD_TestCases, ô F54).
- Quy chuẩn tham số truy vấn lịch sử chat (`ChatClient.getHistory()`): Tham số truy vấn (query string) gửi lên backend bắt buộc phải định dạng đúng chuẩn `user_id`, `session_id`, `limit`, `offset` và trả nguyên vẹn JSON response — "Query string đúng user_id/session_id/limit/offset, trả nguyên response JSON." — (sheet TDD_TestCases, ô F55).
- Tiêu chuẩn hợp đồng lớp thực thể cơ sở (`BaseEntity`): Lớp trừu tượng bắt buộc phải ném lỗi rõ ràng trong 3 trường hợp: khởi tạo trực tiếp `new BaseEntity()`, gọi phương thức tĩnh `BaseEntity.fromJSON({})`, và lớp con kế thừa nhưng không override phương thức `toJSON()` — "Ném lỗi rõ ràng ở cả 3 trường hợp." — (sheet TDD_TestCases, ô F56).
- Quy chuẩn thực thể tin nhắn (`MessageEntity`):
  - Phải ánh xạ đúng các trường từ response của backend và xác định chính xác thuộc tính `isFromAI` — "isFromAI đúng" — (sheet TDD_TestCases, ô F57).
  - Kiểm tra tính hợp lệ của vai trò theo `API_SPEC.md mục 1` qua hàm `isValidRole()` và lọc bỏ các role không hợp lệ — "isValidRole() đúng theo API_SPEC.md mục 1" — (sheet TDD_TestCases, ô F57).
  - Thuộc tính `displayContent` phải tự động hiển thị placeholder thay thế khi nội dung tin nhắn là chuỗi JSON-form — "displayContent hiện placeholder cho form." — (sheet TDD_TestCases, ô F57).
- Quy chuẩn định dạng thời gian (`formatTimestamp()`): Chuyển đổi chuỗi ISO hợp lệ thành định dạng hiển thị `"HH:mm"`; khi đầu vào rỗng hoặc chuỗi rác không hợp lệ thì trả về chuỗi rỗng và tuyệt đối không được ném lỗi (không throw) — "Trả "HH:mm" hoặc rỗng, không throw." — (sheet TDD_TestCases, ô F58).
- Tiêu chuẩn phòng chống XSS phía Frontend (`escapeHtml()`): Phải escape đúng tất cả các ký tự đặc biệt nguy hiểm (ví dụ chuỗi chứa `<script>`), xử lý an toàn chuỗi văn bản thường và không ném lỗi khi nhận giá trị `null` hoặc `undefined` — "Escape đúng ký tự đặc biệt, không throw." — (sheet TDD_TestCases, ô F59).
- Quy trình tải lịch sử tin nhắn ban đầu (`ChatEngine.loadHistory()`):
  - Chỉ tải dữ liệu đúng một lần duy nhất khi mở widget lần đầu (`widget:opened`), sau đó phát sự kiện `chat:history-loaded` — "Publish chat:history-loaded đúng; lần mở thứ 2 KHÔNG gọi lại API." — (sheet TDD_TestCases, ô F60).
  - Khi xảy ra lỗi kết nối, phát sự kiện `app:error` và nuốt lỗi an toàn (không throw) — "lỗi -> app:error + không throw" — (sheet TDD_TestCases, ô F60).
- Tiêu chuẩn hiển thị bubble tin nhắn (`MessageRenderer`):
  - Gán CSS class chính xác theo role của tin nhắn và escape HTML chống mã độc — "Class đúng theo role; escape HTML" — (sheet TDD_TestCases, ô F61).
  - Thời gian hoạt ảnh cuộn trang (`computeScrollDuration()`) phải tính đúng theo công thức và áp trần tối đa không vượt quá 2000ms — "scroll duration đúng công thức, giới hạn tối đa 2000ms." — (sheet TDD_TestCases, ô F61).
- Quy chuẩn cấu trúc khung WidgetShell bổ sung: Đảm bảo tồn tại đồng thời cả 2 container trong cấu trúc DOM là vùng lịch sử chat `data-role="chat-body"` và vùng nhập liệu `data-role="chat-input-area"` — "Cả 2 container đều tồn tại trong markup." — (sheet TDD_TestCases, ô F62).
- Quy chuẩn gọi API nạp bối cảnh tin nhắn Service 4 (`ChatClient.getContext()`):
  - Tham số cuộn lên: `get_before=20, get_after=0`; tham số cuộn xuống: `get_before=0, get_after=20` — "getContext() cuộn LÊN (get_before=20,get_after=0); cuộn XUỐNG (get_before=0,get_after=20)" — (sheet TDD_TestCases, ô E64).
  - Đường dẫn path phải mã hóa an toàn ký tự đặc biệt của `message_id` qua `encodeURIComponent(messageId)` và trả nguyên response JSON — "Query string đúng; path đúng encodeURIComponent(messageId); trả nguyên response JSON." — (sheet TDD_TestCases, ô F64).
- Quy tắc điều tiết tần suất cuộn (`canFetch()` - Throttle 30s): Tách biệt cửa sổ throttle theo từng chiều cuộn độc lập; khi khoảng cách thời gian `now - lastFetchAt >= throttleMs` (30s) trả về `true`, ngược lại trả về `false`; trường hợp đặc biệt `lastFetchAt=0` (chưa từng nạp bối cảnh) luôn trả về `true` cho phép gọi ngay — "Đủ throttle -> true; chưa đủ -> false; lastFetchAt=0 -> true." — (sheet TDD_TestCases, ô F65).
- Quy trình cuộn lên nạp tin cũ (`loadOlder()`):
  - Lấy mốc là tin đầu tiên trong danh sách, gửi tham số `get_before=scrollLoadCount&get_after=0&includeCurrent=false` — (sheet TDD_TestCases, ô F66).
  - Khi backend trả về hết lịch sử cũ, gán cờ `hasMoreOlder=false` để dừng hẳn việc gọi API cuộn lên — "hasMoreOlder=false khi hết" — (sheet TDD_TestCases, ô F66).
  - Cơ chế dọn dẹp bộ nhớ đệm (eviction): Khi tổng số tin nhắn vượt quá ngưỡng cấu hình `maxCacheMessages`, tiến hành loại bỏ (evict) các tin mới nhất ở cuối danh sách và bật lại cờ `hasMoreNewer=true` — "evict cuối + hasMoreNewer=true" — (sheet TDD_TestCases, ô F66).
  - Khi gặp lỗi mạng, phát sự kiện `app:error` và không ném lỗi ra ngoài — "publish app:error không throw." — (sheet TDD_TestCases, ô F66).
- Quy trình cuộn xuống nạp tin mới (`loadNewer()`):
  - Lấy mốc là tin cuối cùng trong danh sách, gửi tham số `get_before=0&get_after=scrollLoadCount` — (sheet TDD_TestCases, ô F67).
  - Cờ `hasMoreNewer=false` KHÔNG dừng vĩnh viễn (để tránh bỏ sót tin mới sau này) mà chỉ bị chặn bởi cơ chế throttle (hết throttle cho phép gọi lại) — "hasMoreNewer=false không chặn lần gọi sau (throttle mới chặn)" — (sheet TDD_TestCases, ô F67).
  - Khi vượt quá `maxCacheMessages`, loại bỏ (evict) các tin cũ nhất ở đầu danh sách và bật lại cờ `hasMoreOlder=true` — "evict đầu + hasMoreOlder=true." — (sheet TDD_TestCases, ô F67).
- Thuật toán xác định vị trí gần mép cuộn (`isNearTop()` / `isNearBottom()`): Trả về `true` khi khoảng cách nhỏ hơn hoặc bằng ngưỡng (`<= threshold`) và `false` khi lớn hơn ngưỡng (`> threshold`), bảo đảm chính xác tại giá trị biên bằng đúng threshold — "true khi <= threshold, false khi > threshold (kể cả giá trị biên)." — (sheet TDD_TestCases, ô F68).
- Quy chuẩn nối HTML tin nhắn (`buildBubblesHtml()` / `isScrolledToBottom()`): Ghép nối đúng thứ tự các bubble tin nhắn mà không bị chuyển hướng sang trạng thái trống (empty-state); tính toán đúng vị trí đáy theo ngưỡng threshold — "HTML nối đúng theo thứ tự, không lẫn empty-state; true/false đúng theo threshold." — (sheet TDD_TestCases, ô F69).
- Tiêu chuẩn chống giật màn hình khi cuộn và kiểm soát cờ hoạt ảnh (`#prependOlder()`, `#appendNewer()`, `dataset.autoScrolling`):
  - Khi nạp tin cũ (prepend): Giá trị `scrollTop` phải được bù đúng bằng phần chiều cao được chèn thêm để giữ nguyên tầm nhìn của người dùng, không bị nhảy màn hình — "scrollTop bù đúng phần chiều cao chèn thêm (prepend)" — (sheet TDD_TestCases, ô F70).
  - Khi nạp tin mới (append): Tự động cuộn xuống đáy nếu người dùng đang ở gần đáy; giữ nguyên vị trí cuộn nếu người dùng đang cuộn xem ở giữa cuộc hội thoại — "tự cuộn xuống cuối khi đang gần đáy, giữ nguyên khi đang xem giữa (append)" — (sheet TDD_TestCases, ô F70).
  - Quản lý cờ hoạt ảnh cuộn tự động: Thiết lập `dataset.autoScrolling="true"` ngay khi bắt đầu hiệu ứng animate cuộn xuống lần đầu và xóa cờ ngay khi hoàn thành để ngăn chặn việc bắt nhầm sự kiện cuộn kích hoạt `loadOlder()` ngoài ý muốn — "dataset.autoScrolling="true" ngay khi bắt đầu animate, xoá khi xong." — (sheet TDD_TestCases, ô F70).
- Quy chuẩn gửi tin nhắn người dùng (`ChatClient.sendMessage()`): Thực hiện HTTP POST `/chat/send` với thân dữ liệu JSON gồm `{user_id, session_id, message}` và trả nguyên vẹn cấu trúc `{reply, id, role, input_form, ...}` — "POST /chat/send với body {user_id,session_id,message}; trả nguyên {reply,id,role,input_form,...}." — (sheet TDD_TestCases, ô F72).
- Quy trình điều phối gửi tin và cơ chế gửi lại (`sendUserMessage()`, `#attemptSend()`, `#retryLastFailed()`):
  - Phát sự kiện tuần tự: `chat:sending` -> `chat:message-received` (hoặc `app:error` nếu thất bại) — "Emit đúng thứ tự chat:sending -> chat:message-received (hoặc app:error)" — (sheet TDD_TestCases, ô F73).
  - Khi nhận sự kiện thử lại `app:retry`, hệ thống tự động gửi lại ĐÚNG nội dung tin nhắn cũ vừa bị lỗi mà không đòi hỏi phải phát lại sự kiện `chat:send` — "retry gửi lại ĐÚNG text cũ, không cần chat:send lại." — (sheet TDD_TestCases, ô F73).
- Tiêu chuẩn trạng thái khung nhập liệu: Ô nhập `data-role="chat-input"` và nút gửi `data-role="chat-send"` được kích hoạt (không còn attribute `disabled`), đồng thời tồn tại vùng hiển thị thông báo `data-role="toast-area"` — "Input/nút gửi không disabled; có data-role="toast-area"." — (sheet TDD_TestCases, ô F74).

---

### sheet TDD_TestCases phần 4/5
### 1. Quy tắc hiển thị tin nhắn và an toàn nội dung (Task 5)
- **Chống tấn công XSS khi render Markdown**:
  - Dữ liệu trước khi nạp vào thư viện `marked` bắt buộc phải được escape (`escape TRƯỚC khi đưa cho marked`) để ngăn chặn injection khi AI trả về mã HTML thô lẫn trong markdown — `(sheet TDD_TestCases, ô C75, D75)`.
  - Cơ chế fallback: Nếu CDN chưa nạp kịp hoặc `marked.parse()` phát sinh lỗi (throw exception), hệ thống phải fallback về chế độ escape thô mà không làm sập giao diện — `(sheet TDD_TestCases, ô D75, F75)`.
  - Phân loại xử lý theo vai trò (role): Tin nhắn có `role=ai` mới đưa qua bộ phân tích markdown; tin nhắn từ phía người dùng (`role=user` hoặc `role=human`) chỉ được escape thô — `(sheet TDD_TestCases, ô E75, F75)`.
- **Render sơ đồ Mermaid qua CDN**:
  - Tự động tìm kiếm các khối mã nguồn có định dạng `code.language-mermaid`, trích xuất mã biểu đồ và gọi `window.mermaid.render(id, code)` — `(sheet TDD_TestCases, ô C76, D76, F76)`.
  - Thay thế khối `<pre>` gốc bằng thẻ `<div class="chat__mermaid">` chứa nội dung SVG đã vẽ — `(sheet TDD_TestCases, ô D76, F76)`.
  - Xử lý ngoại lệ: Nếu thiếu thư viện CDN hoặc mã mermaid bị lỗi cú pháp, giữ nguyên khối code block ban đầu và tuyệt đối không throw lỗi làm gãy luồng thực thi — `(sheet TDD_TestCases, ô D76, F76)`.
- **Cơ chế Optimistic UI cho bong bóng chat**:
  - Khi người dùng gửi tin (`chat:send`), chèn ngay lập tức bong bóng của người dùng (`role=user`) vào giao diện trước khi có phản hồi mạng — `(sheet TDD_TestCases, ô C77, D77, F77)`.
  - Khi nhận được phản hồi (`chat:message-received`), chèn bong bóng của AI (`role=ai`) vào cuối danh sách tin nhắn — `(sheet TDD_TestCases, ô C77, F77)`.
  - Kiểm tra tính hợp lệ: Nếu văn bản rỗng, không chèn bất kỳ bong bóng nào vào DOM — `(sheet TDD_TestCases, ô E77, F77)`.
- **Quản lý trạng thái Loading (Typing Indicator)**:
  - Hiển thị hiệu ứng 3 chấm nhảy đúng theo cấu trúc markup quy định tại `COMPONENT_CONTRACT.md mục 3.4` — `(sheet TDD_TestCases, ô C78, F78)`.
  - Tự động điều phối qua EventBus: Tự động `show()` khi nhận event `chat:send`; tự động `hide()` khi nhận event `chat:message-received` hoặc `app:error` — `(sheet TDD_TestCases, ô D78, E78)`.
  - Chống trùng lặp DOM: Khi hàm `show()` bị gọi 2 lần liên tiếp, không được phép chèn trùng lặp phần tử indicator vào cây DOM — `(sheet TDD_TestCases, ô D78, F78)`.
- **Hiển thị thông báo Toast lỗi & Nút "Thử lại"**:
  - Phần tử Toast mang thuộc tính trợ năng `role="alert"`; nội dung thông điệp phải được escape XSS an toàn — `(sheet TDD_TestCases, ô D79, F79)`.
  - Khi click vào nút "Thử lại" (`data-action="toast-retry"`), hệ thống phát sự kiện `app:retry` lên EventBus và Toast tự động ẩn đi — `(sheet TDD_TestCases, ô D79, F79)`.
  - Tự động hiển thị qua sự kiện `app:error` (hiển thị thông điệp nhận từ payload hoặc thông điệp mặc định); an toàn không throw lỗi khi phần tử gốc `root === null` — `(sheet TDD_TestCases, ô D79, F79)`.
- **Tải Script CDN Idempotent (script-loader.js)**:
  - Hàm `loadScript(src)` tạo thẻ `<script src>` gắn vào thẻ `<head>` của trang và trả về Promise giải quyết (resolve) khi kích hoạt sự kiện `onload` — `(sheet TDD_TestCases, ô D80, F80)`.
  - Đảm bảo tính idempotent: Gọi nhiều lần với cùng một đường dẫn `src` chỉ tạo đúng 1 thẻ `<script>` duy nhất trong DOM, không tải lại — `(sheet TDD_TestCases, ô C80, D80, F80)`.
  - Khi xảy ra lỗi tải (`onerror`), bắt buộc phải reject với một đối tượng `Error` có thông điệp rõ ràng — `(sheet TDD_TestCases, ô D80, F80)`.

### 2. Quy chuẩn biểu mẫu tương tác động CustomForm (Task 6)
- **Ánh xạ thực thể CustomFormEntity (API_SPEC.md §1 Case 2)**:
  - Hàm `fromJSON()` bắt buộc phải có hai trường định danh điều phối: `orchestrator_id` và `current_step`; nếu thiếu một trong hai trường này bắt buộc phải ném ngoại lệ rõ ràng — `(sheet TDD_TestCases, ô D82, F82)`.
  - Giá trị mặc định: Nếu response từ backend thiếu tiêu đề (`title`), tự động gán mặc định là `"Untitled Form"` — `(sheet TDD_TestCases, ô D82, F82)`.
  - Hàm `withUserInput(values)` thực hiện gộp dữ liệu người dùng nhập theo `input_name`; những trường có trong `values` nhận dữ liệu mới, những trường không có trong `values` bắt buộc phải giữ nguyên giá trị cũ — `(sheet TDD_TestCases, ô D83, F83)`.
  - Xác định bước kết thúc: Thuộc tính `isFinalStep` trả về `true` khi và chỉ khi `next_step === "END"` — `(sheet TDD_TestCases, ô C83, D83, F83)`.
- **Dựng khung biểu mẫu CustomInputForm (COMPONENT_CONTRACT.md mục 3.2)**:
  - Khung biểu mẫu mang định danh `data-component="custom-input-form"`, hiển thị đầy đủ cấu trúc header, body và footer — `(sheet TDD_TestCases, ô D84, F84)`.
  - Cơ chế tự sinh nút hành động: Nếu cấu hình `actions === null`, tự động tạo nút submit mặc định mang nhãn `"Gửi"` — `(sheet TDD_TestCases, ô D84, F84)`.
  - Quy tắc gom nhóm trường: Các trường dữ liệu liên tiếp có cùng giá trị `group_id` bắt buộc phải được gộp chung vào 1 thẻ `<fieldset>`; khi gặp trường có `group_id` khác, phải đóng fieldset hiện tại và mở một `<fieldset>` mới — `(sheet TDD_TestCases, ô D84, F84)`.
- **Phân phối 24 loại trường nhập liệu (HTML5 Dispatching)**:
  - Mọi `input_type` phải được ánh xạ chính xác sang thẻ HTML5 tương ứng — `(sheet TDD_TestCases, ô D85, F85)`.
  - Loại `checkbox`: Nếu là checkbox đơn thì render 1 thẻ checkbox; nếu là nhóm checkbox thì render danh sách nhiều checkbox tương ứng — `(sheet TDD_TestCases, ô E85, F85)`.
  - Loại `file`: Luôn ở trạng thái vô hiệu hóa (`disabled`) kèm dòng ghi chú rõ ràng `"hỗ trợ ở bản sau"` (loại trừ tính năng upload file thật ở giai đoạn hiện tại) — `(sheet TDD_TestCases, ô D85, F85, I85)`.
  - Loại `hidden`: Không render nhãn (`label`) và không render phần tử bao bọc (`wrapper`) ra giao diện — `(sheet TDD_TestCases, ô D85, F85)`.
  - Loại không xác định (type lạ): Bắt buộc phải fallback về dạng `<input type="text">` cơ bản, tuyệt đối không được throw ngoại lệ làm gián đoạn form — `(sheet TDD_TestCases, ô D85, F85)`.
- **Xác thực dữ liệu tối thiểu phía Frontend (Validation)**:
  - Kiểm tra tính bắt buộc (`required`): Trường rỗng phải báo lỗi — `(sheet TDD_TestCases, ô D86, F86)`.
  - Kiểm tra miền giá trị số: Số nằm ngoài khoảng `min`/`max` phải báo lỗi tương ứng — `(sheet TDD_TestCases, ô D86, F86)`.
  - Xử lý nhóm checkbox: Trả về kết quả là một mảng (`array`) chứa các giá trị `value` được người dùng chọn — `(sheet TDD_TestCases, ô D86, F86)`.
  - Trích xuất trường ẩn (`hidden`): Giá trị của trường `hidden` bắt buộc phải được lấy trực tiếp từ thuộc tính `field.value` của cấu hình, tuyệt đối không truy vấn đọc từ DOM — `(sheet TDD_TestCases, ô D86, F86)`.
  - Bỏ qua các nút bấm: Các trường dạng nút bấm (`submit`, `reset`...) nếu nằm lẫn trong mảng cấu hình `fields[]` bắt buộc phải bị bỏ qua hoàn toàn, không đưa vào danh sách input cần validate — `(sheet TDD_TestCases, ô D86, F86)`.
  - Hiển thị thông báo lỗi (`applyErrors`): Phải xóa toàn bộ thông báo lỗi cũ trước đó rồi mới gán nội dung lỗi mới vào thuộc tính `textContent` của đúng trường bị lỗi — `(sheet TDD_TestCases, ô E86, F86)`.
- **Biểu mẫu hiển thị kết quả CustomOutputForm (Read-only)**:
  - Mang định danh `data-component="custom-output-form"` và bắt buộc có class CSS `locked` — `(sheet TDD_TestCases, ô F87)`.
  - Tất cả các trường input đều ở trạng thái vô hiệu hóa (`disabled`) hiển thị đúng giá trị đã điền — `(sheet TDD_TestCases, ô C87, F87)`.
  - Đối với các trường lựa chọn (`select`, `radio`, `checkbox`): Bắt buộc phải hiển thị nhãn (`label`) thay vì giá trị mã (`value`); đối với checkbox nhiều lựa chọn phải nối đúng các nhãn đã chọn lại với nhau — `(sheet TDD_TestCases, ô D87, F87)`.
  - Tuyệt đối KHÔNG render bất kỳ nút bấm nào (`submit`, `reset`) và KHÔNG render các trường ẩn (`hidden`) — `(sheet TDD_TestCases, ô D87, F87)`.
  - An toàn khi thiếu dữ liệu: Hàm `render()` phải hoạt động an toàn, không ném lỗi nếu thiếu `target` hoặc thiếu đối tượng `form` — `(sheet TDD_TestCases, ô E87, F87)`.
- **Điều phối biểu mẫu trong ChatEngine**:
  - Khi phản hồi từ server có trường `input_form` khác null, parse thành thực thể `CustomFormEntity` và phát sự kiện `chat:form-required` với payload `{form: CustomFormEntity}`; nếu `input_form === null` thì tuyệt đối không phát sự kiện này — `(sheet TDD_TestCases, ô D88, F88)`.
  - **Quy chuẩn gửi dữ liệu form lên backend (Phát hiện quan trọng qua kiểm thử thực tế)**: Khi người dùng gửi form (sự kiện `form:submitted`), trường `message` gửi lên backend THẬT bắt buộc phải là một chuỗi JSON được chuẩn hóa (`JSON.stringify(form.toJSON())`), KHÔNG được gửi đối tượng object thô (backend sẽ trả lỗi HTTP 422 Unprocessable Entity nếu gửi object thô). Nếu gặp lỗi phát sự kiện `app:error`; khi kích hoạt `app:retry` phải gửi lại chính xác cùng chuỗi JSON nội dung form cũ — `(sheet TDD_TestCases, ô C89, D89, F89, I89)`.

### 3. Quy chuẩn đánh giá và phản hồi chất lượng AI (Task 8)
- **Bảng ánh xạ bắt buộc giữa Điểm số (Rating) và Loại phản hồi (feedbackType)**:
  - Đánh giá 4 hoặc 5 sao: Hệ thống tự động gán `feedbackType = "like"` — `(sheet TDD_TestCases, ô D90, F90)`.
  - Đánh giá từ 1 đến 3 sao: Hệ thống tự động gán `feedbackType = "dislike"` — `(sheet TDD_TestCases, ô D90, F90)`.
  - Trường hợp người dùng chỉ bấm nút Like (không chấm sao): Mặc định điểm số là 5 (`{rating: 5, feedbackType: "like"}`) — `(sheet TDD_TestCases, ô D90, F90)`.
  - Trường hợp người dùng chỉ bấm nút Dislike (không chấm sao): Mặc định điểm số là 3 (`{rating: 3, feedbackType: "dislike"}`) — `(sheet TDD_TestCases, ô D90, F90)`.
- **Dựng cấu trúc và cập nhật DOM điều khiển Feedback**:
  - Thuộc tính `data-message-id` gắn trên phần tử cha; hiển thị thanh đánh giá 5 sao — `(sheet TDD_TestCases, ô D91, F91)`.
  - Tô màu sao: $N$ ngôi sao đầu tiên ($N = \text{rating}$) được gắn class `chat__star--filled` — `(sheet TDD_TestCases, ô D91, F91)`.
  - Trạng thái nút bấm: Đúng 1 nút tương ứng (Like hoặc Dislike) có thuộc tính trợ năng `aria-pressed="true"`, nút còn lại mang `aria-pressed="false"` — `(sheet TDD_TestCases, ô D91, F91)`.
  - Trường hợp chưa có đánh giá (`feedback === null`): Cả 5 ngôi sao đều không có class filled (0 sao filled), và cả hai nút Like / Dislike đều mang `aria-pressed="false"` — `(sheet TDD_TestCases, ô D91, F91)`.
  - Cho phép sửa đổi đánh giá: Hàm `applyFeedbackUi()` cho phép toggle class sao và thuộc tính `aria-pressed` khi người dùng bấm lại để thay đổi đánh giá trong cùng một lượt xem tin nhắn — `(sheet TDD_TestCases, ô D91, F91)`.
- **Cơ chế Event Delegation và phân tách tầng kiến trúc**:
  - Gắn duy nhất 1 bộ lắng nghe sự kiện `click` (Event Delegation) trên container tin nhắn chung để tránh bị mất listener khi re-render nội dung — `(sheet TDD_TestCases, ô D92)`.
  - Phân tách trách nhiệm kiến trúc: Component hiển thị (Presentation) tuyệt đối KHÔNG được gọi trực tiếp `apiClient` (`ARCHITECTURE.md §2`), mà chỉ giải quyết payload và phát sự kiện `chat:feedback-selected` lên EventBus cho `ChatEngine` điều phối — `(sheet TDD_TestCases, ô D92, K92)`.
  - Nhấp chuột ra ngoài vùng `.chat__feedback` không phát sinh sự kiện gì và không gây ra ngoại lệ — `(sheet TDD_TestCases, ô E92, F92)`.
- **Trích xuất thông tin đánh giá trong MessageEntity**:
  - Thuộc tính getter `feedback` đọc từ cấu trúc `metadata.feedback` được lưu trữ trong tin nhắn — `(sheet TDD_TestCases, ô C93, D93)`.
  - Chuyển đổi tên trường: Ánh xạ trường `"type"` từ API backend thành trường `"feedbackType"` trong cấu trúc dữ liệu nội bộ của ứng dụng — `(sheet TDD_TestCases, ô D93, F93)`.
  - Trả về `null` nếu tin nhắn thiếu `metadata` hoặc trường `rating === null` (chưa từng được đánh giá) — `(sheet TDD_TestCases, ô D93, F93)`.
- **Giao thức gọi API gửi đánh giá (`chat-client.js`)**:
  - Phương thức `sendFeedback()` thực hiện HTTP POST tới đường dẫn `/chat/interaction/feedback` — `(sheet TDD_TestCases, ô C94, F94)`.
  - Payload JSON gửi lên bắt buộc gồm 5 trường: `{message_id, user_id, rating, feedback_type, comment}` — `(sheet TDD_TestCases, ô D94, F94)`.
  - Trả nguyên vẹn đối tượng response từ backend gồm `status` và `message` — `(sheet TDD_TestCases, ô F94)`.
- **Quy trình điều phối gửi đánh giá trong ChatEngine**:
  - Đăng ký lắng nghe sự kiện `chat:feedback-selected`, lấy thông tin `userId` từ cấu hình hệ thống và gọi `chatClient.sendFeedback()` — `(sheet TDD_TestCases, ô D95, F95)`.
  - Nếu gửi thành công: Phát sự kiện `chat:feedback-sent` kèm thông điệp trả về từ server: `{messageId, rating, feedbackType, message}` — `(sheet TDD_TestCases, ô D95, F95)`.
  - Nếu gửi thất bại: Phát sự kiện `app:error` với mã lỗi `FEEDBACK_FAILED`, và tuyệt đối KHÔNG phát sự kiện `chat:feedback-sent` — `(sheet TDD_TestCases, ô D95, F95)`.
- **Phân định hiển thị nút "Thử lại" trên Toast theo loại trạng thái**:
  - **Sửa lỗi logic quan trọng**: Nút "Thử lại" (`data-action="toast-retry"`) CHỈ ĐƯỢC PHÉP xuất hiện khi Toast có `type === "error"`; đối với các loại Toast `type === "success"`, `warning`, `info` tuyệt đối KHÔNG được chèn nút "Thử lại" (trước đó hàm `buildMarkup()` bị lỗi luôn chèn nút này cho mọi loại toast) — `(sheet TDD_TestCases, ô C96, D96, F96)`.
  - Đăng ký sự kiện thành công: Khi nhận sự kiện `chat:feedback-sent`, hiển thị Toast dạng `type="success"` với thông điệp nhận từ payload, hoặc hiển thị thông điệp mặc định `"Đã ghi nhận đánh giá."` nếu payload thiếu thông điệp — `(sheet TDD_TestCases, ô D96, F96)`.

---

### sheet TDD_TestCases phần 5/5
- Quy tắc cấu trúc markup của Toast component: Nút "Thử lại" (`data-action="toast-retry"`) chỉ được phép xuất hiện đối với thông báo lỗi (`type="error"`), không được phép hiển thị cho các loại thông báo khác như `type="success"`, `type="warning"`, `type="info"` — `buildMarkup() trước đó LUÔN chèn nút Thử lại bất kể type, sai lệch so với COMPONENT_CONTRACT.md mục 3.5 gốc (chỉ đúng cho luồng error/retry của Task 5)` — `(sheet TDD_TestCases, ô I96)`.
- Tiêu chuẩn tuân thủ hợp đồng component (Contract Adherence): Mọi cài đặt DOM/markup trong UI component phải tuân thủ nghiêm ngặt theo hợp đồng component gốc (`COMPONENT_CONTRACT.md mục 3.5`), việc tự ý thêm nút điều khiển ngoài đặc tả là vi phạm hợp đồng và phải được coi là bug cần sửa — `(sheet TDD_TestCases, ô I96, K96)`.
- Tiêu chuẩn quản lý phạm vi thay đổi giữa các Task: Cơ chế retry của nút "Thử lại" ban đầu chỉ thiết kế riêng cho luồng xử lý lỗi của Task 5, khi thực hiện Task 8 (Feedback) phải sửa chữa để không áp dụng tràn lan cho các luồng thành công khác — `(sheet TDD_TestCases, ô I96, J96)`.
- Tiêu chuẩn nghiệm thu kiểm thử (Acceptance Criteria): Testcase kiểm tra sửa lỗi Toast markup phải đạt trạng thái test là `Pass` và trạng thái xử lý của lập trình viên là `Done` — `(sheet TDD_TestCases, ô G96, H96)`.

## Biểu mẫu, cột, trường, ID

### sheet TDD_TestCases phần 1/5
### Cấu trúc các cột của bảng kiểm thử (TDD_TestCases)
- **Cột A (ID issues)**: Số thứ tự / ID định danh vấn đề kỹ thuật (`1.0` đến `26.0`).
- **Cột B (ID testcase)**: Mã định danh test case:
  - Happy Path: `HP_01`, `HP_02`, `HP_03`, `HP_04`, `HP_05`, `HP_06`.
  - Edge Cases: `EC_01`, `EC_02`, `EC_03`, `EC_04`, `EC_05`, `EC_06`.
  - Backend Unit Test Specs: `UT_01`, `UT_02`, `UT_03`, `UT_04`, `UT_05`, `UT_06`, `UT_07`.
  - Frontend Widget Unit Test Specs: `UT_08`, `UT_09`, `UT_10`, `UT_11`, `UT_12`, `UT_13`, `UT_14`.
- **Cột C (Name)**: Tên tiêu đề trường hợp kiểm thử hoặc tên hàm/module cần test.
- **Cột D (Summary)**: Tóm tắt mục tiêu kiểm thử.
- **Cột E (Step)**: Các bước tiến hành (chuỗi hành động hoặc mã gọi hàm).
- **Cột F (Expected results)**: Kết quả mong đợi chi tiết.
- **Cột G (Trạng thái test)**: Dropdown danh sách gồm: `Pass`, `Fail`, `Not run`. Tại phần 1/5, các dòng từ 25 đến 30 có giá trị thật là `Pass`, các dòng trước đó để trống.
- **Cột H (Trạng thái dev xử lý)**: Tiến độ xử lý của kỹ sư phát triển. Các dòng từ 25 đến 30 có giá trị thật là `Done`.
- **Cột I (Ghi chú)**: Ghi chú tham chiếu kiến trúc, node xử lý hoặc tài liệu đối chiếu (`ARCHITECTURE.md`, `DoD`, `Use-case`, `LangGraph`).
- **Cột J (Use-Case Reference (ID))**: Mã tham chiếu ca sử dụng (giá trị thật: `WBS Task 1/2 (Widget Shell)`).
- **Cột K (Acceptance Criteria Ref)**: Tiêu chí chấp nhận tham chiếu (giá trị thật: `N/A (infra/UI khung, không có AC/User Story trực tiếp)`).

---

### sheet TDD_TestCases phần 2/5
### Cấu trúc các cột của bảng kiểm thử (TDD_TestCases)
- **Cột A (ID issues)**: Số thứ tự / ID định danh vấn đề kỹ thuật (`26.0` đến `46.0`).
- **Cột B (ID testcase)**: Mã định danh test case:
  - Task 1: `UT_14`, `EC_07`, `EC_08`.
  - Task 2: `UT_22`, `UT_23`, `UT_24`, `EC_10`, `EC_11`, `UT_25`, `UT_26`, `UT_27`, `UT_28`, `EC_12`, `UT_15`, `UT_16`, `EC_09`, `UT_17`, `UT_18`, `UT_19`, `UT_20`, `UT_21`.
- **Cột C (Name)**: Tên tiêu đề trường hợp kiểm thử, quy tắc kiểm thử của hàm hoặc phương thức.
- **Cột D (Summary)**: Tóm tắt mục tiêu và tiêu chuẩn kỹ thuật cần đạt.
- **Cột E (Step)**: Các bước thực hiện bằng hàm / lệnh code kiểm thử.
- **Cột F (Expected results)**: Kết quả kỳ vọng chi tiết (giá trị trả về, class CSS, cờ không ném ngoại lệ).
- **Cột G (Trạng thái test)**: Toàn bộ các dòng từ dòng 31 đến dòng 51 trong phần này đều có giá trị thật là `Pass`.
- **Cột H (Trạng thái dev xử lý)**: Toàn bộ các dòng từ dòng 31 đến dòng 51 trong phần này đều có giá trị thật là `Done`.
- **Cột I (Ghi chú)**: Ghi chú tham chiếu tài liệu:
  - `ARCHITECTURE.md §4` (EventBus).
  - `ARCHITECTURE.md §6` / `utils/storage.js` (Lưu trữ).
  - `WIDGET_EMBED.md mục 2` (Trạng thái, Markup).
  - `WIDGET_EMBED.md mục 3` (Cấu hình nhúng, Vị trí, Màu sắc, zIndex).
- **Cột J (Use-Case Reference (ID))**: Giá trị thật xuyên suốt toàn bộ các dòng là `WBS Task 1/2 (Widget Shell)`.
- **Cột K (Acceptance Criteria Ref)**: Giá trị thật xuyên suốt toàn bộ các dòng là `N/A (infra/UI khung, không có AC/User Story trực tiếp)`.

---

### sheet TDD_TestCases phần 3/5
### Cấu trúc các cột của sheet TDD_TestCases
- **Cột A (ID issues)**: Số định danh issue kiểm thử, từ `46.0` đến `66.0`.
- **Cột B (ID testcase)**:
  - Task 1/2 hoàn thiện: `UT_21`.
  - Task 3: `UT_29-32`, `EC_13-14`, `UT_33-35`, `UT_36-38`, `UT_39-43`, `EC_15-16`, `UT_44-45`, `EC_17`, `UT_46-47`, `EC_18`, `UT_48-50`, `EC_19-20`, `UT_51-56`, `EC_21-22`, `UT_57-58`.
  - Task 4: `UT_59-61`, `UT_62`, `EC_23`, `UT_63-65`, `EC_24-26`, `UT_66-68`, `UT_69-70`, `EC_28`, `UT_73-74`, `UT_75-76`, `EC_29`, `EC_30`.
  - Task 5: `UT_79-80`, `UT_87-89`, `EC_37-40`, `UT_90-91`.
- **Cột C (Name)**: Tên định danh file, hàm và mục tiêu kiểm thử.
- **Cột D (Summary)**: Tóm tắt yêu cầu kiểm thử và tiêu chuẩn kỹ thuật cần đạt.
- **Cột E (Step)**: Các bước gọi hàm, mock dữ liệu và điều kiện kiểm thử.
- **Cột F (Expected results)**: Kết quả kỳ vọng chi tiết (trả về giá trị, class CSS, cờ trạng thái, không throw lỗi).
- **Cột G (Trạng thái test)**: Danh sách dropdown chọn một trong ba giá trị `"Pass,Fail,Not run"`. Toàn bộ các dòng từ dòng 52 đến dòng 74 đều có giá trị thật là `Pass`.
- **Cột H (Trạng thái dev xử lý)**: Toàn bộ các dòng từ dòng 52 đến dòng 74 đều có giá trị thật là `Done`.
- **Cột I (Ghi chú)**: Ghi chú tham chiếu kiến trúc và xuất xứ bài test:
  - `COMPONENT_CONTRACT.md mục 3.6` (WidgetShell markup).
  - `ARCHITECTURE.md §3.1` (BaseApiClient, ChatClient).
  - `API_SPEC.md §2` (History API).
  - `ARCHITECTURE.md §3` (BaseEntity contract).
  - `API_SPEC.md mục 1` (MessageEntity).
  - `ARCHITECTURE.md §1 (utils/data-format.js)` (Timestamp).
  - `fe-web-security` (Chống XSS DOM helpers).
  - `CHATBOT_BEHAVIOR.md mục 1/6` (ChatEngine load history).
  - `COMPONENT_CONTRACT.md mục 3.1` (MessageRenderer).
  - `WBS Task 3` (Container bổ sung).
  - `CHATBOT_BEHAVIOR.md mục 8` (Throttle và cuộn 2 chiều).
  - `API_SPEC.md §4` (Service 4 Context API).
  - `WBS Task 4` (Scroll bounds).
  - `Phát hiện qua Playwright smoke-test thật — xem NhatKyThayDoi` (Bug autoScrolling).
  - `CHATBOT_BEHAVIOR.md mục 2/7` (Send user message và retry).
  - `WBS Task 5` (Wiring input & Toast area).
- **Cột J (Use-Case Reference (ID))**: Giá trị thật gồm `WBS Task 1/2 (Widget Shell)`, `WBS Task 3`, `WBS Task 4`, `WBS Task 5`.
- **Cột K (Acceptance Criteria Ref)**:
  - Task 1/2: `N/A (infra/UI khung, không có AC/User Story trực tiếp)`.
  - Task 3: `API_SPEC.md §2; CHATBOT_BEHAVIOR.md mục 1/6`.
  - Task 4: `API_SPEC.md §4; CHATBOT_BEHAVIOR.md mục 8`.
  - Task 5: `API_SPEC.md §1; CHATBOT_BEHAVIOR.md mục 2/5/7; COMPONENT_CONTRACT.md mục 3.1/3.4/3.5`.

---

### sheet TDD_TestCases phần 4/5
### 1. Cấu trúc bảng tính kiểm thử `TDD_TestCases`
- **Tên sheet**: `TDD_TestCases`
- **Vùng dữ liệu**: A1:Z96 (trong đó phần 4/5 khảo sát dải B75:K96).
- **Cấu trúc 11 cột chức năng**:
  - Cột A (`ID issues`): Mã định danh vấn đề hoặc số thứ tự kiểm thử cấp cao (kiểu số thực, ví dụ: `67.0`, `68.0`, ... `86.0`), hoặc chứa tiêu đề phân nhóm kịch bản (ví dụ ô A81).
  - Cột B (`ID testcase`): Mã kịch bản kiểm thử đơn vị (UT - Unit Test) và mã ca kiểm thử biên/biến thể (EC - Equivalence/Edge Case), ví dụ: `UT_92-94,EC_41`, `UT_95,EC_42-43`, `UT_98-100,EC_45`, `UT_126-128`, v.v.
  - Cột C (`Name`): Tên file mã nguồn, tên phương thức và mô tả tóm tắt hành vi kiểm thử.
  - Cột D (`Summary`): Mục tiêu kiểm thử, các yêu cầu đảm bảo chất lượng và phạm vi bao phủ.
  - Cột E (`Step`): Điều kiện đầu vào, các bước thực thi, tham số truyền vào và phương pháp giả lập (mocking).
  - Cột F (`Expected results`): Kết quả kỳ vọng chi tiết về DOM, EventBus, giá trị trả về hoặc ngoại lệ.
  - Cột G (`Trạng thái test`): Cột ô chọn Dropdown validation với danh sách giá trị `"Pass,Fail,Not run"`. Trong phạm vi phần này, toàn bộ các dòng kiểm thử đều đạt trạng thái `Pass`.
  - Cột H (`Trạng thái dev xử lý`): Tiến độ phát triển của kỹ sư phần mềm, toàn bộ đạt giá trị `Done`.
  - Cột I (`Ghi chú`): Tham chiếu tiêu chuẩn bảo mật, ghi chú ngoại lệ, tài liệu liên quan hoặc các ghi chú phát hiện lỗi thực tế.
  - Cột J (`Use-Case Reference`): Mã nhiệm vụ công việc theo WBS (gồm `WBS Task 5`, `WBS Task 6`, `WBS Task 8`).
  - Cột K (`Acceptance Criteria Ref`): Mã tham chiếu các điều kiện chấp nhận từ các tài liệu đặc tả kỹ thuật gốc (`API_SPEC.md`, `CHATBOT_BEHAVIOR.md`, `COMPONENT_CONTRACT.md`, `CUSTOM_VIEW_SPEC.md`, `ARCHITECTURE.md`).

### 2. Danh sách các trường dữ liệu và Entity chi tiết
- **Thực thể CustomFormEntity**:
  - `orchestrator_id` (string, bắt buộc): Định danh luồng điều phối của AI engine.
  - `current_step` (string, bắt buộc): Bước hiện tại của kịch bản biểu mẫu.
  - `next_step` (string): Bước kế tiếp; nếu mang giá trị `"END"` thì `isFinalStep = true`.
  - `title` (string): Tiêu đề của form, mặc định `"Untitled Form"` nếu thiếu.
  - `description` (string): Mô tả hướng dẫn điền form.
  - `fields` (array): Danh sách các định nghĩa trường nhập liệu.
  - `actions` (array): Danh sách các nút hành động; nếu null tự tạo nút `"Gửi"`.
  - `user_input` (object): Đối tượng lưu trữ các giá trị người dùng đã nhập.
- **Trường nhập liệu (Field Definition)**:
  - `input_name` (string): Khóa định danh của trường.
  - `input_type` (string): Một trong 24 loại input HTML5 (text, select, radio, checkbox, file, hidden, ...).
  - `label` (string): Nhãn hiển thị của trường.
  - `value` (any): Giá trị mặc định hoặc giá trị cấu hình (đối với trường hidden).
  - `group_id` (string/number): Mã nhóm để gộp các trường liên tiếp vào chung 1 thẻ `<fieldset>`.
  - `required` (boolean): Cờ bắt buộc nhập dữ liệu.
  - `min` / `max` (number): Ngưỡng giá trị nhỏ nhất và lớn nhất cho trường kiểu số.
  - `options` (array): Danh sách các tùy chọn `{label, value}` cho select, radio, checkbox.
- **Dữ liệu đánh giá phản hồi (Feedback Payload)**:
  - `message_id` / `messageId` (string): Mã định danh tin nhắn AI được đánh giá.
  - `user_id` / `userId` (string): Mã định danh người dùng gửi đánh giá.
  - `rating` (integer): Điểm số đánh giá từ 1 đến 5 sao.
  - `feedback_type` / `feedbackType` (string): Phân loại đánh giá, nhận giá trị `"like"` hoặc `"dislike"`.
  - `comment` (string, tùy chọn): Ý kiến đóng góp chi tiết của người dùng.
- **Các thành phần DOM, CSS và Thuộc tính Data**:
  - `data-component="custom-input-form"`, `data-component="custom-output-form"`.
  - `class="locked"` (áp dụng cho CustomOutputForm để khóa toàn bộ input).
  - `class="chat__mermaid"` (phần tử div bọc SVG render từ Mermaid).
  - `class="chat__star--filled"` (áp dụng cho các ngôi sao được chấm điểm).
  - `data-action="toast-retry"` (nút thử lại trên Toast lỗi).
  - `data-message-id` (gắn trên khối control feedback).
  - `aria-pressed="true" / "false"` (thuộc tính trợ năng cho nút like/dislike).
  - `role="alert"` (thuộc tính trợ năng cho Toast thông báo lỗi).

---

### sheet TDD_TestCases phần 5/5
- Bảng testcase gồm các cột (dòng 96):
  - Cột G (`Trạng thái test`): Ô chọn từ danh sách kiểm thực (dropdown validation) gồm các giá trị `"Pass,Fail,Not run"`. Giá trị thực tế: `Pass`.
  - Cột H (`Trạng thái dev xử lý`): Ô nhập văn bản tự do ghi nhận tiến độ dev. Giá trị thực tế: `Done`.
  - Cột I (`Ghi chú`): Ô nhập văn bản tự do ghi chú lý do sửa lỗi, lịch sử bug và sai lệch hợp đồng component. Giá trị thực tế: `Sửa bug: buildMarkup() trước đó LUÔN chèn nút Thử lại bất kể type, sai lệch so với COMPONENT_CONTRACT.md mục 3.5 gốc (chỉ đúng cho luồng error/retry của Task 5).`.
  - Cột J (`Use-Case Reference (ID)`): Ô nhập mã định danh WBS Task hoặc Use-Case liên kết. Giá trị thực tế: `WBS Task 8`.
  - Cột K (`Acceptance Criteria Ref`): Ô nhập tham chiếu tiêu chí chấp nhận / tài liệu hợp đồng component. Giá trị thực tế: `COMPONENT_CONTRACT.md mục 3.5`.
  - *(Kế thừa dòng 96 từ c038)*: Cột A (`ID issues` = `86.0`), Cột B (`ID testcase` = `UT_135-136,EC_57-58`), Cột C (`Name`), Cột D (`Summary`), Cột E (`Step`), Cột F (`Expected results`).

## Liên kết

### sheet TDD_TestCases phần 1/5
- **Sheet `TDD-TestScenario`**: Các mã `HP_01` -> `HP_06` và `EC_01` -> `EC_06` khớp chính xác với cột Test Case ID trong các kịch bản của sheet `TDD-TestScenario`.
- **Đặc tả Ca sử dụng & Trình tự**:
  - Ghi chú ô I5 trỏ tới `Transaction 3 trong Sequence Diagram`.
  - Ghi chú ô I10 trỏ tới `luồng ngoại lệ Bước 1.5 trong Use-case`.
  - Ghi chú ô I13 trỏ tới `luồng ngoại lệ Bước 1-3.8 trong Use-case`.
- **Tài liệu Kiến trúc `ARCHITECTURE.md`**:
  - Mục §3.2 quy định thiết kế `BaseComponent`, cơ chế kiểm tra `new.target` và các method trừu tượng (`init`, `render`, `destroy`).
  - Mục §4 quy định thiết kế hệ thống sự kiện `EventBus` (Pub/Sub).
- **Hệ thống lưu trữ & Checkpointing**:
  - Liên kết kỹ thuật giữa `AgentState`, `memory_handler`, `DB Adapter` với cơ sở dữ liệu `MongoDB`/`Postgres` và bộ nhớ đệm `Redis`.

---

### sheet TDD_TestCases phần 2/5
- **Nối tiếp với phần 1/5 (`c035`)**: Dòng 31 hoàn thiện kết quả kiểm thử (các cột F, G, H, I, J, K) cho test case `UT_14` (`EventBus.off()`) đã được bắt đầu ở cuối file `c035`.
- **Chuyển tiếp sang phần 3/5 (`c037`)**: Dòng 52 bắt đầu test case `UT_21` (`WidgetShell.buildMarkup(): chèn đúng title/subtitle`) từ cột A đến D, các cột E52 trở đi được trình bày tiếp trong file `c037`.
- **Sheet `TDD-TestScenario`**: Các mã test case `UT_15`, `UT_19`, `UT_20` tại các dòng A45, A50, A51 liên kết trực tiếp với các bước kiểm thử của kịch bản Task 2 (WidgetShell UI khung) trong sheet `TDD-TestScenario` (cột C ô 73, 74, 75, 76).
- **Tài liệu Kiến trúc & Đặc tả**:
  - `ARCHITECTURE.md §4`: Quy định thiết kế `EventBus`.
  - `ARCHITECTURE.md §6`: Quy định wrapper tiện ích `utils/storage.js`.
  - `WIDGET_EMBED.md mục 2`: Đặc tả cấu trúc markup và trạng thái thu gọn/mở rộng của widget.
  - `WIDGET_EMBED.md mục 3`: Đặc tả tham số cấu hình nhúng (vị trí góc màn hình, theme color mặc định `#4F46E5`, zIndex mặc định `999999`).

---

### sheet TDD_TestCases phần 3/5
- **Nối tiếp từ phần 2/5 (`c036`)**: Dòng 52 hoàn thiện các cột từ E52 đến K52 cho test case `UT_21` (`WidgetShell.buildMarkup()`) đã mở đầu từ cuối file `c036`.
- **Chuyển tiếp sang phần 4/5 (`c038`)**: Dòng 75 bắt đầu ô A75 (`66.0`) tại cuối file này, các cột từ B75 đến K75 được mô tả chi tiết tại đầu file `c038`.
- **Sheet `TDD-TestScenario`**: Các test case từ UT_29 đến UT_91 tương ứng với các bước xác thực của Task 3, Task 4, Task 5 trong kịch bản kiểm thử TDD.
- **Tài liệu Kiến trúc & Đặc tả**:
  - `ARCHITECTURE.md §1, §3, §3.1`: Cấu trúc BaseApiClient, ChatClient, BaseEntity và tiện ích format.
  - `API_SPEC.md §1, §2, §4`: Đặc tả giao thức API gửi tin nhắn, lấy lịch sử hội thoại và lấy bối cảnh cuộn (Service 4).
  - `CHATBOT_BEHAVIOR.md mục 1, 2, 5, 6, 7, 8`: Hành vi mở popup, gửi nhận tin, hiển thị loading, bắt lỗi retry và quy luật cuộn trang 2 chiều.
  - `COMPONENT_CONTRACT.md mục 3.1, 3.4, 3.5, 3.6`: Hợp đồng giao diện của MessageRenderer, Loading, Toast và WidgetShell.
  - `NhatKyThayDoi`: Ghi nhận phát hiện lỗi thực tế của cờ `autoScrolling` qua công cụ kiểm thử tự động Playwright smoke-test.

---

### sheet TDD_TestCases phần 4/5
- **Nối tiếp từ phần 3/5 (`c037`)**: Hoàn thiện dòng 75 (ô A75 = `66.0` nằm ở cuối c037, các ô từ B75 đến K75 nằm ở đầu phần c038 này thuộc WBS Task 5).
- **Chuyển tiếp sang phần 5/5 (`c039`)**: Dòng 96 ở phần này bị thiếu ô I96; nội dung ô I96 được ghi nhận tại c039 giải thích nguyên nhân sửa lỗi: hàm `buildMarkup()` trước đó luôn chèn nút "Thử lại" cho mọi loại toast, cần sửa để chỉ hiển thị cho toast lỗi (`type="error"`).
- **Tài liệu Đặc tả Giao thức & API**:
  - `API_SPEC.md §1 Case 2`: Đặc tả cấu trúc JSON của CustomForm khi AI yêu cầu cung cấp thêm thông tin.
  - `API_SPEC.md §1`: Quy định định dạng chuỗi JSON khi gửi form lên backend (đã cập nhật sau khi phát hiện backend trả lỗi HTTP 422 nếu gửi object thô).
  - `API_SPEC.md §2`: Đặc tả cấu trúc lịch sử hội thoại và trích xuất `metadata.feedback`.
  - `API_SPEC.md §5`: Đặc tả giao thức API gửi phản hồi đánh giá `POST /chat/interaction/feedback`.
- **Tài liệu Hành vi Chatbot & Hợp đồng Thành phần Giao diện**:
  - `CHATBOT_BEHAVIOR.md mục 2`: Hành vi hiển thị bong bóng chat và cơ chế Optimistic UI.
  - `CHATBOT_BEHAVIOR.md mục 5`: Hành vi và chu kỳ hiển thị của Typing indicator (Loading).
  - `CHATBOT_BEHAVIOR.md mục 7`: Cơ chế hiển thị thông báo lỗi Toast và vòng lặp Retry.
  - `COMPONENT_CONTRACT.md mục 3.1`: Cấu trúc DOM, quy chuẩn CSS và khối điều khiển feedback của MessageRenderer.
  - `COMPONENT_CONTRACT.md mục 3.2`: Hợp đồng giao diện biểu mẫu nhập liệu động CustomInputForm.
  - `COMPONENT_CONTRACT.md mục 3.3`: Hợp đồng giao diện biểu mẫu kết quả chỉ đọc CustomOutputForm.
  - `COMPONENT_CONTRACT.md mục 3.4`: Cấu trúc HTML và hiệu ứng của Loading component.
  - `COMPONENT_CONTRACT.md mục 3.5`: Hợp đồng thành phần Toast, phân biệt rõ cấu trúc giữa toast lỗi và toast thành công.
  - `CUSTOM_VIEW_SPEC.md (toàn bộ, đặc biệt §2, §3, §5(b), §7, §8)`: Đặc tả toàn diện về CustomForm, 24 loại input_type, nguyên tắc validation phía client và quy chuẩn gộp dữ liệu.
- **Tài liệu Kiến trúc & Tiêu chuẩn Bảo mật**:
  - `ARCHITECTURE.md §2`: Nguyên tắc phân tầng kiến trúc — các Presentation Component tuyệt đối không được gọi trực tiếp `apiClient` mà phải thông qua EventBus để ChatEngine điều phối.
  - `ARCHITECTURE.md §7`: Kiến trúc xử lý luồng biểu mẫu động (CustomForm workflow).
  - `WIDGET_EMBED.md mục 5`: Tiêu chuẩn nhúng widget và cơ chế tải thư viện CDN độc lập.
  - `fe-web-security`: Tiêu chuẩn an toàn thông tin chống tấn công XSS trên giao diện web.
- **Kế hoạch thực hiện WBS**:
  - `WBS Task 5`: Gửi tin nhắn và hiển thị phản hồi AI.
  - `WBS Task 6`: Biểu mẫu động CustomForm (Case 2).
  - `WBS Task 8`: Đánh giá phản hồi chất lượng AI (Feedback).

---

### sheet TDD_TestCases phần 5/5
- Liên kết WBS Task: Tham chiếu đến `WBS Task 8` (Đánh giá phản hồi AI - Feedback) qua ô J96.
- Liên kết tài liệu kỹ thuật: Tham chiếu trực tiếp đến `COMPONENT_CONTRACT.md mục 3.5` (Hợp đồng component cho Toast UI) qua ô K96 và I96.
- Liên kết với Task tiền nhiệm: Liên kết hồi quy với `Task 5` (luồng error/retry của chức năng gửi tin nhắn và hiển thị phản hồi AI) qua ô I96.
- Liên kết dữ liệu trong sheet: Dòng 96 là sự tiếp nối dữ liệu từ phần 4/5 (`c038.md`, chứa các ô A96:F96) ghép với phần 5/5 (`c039.md`, chứa các ô G96:K96).

## Chỗ chưa rõ

### sheet TDD_TestCases phần 1/5
- **Hình ảnh đi kèm**: Không có hình ảnh nào trong phần này (đúng với ghi chú của file gốc).
- **Chưa rõ & chưa kiểm chứng trong tài liệu gốc**:
  - **Lỗi sao chép văn bản tại ô F8 (HP_06)**: Cột Kết quả mong đợi (F8) bị chép y nguyên nội dung của cột Step (E8): *"1. Đang ở bước nhập Form, gõ: "Hướng dẫn tôi cách viết". 2. Nhận phản hồi và quay lại tiếp tục."* thay vì mô tả kết quả mong đợi của hệ thống (ví dụ: Supervisor ngắt luồng hiển thị hướng dẫn và khôi phục form như mô tả bên sheet TestScenario).
  - **Lỗi sao chép văn bản tại ô F18 (UT_02)**: Cột Kết quả mong đợi (F18) bị chép y nguyên nội dung của cột Step (E18): *"Input content_type = 'video'."* thay vì nêu rõ JSON Schema mong đợi được trả ra từ `Node-NeededForm`.
  - **Số lượng method trừu tượng tại UT_10**: Tên test case tại ô C27 ghi *"Lớp con override đủ 4 method hoạt động đúng"*, nhưng phần Step tại ô E27 chỉ liệt kê 3 method: *"Gọi init/render/destroy trên lớp con ĐÃ override đủ"*. Tài liệu không nêu rõ method thứ 4 là gì.
  - **Các cột để trống từ dòng 3 đến 23**: Các cột G (Trạng thái test), H (Trạng thái dev xử lý), J (Use-Case Reference), K (Acceptance Criteria Ref) hoàn toàn để trống đối với toàn bộ các mục Happy Path, Edge Cases và Backend Unit Test Specs.
  - **Dòng 31 (UT_14) bị cắt ngang**: Dòng 31 chỉ có nội dung từ cột A đến cột E trong phần 1/5 này, các cột F, G, H, I, J, K nằm ở phần tiếp theo (sheet TDD_TestCases phần 2/5 - file c036).

### sheet TDD_TestCases phần 2/5
- **Hình ảnh đi kèm**: Không có hình ảnh nào trong phần này (đúng với ghi chú của file gốc).
- **Chưa rõ & chưa kiểm chứng trong tài liệu gốc**:
  - **Sự phân mảnh dòng giữa các phần của sheet**:
    - Dòng 31 bị chia cắt: phần đầu (cột A:E) ở `c035`, phần sau (cột F:K) ở `c036`.
    - Dòng 52 bị chia cắt: phần đầu (cột A:D) ở cuối `c036`, phần sau (cột E:K) nằm ở đầu file tiếp theo `c037`.
  - **Trùng lặp mã ID test case (`UT_15`)**: Mã `UT_15` xuất hiện tại dòng 45 (dành cho `WidgetShell.resolveInitialState()`) bị trùng lặp hoàn toàn với mã `UT_15` tại dòng 19 của sheet (dành cho `State Persistence Save` ở phần Backend Unit Test Specs).
  - **Biến kiểm thử `handlerLaHoan` tại ô E32**: Tài liệu gốc ghi chuỗi `handlerLaHoan` làm tên hàm handler giả lập, có thể là viết tắt của "handler lạ hoắc" hoặc một định danh chưa được chuẩn hóa bằng tiếng Anh.
  - **Cú pháp đối số tại ô E43**: Ô E43 ghi `resolveConfig({themeColor A}, {themeColor B})` là dạng ghi chú giả mã (pseudocode), không phải cú pháp Javascript hợp lệ chuẩn xác.

### sheet TDD_TestCases phần 3/5
- **Hình ảnh đi kèm**: Không có hình ảnh nào trong phần này (đúng với ghi chú của file gốc).
- **Chưa rõ & chưa kiểm chứng trong tài liệu gốc**:
  - **Dòng bị cắt ngang**: Dòng 52 bị chia đôi giữa `c036` và `c037`; dòng 75 bị chia đôi giữa `c037` (chỉ có A75) và `c038` (từ B75 trở đi).
  - **Độ nhảy cóc trong đánh số mã test case**:
    - Mã EC tại Task 4 nhảy từ `EC_26` (dòng 66) sang `EC_28` (dòng 68), khuyết mã `EC_27`.
    - Mã UT tại Task 4 nhảy từ `UT_70` (dòng 68) sang `UT_73` (dòng 69), khuyết mã `UT_71` và `UT_72`.
  - **Công thức tính thời gian cuộn**: Ô F61 ghi "scroll duration đúng công thức, giới hạn tối đa 2000ms" nhưng không nêu công thức toán học cụ thể ngay tại ô (phải tham chiếu ngầm qua `COMPONENT_CONTRACT.md mục 3.1`).

### sheet TDD_TestCases phần 4/5
- **Hình ảnh đi kèm**: Không có hình ảnh nào trong phần này (đúng với ghi chú `(không có ảnh)` của file nguồn).
- **Hiện tượng ngắt dòng và thiếu ô dữ liệu giữa các phần**:
  - Dòng 75 bị chia cắt: Ô A75 (`66.0`) nằm ở cuối file `c037.md`, trong khi các ô từ B75 đến K75 nằm ở đầu file `c038.md`.
  - Dòng 96 bị khuyết ô I96 trong file `c038.md`. Ô này xuất hiện ở file `c039.md` với nội dung giải thích lỗi hồi quy của nút "Thử lại" trên Toast component.
- **Thiếu dòng tiêu đề phân nhóm WBS Task 8**:
  - Task 6 có dòng tiêu đề phân nhóm rõ ràng tại ô A81 (`IX. Unit Test Specs — Frontend (Widget) — Task 6...`). Tuy nhiên sau khi kết thúc Task 6 tại dòng 89, dòng 90 chuyển ngay sang WBS Task 8 với số thứ tự `80.0` mà không có dòng tiêu đề phân nhóm dạng `X. Unit Test Specs...`.
- **Chi tiết danh sách 24 input_type (chưa kiểm chứng trong phạm vi sheet)**:
  - Cả tiêu đề A81 và nội dung ô C85 đều đề cập đến việc phân phối "24 input_type", nhưng trong phạm vi sheet `TDD_TestCases` chỉ liệt kê các nhóm đại diện kiểm thử (`text-like`, `select`, `radio`, `checkbox`, `file`, `hidden`, `type không xác định`) mà không ghi đủ danh sách chi tiết 24 loại input cụ thể (cần tra cứu đối chiếu sang tài liệu `CUSTOM_VIEW_SPEC.md §3/§8`).
- **Thứ tự mã kiểm thử biên EC tại Task 8**:
  - Tại dòng 91 (B91) xuất hiện mã `EC_54b`, trong khi mã `EC_54` lại xuất hiện sau đó tại dòng 93 (B93: `UT_132,EC_54`). Điều này phản ánh mã kiểm thử `EC_54b` đã được chèn bổ sung trong quá trình tinh chỉnh kịch bản feedback.

### sheet TDD_TestCases phần 5/5
- Không xem được hình: Không có ảnh đi kèm trong phần này.
- Chưa kiểm chứng: Dải dropdown validation `G1:G8, G10:G15` trong metadata không bao phủ trực tiếp tới dòng 96 (ô G96); chưa kiểm chứng trên file Excel gốc liệu ô G96 có kế thừa Data Validation từ dải trên hay chỉ là ô nhập text tự do có giá trị `Pass`.
- Chưa kiểm chứng: Sheet `TDD_TestCases` có phạm vi vùng tới cột Z (`A1:Z96`), tuy nhiên phần 5/5 chỉ kết thúc ở cột K96. Các cột từ L96 đến Z96 không có dữ liệu trong file trích xuất (nhiều khả năng là các ô trống, chưa kiểm chứng ngoài file nguồn).
