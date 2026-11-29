---
id: Design:cong-ty-video-detail-design-ba-sa
kind: Design
title: Thiết kế chi tiết (Detail Design) cho BA và SA từ video đào tạo
owner_role: lead
keywords: detail design, BA, SA, vòng đời phần mềm, V-model, Use Case, User Story, Sequence Diagram, ERD, RTM, Sizing, Microservice
summary: Tổng hợp quy trình phân tích thiết kế chi tiết cho BA và SA từ video đào tạo nội bộ, kèm mốc thời gian, thuật ngữ, công cụ, lỗi thường gặp và đối chiếu khác biệt với bộ slide chuẩn.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Thiết kế chi tiết (Detail Design) cho BA và SA từ video đào tạo

> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

## 1. Chủ đề và đối tượng
- **Chủ đề:** Quy trình phân tích yêu cầu, thiết kế hệ thống và lập tài liệu Detail Design từ khảo sát nghiệp vụ đến triển khai, kiểm thử và ước lượng hạ tầng (`[0:00]–[1:21:05]`).
- **Đối tượng:** BA, SA, Tech Lead, Developer và Tester tham gia dự án Agile/Scrum hoặc dự án quy mô lớn (`[0:00]`, `[4:41]`, `[29:15]`).

## 2. Các phần của video theo mốc thời gian
1. `[0:00]–[6:50]`: Vai trò BA trong vòng đời phần mềm (SDLC, Agile/Scrum, V-Model), quản lý thay đổi, BACCM.
2. `[6:58]–[12:03]`: Lập kế hoạch phân tích, khơi gợi yêu cầu, RACI, Power/Interest, phạm vi và Scope Creep.
3. `[12:03]–[21:05]`: Phân loại tài liệu, UML (Structure vs Behavioral), Business Process (Swimlane), phân tầng 7–10 cấp và Jira.
4. `[21:05]–[29:48]`: Yêu cầu chức năng vs phi chức năng, phỏng vấn, 4 bậc UI/UX, 5 loại câu hỏi, kiến trúc tập trung/phân tán.
5. `[29:48]–[38:47]`: Nhánh User Story (Story Map, Epic) vs Use Case (Component Diagram, trang A4, Include/Extend/Generalization).
6. `[38:47]–[51:53]`: Đấu thầu (Use Case vs User Story), INVEST, Transaction, Sequence, Activity, ERD và Mockup Design.
7. `[51:53]–[1:02:03]`: Deployment Diagram, đồng bộ AD, tích hợp máy-máy, RTM, 4 loại test + Regression, chi phí vòng đời.
8. `[1:02:03]–[1:14:11]`: Thiết kế sơ bộ, hạ tầng mạng, cân bằng tải, trục tích hợp (ESB/ETL), SSO, độ phức tạp và chào thầu.
9. `[1:14:11]–[1:21:05]`: Thiết kế kỹ thuật (Microservice, API, Cache, DB), Sizing hạ tầng, cấu trúc Service, DoD và file SRS/RTM.

## 3. Quy tắc, quy trình và bước làm (đúng thứ tự)
1. **Vai trò BA theo vòng đời (`[0:00]–[1:50]`):** Khảo sát/định nghĩa yêu cầu -> phân tích, viết và xác nhận tài liệu -> thiết kế (System, Kiến trúc, Phần mềm, Yêu cầu, Chức năng) -> hỗ trợ dev/nghiệp vụ -> chuẩn bị Test Case và cập nhật RTM -> viết tài liệu yêu cầu deploy (cài đặt gì, server nào, gói cài đặt) -> vận hành/bảo trì (Activity Sheet). Trong Scrum, mỗi Sprint 1–4 tuần thu nhỏ cả vòng đời này (`[0:08]`, `[2:23]`).
2. **Đối ứng V-Model (`[2:59]–[3:42]`):** Feature List/Yêu cầu -> UAT; Functional Design -> System Test; High-Level Design -> Integration Test; Detail Design -> chuẩn bị testing và chạy Function Test; viết code -> Unit Test.
3. **Quản lý thay đổi (`[4:55]–[5:26]`):** Mọi thay đổi sau ước lượng đều là Change Request (CR), phải đánh giá tác động, thời gian tăng/giảm và cập nhật lại plan; không tự ý nhận làm mà không cập nhật kế hoạch.
4. **Lập kế hoạch & khơi gợi (`[6:58]–[10:14]`):** Lên kế hoạch, gắn kết bên liên quan, quản trị, lưu trữ đúng kho quy định, cải tiến hiệu suất. Xác định nguồn yêu cầu (người, tài liệu, hệ thống), phân vai RACI, phân loại theo ma trận Power/Interest (4 nhóm).
5. **Quản lý phạm vi (`[10:14]–[12:03]`):** Nêu rõ phần thuộc và không thuộc dự án, ràng buộc, giả định (giả định sai gây CR lớn). Kiểm soát Scope Creep (do quản lý lỏng lẻo, thiếu thông tin/chuyên gia hoặc dev tự vẽ thêm).
6. **Chọn nhánh tài liệu (`[12:17]–[13:14]`):** Khởi đầu giống nhau bằng Business Process; sau đó chọn (a) User Story -> User Story Map + mô tả User Story, hoặc (b) Use Case UML -> Use Case Diagram + Description. Các bước sau giống nhau (Class, Object, Sequence, State Machine, Activity, Component, Deployment).
7. **Phân tích nghiệp vụ (`[14:38]–[18:18]`):** Phỏng vấn từ cấp cao nhất xuống và từ cấp thấp nhất lên rồi gộp (merge) lại. Vẽ Business Process dùng Swimlane (mỗi Lane là 1 Actor), phân biệt nét liền (tin học hóa trên phần mềm) và nét đứt (thủ công bên ngoài) (`[32:07]–[32:40]`).
8. **Phân rã & quy tắc trang A4 (`[18:35]–[19:44]`, `[33:16]–[35:52]`):** Dự án lớn chia 7–10 tầng (Mục tiêu -> Hạ tầng -> Kiến trúc -> Package -> Sub-package -> Module -> Form/Page -> Thao tác). Component Diagram phải phủ hết nghiệp vụ và **bóc tách lớp sao cho mỗi diagram vừa 1 trang A4** (cỡ chữ đọc được mới ký, tối đa A3 gập đôi).
9. **Use Case & Sequence (`[36:52]–[37:40]`, `[42:17]–[45:19]`):** Actor có Generalization; Use Case có `<<include>>` (bắt buộc làm B trước A) và `<<extend>>` (tùy chọn). **Use Case > 12 transaction buộc phải tách nhỏ.** Số transaction trong Sequence Diagram phải khớp 1-1 với Use Case Description, đi qua các tầng kiến trúc; sau đó vẽ Activity Diagram.
10. **Thiết kế CSDL (`[46:50]–[50:31]`):** Không nhảy thẳng vào vẽ bảng DB. Đi từ: Bài toán thực tế -> ERD (Entity, loại thuộc tính, quan hệ nhiều-nhiều có thuộc tính riêng) -> TRD -> triển khai DB; chứng minh tập bảng phủ hết nghiệp vụ.
11. **RTM & Kiểm thử (`[54:42]–[59:08]`):** Truy vết Requirement ID -> Tài liệu (BRD, SRS, UI) -> toàn bộ file code commit Git (không thiếu file nào) -> 4 loại test (Unit, Integration, System, UAT) + Regression Test.
12. **Thiết kế kỹ thuật & Sizing (`[1:08:34]–[1:18:50]`):** Nghiệp vụ -> Mô hình logic -> Hạ tầng/triển khai chi tiết (Microservice qua Gateway, Load Balancing, Service Registry, Logging/Monitoring, SSO, ESB/ETL) -> Phân rã layer công nghệ -> Sizing (cấu hình máy, CPU core, băng thông, data, thời điểm tăng/giảm máy và tổng chi phí 1 năm).
13. **Definition of Done (`[1:19:50]–[1:20:36]`):** Task chỉ Done khi xong thiết kế, Test Case và cập nhật RTM; Epic chỉ Done khi update xong RTM và bàn giao đủ.

## 4. Thuật ngữ và định nghĩa trong video
- **Actor (`[16:18]–[17:08]`):** Tác nhân (người, phòng ban, máy móc hoặc phần mềm ngoài) tác động tới hệ thống.
- **Test hộp trắng vs hộp đen (`[3:42]–[4:13]`):** Hộp trắng viết code test code; hộp đen kiểm tra đầu vào, đầu ra và logic.
- **Scope Creep (`[11:16]–[11:56]`):** Phình phạm vi mất kiểm soát (Technical Scope Creep do kỹ thuật vẽ thêm; Business Scope Creep do vỡ phạm vi nghiệp vụ).
- **Chức năng vs Phi chức năng (`[21:05]–[23:31]`):** Chức năng là hành vi phần mềm; Phi chức năng (chất lượng, đáp ứng, toàn vẹn, bảo mật, di động) là **nguyên nhân chính dẫn đến thay đổi công nghệ** (tách lớp, Microservice, SOA).
- **Transaction (`[41:49]–[42:05]`):** Một lượt người dùng tác động hệ thống và hệ thống phản hồi xong.
- **4 loại test (`[56:13]–[59:08]`):** Unit (code test code); Integration (tích hợp module/hệ thống ngoài); System (toàn hệ thống, chi phí lớn nhất); UAT (vai người dùng test nghiệp vụ); Regression (test hồi quy chỗ bị ảnh hưởng).
- **HA (`[1:14:20]`):** High Availability — 1 nút chết thì nút khác lập tức thay thế.
- **Sizing (`[1:16:48]–[1:17:43]`):** Tính quy mô cấu hình hạ tầng theo tải/dữ liệu tăng trưởng để ra tổng chi phí (1 năm).

## 5. Ví dụ và con số cụ thể
- **Sprint:** 1–4 tuần (`[2:23]`); User Story hoàn thành trong tối đa 1 Sprint (1–2 tuần) (`[40:42]`).
- **Test hộp trắng:** tăng chi phí dự án khoảng **3 lần** (`[4:13]`).
- **Ước lượng:** yêu cầu ban đầu chỉ là bề nổi tảng băng chìm (`[27:01]–[27:17]`).
- **Ví dụ nghiệp vụ:** Quản lý trung tâm đào tạo (`[28:03]`), thanh toán siêu thị (`[31:59]`), app nấu ăn gợi ý món (`[45:29]`), hệ thống quan trắc khổ A2 (`[34:06]`), e-commerce đơn giản gồm Load Balancer + 3 App Server + Cache + FTP + DB + AD (`[52:01]–[53:46]`).
- **Ngưỡng Use Case:** > **12 transaction** phải tách (`[42:23]`).
- **Test case:** dự án thực tế riêng auto test đã 500–700 case (`[58:44]`).
- **Chi phí vòng đời:** Bảo trì 50%, Lập trình 8% (`[1:01:28]–[1:01:33]`; phụ đề nhầm số kiểm thử/thiết kế, xem mục 9).
- **Chào thầu:** thường cấp thiết kế sơ bộ và **1 tháng** để nhà thầu đọc, báo giá (`[1:13:28]`).

## 6. Công cụ nhắc tới và cách dùng
- **Jira (`[19:51]–[20:48]`, `[30:38]–[31:40]`):** Quản lý 3 cấp (Release Phase/Epic -> User Story -> Activity/Sub-task); không thấy cấu trúc 7–10 tầng nên phải xem tài liệu thiết kế.
- **Figma (`[24:44]`, `[25:57]`, `[27:09]`, `[50:46]`):** Vẽ Mockup/Prototype; không thể chỉ nhìn Figma để ước lượng code vì thiếu logic ngầm.
- **Git (`[55:35]–[55:51]`):** Mọi file code commit lên Git phải liệt kê đủ trong RTM.
- **Active Directory (AD) (`[53:18]–[53:46]`):** Quản lý user tập trung; app đồng bộ và xác thực qua AD (AD xóa thì app phải xóa).
- **Công nghệ khác:** Load Balancer (F5/Proxy), Cache, FTP, ESB/ETL, SSO/JWT (Public/Private key, refresh token), Kafka/Message Queue, SQL/NoSQL/Time-series DB, Spring Boot (Controller/Service/DAO/Exception/Log).

## 7. Lưu ý và lỗi thường gặp
- **Không phỏng vấn sếp và nhân viên chung lúc (`[23:56]–[24:16]`):** Sếp nói có, nhân viên nói không; phải tách riêng.
- **Vẽ mockup trắng đen trước (`[26:04]–[26:18]`):** Tránh cãi nhau về màu sắc khi họp khách hàng.
- **Không đếm màn hình tính tiền (`[51:14]–[51:45]`):** 1 form có thể chứa nhiều Use Case; tính chi phí theo Use Case.
- **Bỏ qua ERD khi vẽ DB (`[46:50]–[50:05]`):** Dễ thiếu bảng/dữ liệu, nhất là quan hệ nhiều-nhiều có thuộc tính riêng khi dùng ORM.
- **Thiếu Diagram khi Regression Test (`[58:00]–[59:08]`):** Không có Business Flow/Communication Diagram sẽ phải chạy lại toàn bộ System Test.
- **"Code xong mới phân tích" (`[1:01:44]–[1:01:53]`):** Phân tích theo code đã viết thay vì thiết kế chuẩn.
- **Hiểu hời hợt SSO (`[1:09:50]–[1:10:24]`):** Chỉ biết JWT mà quên sync key, mã hóa mật khẩu, refresh token, Public/Private key.

## 8. Chỗ video nói khác slide (`Design:cong-ty-detail-design-v35`)
- **Pha Deploy (`[1:16]–[1:32]` vs tr.9):** Slide ghi BA viết User Manual và Train user; video nói đội khác làm, nhóm hiện tại viết **tài liệu yêu cầu deploy** (cài gì, server nào, gói cài đặt).
- **V-Model (`[3:25]–[3:42]` vs tr.10):** Video bổ sung **Detail Design** gắn với chuẩn bị testing và Function Test (hộp đen), code gắn Unit Test; nêu chi phí hộp trắng gấp ~3 lần.
- **User Story vs Use Case (`[12:17]–[13:14]`, `[38:47]` vs tr.30–40):** Slide trình bày nối tiếp; video tách làm 2 nhánh lựa chọn từ đầu và nhấn mạnh Use Case là chuẩn duy nhất tính giá thầu.
- **Quy tắc thực chiến ngoài slide:** Vẽ vừa trang A4 (`[33:32]`), Use Case > 12 transaction phải tách (`[42:23]`), tách sếp–nhân viên khi phỏng vấn (`[23:56]`), FE viết UAT hợp lý hơn BE (`[57:25]`), DoD gắn RTM (`[1:19:58]`), và thực tế công ty **gom vào 1 file SRS/tổng hợp** thay vì tách nhiều file dày (`[1:20:13]–[1:20:36]`).
- **Lỗi slide khi giảng (`[1:08:22]`):** File gốc quá to nên mất ảnh khi mở trên Google Drive (khoảng trang 86).

## 9. Chỗ nghe không rõ hoặc đoán từ phụ đề
- **Sai số liệu chi phí (`[1:01:28]–[1:01:33]`):** Phụ đề ghi `200%` (kiểm thử) và `97%` (thiết kế); đối chiếu slide tr.66 là **25%** và **17%**.
- **Từ nhận sai chính tả:** `spin` (Sprint), `diploy`/`lo` (deploy), `test cy`/`t cây` (Test Case), `scamter` (Scrum Master), `tộc trắng tập đen` (hộp trắng/đen), `book business analy core concept` (BACCM), `RAC` (RACI), `Power Invest` (Power/Interest), `scope cp`/`grip` (Scope Creep), `uscate`/`usate`/`USA`/`UK` (Use Case), `lens` (Lane), `tiết độc hóa` (tin học hóa), `compion` (Component), `tron` (Transaction), `IAD` (ERD), `Load và đơ sinh`/`fi` (Load Balancing/F5), `reaction test` (Regression Test), `UIT` (UAT), `dây L Beuty`/`Sinky` (JWT/Sync key), `đ đ`/`GDTM` (DoD/RTM), `SAS`/`SS` (SRS/SS), `B` (BRD), `Microsoft` ở `[1:14:11]` (Microservice).
- **Nhiễu/rời rạc:** `[15:13]–[15:41]` (chuyển slide), `[1:19:30]` (`anti resip diagram` — đoán là ERD hoặc Sequence Diagram cho Like/Dislike).
