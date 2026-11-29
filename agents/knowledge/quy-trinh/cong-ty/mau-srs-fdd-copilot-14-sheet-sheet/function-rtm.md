---
id: Design:cong-ty-mau-srs-fdd-copilot-function-rtm
kind: Design
title: Sheet Function_RTM trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet Function_RTM srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet Function_RTM của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet Function_RTM

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Function_RTM phần 1/3
- Quy tắc kiểm soát ma trận truy vết (RTM Governance): Mọi đơn vị chức năng từ WBS (No. 1.1 đến 4.1) đều phải có đường dẫn file code (`Code Reference`), file tài liệu đặc tả (`SRS Reference`), file Unit Test (`Unit Test Reference`), Integration Test (`Integration Test Reference`), trạng thái dòng đối soát git và sự xác nhận con người (`Yes/No`) cùng ngày ký duyệt — (sheet Function_RTM, các dòng 10–27).
- Tiêu chuẩn đặt tên và đồng bộ Test Case: File test thực tế được phép sử dụng tên mô tả thay cho ID cứng, nhưng phải đối soát và ghi chú rõ ràng vào ma trận RTM (ví dụ: `TDD_TestCases#29-33` kế hoạch gốc ghi `UT_22-24/EC_10-11`, file test thực tế dùng tên mô tả — đã sửa lại cho khớp code thật) — (sheet Function_RTM, ô O13, O14).
- Quy tắc Smoke Test cho Compose Root & Static Server: Với các file đóng vai trò Compose Root (`main.js`) hoặc server tĩnh nội bộ cho dev (`server.js`), cho phép thực hiện smoke-test thủ công qua server local, kết hợp kiểm thử tích hợp theo `TDD-TestScenario mục IV` thay cho unit test đơn lẻ — (sheet Function_RTM, ô O15, O16, P15, P16).
- Quy tắc bảo mật Web Frontend: Thao tác DOM xử lý text phải qua `dom-helpers.js` với hàm `escapeHtml()` để chống tấn công XSS theo tiêu chuẩn bảo mật frontend web (`fe-web-security`) — (sheet Function_RTM, ô G25, J25).
- Quy tắc tải lịch sử một lần (Idempotency của UI): `ChatEngine.loadHistory()` chỉ được kích hoạt duy nhất một lần khi sự kiện `widget:opened` phát ra — (sheet Function_RTM, ô G26).
- Quy trình quản lý rủi ro kỹ thuật: Tính năng lấy ngữ cảnh tin nhắn theo mốc (`ChatClient.getContext()`) phải được liên kết và theo dõi trực tiếp trong sổ đăng ký rủi ro `Risk_Register#RISK-02` — (sheet Function_RTM, ô T29).

### sheet Function_RTM phần 2/3
- Quy tắc Infinite Scroll 2 chiều và quản trị trạng thái cuộn: `ChatEngine.loadOlder()`, `loadNewer()`, `canFetch()` phải xử lý cơ chế throttle và quản lý cờ trạng thái `hasMoreOlder`/`hasMoreNewer`. `WidgetShell` phát hiện chạm ngưỡng qua `isNearTop()`/`isNearBottom()`. `MessageRenderer` dùng `prependOlder()`/`appendNewer()` để duy trì đúng vị trí cuộn mà không giật màn hình; đặc biệt phải xử lý chuẩn cờ `dataset.autoScrolling` để sửa lỗi thực tế phát hiện trong kiểm thử tự động Playwright — (sheet Function_RTM, các dòng 30–32).
- Tiêu chuẩn nạp Script ngoài (Third-party CDN Loading): Việc tải các thư viện CDN (`marked`, `mermaid.js`) phải thông qua `utils/script-loader.js` với tính chất nạp một lần duy nhất (idempotent), tuân thủ quyết định kiến trúc `ADR_Log#ADR-02` và ràng buộc kích thước gói <100KB gzip — (sheet Function_RTM, ô G36, J36, S36).
- Tiêu chuẩn phản hồi và trạng thái chờ tin nhắn: Bắt buộc dùng `Loading` (typing indicator) và `Toast` (hiển thị lỗi kèm nút "Thử lại") theo đúng contract chuẩn và hành vi quy định tại `CHATBOT_BEHAVIOR.md` — (sheet Function_RTM, các dòng 37–38).
- Quy chuẩn serialization dữ liệu CustomForm: Khi gửi dữ liệu form của người dùng lên server (Case 2), dữ liệu `input_form` phải được `JSON.stringify` (quy chuẩn được điều chỉnh và xác nhận sau khi phát hiện qua kiểm thử tích hợp thực tế) — (sheet Function_RTM, ô G47).
- Quy tắc bảo toàn trạng thái CustomForm đã hoàn thành: `CustomOutputForm` luôn ở trạng thái read-only tuyệt đối khi hiển thị lại form đã được người dùng điền và gửi trong quá khứ — (sheet Function_RTM, ô G49).
- Tiêu chuẩn đánh giá và phản hồi (Feedback Loop): Đánh giá của người dùng được lưu trữ trong `metadata.feedback` của `MessageEntity` và đồng bộ qua API `POST /chat/interaction/feedback`. Giao diện bubble AI tự áp dụng trạng thái rating (sao) và tương tác like/dislike tương ứng — (sheet Function_RTM, các dòng 51–53).

### sheet Function_RTM phần 3/3
- Quy tắc điều phối Feedback trong ChatEngine — `ChatEngine.sendFeedback() — orchestrate chat:feedback-selected -> API -> chat:feedback-sent/app:error` — (sheet Function_RTM, ô G54)
- Quy tắc hiển thị thông báo Toast — `Toast — subscribe chat:feedback-sent (toast success) + sửa bug nút "Thử lại" CHỈ hiện type="error" (COMPONENT_CONTRACT.md mục 3.5)` — (sheet Function_RTM, ô G55)
- Tiêu chuẩn truy xuất mã nguồn và kiểm thử đơn vị — Mỗi chức năng phải có file code thực thi tại cột N đi kèm file test UT/EC cụ thể và ID test case tương ứng tại cột O — (sheet Function_RTM, ô N54:O55)
- Quy trình đối soát Git — Ghi nhận rõ trạng thái đối soát `Đã đối soát git`, cờ xác nhận `Yes` và mốc thời gian đối soát `2026-11-09 00:00:00` — (sheet Function_RTM, ô U53:W55)
- Tiêu chuẩn phân cấp chức năng — Cột B đánh dấu nhóm chức năng cấp cao (I.4, I.5), cột C đánh dấu chức năng con chi tiết (8.4, 8.5) — (sheet Function_RTM, ô B57:C55)

## Biểu mẫu, cột, trường, ID

### sheet Function_RTM phần 1/3
- Bảng Ma trận truy vết yêu cầu (Function_RTM):
  - Mã yêu cầu chung: `P-06-002` (ô A2).
  - Vai trò phụ trách: `Người thực hiện / EPIC Leader: XYZ` (ô A3).
  - Cột A – E: `Layer` (1.0, 2.0, 3.0, 4.0, 5.0) — Đánh dấu phân cấp tầng kiến trúc bằng chữ `x` (ô nhập).
  - Cột F: `No.` — Mã số định danh yêu cầu truy vết (I, I.1, 1.0, 1.1, 1.2, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, I.2, 3.0, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 4.0, 4.1) (ô nhập).
  - Cột G: `Yêu cầu` — Tên yêu cầu chức năng gắn với task WBS tương ứng (ô nhập).
  - Cột H: `Description/ GitLab Project's link` — Đường dẫn file mã nguồn trên GitLab/repo (ô nhập).
  - Cột I: `Tham chiếu Business Requirement Docs (BRD Reference)` — Để trống ở các dòng hiện tại.
  - Cột J: `Tham chiếu Tài liệu đặc tả hoặc link đến Google Sheet (SRS Reference/ Sheet URL)` — Tham chiếu file doc: `ARCHITECTURE.md`, `WIDGET_EMBED.md`, `PROJECT.md`, `COMPONENT_CONTRACT.md`, `API_SPEC.md`, `CHATBOT_BEHAVIOR.md`, `fe-web-security` (ô nhập).
  - Cột K – M: `UI Reference`, `SS Reference`, `PS Reference` — Để trống ở các dòng hiện tại.
  - Cột N: `Code Reference` — Đường dẫn mã nguồn thực tế triển khai (ô nhập).
  - Cột O: `Unit Test Reference` — Đường dẫn file test unit và mã test case (UT_xx, EC_xx, TDD_TestCases#xx) (ô nhập).
  - Cột P: `Integration Test Reference` — Tham chiếu test tích hợp hoặc kịch bản TDD (`TDD-TestScenario mục III/IV/V`) (ô nhập).
  - Cột Q – R: `System Test Reference`, `User Acceptance Test Reference` — Để trống ở các dòng hiện tại.
  - Cột S: `ADR Reference` — Tham chiếu quyết định kiến trúc (để trống ở phần này).
  - Cột T: `Risk Reference (Risk_Register)` — Giá trị: `Risk_Register#RISK-02` ở dòng 29 (ô nhập).
  - Cột U: `Trạng thái dòng` — Giá trị: `Đã đối soát git` (ô nhập).
  - Cột V: `Xác nhận của con người (File-based) (Yes/No)` — Giá trị: `Yes` (ô nhập).
  - Cột W: `Ngày xác nhận` — Giá trị ngày: `20/08/2026`, `21/08/2026`, `2026-10-09 00:00:00` (ô nhập).
- Dropdown/Data Validation: Không có.
- Hyperlink: Không có.
- Công thức: Không có, toàn bộ là ô nhập trực tiếp.

### sheet Function_RTM phần 2/3
- Bảng Ma trận truy vết yêu cầu (Function_RTM phần 2/3):
  - Cột A – E: `Layer` (1.0, 2.0, 3.0, 4.0, 5.0) — Đánh dấu phân cấp tầng kiến trúc bằng chữ `x` (ô nhập).
  - Cột F: `No.` — Mã số định danh yêu cầu truy vết: 4.2, 4.3, 4.4, 4.5, I.3, 5.0, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 6.0, 6.1, 6.2, 6.3, 7.0, 7.1, 8.0, 8.1, 8.2, 8.3 (ô nhập).
  - Cột G: `Yêu cầu` — Mô tả chi tiết tính năng kỹ thuật và liên kết task WBS (ô nhập).
  - Cột H: `Description/ GitLab Project's link` — Đường dẫn file mã nguồn trên Git (ô nhập).
  - Cột I: `Tham chiếu Business Requirement Docs (BRD Reference)` — Để trống ở các dòng trong phần này.
  - Cột J: `Tham chiếu Tài liệu đặc tả (SRS Reference)` — Tham chiếu file doc: `CHATBOT_BEHAVIOR.md`, `API_SPEC.md`, `WBS Task 4`, `COMPONENT_CONTRACT.md`, `WIDGET_EMBED.md`, `fe-web-security`, `CUSTOM_VIEW_SPEC.md`, `ARCHITECTURE.md` (ô nhập).
  - Cột K – M: `UI Reference`, `SS Reference`, `PS Reference` — Để trống ở các dòng trong phần này.
  - Cột N: `Code Reference` — Đường dẫn mã nguồn thực tế (ô nhập).
  - Cột O: `Unit Test Reference` — Danh sách file và mã test case (UT_xx, EC_xx, TDD_TestCases#xx) (ô nhập).
  - Cột P: `Integration Test Reference` — Tham chiếu kịch bản TDD (`TDD-TestScenario mục VI/VII/VIII`) (ô nhập).
  - Cột Q – R: `System Test Reference`, `User Acceptance Test Reference` — Để trống ở các dòng trong phần này.
  - Cột S: `ADR Reference` — Tham chiếu quyết định kiến trúc: `ADR_Log#ADR-02` (các dòng 36, 42, 43) (ô nhập).
  - Cột T: `Risk Reference (Risk_Register)` — Tham chiếu rủi ro: `Risk_Register#RISK-02` (dòng 30) (ô nhập).
  - Cột U: `Trạng thái dòng` — Giá trị: `Đã đối soát git` (dòng 29 đến dòng 52) (ô nhập).
  - Cột V: `Xác nhận của con người (File-based) (Yes/No)` — Giá trị: `Yes` (dòng 29 đến dòng 52) (ô nhập).
  - Cột W: `Ngày xác nhận` — Giá trị ngày: `21/08/2026`, `2026-10-09 00:00:00`, `2026-11-09 00:00:00` (ô nhập).
- Dropdown/Data Validation: Không có.
- Hyperlink: Không có.
- Công thức: Không có, toàn bộ là ô nhập trực tiếp.

### sheet Function_RTM phần 3/3
- Bảng ma trận theo dõi yêu cầu chức năng (Requirements Traceability Matrix - RTM):
  - Cột B: Ô đánh dấu nhóm chức năng cấp cao (`x`).
  - Cột C: Ô đánh dấu chức năng cụ thể triển khai (`x`).
  - Cột F: Mã số chức năng (`8.4`, `8.5`, `I.4`, `I.5`).
  - Cột G: Tên chức năng và mô tả chi tiết logic kỹ thuật (ô nhập văn bản).
  - Cột N: Đường dẫn file mã nguồn triển khai (`chat-ui/js/core/chat-engine.js`, `chat-ui/js/components/toast.js`).
  - Cột O: Đường dẫn file UT, mã test case (`UT_126-131`, `UT_134`, `UT_135-136`, `EC_54b`, `EC_55`, `EC_56`, `EC_57-58`) trỏ tới sheet `TDD_TestCases` (`#80`, `#81`, `#82`, `#85`, `#86`).
  - Cột P: Nhóm kịch bản kiểm thử TDD (`TDD-TestScenario mục IX`).
  - Cột U: Trạng thái đối soát mã nguồn Git (`Đã đối soát git`).
  - Cột V: Cờ xác nhận đối soát hoàn tất (`Yes`).
  - Cột W: Dấu thời gian đối soát (`2026-11-09 00:00:00`).

## Liên kết

### sheet Function_RTM phần 1/3
- Liên kết sang sheet `WBS`:
  - No. `1.1`, `1.2` tương ứng WBS Task 1 (ô O5 sheet WBS).
  - No. `2.1`, `2.2`, `2.3`, `2.4`, `2.5` tương ứng WBS Task 2 (ô O6 sheet WBS).
  - No. `3.1`, `3.2`, `3.3`, `3.4`, `3.5`, `3.6`, `3.7`, `3.8` tương ứng WBS Task 3 (ô O8 sheet WBS).
  - No. `4.1` tương ứng WBS Task 4 (ô O9 sheet WBS).
- Liên kết sang sheet `TDD_TestCases`:
  - `TDD_TestCases#20-23`: UT_08 đến UT_11 (BaseComponent).
  - `TDD_TestCases#24-28`: UT_12 đến UT_14, EC_07 đến EC_08 (EventBus).
  - `TDD_TestCases#29-33`: storage.test.js (5 test).
  - `TDD_TestCases#34-38`: config.test.js (5 test).
  - `TDD_TestCases#39-46`: UT_15 đến UT_21, EC_09 (WidgetShell).
  - `TDD_TestCases#47`: UT_29 đến UT_32, EC_13 đến EC_14 (BaseApiClient).
  - `TDD_TestCases#48`: UT_33 đến UT_35 (ChatClient.getHistory).
  - `TDD_TestCases#49`: UT_36 đến UT_38 (BaseEntity).
  - `TDD_TestCases#50`: UT_39 đến UT_43, EC_15 đến EC_16 (MessageEntity).
  - `TDD_TestCases#51`: UT_44 đến UT_45, EC_17 (data-format).
  - `TDD_TestCases#52`: UT_46 đến UT_47, EC_18 (dom-helpers).
  - `TDD_TestCases#53`: UT_48 đến UT_50, EC_19 đến EC_20 (ChatEngine.loadHistory).
  - `TDD_TestCases#54`: UT_51 đến UT_56, EC_21 đến EC_22 (MessageRenderer).
  - `TDD_TestCases#56`: UT_59 đến UT_61 (ChatClient.getContext).
- Liên kết sang sheet `TDD-TestScenario`:
  - `mục III`: Integration test EventBus.
  - `mục IV`: Integration/smoke test main.js, server.js, widget-shell.js.
  - `mục V`: Integration test ChatEngine, MessageRenderer.
- Liên kết tài liệu đặc tả kiến trúc (SRS Ref, cột J):
  - `ARCHITECTURE.md`: §1, §3.1, §3.2, §4, §6, §7.
  - `WIDGET_EMBED.md`: mục 2, 3, 6, 8.
  - `PROJECT.md`: mục 1.
  - `COMPONENT_CONTRACT.md`: mục 3.1, mục 3.6.
  - `API_SPEC.md`: mục 1, §2, §4.
  - `CHATBOT_BEHAVIOR.md`: mục 1, 6, 7.
- Liên kết quản lý rủi ro (cột T):
  - `Risk_Register#RISK-02` (gắn với No. 4.1).

### sheet Function_RTM phần 2/3
- Liên kết sang sheet `WBS`:
  - No. `4.2`, `4.3`, `4.4`, `4.5` tương ứng WBS Task 4.
  - No. `5.1`, `5.2`, `5.3`, `5.4`, `5.5`, `5.6`, `5.7`, `5.8` tương ứng WBS Task 5.
  - No. `6.1`, `6.2`, `6.3` tương ứng WBS Task 6.
  - No. `7.1` tương ứng WBS Task 7.
  - No. `8.1`, `8.2`, `8.3` tương ứng WBS Task 8.
- Liên kết sang sheet `TDD_TestCases`:
  - `TDD_TestCases#57,58,59`: UT_62 đến UT_68, EC_23 đến EC_26 (ChatEngine infinite scroll).
  - `TDD_TestCases#60`: UT_69 đến UT_70, EC_28 (WidgetShell scroll listener).
  - `TDD_TestCases#61,62`: UT_73 đến UT_76, EC_29 đến EC_30 (MessageRenderer prepend/append).
  - `TDD_TestCases#71`: UT_77 đến UT_78, EC_31 (script-loader).
  - `TDD_TestCases#69`: UT_81 đến UT_83, EC_32 đến EC_33 (Loading indicator).
  - `TDD_TestCases#70`: UT_84 đến UT_86, EC_34 đến EC_36 (Toast error).
  - `TDD_TestCases#63`: UT_79 đến UT_80 (ChatClient.sendMessage).
  - `TDD_TestCases#64`: UT_87 đến UT_89, EC_37 đến EC_40 (ChatEngine gửi tin và retry).
  - `TDD_TestCases#65`: UT_90 đến UT_91 (WidgetShell input/button wiring).
  - `TDD_TestCases#66,67,68`: UT_92 đến UT_97, EC_41 đến EC_44 (MessageRenderer markdown/mermaid).
  - `TDD_TestCases#72,73`: UT_98 đến UT_102, EC_45 đến EC_46 (CustomFormEntity).
  - `TDD_TestCases#74,75,76`: UT_108 đến UT_122, EC_50 đến EC_52 (CustomInputForm).
  - `TDD_TestCases#78,79`: UT_123 đến UT_125, EC_53 (ChatEngine form events).
  - `TDD_TestCases#77`: UT_103 đến UT_107, EC_47 đến EC_49 (CustomOutputForm).
  - `TDD_TestCases#84`: UT_133 (ChatClient.sendFeedback).
  - `TDD_TestCases#83`: UT_132, EC_54 (MessageEntity feedback getter).
- Liên kết sang sheet `TDD-TestScenario`:
  - `mục VI`: Infinite scroll test (ChatEngine, WidgetShell, MessageRenderer).
  - `mục VII`: Chat kịch bản đơn giản test (Loading, Toast, ChatEngine, WidgetShell, MessageRenderer).
  - `mục VIII`: CustomForm test (CustomInputForm, ChatEngine, CustomOutputForm).
- Liên kết quyết định kiến trúc và quản lý rủi ro:
  - `ADR_Log#ADR-02`: Quyết định dùng thư viện ngoài qua CDN (`script-loader.js`, `marked`, `mermaid.js`).
  - `Risk_Register#RISK-02`: Rủi ro liên quan đến infinite scroll và tải dữ liệu ngữ cảnh chat.
- Liên kết tài liệu đặc tả:
  - `CHATBOT_BEHAVIOR.md`: mục 2, 5, 7, 8.
  - `API_SPEC.md`: §1, §2, §4, §5.
  - `COMPONENT_CONTRACT.md`: mục 3.1, 3.2, 3.3, 3.4, 3.5.
  - `CUSTOM_VIEW_SPEC.md`: §2, §3, §4, §5, §7, §8.
  - `WIDGET_EMBED.md`: mục 5.
  - `ARCHITECTURE.md`: §7.

### sheet Function_RTM phần 3/3
- Liên kết nội bộ workbook:
  - Sheet `TDD_TestCases`: Trỏ tới các test case ID chi tiết `#80, 81, 82` (dòng 53), `#85` (dòng 54), `#86` (dòng 55).
  - Sheet `TDD-TestScenario`: Trỏ tới `mục IX` (dòng 53, 54, 55).
  - Sheet `Function_RTM` phần 1/3 (c007) và phần 2/3 (c008): Tiếp nối nội dung các cột A đến N của dòng 53.
- Liên kết tài liệu bên ngoài:
  - `COMPONENT_CONTRACT.md` mục 3.5 (quy định về nút "Thử lại" CHỈ hiện khi `type="error"`).
- Liên kết mã nguồn dự án:
  - `chat-ui/js/components/message-renderer.test.js`
  - `chat-ui/js/core/chat-engine.js`
  - `chat-ui/js/core/chat-engine.test.js`
  - `chat-ui/js/components/toast.js`
  - `chat-ui/js/components/toast.test.js`

## Chỗ chưa rõ

### sheet Function_RTM phần 1/3
- Không có ảnh đi kèm trong sheet/phần này.
- Tiêu đề đầu sheet ghi lỗi chính tả: `DESINGED` thay vì `DESIGNED` (`REQUIREMENTS TRACEABILITY MATRIX FOR DESINGED FUNCTION`).
- Dòng 24 (No. 3.5 - `data-format.js`) và Dòng 25 (No. 3.6 - `dom-helpers.js`): Các cột U (Trạng thái dòng), V (Xác nhận của con người), W (Ngày xác nhận) đều để trống, chưa được đối soát git hay ký duyệt (khác với các dòng xung quanh).
- Dòng 29 (No. 4.1 - `ChatClient.getContext()`): Phần trạng thái và ký duyệt (cột U, V, W) nằm ở đầu file phần 2/3 (c008: U29=`Đã đối soát git`, V29=`Yes`, W29=`21/08/2026`).
- Định dạng ngày tháng ở cột W không đồng nhất: Dòng 10, 11, 13 dùng `dd/MM/yyyy` (`20/08/2026`, `21/08/2026`); dòng 21, 22, 23, 26, 27 lại dùng chuẩn ISO `yyyy-MM-dd hh:mm:ss` (`2026-10-09 00:00:00`).

### sheet Function_RTM phần 2/3
- Không có ảnh đi kèm trong sheet/phần này.
- Dòng 53 (No. 8.3 - `MessageRenderer.resolveFeedback()...`): Các cột từ O (Unit Test), P (Integration Test), U (Trạng thái dòng), V (Xác nhận con người) đến W (Ngày xác nhận) đều để trống, chưa được đối soát git hay ký duyệt (nội dung chi tiết của No. 8.3 có thể tiếp diễn ở phần 3/3 c009).
- Dòng 51 và 52 (No. 8.1, No. 8.2): Cột H (Description/GitLab Link) và Cột J (SRS Reference) để trống, khác với các dòng từ 30 đến 49 có đầy đủ cả 2 cột này.
- Dòng 33 (No. 4.5) và Dòng 43 (No. 5.8) về `config.js`: Cột O và P đều đánh dấu `-` (không có file test riêng cho cấu hình hằng số).
- Định dạng ngày tháng ở cột W có 3 kiểu khác nhau: `dd/MM/yyyy` (`21/08/2026` ở dòng 29-43), `yyyy-MM-dd hh:mm:ss` (`2026-10-09 00:00:00` ở dòng 45-49), và `2026-11-09 00:00:00` ở dòng 51-52.

### sheet Function_RTM phần 3/3
- Không có hình ảnh đính kèm trong sheet.
- Dòng 53 bị cắt ngang do chia phần (chunking): các ô từ A53 đến N53 nằm ở phần 2/3 (c008), phần 3/3 chỉ ghi nhận từ cột O53 trở đi.
- Dòng 56 là dòng trống trong sheet gốc (không có dữ liệu giữa dòng 55 và dòng 57).
- Hai nhóm chức năng I.4 và I.5 (dòng 57 và 58) mới chỉ có mã và tên nhóm chức năng, chưa có các chức năng con, đường dẫn code triển khai hoặc thông tin test case đối soát đi kèm.
