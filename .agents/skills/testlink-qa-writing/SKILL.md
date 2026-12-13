---
name: testlink-qa-writing
description: Quy chuẩn viết, gộp gọn và rà soát Test Case Manual QA trên TestLink MCP — khớp 100% code FE/BE/i18n, thuần tiếng Việt nghiệp vụ, chuẩn HTML TestLink và bảo toàn trạng thái Pass.
---

# Quy Chuẩn Viết & Cập Nhật Test Case Trên TestLink MCP

Áp dụng mỗi khi tạo mới, gộp gọn, rà soát hoặc cập nhật Test Case trên TestLink MCP (hoặc tài liệu kịch bản kiểm thử thủ công đi kèm).

## Bước 1: Đối Chiếu Sự Thật (Theo Từng Pha Dự Án)
Tùy thời điểm viết Test Case, áp dụng đúng 1 trong 2 chế độ sau:

### Chế độ A — Viết TRƯỚC khi code (pha Thiết kế / ATDD / Gate 2, chưa có code)
1. **Nguồn sự thật:** đọc **Đặc tả hiện hành (`Active Source` / SRS)**, **Mockup/Wireframe**, từ điển thuật ngữ **`GLOSSARY.json`**, và kiểm tra các màn hình/component dùng chung **đã có sẵn** (nếu làm tính năng mở rộng trên nền cũ).
2. **Cách viết khi UI chưa chốt wording:** mô tả đúng luồng thao tác, điều kiện biên và ý nghĩa kết quả quan sát được (không tự bịa câu thông báo chi tiết hoặc tên nút chưa được duyệt).
3. **Đánh dấu rà lại:** ghi chú bắt buộc chạy lại **Chế độ B** ngay sau khi Dev code xong (trước khi bàn giao QA test).

### Chế độ B — Rà soát / Cập nhật SAU khi đã có code (trước bàn giao QA / Release)
1. **Đọc code Frontend + file ngôn ngữ (`locales/vi/*.json`) + logic Backend thật** đang chạy (ưu tiên code thật nếu có chỉnh sửa so với đặc tả cũ) để chốt đúng 100%:
   - Nhãn nút, tiêu đề cửa sổ, cột bảng, thẻ thống kê.
   - Quy tắc kiểm tra dữ liệu đầu vào (regex, `maxLength`, định dạng SĐT, cấp địa chỉ) và **đúng từng câu thông báo lỗi** hiển thị trên giao diện.
   - Hành vi phân tách lỗi (viền đỏ từng ô vs khung cảnh báo ngoài biểu mẫu) và trạng thái khóa/mở nút.
   - Nếu phát hiện i18n/UI bị lệch với logic validate (ví dụ câu báo ghi sai số ký tự tối đa), báo Dev và ghi chú rõ cho QA.

### Chung cho cả 2 chế độ
- **Kiểm tra trạng thái Test Plan hiện hành** (`testlink_list_plan_test_cases`) trước khi sửa hoặc đề xuất xóa để biết ca nào đã `Pass`, ca nào `Blocked` / `Not Run`.

## Bước 2: Thiết Kế Gọn — Không Chẻ Vụn, Không Trùng Chéo Task
1. **Gom theo luồng thao tác & biểu mẫu (không chẻ 1-1 từ bảng EP/BVA):**
   - Các kiểm tra hợp lệ trên cùng 1 biểu mẫu (SĐT, địa chỉ, ghi chú...) gom vào **1 Test Case** với các bước rõ ràng.
   - Gom luôn hành vi hiển thị lỗi (viền đỏ từng ô / khung cảnh báo ngoài biểu mẫu) cùng vào nhóm kiểm tra cửa sổ sửa, không tách thành thư mục riêng gây lặp.
   - Các điều kiện tiền kiểm dữ liệu đầu vào gom vào **1 Test Case** (1 bước kiểm nhóm vi phạm, 1 bước kiểm nhóm biên hợp lệ).
2. **Không copy-paste N màn hình cho tính năng dùng chung:**
   - Với component/tính năng dùng chung nhiều màn hình (Xuất Excel, Bộ lọc, Cột hiển thị...): giữ **bộ ca chi tiết tại 1 màn đại diện** + **1 ca kiểm tra nhanh trên các màn còn lại** + **các ca đặc thù riêng từng màn**.
3. **Chống trùng lặp & dính chéo task:**
   - Không đặt kịch bản của tính năng chưa release vào Suite của task đang test release (tránh `Blocked` oan).
   - Mỗi hành vi chỉ nằm ở đúng 1 nơi thuộc đúng task sở hữu.

## Bước 3: Ngôn Ngữ 100% Tiếng Việt Nghiệp Vụ (Dành Cho QA/Tester)
- **CẤM TUYỆT ĐỐI** đưa vào tiêu đề, mô tả, điều kiện hoặc bước test:
  - Tên file code, tên hàm, tên biến (`phoneValidator.ts`, `clearSelection`, `ExportExcelButton`...).
  - Biểu thức chính quy (`^9\d{9}$`), thuộc tính HTML (`maxLength=2000`, `pageSize`, `blur`).
  - Mã enum nội bộ (`ORDER_NOT_READY`, `JNT_OUT_OF_ZONE`, `CONFIG_ERROR`...) — hãy viết bằng đúng câu thông báo tiếng Việt thật mà QA nhìn thấy.
  - Thuật ngữ lập trình tiếng Anh (`Drawer`, `SSE`, `DB`, `BE`, `FE`, `DevTools`, `HTTP 500`, `inline`, `restart`, `Data-driven`, `Smoke-check`) — trừ khi đó là lệnh/tham số trong ca kiểm thử tích hợp dành cho QA kỹ thuật.
  - Mã đơn giả kiểu biến (`ORD-ERR-FORM`, `ORD-OUT-ZONE`, `JT-TRK-01`...) — dùng mô tả tự nhiên (*"1 đơn đang ở thẻ Lỗi"*, *"1 đơn bị lỗi ngoài vùng giao"*).
  - Từ mô tả máy móc gây hiểu nhầm (ví dụ: không viết *"Đồng bộ trạng thái cột..."* mà viết *"Bật cột X trên bảng ngoài thì popup Xuất Excel tự tích sẵn cột này"*).
- **Dùng tên màn hình tiếng Việt & ví dụ cột/giá trị thật trên giao diện:** viết *"màn Theo dõi hành trình đơn"* thay vì chỉ ghi *"MAN-06"*; nêu ví dụ cột thật (ví dụ `"Tên khách hàng"`, `"Số điện thoại"`, `"Địa chỉ"`) thay vì ghi chung chung *"một cột mở rộng"*.
- **Cấm văn phong dịch máy/kỹ thuật:** không viết *"Lazy Column"*, *"cột chưa nằm trong dữ liệu tải ban đầu"*, *"bảng tải ngắn"*, *"đồng bộ trạng thái"* — hãy viết trực tiếp điều mắt người dùng thấy (*"Bật thêm cột đang ẩn thì bảng tự tải đủ dữ liệu, không bị trống"*).

## Bước 4: Quy Chuẩn Định Dạng HTML Riêng Cho TestLink
TestLink render các ô bằng **HTML**, do đó bắt buộc tuân thủ:
1. **Độ dài tên Test Case:** luôn **`≤ 100` ký tự** (tránh lỗi `API_TESTCASE_NAME_LEN_EXCEEDED`).
2. **Tách dòng Step gọn, thẳng hàng 1-1:** nếu một Test Case có nhiều kịch bản/tình huống con (nhiều nhánh lỗi, nhiều điều kiện), tách mỗi tình huống thành **1 Step riêng (`step_number: 1, 2, 3...`)**.
3. **Không lặp nhãn đánh số thừa:** cột `#` đã tự đánh số `1, 2, 3...`, không viết thêm `Nhánh 1..5` hay `Kịch bản A..D` vào đầu dòng.
4. **Xuống dòng trong cùng 1 ô:** BẮT BUỘC dùng thẻ **`<br/>`** và dấu chấm tròn **`•`**; **CẤM dùng `\n` thuần** (sẽ bị dồn thành 1 cục chữ).
5. **Cấm thẻ `<code>` tô nền hồng** (gây cảm giác giống tên biến code).
6. **Cấm dùng ngoặc nhọn `<...>` làm placeholder hoặc dấu `<=`, `>=` thô:** trình duyệt sẽ nuốt mất chữ bên trong như thẻ HTML lỗi. Luôn đổi thành **`[mã đơn]`**, **`[mã vận đơn]`**, **`≤`**, **`≥`**.

## Bước 5: An Toàn Cập Nhật & Quét Kiểm Chứng Trước Khi Báo Xong
1. **Bảo toàn trạng thái `Pass`:** khi cập nhật nội dung Test Case đã gắn vào Test Plan, luôn truyền `version: 1` (sửa tại chỗ, không tạo version mới).
2. **Ca trùng không xóa được trên TestLink:** không sửa tên bằng tiền tố rối mắt; trả lại tên sạch rồi hướng dẫn gỡ khỏi Test Plan (hoặc đánh dấu `Obsolete` / tắt version trên web).
3. **Quét kiểm chứng sau cập nhật:** gọi `testlink_list_test_cases(..., details="full")` để chắc chắn:
   - `0` ca còn `\n` thuần trong `actions` / `expected_results`.
   - `0` ca còn ngoặc `<...>` bị trình duyệt nuốt chữ.
   - `0` ca còn thẻ `<code>`, mã giả `ORD-/JT-` hay tên biến/file code.
   - Xác nhận lại trên `testlink_list_plan_test_cases` rằng toàn bộ ca đã `Pass` trước đó vẫn giữ nguyên `exec_status: "p"`.
