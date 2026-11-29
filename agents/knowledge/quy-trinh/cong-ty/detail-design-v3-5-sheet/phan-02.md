---
id: Design:cong-ty-detail-design-v35-phan-02
kind: Design
title: Phần phan-02 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-02 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-02 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-02

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 19-24
- Quy tắc thiết kế quy trình theo đối tượng người xem: High level (cấp trên) chỉ quan tâm tổng quan không cần biết công nghệ; Low level (developer) đòi hỏi chi tiết, quy trình thực hiện và bao quát mọi trường hợp ngoại lệ — "Dành cho người dùng high level và lower level" — (tr.19).
- Phân biệt rõ Pool và Lane trong sơ đồ quy trình: Pool đại diện cho thực thể tổ chức/phòng ban/hệ thống; Lane đại diện cho Actor cụ thể (người hoặc máy) thực hiện hành động — "Pool: Hồ bơi => thực thể... Lane: Làn bơi => bao gồm các Actor" — (tr.19).
- Bắt buộc phối hợp cả BPMN và UML trong dự án: BPMN tiếp cận hướng quy trình (process-oriented) xác định số bước và thời gian; UML tiếp cận hướng đối tượng (object-oriented) thiết kế đa khía cạnh; hai bên bổ trợ nhau để bao quát toàn diện hệ thống — "Nên cần kết hợp cả 2 để cover được hết những trường hợp" — (tr.19).
- Quy chuẩn thiết kế quy trình nghiệp vụ liên cơ quan (Quy trình xét thi đua khen thưởng): phân định rõ ràng trách nhiệm giữa đơn vị cấp dưới (lập hồ sơ, nhận kết quả) và đơn vị cấp trên (tiếp nhận, thẩm định tiêu chuẩn, kiểm tra hợp lệ, phê duyệt, quyết định); mọi bước phê duyệt đều phải đồng bộ với CSDL chuyên ngành — "Quy trình xét danh hiệu thi đua, khen thưởng" — (tr.20).
- Tiêu chuẩn phân rã hệ thống 6 tầng (từ tổng thể đến chi tiết): 1. Chương trình (Mục tiêu dự án) → 2. Dự án (Hạ tầng, nghiệp vụ) → 3. Tác vụ (Mô hình triển khai phân hệ lớn) → 4. Tiểu tác vụ (Packages lớn) → 5. Gói công việc (Package nhỏ) → 6. Mức độ nỗ lực (Modules) — "1. Chương trình... 6. Mức độ nỗ lực" — (tr.21).
- Quy trình chuẩn 4 giai đoạn phân tích thiết kế: Business Analysis (Phân tích nghiệp vụ) → Logic Analysis (Phân tích logic) → System Analysis (Phân tích hệ thống) → UI/UX (Thiết kế giao diện) — (tr.21).
- Phân rã cấu trúc công việc theo WBS 4 cấp: Project → Phase or Deliverable → Work package → Activities — (tr.21).
- Tiêu chuẩn xác định yêu cầu phi chức năng (NFR): NFR không định nghĩa hành vi chức năng trực tiếp nhưng là điều kiện bắt buộc đảm bảo hệ thống vận hành tốt và đạt chất lượng (tính đáp ứng, dễ dùng, bảo mật, di động, toàn vẹn dữ liệu) — "Không liên quan trực tiếp tới hành vi – chức năng của giải pháp. Nhưng lại là các điều kiện giúp hệ thống chạy tốt và đảm bảo được chất lượng như yêu cầu" — (tr.22).
- 4 mục tiêu cốt lõi khi khai thác yêu cầu: tiếp cận nghiệp vụ/môi trường, tìm hiểu cách vận hành hệ thống, chỉ ra hạn chế bất cập hiện tại, xác định vấn đề cần nghiên cứu thay đổi — "Phương pháp khai thác yêu cầu" — (tr.23).
- Tiêu chuẩn thực hiện phỏng vấn khai thác yêu cầu:
  - Khâu chuẩn bị: lên danh sách chủ đề, danh sách đối tượng, liên hệ hẹn lịch trước — "Trước khi phỏng vấn" — (tr.23).
  - Khâu phỏng vấn: làm chủ cuộc phỏng vấn, tạo sự tin tưởng, chú tâm lắng nghe không vội nhận xét, hỏi các câu định lượng rõ ràng (Cái gì? Bao giờ? Cách nào có?), dùng ngôn ngữ nghiệp vụ tránh dùng ngôn ngữ tin học — "Trong khi phỏng vấn" — (tr.23).
  - Khâu kết thúc: tóm tắt nội dung, hệ thống hóa thông tin, bắt buộc lập biên bản phỏng vấn, để ngỏ đường hợp tác tiếp theo, tránh kéo dài hoặc hỏi quá tải — "Kết thúc phỏng vấn" — (tr.23).
- Tiêu chuẩn nghiên cứu tài liệu: khai thác cả vấn đề tồn tại, cơ hội mới, định hướng tổ chức, nguyên nhân tồn tại hệ thống cũ, thông tin nhân sự liên quan và cấu trúc quy tắc xử lý dữ liệu — "Nghiên cứu tài liệu" — (tr.24).
- Tiêu chuẩn quan sát hiện trường: xem xét quy trình thực tế tại nơi làm việc, theo dõi luồng luân chuyển thông tin, trực tiếp tham gia một hoặc toàn bộ quy trình để nắm bắt thông tin sát thực tế — "Quan sát hiện trường" — (tr.24).
- Quy trình tiến hóa thiết kế UI/UX qua 4 giai đoạn với độ chi tiết và độ vất vả tăng dần: Sketch → Wireframe → Mockup → Prototype; Prototype dùng để kiểm thử với người dùng trước khi tiến hành viết code — "Trong thiết kế UI/UX, prototype của một giao diện được dùng để thực hiện các thử nghiệm với người dùng trước khi chúng ta chuyển bản thiết kế thành code" — (tr.24).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 25-30
- Quy tắc phân loại câu hỏi khảo sát: Sử dụng đúng 5 loại câu hỏi (đóng, mở, tìm hiểu, định hướng, giả định) theo đúng mục đích; dùng câu hỏi tìm hiểu sau câu hỏi mở để đào sâu vấn đề — "Mục đích: Câu hỏi này thường được dùng theo sau câu hỏi mở để đào sâu hơn một vấn đề đã định" (tr.25).
- Tiêu chuẩn chuẩn bị trước phỏng vấn: Đọc kỹ tài liệu hiện có trước khi hỏi khách hàng — "Đọc kỹ tài liệu trước khi hỏi khách hàng tránh trường hợp tài liệu có rồi mà không đọc kĩ" (tr.26).
- Quy tắc kiểm soát nhịp điệu khảo sát: Tránh dồn dập hỏi câu hỏi đóng, tránh độc thoại một chiều — "Lưu ý là tránh dùng các câu hỏi đóng liên tục, dồn dập, người nghe sẽ nghĩ là bạn đang tra khảo họ hoặc bắt họ làm một bài trắc nghiệm nào đó" (tr.26), "Hỏi liên tục mà không cho đối phương có cơ hội hỏi lại, khiến cuộc giao tiếp diễn ra một chiều" (tr.26).
- Tiêu chuẩn lắng nghe và làm rõ: Câu hỏi hiệu quả phải đi kèm lắng nghe chân thành để hiểu đúng ý đối phương — "Những câu hỏi hiệu quả cần đi cùng với lắng nghe một cách cẩn thận để bạn có thể hiểu đối phương thực sự có ý gì trong từng câu trả lời của họ" (tr.26).
- Quy tắc nhận diện nhu cầu ngầm (Iceberg): Yêu cầu nhìn thấy ban đầu chỉ là bề nổi — "Những cái khách hàng yêu cầu và chúng ta nhìn thấy đôi khi chỉ chiếm khoảng 30% nhu cầu thật sự của họ mà thôi" (tr.27).
- Tiêu chuẩn xây dựng Business Case: Phải định lượng khách quan lợi ích kỳ vọng và dự báo rõ hậu quả chắc chắn xảy ra — "Expected Benefit: là mục đích cuối cùng của dự án. Tất cả các lợi ích nên được đo lường đo khách quan, ví dụ doanh thu, chi phí tiết kiệm được, thị phần" (tr.27), "Expected Dis-Benefit: ước tính hậu quả xảy ra khi thực hiện dự án. Hậu quả là điều chắc chắn xảy ra, tác động đến ai hoặc cái gì đó theo chiều hướng xấu" (tr.27).
- Tiêu chuẩn kiểm soát rủi ro và chi phí: Luôn tính đủ chi phí vận hành sau dự án và phương án giảm thiểu rủi ro — "Cost: chi phí của dự án và chi phí vận hành để vận hành output của dự án, cũng như nguồn ngân sách cho dự án" (tr.27), "Risk: Dự án nào cũng rủi ro, cần đưa ra phương án giảm thiểu rủi ro" (tr.27).
- Quy trình kiểm tra tính hợp lệ và tiêu chuẩn: Trong quy trình nghiệp vụ xét duyệt (BPMN), bước thẩm định hồ sơ phải tách riêng luồng "Kiểm tra tính hợp lệ" và "Kiểm tra các tiêu chuẩn", có kết nối tra cứu CSDL trước khi phê duyệt — (tr.28).
- Quy chuẩn cấu trúc User Story Map: Cần xác định rõ khung Backbone và Walking Skeleton trước khi chia nhỏ thành các tầng phát hành Release — "Backbone là nhóm các tính năng thiết yếu để hệ thống hoạt động được" (tr.30), "Khi các tính năng này đã hoàn thành, phần mềm sẽ đáp ứng được những yêu cầu cơ bản nhất của khách hàng" (tr.30).
- Tiêu chuẩn điều chuyển Story giữa các Release: Được phép dịch chuyển story giữa các bản release khi có thêm dữ kiện — "Một story có thể được chuyển từ bản release này sang bản release khác khi nhóm có nhiều thông tin về dự án hơn" (tr.30).
- Tiêu chuẩn chi tiết hóa User Story: Mỗi User Story được chọn vào Sprint phải đi kèm bộ tiêu chí chấp nhận cụ thể — `User Story` gắn liền với `Set of Acceptance Criterion` (Acceptance Criteria 1, Acceptance Criteria 2) (tr.30).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 31-36
- Quy tắc phân rã chức năng từ User Story Map: Cấu trúc phân cấp chức năng phải đi từ Hệ thống -> Phân hệ (Sub Section / Quản trị hệ thống) -> Nhóm chức năng (Quản lý tài khoản, Quản lý người dùng, Quản lý nhóm) -> Màn hình danh sách/tìm kiếm -> Các thao tác chi tiết (Xem, Thêm, Sửa, Xóa, Gán nhóm) — (tr.31).
- Quy chuẩn tin học hoá quy trình nghiệp vụ: Sơ đồ quy trình tin học hoá (BPMN Swimlane) phải thể hiện rõ tương tác 3 bên: Người dùng (Khách hàng) - Người vận hành (Thu ngân/Cán bộ) - Hệ thống dữ liệu (CSDL) để xác định rõ ranh giới tự động hoá và lưu vết — (tr.32).
- Quy tắc gắn kết thiết kế với quản lý dự án: Thiết kế Component Diagram và Use Case Diagram là căn cứ trực tiếp để lập WBS Detail và dự toán chi phí theo Use Case — "Ví dụ: WBS Detail", "Ví dụ: Dự toán chi phí theo UC" (tr.32).
- Quy tắc ánh xạ kiến trúc sang chức năng chi tiết: Mỗi Component/Package trong Component Diagram phải được phân rã thành một Use Case Diagram riêng tương ứng (như Package "Quản lý nhóm người dùng" ánh xạ sang Use Case Diagram cùng tên) — (tr.33).
- Tiêu chuẩn phân quyền vai trò trên Use Case: Áp dụng kế thừa vai trò (Generalization) để tối ưu phân quyền; các quyền tra cứu/xem cho phép cả `Admin` và `CXO`, các quyền can thiệp thay đổi dữ liệu (Tạo, Sửa, Xóa, Thêm/Bớt người dùng) giới hạn cho `Admin` — (tr.33).
- Tiêu chuẩn tái sử dụng chức năng qua Use Case liên gói (Inter-package Use Case): Khi một chức năng cần dùng tiện ích của gói khác thì mô hình hóa quan hệ `--Use-->` trỏ tới Use Case của gói đó (ví dụ: `L1-QuanLyTaiKhoan : Đăng nhập (Login)`, `L1-QuanLyTaiKhoan : Xem danh sách người dùng`) — (tr.33).
- Tiêu chuẩn dùng quan hệ `Include`: Chỉ dùng Include khi hành vi B là bắt buộc tiên quyết để hành vi A diễn ra — "Include: Để Use Case A xảy ra, thì Use Case B phải đạt được" (tr.34).
- Tiêu chuẩn dùng quan hệ `Extend`: Chỉ dùng Extend khi hành vi B là tuỳ chọn (optional), chỉ phát sinh trong điều kiện/ngữ cảnh cụ thể tại các extension point — "Extend: Một Use Case B là extend của Use Case A thì có nghĩa Use Case B chỉ là một thứ optional, và chỉ xảy ra trong một hoàn cảnh cụ thể nào đó" (tr.34).
- Tiêu chuẩn dùng quan hệ `Generalization`: Dùng Generalization khi có mối quan hệ cha con (kế thừa tổng quát hoá - chuyên biệt hoá) giữa các Actor hoặc giữa các Use Case — "Generalization: Là quan hệ cha con giữa các Use Case hay Actor với nhau" (tr.34).
- Quy chuẩn xây dựng hồ sơ Personas: Mỗi vai trò người dùng bắt buộc phải có một hồ sơ Persona với ảnh đại diện, thông tin nhân khẩu và 4 khối tâm lý (Motivations, Goals, Frustrations, Interests) nhằm định hướng quyết định phát triển sản phẩm — "Đặt một nhân vật đại diện cho từng vai trò của người dùng/khách hàng sử dụng sản phẩm/phần mềm của dự án", "Viết ra những gì thúc đẩy họ cần tính năng đó trong sản phẩm/phần mềm" (tr.36).

---

## Biểu mẫu, cột, trường, ID

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 19-24
### 1. Cấu trúc bảng phân làn quy trình (Pool & Lane Specification) (tr.19, tr.20)
- `Pool`: Đại diện cho tổ chức / bộ phận / phòng ban / hệ thống.
  - Ví dụ: "Quy trình xét khen thưởng danh hiệu thi đua, khen thưởng".
- `Lanes` (Làn bơi): Đại diện cho các Actor cá nhân / vai trò thực hiện.
  - Ví dụ 3 làn bơi cụ thể:
    - Lane 1: `Cán bộ nghiệp vụ (đơn vị cấp dưới)`
    - Lane 2: `Cán bộ nghiệp vụ (đơn vị cấp trên)`
    - Lane 3: `Cán bộ có trách nhiệm phê duyệt (đơn vị cấp trên)`
- `Data Store`:
  - `CSDL Thi đua khen thưởng ngành Tài chính`

### 2. Các bước, tài liệu và điểm quyết định trong quy trình xét khen thưởng (tr.20)
| Tên phần tử | Loại hình phần tử (Ký hiệu) | Thuộc Làn bơi (Lane) | Ghi chú / Điều kiện luồng |
|---|---|---|---|
| Hồ sơ đề nghị xét danh hiệu thi đua, khen thưởng | Document (Tài liệu) | Cán bộ nghiệp vụ (đơn vị cấp dưới) | Đầu vào khởi tạo hoặc nhận trả về khi không hợp lệ |
| Thông báo kết quả đề nghị | Document (Tài liệu) | Cán bộ nghiệp vụ (đơn vị cấp dưới) | Kết quả đầu ra cuối cùng gửi về đơn vị |
| Tiếp nhận hồ sơ đề nghị | Input/Output (Hình bình hành) | Cán bộ nghiệp vụ (đơn vị cấp trên) | Nhận hồ sơ từ đơn vị cấp dưới |
| Kiểm tra các tiêu chuẩn | Decision (Hình thoi) | Cán bộ nghiệp vụ (đơn vị cấp trên) | Rẽ nhánh: `Yes` (đạt) / `No` (không đạt) |
| Kiểm tra tính hợp lệ | Decision (Hình thoi) | Cán bộ nghiệp vụ (đơn vị cấp trên) | Rẽ nhánh: `Hợp lệ` / `Không hợp lệ` |
| Xét duyệt danh hiệu | Process (Hình chữ nhật) | Cán bộ nghiệp vụ (đơn vị cấp trên) | Thực hiện khi tiêu chuẩn = `Yes` |
| Phê duyệt hồ sơ đề nghị, cập nhật số quyết định khen thưởng | Process (Hình chữ nhật) | Cán bộ nghiệp vụ (đơn vị cấp trên) | Cập nhật số QĐ và phát sinh thông báo kết quả |
| Đề xuất lên đơn vị cấp trên | Process (Hình chữ nhật) | Cán bộ nghiệp vụ (đơn vị cấp trên) | Chuyển tiếp lên cấp cao hơn |
| Tra cứu số liệu | Process (Hình chữ nhật) | Cán bộ phê duyệt (đơn vị cấp trên) | Đọc dữ liệu từ CSDL ngành Tài chính |
| Phê duyệt đề xuất | Process (Hình chữ nhật) | Cán bộ phê duyệt (đơn vị cấp trên) | Ghi nhận phê duyệt vào CSDL ngành Tài chính |
| Quyết định gửi đề xuất của đơn vị cấp dưới lên đơn vị quản lý cấp cao hơn | Process (Hình chữ nhật) | Cán bộ phê duyệt (đơn vị cấp trên) | Ban hành chủ trương chuyển tiếp |
| Quyết định khen thưởng | Process (Hình chữ nhật) | Cán bộ phê duyệt (đơn vị cấp trên) | Ban hành quyết định khen thưởng |
| CSDL Thi đua khen thưởng ngành Tài chính | Data Store (Hình trụ) | Cơ sở dữ liệu dùng chung | Tra cứu và lưu trữ kết quả khen thưởng |

### 3. Khung phân rã hệ thống 6 tầng (Russian Doll Structure) (tr.21)
| Cấp bậc | Tên tầng phân rã | Nội dung / Giao phẩm tương ứng |
|---|---|---|
| Cấp 1 | Chương trình | Tài liệu liên quan đến việc hình thành dự án, mục tiêu dự án |
| Cấp 2 | Dự án | Hạ tầng triển khai, nghiệp vụ chuyên môn |
| Cấp 3 | Tác vụ | Mô hình triển khai của cả hệ thống (các phần mềm/ phân hệ lớn) |
| Cấp 4 | Tiểu tác vụ | Packages/ Packages lớn và luồng qua lại giữa chúng |
| Cấp 5 | Gói công việc | Package nhỏ và qua lại giữa chúng |
| Cấp 6 | Mức độ nỗ lực | Modules và qua lại giữa chúng |

### 4. Cấu trúc WBS (Work Breakdown Structure) 4 tầng (tr.21)
- Cấp 1: `Project`
- Cấp 2: `Phase or Deliverable`
- Cấp 3: `Work package`
- Cấp 4: `Activities`

### 5. Cấu trúc thang tiến hóa UI/UX 4 bậc (tr.24)
- Trục Y: `Độ "vất vả" để làm`
- Trục X: `Độ chi tiết`
- 4 cấp độ: `Sketch` → `Wireframe` → `Mockup` → `Prototype`

### 6. Danh mục thuộc tính Yêu cầu phi chức năng (NFR) (tr.22)
- Tính đáp ứng
- Tính dễ dùng
- Khả năng bảo mật hệ thống
- Tính di động
- Tính toàn vẹn dữ liệu

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 25-30
- **Hồ sơ / Giấy tờ nghiệp vụ (tr.28)**:
  - Hồ sơ đề nghị xét danh hiệu thi đua, khen thưởng
  - Quyết định khen thưởng
  - Quyết định gửi đề xuất của đơn vị cấp dưới lên đơn vị quản lý cấp cao hơn
  - Thông báo kết quả đề nghị
- **Kho dữ liệu (Data Store) (tr.28)**:
  - CSDL Thi đua khen thưởng ngành Tài chính
- **Biểu mẫu & chứng từ thư viện - đào tạo (tr.29)**:
  - Phiếu nhập kho
  - Phiếu mượn / Phiếu mượn từ cơ sở / khóa mượn
  - Phiếu hoá đơn bán sách
  - Phiếu thanh toán tiền thưởng
  - Biên bản kiểm kê tài liệu
  - Hồ sơ đơn xin bảo lưu
  - Đề kiểm tra, học bạ
- **Danh mục biểu mẫu báo cáo (tr.29)**:
  - Báo cáo nhập
  - Báo cáo Xuất
  - Báo cáo Tồn
  - Báo cáo kiểm kê
  - Báo cáo tiêu huỷ/ xử lý sau kiểm kê
  - Báo cáo mượn
  - Báo cáo trả
  - Báo cáo quá hạn trả
- **Thực thể / ID phân cấp User Story (tr.30)**:
  - Context
  - Stakeholder (Stakeholder 1, Stakeholder 2, Stakeholder 3)
  - Need (Need 1)
  - Solution (Solution1, Solution2)
  - Epic
  - User Story (Main US 1..n, Sub US 1..n, Story 1..20)
  - Acceptance Criteria (Acceptance Criteria 1, Acceptance Criteria 2)

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 31-36
### 1. Cấu trúc trường dữ liệu Hồ sơ Persona (Template Personas) (tr.36)
| Nhóm trường | Tên trường | Ý nghĩa / Giá trị nhập |
| :--- | :--- | :--- |
| **Nhận diện** | `Avatar` | Hình ảnh chân dung đại diện cho vai trò |
| **Thông tin cá nhân** | `Name` | Tên của Persona đại diện |
| | `Age` | Độ tuổi |
| | `Work` | Nghề nghiệp / Chức danh công việc |
| | `Location` | Khu vực địa lý, nơi làm việc |
| **Mô tả tính cách** | `Bio` | Tiểu sử tóm tắt |
| | `Adjectives` | Các tính từ mô tả phong cách / đặc điểm |
| | `Description` | Mô tả chi tiết hành vi |
| | `Quotes` | Câu trích dẫn / phương châm nói |
| **Định hướng nhu cầu** | `Motivations` | Động lực thúc đẩy sử dụng hệ thống |
| | `Goals` | Mục tiêu cần đạt được |
| | `Frustrations` | Khó khăn, điểm nghẽn, sự bức xúc |
| | `Interests` | Sở thích, mối quan tâm |

### 2. Danh mục Use Case và Mã liên kết chức năng (tr.33, tr.34, tr.35)
- **Mã định danh Use Case liên gói (tr.33)**:
  - `L1-QuanLyTaiKhoan : Đăng nhập (Login)`
  - `L1-QuanLyTaiKhoan : Xem danh sách người dùng`
- **Tên các Use Case trong hệ thống Quản lý nhóm người dùng (tr.33)**:
  - Xem danh sách các nhóm đã được tạo, tìm kiếm nhóm theo tiêu chí
  - Tạo nhóm người dùng
  - Sửa nhóm người dùng
  - Xoá nhóm người dùng
  - Tìm các tài khoản người dùng đang được đưa vào một nhóm
  - Thêm người dùng vào nhóm người dùng cụ thể
  - Xoá người dùng khỏi một nhóm nào đó
  - Liệt kê các nhóm đã được gắn cho một tài khoản
- **Danh mục Extension Points (tr.34)**:
  - Quên mật khẩu
  - Muốn bảo mật tài khoản
  - Muốn khóa tài khoản
  - Muốn tạo tài khoản mới
- **Danh mục Use Case phân rã Quản lý học viên (tr.35)**:
  - Xem danh sách học viên (Base)
  - Chỉnh sửa thông tin học viên (Include)
  - Xóa thông tin học viên (Include)
  - Thêm học viên và tạo thông tin học viên mới (Include)
  - Xếp lớp cho học viên (Extend)
  - Xem thông tin chi tiết học viên (Extend)
  - Lịch sử / quá trình học (Extend)
  - Bảo lưu học viên (Extend)
  - Xem đánh giá của học viên (Extend)
  - Chuyển đổi trạng thái học viên (Extend)

---

## Liên kết

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 19-24
- **Liên kết phía trước:** Kết nối trực tiếp với phân loại sơ đồ UML và cấu trúc hành vi/cấu trúc hệ thống ở trang 17-18 (S04-c003); cụ thể hóa phương pháp tiếp cận quy trình (BPMN vs UML).
- **Liên kết nghiệp vụ nội tại:**
  - Định nghĩa Pool và Lane (tr.19) được minh họa và áp dụng trực tiếp vào quy trình thực tế "Quy trình xét danh hiệu thi đua, khen thưởng" tại trang 20.
  - Cấu trúc phân rã 6 tầng (Chương trình → Dự án → Tác vụ → Tiểu tác vụ → Gói công việc → Mức độ nỗ lực) tại trang 21 gắn kết chặt chẽ với mô hình WBS và bản phác thảo kiến trúc phần mềm thực tế (Packages → Modules → Form/Page → CRUD).
  - Tiến trình 4 bước (Business Analysis → Logic Analysis → System Analysis → UI/UX) kết nối với các kỹ thuật khai thác yêu cầu (phỏng vấn, nghiên cứu tài liệu, quan sát, khảo sát) tại trang 23-24 và quy trình thiết kế giao diện từ Sketch đến Prototype.
- **Liên kết phía sau:** Cung cấp nền tảng chi tiết về BPMN, NFR và kỹ thuật thu thập thông tin để chuẩn bị cho các phần thiết kế chi tiết ca sử dụng (Use Case), sơ đồ tuần tự (Sequence Diagram), thiết kế cơ sở dữ liệu và đặc tả màn hình ở các trang tiếp theo của tài liệu.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 25-30
- Liên kết với mục 2 "User Story Map" ở trang 31 (tiếp nối phần chi tiết hóa User Story Mapping thành cây chức năng hệ thống).
- Liên kết với mục 3 "Component Diagram" và "Use-Case Diagram" ở các trang 32, 33, 34, 35 (chuyển hóa từ quy trình nghiệp vụ và User Story sang thiết kế phần mềm).
- Liên kết chéo giữa sơ đồ quy trình nghiệp vụ (tr.28, 29) với CSDL và các kho dữ liệu (CSDL ngành Tài chính, kho sách thư viện).

---

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 31-36
- Liên kết với mục 2 "User Story Map" ở trang 30 (cấu trúc Backbone, Walking Skeleton được cụ thể hoá thành cây chức năng ở trang 31).
- Liên kết giữa Component Diagram (tr.32) với công tác quản trị dự án: liên kết trực tiếp tới tài liệu tính toán ngoài gồm file Excel `WBS Detail` và `Dự toán chi phí theo UC`.
- Liên kết giữa Package kiến trúc ở trang 33 với Use Case chi tiết của package đó.
- Liên kết liên gói (inter-package) thông qua mã `L1-QuanLyTaiKhoan` giữa gói Quản lý nhóm người dùng và gói Quản lý tài khoản.
- Liên kết từ hồ sơ Personas (tr.36) tới các Actor và Use Case tương ứng ở trang 33, 34, 35 (mỗi Persona đại diện cho một vai trò sử dụng các tính năng tương ứng).

---

## Chỗ chưa rõ

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 19-24
- Đã xem đầy đủ và chi tiết toàn bộ 6 hình ảnh từ `tr019.jpg` đến `tr024.jpg`, không có hình ảnh nào bị lỗi không xem được.
- **Điểm đáng chú ý trong tài liệu gốc:**
  - Ở trang 20 (`tr020.jpg`): Tệp văn bản bóc tách `c004.md` chỉ ghi một dòng duy nhất `(trang này gần như không có chữ, xem ảnh)` do toàn bộ trang là một sơ đồ quy trình dạng hình vẽ (swimlane diagram). Toàn bộ nội dung của quy trình xét thi đua khen thưởng (tên các lane, các bước xử lý, điểm rẽ nhánh, cơ sở dữ liệu) đã được đọc trực tiếp từ ảnh `tr020.jpg` và trích xuất chi tiết thành bảng và mô tả luồng.
  - Ở trang 21 (`tr021.jpg`): Phần hình chụp sổ tay viết tay bên phải có một số chữ viết tắt nghiệp vụ thực tế (như "Trạm Q/quan", "Trạm TĐ", "Ap Team", "Data staging", "ESB/ETL"). Các chữ này được ghi nhận đúng theo nét bút thực tế trên ảnh sổ tay.
  - Ở trang 23 (`tr023.jpg`): Dòng chữ cuối cùng của cột giữa bị mất chữ ở đuôi trên slide gốc: "Nên có câu hỏi về đánh giá (lời khuyên) đối với qui trình hiệ" (nguyên văn bị cụt ở chữ "hiệ", suy đoán là "hiện tại" hoặc "hiện hành" nhưng nội dung trích vẫn ghi nhận đúng hiện trạng văn bản).
  - Ở trang 24 (`tr024.jpg`): Đồ thị tiến hóa giao diện sử dụng cụm từ nguyên văn `Độ "vất vả" để làm` cho trục Y; trích xuất giữ nguyên cụm từ này không chỉnh sửa.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 25-30
- Toàn bộ 6 hình ảnh (`tr025.jpg` đến `tr030.jpg`) đã được mở xem trực tiếp và phân tích đầy đủ.
- *Đáng chú ý*: Tại trang 29 (`tr029.jpg`), sơ đồ chi tiết bên phải tích hợp số lượng rất lớn các luồng nghiệp vụ đào tạo và thư viện với cỡ chữ rất nhỏ; tài liệu không có văn bản giải thích đi kèm ngoài tiêu đề "Ví dụ: phân tích quy trình" nên nội dung đã được đọc và trích nguyên văn tối đa trực tiếp từ sơ đồ ảnh.
- *Chưa kiểm chứng*: Các mã số `Story 1` đến `Story 20` trên sơ đồ trang 30 là ví dụ minh họa trực quan cho phương pháp phân tầng Story Mapping của tác giả tài liệu, không gắn với một mã dự án cụ thể nào trong văn bản.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 31-36
- Toàn bộ 6 hình ảnh (`tr031.jpg` đến `tr036.jpg`) đã được mở xem trực tiếp và phân tích đầy đủ.
- *Đáng chú ý*: Tại trang 32 (`tr032.jpg`), sơ đồ kiến trúc tổng thể "Big picture - Component Diagram" bị một biểu tượng logo lớn `Microsoft Excel Worksheet` chèn đè ở chính giữa làm che khuất một số đường nối trung tâm; đồng thời kích thước chữ trong các khối component nhỏ của sơ đồ này bị mờ khi chụp thu nhỏ, tuy nhiên các nhóm component chính và liên kết hai ví dụ `WBS Detail`, `Dự toán chi phí theo UC` vẫn xác định rõ.
- *Chưa kiểm chứng*: File Excel thực tế của hai tài liệu liên kết `WBS Detail` và `Dự toán chi phí theo UC` không đính kèm bên trong nội dung PDF nên chi tiết các công thức và bảng tính bên trong các file đó chưa thể kiểm chứng.
