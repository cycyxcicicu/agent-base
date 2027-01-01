# Phân tích từng hình thiết kế trong mẫu SRS_FDD

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc `agents/protocols/` thì theo các nơi đó.

Ảnh ở `agents/templates/srs-fdd/anh-mau/` (`cp/` dưới đây là `copilot/`). 54 tệp gồm 50 hình khác nhau và 4 bản trùng; đã mở đọc đủ 50 hình ngày 30/12/2026 (H1 đến H50). Chữ quá nhỏ thì ghi rõ; nghĩa không chắc ghi "suy ra". Đối chiếu ký hiệu theo `diagrams/chuan-ky-hieu-moi-loai.md`, chưa đọc lại nguồn chuẩn gốc. Đường nối và chữ cần sửa từng hình: `srs/sua-duong-va-chu-tung-hinh.md`.

Mỗi hình: **Loại thật** (theo nội dung, không theo tiêu đề) · **Đọc hình** · **Học** · **Lệch chuẩn** · **Vẽ bằng** (`type` của `ve-so-do.py`).

## A. Nghiệp vụ và phân rã

### H1. Sáu cấp phân rã (`v3/Component_De_B12_9.png`)
- Loại thật: sơ đồ khái niệm, không phải UML.
- Đọc: Chương trình → Dự án → Tác vụ → Tiểu tác vụ → Gói công việc → Mức độ nỗ lực; mỗi cấp nối với loại hình nên vẽ (tài liệu mục tiêu → hạ tầng → mô hình triển khai → package lớn → package nhỏ → module).
- Học: cấp càng sâu, hình càng chi tiết.
- Lệch: theo hiểu biết của tôi, PMI coi "level of effort" là một loại hoạt động chứ không phải cấp phân rã (chưa đối chiếu).
- Vẽ bằng: chưa có khung lồng nhau; dùng `architecture` dạng cây.

### H2. Quy trình nghiệp vụ theo phòng ban (`v3/Component_De_G12_12.png`)
- Loại thật: swimlane theo kiểu BPMN, một pool, bốn lane.
- Đọc: Marketing khảo sát thị trường → Đào tạo xây chương trình → quay lại Marketing quảng bá → chăm sóc khách → mở lớp → quản lý lớp → kiểm tra cuối khóa → kết thúc. Thư viện nhận tài liệu, Kế toán quản lý chi phí lớp.
- Học: mức tổng, mỗi ô là một quy trình con (hộp hai vạch); làn là phòng ban.
- Lệch: Start, End vẽ vòng đôi (BPMN dùng vòng đôi cho sự kiện trung gian); mũi tên hai chiều với kế toán không nói gửi gì.
- Vẽ bằng: `bpmn` (chưa có hộp quy trình con) hoặc `swimlane`.

### H3. Luồng nghiệp vụ toàn hệ thống (`v3/Component_De_G29_13.png`)
- Loại thật: lưu đồ tổng thể, không chia làn.
- Đọc: khảo sát và chương trình ở trên; mua sắm, nhập kho tài liệu bên trái; xếp lớp, mở lớp, bảo lưu ở giữa; mượn trả, gia hạn, bồi thường, kiểm kê, tiêu hủy ở dưới; tám hộp báo cáo đứng riêng. Đường đỏ khoanh "Quản lý học viên" và các quan hệ của nó.
- Học: tô đỏ một cụm để nói phần đang bàn; hình tờ giấy lượn là chứng từ.
- Lệch: không Start, End, không làn; đường cắt nhau nhiều; tám báo cáo không nối gì. Nên tách mỗi cụm một hình.
- Vẽ bằng: `flow` hoặc `bpmn` từng cụm.

### H4. Cây chức năng (`v3/Component_De_B164_5.png`)
- Loại thật: cây phân rã chức năng (tiêu đề ghi User-Story Map).
- Đọc: Hệ thống → Quản trị → ba nhóm (tài khoản, người dùng, nhóm người dùng) → thao tác lá.
- Học: lá tô xanh (suy ra: được chọn làm); tên động từ + đối tượng.
- Lệch: không phải story map (không có hoạt động theo dòng kể, không có đợt phát hành); "Danh sách người dùng" là danh từ; lỗi chính tả "thôgn".
- Vẽ bằng: `architecture` với `"flow": "right"`.

### H5. Từ nhu cầu tới story (`v3/Component_De_I164_8.png`)
- Loại thật: sơ đồ phân cấp User Need → Epic → User story → Tasks và Acceptance criteria (nguồn ghi trên hình: salmapatel.co.uk).
- Học: mỗi story có task và AC riêng; AC là điều kiện kiểm được ("It's done when the user can...").
- Lưu ý: có một đường nối thẳng nhu cầu tới story, không bắt buộc qua epic. Đây không phải story map theo Patton.

## B. Màn hình

### H6. Luồng màn hình (`v3/Component_De_B73_7.png`)
- Loại thật: screen flow của luồng tải nội dung lên mạng xã hội.
- Đọc: đăng nhập → trang chủ → tự động tải lên → tải media (từ AI hoặc máy) → đang tải → xong → sắp xếp → tiêu đề → hashtag → xem trước → chọn nơi đăng (quyết định vàng: chưa kết nối thì popup, đã kết nối thì màn đăng) hoặc sửa.
- Học: popup lỗi và hủy màu đỏ, điểm vào bo tròn, số trên từng bước, mũi tên ghi nút bấm.
- Lệch: chữ rất nhỏ; số đỏ và số xanh đánh riêng, không có bảng tra.
- Vẽ bằng: `architecture`; màu theo loại **chưa làm được**.

### H7. Màn thật nối theo thao tác (`v3/Component_De_B95_4.png`)
- Loại thật: **wireflow** (tiêu đề ghi Wire Frame): ảnh màn thật nối bằng mũi tên.
- Đọc: chưa đăng nhập → đăng nhập; bấm nút AI → thư viện mẫu → xem mẫu → dùng prompt mẫu; nhập prompt → đang tạo → thành công (xanh) hoặc lỗi (đỏ) → hết credit thì popup → lưu vào thư viện → đăng.
- Học: nhóm màn cùng trạng thái vào một khung; ghi chú việc cần đổi ngay cạnh màn; hủy và lỗi tô đỏ.
- Lệch: không đọc được chữ trong từng màn, nên cần kèm bảng thành phần và thao tác.
- Vẽ bằng: **chưa làm được** (cần ảnh chụp). Mô tả từng màn bằng `wireframe`.

## C. Module, use case

### H8. Bản đồ module A đến L (`v3/Component_De_D138_14.png`)
- Loại thật: package diagram (tiêu đề ghi Component).
- Đọc: A đăng nhập và phân quyền, B học viên, C giáo viên, D chương trình học, E marketing, F đăng ký học, G lớp học, H lịch, I tài liệu lớp, J kho tài liệu, K thư viện, L chi phí.
- Học: mã khối và mã con (`G.6.1`) dùng lại ở use case, WBS; khối đang bàn đổi màu viền và màu đường đi ra.
- Lệch: "Thêm mới, Sửa, Xóa" ở E vẽ thành gói; một biểu tượng file Excel đè lên khối H.
- Vẽ bằng: `architecture` (shape `package`, `groups`); màu theo khối chưa làm được.

### H9. Phụ thuộc gói quản trị (`v3/Component_De_B201_15.png`)
- Loại thật: package diagram. Năm gói; phân quyền dùng tài khoản, nhóm, danh sách chức năng.
- Học: mũi tên ghi `use`, chiều từ bên dùng sang bên được dùng.
- Lệch: UML vẽ phụ thuộc bằng nét đứt đầu mở; hình dùng nét liền đầu đặc.
- Vẽ bằng: `package`.

### H10. Use case (`v3/Component_De_H195_6.png`)
- Đọc: User là cha; Admin và CXO kế thừa. Admin nối mọi use case (đỏ), CXO nối một phần (xanh đậm). Các use case nhóm người dùng nối nhau bằng `Use`.
- Học: tác nhân ngoài khung; mỗi tác nhân một màu đường; use case ở module khác ghi tiền tố `L1-QuanLyTaiKhoan :`.
- Lệch: kế thừa ghi "Extends" dễ lẫn `«extend»`; `Use` phải là `«include»` hoặc `«extend»`; đường tác nhân có mũi tên.
- Vẽ bằng: `usecase` (màu theo tác nhân chưa làm được).

## D. Thành phần và kiến trúc

### H11. "Business Flow" của AI Agent (`cp/Component_De_B12_1.png`)
- Loại thật: **kiến trúc kèm luồng đánh số**, không phải quy trình nghiệp vụ (không vai, quyết định, điểm đầu cuối).
- Đọc: 1 người dùng gửi yêu cầu tới Front-End → Back-End → 2 AI Agent → 3 LLM, 4 thông tin cá nhân, 5 cache; module prompt → 6 Planner → 7 PlayWright; 8 kho prompt; 9 worker; 10 thông báo thời gian thực; 11 quản trị; 12 quản lý prompt; 13 Back-End với PlayWright.
- Học: số bước trên đường; nhãn `NEW` đánh dấu phần làm mới; icon đúng sản phẩm (Redis, node).
- Lệch: không có bảng giải thích 13 bước; "Requet", "Managerment", "Sort-term" sai chính tả.
- Vẽ bằng: `architecture` (`badge`).

### H12. Thiết kế chức năng tổng quan (`cp/Component_De_B55_2.png`)
- Loại thật: component trong package, bốn tầng: sinh nội dung (StoryBoard, Space, OneTake), tác tử, dữ liệu và ML, hệ thống.
- Học: gom component theo gói, gói theo tầng.
- Lệch: gần như mọi đường hai đầu, không nhãn, không biết ai gọi ai; "Virtualize" chứa giám sát và log; "Gent" sai chính tả.
- Vẽ bằng: `architecture` (`groups`); khung lồng hai cấp chưa làm được.

### H13. Component theo tầng, điều phối tác tử (`cp/Component_De_B85_3.png`)
- Đọc: tầng giao tiếp (chat, nhập, xuất, thời gian thực) ↔ bộ điều phối ReAct (Planner, Tools) ↔ công cụ có sẵn (tìm, cào, sinh ảnh, video) ↔ dịch vụ ngoài (S3, AI, Redis, vector DB).
- Học: khung tầng, icon chức năng, gộp đường qua một thanh chung để đỡ rối.
- Lệch: dấu tích xanh không có chú giải; khung "AWS Services" chứa cả tìm kiếm của bên khác; đường chéo chồng nhau; "Scaper", "sesion".
- Vẽ bằng: `architecture`; khung nền màu và thanh gộp chưa làm được.

### H14. Cấu trúc mã và luồng đăng nhập chat (`cp/Component_De_A112_4.png`)
- Đọc: phía trên 12 bước: đăng nhập SSO → lưu phiên → chuyển tới chat → yêu cầu tạo nội dung → gọi ChatAPI → lấy phiên → gọi tác tử → mở form hỏi thêm → người dùng điền → nhận kết quả và thông báo. Phía dưới gói mã: Agents, apps (apis, services, repos, models), Core (llm_providers, memory, db), config. Hai bên: 10 việc cần chuyên sâu và danh sách API (mục 2 bỏ trống).
- Học: tên gói và lớp đúng tên mã; adapter sau interface và factory; ghi chú rủi ro (retry, saga, cache, bảo mật) cạnh hình.
- Lệch: hai hình gộp một (luồng và cấu trúc); đường đậm không có chú giải.
- Vẽ bằng: tách `sequence` cho 12 bước và `package` cho cấu trúc.

### H15. Kiến trúc theo đội (`cp/Component_De_A156_5.png`)
- Loại thật: kiến trúc phân theo đội (tiêu đề ghi Deployment; không có nút chạy và artifact).
- Đọc: Content Pilot cung cấp yêu cầu và nhật ký; Data thu thập → phân loại → nhúng → RAG, graph DB; ML: mô hình phân loại, gợi ý; AI: web, proxy, API tác tử, worker, công cụ, workflow.
- Học: khung nét đứt mỗi đội, số bước đánh lại trong từng khung.
- Lệch: đường dài vòng quanh hình; thanh đỏ (fork) và thoi (merge) lẫn ký hiệu activity.
- Vẽ bằng: `architecture` (`groups`, `badge`).

### H16. Dây chuyền tạo nội dung (`v3/Component_De_B222_1.png`)
- Đọc: 1 thu thập → 2 xử lý ảnh → 3 OCR → 4 tối ưu thông tin → 5 viết blog, 6 giọng đọc, 7 video, 9 ảnh → 8 đăng mạng xã hội.
- Học: nhãn đường là **dữ liệu** truyền đi (`images`, `voices`); mã con `9.0`, `9.1`, `9.2` gom trong khung.
- Lệch: đường đứt chạy ra ngoài mép, không biết nối đâu; "Conent".
- Vẽ bằng: `architecture` hoặc `dfd`.

### H17. Triển khai mạng web (`v3/Component_De_B245_3.png`)
- Đọc: người dùng → mạng → tường lửa → proxy cân bằng tải ↔ AD; ba web server ↔ cache, FTP, DB, hai cụm đồng bộ.
- Học: icon thiết bị, nhiều web server vẽ riêng.
- Lệch: không giao thức, cổng; hai biểu tượng đồng bộ không tên; một tường lửa, một proxy trên hình là điểm hỏng đơn (cần hỏi); đường đan chéo.
- Vẽ bằng: `architecture` (`net:*`).

### H18. Tích hợp REST với AD (`v3/Component_De_I247_2.png`)
- Đọc: AD Server ↔ sáu service tài khoản ↔ ECMS Web Server. Một đường ghi URL, cổng 443, POST, JSON.
- Học: ghi giao thức, đường dẫn, cổng, phương thức trên đường.
- Lệch: chỉ một trong sáu đường có nhãn; chiều gọi không rõ. **Ví dụ JSON trả cả trường `password` (băm) và cờ `admin`**: không chép cách này vào thiết kế API.
- Vẽ bằng: `architecture`.

### H19. Kiến trúc hệ thống theo vùng (`v3/Component_De_E271_17.png`)
- Đọc: người dùng trong, ngoài, hệ khác → tường lửa, cân bằng tải, proxy → cụm ứng dụng, staging, ETL → tường lửa → máy chủ CSDL, SAN.
- Học: đường đứt chia vùng mạng; vẽ dự phòng ở tầng CSDL.
- Lệch: ảnh quét, vài tên bị che; không giao thức.
- Vẽ bằng: `architecture` (`groups`).

### H20. Trục tích hợp (`v3/Component_De_I275_19.png`)
- Đọc: phần mềm nghiệp vụ và danh mục dùng chung ↔ trục tích hợp ↔ kho dữ liệu; người dùng đọc từ kho.
- Học: mọi trao đổi qua một trục.
- Lệch: mã `01`, `02`, `03` không có bảng giải thích.
- Vẽ bằng: `architecture` hoặc `dfd`.

## E. Thiết kế phần mềm

### H21. MVVM (`v3/Component_De_F298_18.png`)
- Đọc: View gửi lệnh tới ViewModel, ViewModel gán dữ liệu cho View, ViewModel trao đổi dữ liệu với Model.
- Lệch: mũi tên là luồng dữ liệu chứ không phải phụ thuộc, hình không nói; hai nửa vẽ khác nhau.
- Vẽ bằng: `architecture`.

### H22. Bản đồ kiến thức kiến trúc sư (`v3/Component_De_B298_16.png`)
- Loại thật: mind map học tập, **không phải thiết kế hệ thống**. Hai khung đỏ: Bối cảnh → Bên liên quan → Nhu cầu, rồi Nhu cầu → Giải pháp → User story.
- Học: chuỗi truy vết từ bối cảnh tới story.

## F. Khoan sâu (hai hình ghép)

### H23. Từ quy trình tới màn đăng nhập (`v3/DauMucTaiLie_B39_1.png`)
- Đọc: quy trình xét thi đua → triển khai → mạng có nút A đến J → nút H mở thành các gói → gói quản trị mở thành danh mục → use case → bảng đặc tả → màn đăng nhập và sequence.
- Học: khoanh đỏ một phần tử rồi kéo mũi tên sang hình chi tiết; bảng đặc tả chia "người làm gì" và "hệ thống làm gì".
- Lệch: **khoanh đỏ use case "Xóa phân loại đơn vị" nhưng bảng và màn lại là "Đăng nhập"**, đứt chuỗi truy vết.

### H24. Từ mạng tới lớp (`v3/DauMucTaiLie_D67_5.png`)
- Đọc: máy chủ → Layer 01 → Layer 02 → Layer 03 → component ứng dụng → lớp cấu hình bảo mật có bước đánh số đỏ.
- Học: một đường truy vết từ hạ tầng tới mã.
- Lệch: thu quá nhỏ, không đọc được khi in một trang.
- Vẽ bằng (H23, H24): từng hình vẽ được; **khung đỏ và mũi tên nối giữa các hình chưa làm được**.

## G. Sequence, activity, dữ liệu của chức năng chat

### H25. Popup mời tài khoản (`cp/20210620_img-kem-14.png`)
- Loại thật: mockup màn hình (tiếng Nhật).
- Đọc: popup có email (bắt buộc), quyền (bắt buộc), Hủy, Mời; góc dưới có toast thành công và toast lỗi mã 1023.
- Học: đánh dấu trường bắt buộc; vẽ cả kết quả thành công và lỗi, lỗi có mã.
- Lệch: hai toast hiện cùng lúc nên phải chú thích là hai trường hợp; không có lỗi ngay tại ô (email sai, đã được mời), không có trạng thái đang gửi. Mockup nên dùng tên, ảnh, email giả.
- Vẽ bằng: `wireframe`.

### H26. Sequence tạo nội dung qua chat (`cp/Use-Case01-P_C11_1.png`)
- Đọc: User → UI → ChatAPI → các node → AgentStates, ChatBotAI. Chia 4 giao dịch: xác định loại nội dung; sinh form; kiểm dữ liệu nhập; xác nhận kịch bản.
- Học: chia giao dịch có ghi chú điều kiện lặp; số bước `giao_dịch.bước`; phân biệt boundary, control, entity; nét đứt cho trả về.
- Lệch: lặp và rẽ nhánh viết bằng chữ, phải dùng khung `loop`, `alt`; dấu X (hủy đối tượng) đặt cả ở kho trạng thái và AI; thiếu số 4.1, 5.1; thông điệp 5 dùng chấm đen (thông điệp không rõ nguồn).
- Cần hỏi: bước 2.3 UI gọi thẳng node, bỏ qua ChatAPI. Đúng mã hay vẽ sót?
- Vẽ bằng: `sequence` (`frames`).

### H27. Activity theo thành phần (`cp/Use-Case01-P_C70_2.png`)
- Đọc: làn User, ChatUI, hai tác tử, BE, LLM. Phân loại ý định → chat thường thì trả lời; tạo nội dung thì phân tích yêu cầu → form bổ sung → soạn kịch bản → đánh giá → xác nhận → xuất bản.
- Học: tên bước trùng tên node trong mã (`RouterNode`, `ScriptDrafting`) kèm mô tả; vòng "chưa đạt" quay lại soạn.
- Lệch: quyết định vẽ lục giác thay vì thoi; làn `User_manual_Agent` trống; một node không có tên.
- **Lỗi logic ký hiệu:** nhánh Đồng ý và Không đồng ý nhập vào **thanh join**. Join chờ đủ cả hai luồng, mà hai nhánh loại trừ nhau nên sẽ không bao giờ đi tiếp. Phải dùng thoi merge.
- Vẽ bằng: `activity`.

### H28. Luồng node và mô hình dữ liệu (`cp/Use-Case01-P_C121_3.png`)
- Đọc: bốn bước đầu và các node sau, mỗi node ghi việc đọc, ghi vào `AgentState`; kèm các lớp form, kịch bản, output và ba kho (cache, lịch sử, vector).
- Học: nói rõ mỗi bước đổi dữ liệu nào.
- Lệch: ba hình gộp một, không đọc được khi in. Tách: `activity`, `class`, `architecture`.

### H29. Lưu trữ chat và trạng thái (`cp/Use-Case01-P_B213_4.png`)
- Đọc: MongoDB có message, session, topic, chỉ mục tìm kiếm, user; `AgentState` chứa hồ sơ và ngữ cảnh.
- Học: chú thích trường khó hiểu; có trường phiên bản cấu trúc trạng thái.
- Lệch: hình thoi aggregation dùng làm khóa ngoại; dấu `+` của lớp cho trường CSDL; còn dòng `+` trống; `JSONB` là kiểu của PostgreSQL, không phải MongoDB; `ID` của topic ghi là `FK`; `custom_state_felds`, `created_ad`, `is_snipped` (suy ra là pinned), `deactived_at`.
- Vẽ bằng: `erd` cho kho, `class` cho trạng thái.

### H30. Màn chat có đánh số API và quy tắc (`cp/Use-Case01-P_C341_5.png`)
- Loại thật: wireframe có chú thích thao tác. **Ví dụ tốt nhất trong mẫu cho phần mô tả UI.**
- Đọc: tìm kiếm, lịch sử theo cuộn, chấm sao và like/dislike, form bổ sung, tải tệp, form kịch bản; số 1 đến 7 ứng với API.
- Học: quy tắc nghiệp vụ gắn ngay cạnh thành phần gây ra nó; mỗi thao tác trỏ tới một API.
- **Lỗ hổng quy tắc:** đang chấm 1 đến 3 sao mà bấm like thì điểm thế nào? Hình chỉ nói trường hợp chưa chấm và đã chấm 4 đến 5.
- Thiếu: trạng thái lỗi, rỗng, đang tải; giới hạn loại và dung lượng tệp.
- Vẽ bằng: `wireframe`.

### H31. Danh sách API của form chat (`cp/Use-Case01-P_C447_6.png`)
- Đọc: bảy API, mỗi API một đoạn mô tả.
- Học: số trùng với H30 nên tra chéo được.
- Lệch: không phương thức, request, response, mã lỗi; `context?<message_id>` thiếu tên tham số.
- Vẽ bằng: `architecture` (`badge`), kèm bảng API.

## H. Đầu mục, màn danh sách, sequence

### H32. Mẫu persona (`v3/Actors_Peron_A10_1.png`)
- Biểu mẫu trống: tên, tuổi, nghề, nơi ở, tiểu sử, động lực, mục tiêu, khó chịu, sở thích.
- Lưu ý: persona là người dùng điển hình; actor là vai trong use case. Không thay nhau.
- Vẽ bằng: không vẽ, điền bảng.

### H33. Bốn bước phân tích (`v3/Component_De_B24_10.png`)
- Nghiệp vụ → logic → hệ thống → UI/UX. Đây là thứ tự đọc; suy ra khi làm vẫn phải quay lại khi màn hình lộ quy tắc thiếu.

### H34. Cấu trúc WBS (`v3/Component_De_B26_11.png`)
- Dự án → giai đoạn hoặc sản phẩm bàn giao → gói công việc; hoạt động nằm **dưới đường ngăn**.
- Học: WBS dừng ở gói công việc; hoạt động là bước lập lịch sau đó.

### H35. Danh sách học viên (`v3/Functions_Se_C28_1.png`)
- Đọc: tìm nhanh, nút tìm nâng cao, xuất, in, cột; bảng có chọn tất cả, ID là liên kết, sửa, xóa; phân trang; Thêm, Xóa nhiều.
- Học: đủ thao tác của một màn CRUD.
- Cần chốt: xóa có hỏi xác nhận không, xóa mềm hay cứng; ai được xóa, xuất; bảng rỗng hiện gì; ID bấm mở gì.
- Lệch: biểu tượng không nhãn; lẫn Anh, Việt.

### H36. Tìm kiếm nâng cao (`v3/Functions_Se_C50_2.png`)
- Đọc: tám điều kiện; bộ chọn ngày; tỉnh, quận, xã.
- Cần chốt: các ô kết hợp AND hay OR; tìm chính xác hay gần đúng; quận, xã có phụ thuộc tỉnh không; định dạng ngày.
- Thiếu: nút xóa điều kiện; ô chọn lại ghi "Nhập từ khóa".
- Vẽ bằng (H35, H36): `wireframe`.

### H37. Tích hợp REST (`v3/Functions_Se_C67_7.png`)
- Cùng nội dung H18, xem H18.

### H38. Sequence tạo nội dung theo lô (`v3/Functions_Se_C136_5.png`)
- Đọc: lấy URL → lặp cho ba nguồn: đăng ký lô, đẩy Redis, tạo nội dung, cập nhật tiến độ, ghi log; lỗi thì phân tích log, gửi Slack.
- Học: khung `LOOP`; icon đúng sản phẩm; mã lô để theo dõi; đường log và cảnh báo có trên hình.
- Lệch: khung lỗi phải là `opt` kèm điều kiện; mũi tên hai đầu "Update Progress"; chữ quá nhỏ.
- Vẽ bằng: `sequence`.

## I. Dữ liệu

### H39. Ký hiệu thuộc tính Chen (`v3/Functions_Se_C174_9.png`)
- Hình dạy học: khóa gạch chân, đa trị viền đôi, dẫn xuất nét đứt.
- Lệch: nhãn "thuộc tính chứa" cho `Date_Employed` không rõ (suy ra ý là thuộc tính lưu trữ, đối lại dẫn xuất).

### H40. Trình tự thiết kế CSDL (`v3/Functions_Se_B168_8.png`)
- Bài toán → ER → mô hình quan hệ → CSDL.

### H41. ERD trang tin (`v3/Functions_Se_E171_10.png`)
- Đọc: chuyên mục, nguồn, bài, bình luận (tự tham chiếu), like, người dùng, nhóm, phân quyền.
- Học: ký hiệu chân chim có ghi 1, n; bảng trung gian cho like.
- Thiếu: thuộc tính, khóa; bắt buộc hay tùy chọn.
- Cần chốt: người dùng và nhóm là n-n nhưng không có bảng trung gian; một dòng phân quyền cấp cho người hay cho nhóm, nhiều dòng mâu thuẫn thì cái nào thắng?

### H42. Phác tay gom log (`v3/Functions_Se_G129_4.png`)
- Đọc: mỗi bước của lô A ghi một log, gom theo `product: BatchID`.
- Học: mã tương quan xuyên các bước; phác tay dùng khi bàn, vẽ lại trước khi đưa vào tài liệu.
- Cần hỏi: bước 8 không nối và không ghi log, bước 6 không có.

### H43. Activity tìm học viên (`v3/Functions_Se_H129_6.png`)
- Đọc: hai làn người dùng và hệ thống: mở danh sách, tìm, đổi số dòng, đổi trang.
- Lệch: điểm đầu vẽ vòng đôi (phải là chấm đặc); "Gửi lệnh", "Trả dữ liệu" mơ hồ; "Kiểm tra thông tin" phải là câu hỏi; nhãn đè lên nhau.
- **Lỗi nghiệp vụ:** dữ liệu không hợp lệ thì kết thúc luôn. Nên báo lỗi và quay lại ô nhập.

### H44. Mô hình dữ liệu trung tâm đào tạo (`v3/Functions_Se_H168_3.png`)
- Học: khoanh cụm lớp học; tách ngày dự kiến và ngày thực tế.
- Lệch: nhãn "Relation" trên mọi đường không nói gì; hình thoi aggregation dùng làm khóa ngoại.
- **Cần rà:** năm bảng quanh kiểm tra đầu vào và tư vấn có cột gần giống hệt (suy ra chép dán); `TenLopHoc` đánh dấu khóa ngoại; mật khẩu là `string`, phải lưu băm.
- Vẽ bằng (H41, H44): `erd`.

## J. Kịch bản kiểm thử

### H45. Sơ đồ kiểm thử đa ngôn ngữ (`v3/TDD-TestScen_C3_1.png`)
- Đọc: đổi IP, chọn ngôn ngữ, rồi kiểm template, AI, bản dịch, giao diện, thanh toán.
- Học: phân rã vùng kiểm theo ảnh hưởng của một thay đổi.
- **Mâu thuẫn:** một hộp ghi 8 ngôn ngữ, hộp khác ghi 11.
- Thiếu: mã test, kết quả mong đợi; chấm đen, dấu X và dấu tích không chú giải.

### H46. Luồng theo quốc gia (`v3/TDD-TestScen_C28_2.png`)
- Đọc: trang công khai chọn theo IP; sau đăng nhập chọn theo quốc gia tài khoản; thanh toán Korea hoặc Global → bàn giao → lưu trữ.
- **Cần chốt:** IP và quốc gia tài khoản khác nhau thì theo cái nào? Hộp sau đăng nhập ghi "Korea IP, Global IP" dù đang xét quốc gia (suy ra chép dán).

### H47. Sơ đồ màn hình (`v3/TDD-TestScen_E44_3.png`)
- Loại thật: sitemap, nhóm theo phân hệ, mỗi màn một mã.
- Học: mã màn dùng để truy vết sang test.
- Chữ quá nhỏ, chưa kiểm được trùng mã.

## K. Ba phiên bản thiết kế thu thập dữ liệu (nằm ở sheet WBS)

Đây là lưu đồ kiến trúc, **không phải WBS**: không có gói công việc hay ước lượng.

### H48. Phiên bản 1 (`v3/WBS_Planning_C17_1.png`)
- URL được hỗ trợ thì gọi API, không thì cào; không có cấu trúc thì dùng thư viện AI; trang cần trình duyệt ảo đi qua hàng đợi, kết quả ghi Redis.
- **Lỗi:** quyết định "URL được hỗ trợ?" có **hai nhánh cùng nhãn Y** (tới API và tới Proxy).

### H49. Phiên bản 2 (`v3/WBS_Planning_C18_2.png`)
- Thay đổi: phân tích AI chuyển sang hàng đợi; nội dung message ghi rõ (mã lô, cách cào, HTML); bước đánh số 4.x.
- **Thiếu so với v1:** nhánh lỗi. Quyết định "State" chỉ còn Success, không có thất bại, quá hạn. Không còn vẽ Redis nên không biết ai ghi trạng thái.

### H50. Phiên bản 3 (`v3/WBS_Planning_C19_3.png`)
- Thêm: kho trình duyệt, quản lý kịch bản hành vi, quản lý worker.
- Vẫn thiếu nhánh lỗi. Giả lập hành vi và dấu vân trình duyệt: cần kiểm điều khoản của trang nguồn.
- Học (H48 đến H50): giữ từng phiên bản và đánh số để thấy vì sao đổi; khi đổi phải rà xem có rơi nhánh nào.
- Vẽ bằng: `architecture` hoặc `flow`.

## Câu hỏi nghiệp vụ mẫu còn để ngỏ

| Hình | Câu hỏi |
|---|---|
| H30 | Đang 1 đến 3 sao mà bấm like thì điểm thành bao nhiêu? |
| H46 | IP và quốc gia tài khoản khác nhau thì theo cái nào? |
| H45 | 8 hay 11 ngôn ngữ? |
| H41 | Quyền cấp cho người và nhóm mâu thuẫn thì cái nào thắng? |
| H35 | Xóa học viên là xóa mềm hay cứng, ai được xóa? |
| H49 | Cào thất bại hoặc quá hạn thì làm gì? |

## Rút ra chung

Nên giữ: số bước hoặc mã trên hình; nhãn đường là dữ liệu hoặc giao thức; icon đúng sản phẩm; khung theo tầng, đội; khoanh đỏ để khoan sâu; `NEW` cho phần làm mới.

Không chép: tiêu đề mục không khớp loại hình (H11, H15, H7); đường hai đầu không nhãn; số không có bảng tra; dấu và màu không chú giải; hình quá lớn không đọc được.
