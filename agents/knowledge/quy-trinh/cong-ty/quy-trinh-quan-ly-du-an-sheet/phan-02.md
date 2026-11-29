---
id: Design:cong-ty-quan-ly-du-an-phan-02
kind: Design
title: Phần phan-02 trong Quy trình quản lý dự án (tài liệu công ty)
owner_role: lead
keywords: phần phan-02 quản lý dự án project management kế hoạch vai trò báo cáo rủi ro
summary: Phần phan-02 của Quy trình quản lý dự án (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-quan-ly-du-an
---
# Phần phan-02

> **Loại: tham khảo.** Tách từ `quy-trinh-quan-ly-du-an.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Project Management Process (trang 19-24)
- Quy tắc 6 bước cốt lõi quản lý dự án — Xác định vấn đề -> Phát triển giải pháp -> Lập kế hoạch -> Triển khai -> Giám sát kiểm soát -> Kết thúc — (tr.19)
- Tiêu chuẩn 6 câu hỏi lập kế hoạch dự án — Kế hoạch phải trả lời: Làm gì? Ai làm? Làm thế nào? Khi nào làm? Chi phí? Cần phương tiện gì? — (tr.19)
- Tiêu chuẩn 3 câu hỏi giám sát và kiểm soát — Có đang đi đúng mục tiêu? Nếu không, phải làm gì? Kế hoạch có nên thay đổi không? — (tr.19)
- Tiêu chuẩn 3 câu hỏi kết thúc dự án (Họp rút kinh nghiệm/Post-mortem) — Đã làm tốt việc gì? Việc gì cần cải tiến? Chúng ta học được gì nữa? — (tr.19)
- Nguyên lý phân tầng Vòng đời dự án và Vòng đời quản lý dự án — Trong dự án phần mềm, mỗi giai đoạn kỹ thuật (Design, Code, Test, Train, Implement) đều phải thực thi đầy đủ 5 nhóm quy trình quản trị (Initiating, Planning, Executing, Monitoring & Controlling, Closing) — (tr.20)
- Nguyên lý đóng dự án — "Before you start anything, learn how to finish it" (Trước khi bắt đầu bất cứ điều gì, hãy học cách kết thúc nó) — (tr.21)
- Quy trình khởi tạo dự án thực tế — Đi tuần tự qua: Business Case -> Project Brief -> Project Proposal -> ISSC -> Project Charter -> Phê duyệt [V] — (tr.22)
- Quy trình lập kế hoạch thực tế — Xuất phát từ Project Scope Baseline -> lập WBS -> rẽ nhánh lập kế hoạch Nguồn lực/Chất lượng/Kiến trúc/Thay đổi và Mua sắm/Giao tiếp/Đào tạo/Rủi ro -> tổng hợp thành Project Plan -> Planning Completion — (tr.22)
- Quy trình thực thi dự án thực tế — Direct & Manage Project Execution -> Conduct Procurement -> Perform QA -> Distribute Project Information -> Manage Stakeholders -> Executing & Directing — (tr.22)
- Quy trình giám sát & kiểm soát thực tế — Status Report -> Administer Procurement -> Report Performance -> Monitor & Control risk -> Quality Control -> Change Control -> Production Readiness -> Monitoring & Controlling — (tr.22)
- Quy trình kết thúc dự án thực tế — Project Closure Documents -> Close Procurement -> Production Deployment -> Project Closure meeting — (tr.22)
- Cấu trúc chuẩn PMBOK 4th Edition — Gồm 9 Knowledge Areas và 42 Processes chia thành 5 nhóm quy trình — (tr.23)
- Cấu trúc chuẩn PMBOK 5th Edition — Gồm 10 Knowledge Areas (bổ sung riêng Stakeholder Management) và 47 Processes chia thành 5 nhóm quy trình — (tr.24)
- Quy tắc quy trình đầu ra tối hậu — Nhóm quy trình Closing sau khi hoàn tất sẽ nghiệm thu và tạo ra Final Product, Service, or Result — (tr.23)
- Quy tắc các vùng kiến thức chỉ xuất hiện ở khâu Planning — Scope, Time, Cost, Risk trong PMBOK 5th Edition không có quy trình thực thi trực tiếp (Executing = 0 quy trình), chỉ có Planning và Controlling — (tr.24)

### Software Development Life Cycle và Check list các Phase (Initiation, Planning/Definition, Execution/Solution, Execution/Construction, Closing/Transition)
- Vòng đời phần mềm SDLC chuẩn hóa theo CMMI gồm 6 giai đoạn (Stages): Initiation ➔ Definition ➔ Solution ➔ Construction ➔ Transition ➔ Termination — "Software Development Life Cycle" — (tr.25).
- Các giai đoạn tương ứng với các vòng lặp (Iterations): Initiation (Start), Definition (Def), Solution (Sol1, Sol2), Construction (Con1, Con2, Con3), Transition (Tran1, Tran2), Termination (Close) — "Software Development Life Cycle" — (tr.25).
- Khung quy trình chia làm 3 nhóm chính: MANAGEMENT, ENGINEERING, SUPPORT tương ứng với các Process Area của CMMI — "MANAGEMENT", "ENGINEERING", "SUPPORT" — (tr.25).
- May đo quy trình (Tailoring) và xác định điều lệ dự án (Project Charter) phải thực hiện ngay tại giai đoạn Initiation bằng biểu mẫu "Tailoring sheet" / "Tailoring Result Template" — "Tailoring sheet", "Tailoring Result Template" — (tr.25, tr.26).
- Quy tắc bắt buộc trong ước lượng: Tại Initiation, ước lượng WBS là tùy chọn không bắt buộc ("Estimate WBS (không bắt buộc)"); nhưng khi sang giai đoạn Planning (Definition), ước lượng theo WBS là bắt buộc tuyệt đối ("Estimate WBS (bắt buộc)") song song với Estimate UCP — "Estimate WBS (không bắt buộc)", "Estimate WBS (bắt buộc)" — (tr.26, tr.27).
- Thực hành tốt nhất và bài học kinh nghiệm cốt lõi (Best Practice & Lesson Learned): Tài liệu kiểm soát dự án "Project Control Document" bắt buộc phải được thiết lập và quản lý gắn liền với tiến độ dự án ("Project Schedule") từ giai đoạn Definition và duy trì kiểm soát xuyên suốt Solution, Construction, Transition — "Project Control Document", "Lesson Learned!", "BEST PRACTICE" — (tr.27, tr.28, tr.29, tr.30).
- Chế độ ghi chép và báo cáo hàng ngày thường trực: "TimeSheet" và "Nhật ký thi công" được đánh số 0, bắt buộc thực hiện trong tất cả các giai đoạn từ Initiation, Definition, Solution, Construction đến Transition — "0 TimeSheet", "0 Nhật ký thi công" — (tr.26, tr.27, tr.28, tr.29, tr.30).
- Hệ thống báo cáo định kỳ CI Report: Giai đoạn Planning (Definition) yêu cầu Internal Weekly Report, External Weekly Report, External Monthly Report; khi bước sang các giai đoạn triển khai (Solution, Construction, Transition) chuyển thành Internal Weekly Report, External Weekly Report, Test Report, Training Report summary — "CI Report" — (tr.27, tr.28, tr.29, tr.30).
- Quy trình quản lý yêu cầu và ma trận truy vết (RTM): Lập từ Definition thông qua UC (từ Sheet UC trong file Tổng dự toán), SRS, RTM; RTM phải được duy trì cập nhật và kiểm soát liên tục qua các giai đoạn Solution, Construction, Transition để chống thất thoát yêu cầu — "UC (Sheet UC, file Tổng dự toán)", "SRS", "RTM" — (tr.25, tr.27, tr.28, tr.29, tr.30).
- Quy trình thiết kế và phát triển kỹ thuật: Thiết kế kiến trúc giải pháp SAD (Solution Architec Design) thực hiện tại Definition và Solution; thiết kế chi tiết DDD và thiết kế cơ sở dữ liệu DataBase Design thực hiện tại Solution và Construction — "SAD", "DDD", "DataBase Design" — (tr.25, tr.27, tr.28, tr.29).
- Quy trình kiểm thử và nghiệm thu người dùng: Lập Test Plan và UAT plan từ giai đoạn Definition; phát triển test cases và unit test ở Solution; thực thi kiểm thử và xuất Test Reports tại Construction; tại Transition bắt buộc thực hiện kiểm thử nghiệm thu và phát hiện lỗi rò rỉ ("Execute UAT & Detect Leakage!") — "Execute UAT & Detect Leakage!" — (tr.25, tr.27, tr.30).
- Bộ hồ sơ nghiệm thu đóng dự án (UAT Delivery Package): Tại Transition phải hoàn tất 4 tài liệu nghiệm thu then chốt: UAT Plan, UAT Test Scearios, VAL UAT Report và User Manual kèm UAT Protocal — "UAT Protocal", "VAL UAT Report", "User Manual" — (tr.30).
- Quy trình quản lý cấu hình và đo lường: Kế hoạch CM Plan và MA Plan lập tại Initiation/Definition; báo cáo CM report và thu thập số liệu đo lường MA Collection (dùng biểu mẫu MA Form) phải được thực hiện định kỳ qua từng giai đoạn — "CM report", "MA Collection (MA Form)" — (tr.25, tr.26, tr.27, tr.28, tr.29, tr.30).
- Quy trình kiểm tra chất lượng độc lập (QA/PPQA): Hoạt động QA được lên kế hoạch (QA Plan) từ Initiation/Definition; sang giai đoạn thực thi phải thực hiện kiểm tra đánh giá theo "Project Audit checklist", lập báo cáo "PPQA Summary Audti report" và ghi vết xử lý sự không phù hợp tại "NCTracking Log" — "Project Audit checklist", "PPQA Summary Audti report", "NCTracking Log" — (tr.28, tr.29, tr.30).
- Quy tắc kiểm soát thay đổi: Bắt đầu từ giai đoạn Solution, mọi thay đổi phải được quản lý chặt chẽ qua cặp tài liệu Change Request Form và Change Request Log — "Change Request Form", "Change Request Log" — (tr.28, tr.29, tr.30).

---

### Check list for Closing Phase (Termination) và Vai trò của nhà quản lý dự án
- Bộ 4 mục tiêu trách nhiệm cốt lõi của PM: PM chịu trách nhiệm chính đảm bảo mọi công việc hoàn thành: (1) đúng thời gian, (2) trong ngân sách được cấp, (3) theo quy mô xác định, (4) đạt yêu cầu chất lượng đề ra — "Trách nhiệm chính của nhà quản lý dự án là đảm bảo mọi công việc được: Hoàn thành đúng thời gian. Trong ngân sách được cấp. Theo quy mô xác định. Đạt yêu cầu chất lượng đề ra." — (tr.32).
- Tiêu chuẩn định vị nghề nghiệp quản lý: Quản lý dự án được chuẩn hóa là một nghề chuyên nghiệp chứ không đơn thuần chỉ là một công việc sự vụ — "Công tác quản lý là một nghề chứ không đơn thuần là một công việc." — (tr.32).
- Phong cách quản lý PUSH vs PULL: Phân biệt rõ vai trò quản lý truyền thống (Manager - PUSH: đẩy công việc từ phía sau) với vai trò lãnh đạo (Leader - PULL: tiên phong kéo và dẫn dắt đội ngũ tiến về phía trước) — "Manager PUSH", "Leader PULL" — (tr.32).
- Quy tắc tư duy "Tinh thần tiên phong" (chống tư tưởng đối phó): PM phải chủ động tìm hiểu xung quanh để phát hiện việc cần làm thúc đẩy tổ chức; không thụ động chờ xin phép hay chờ được giao việc mới làm — "Không cần xin phép phải được giao việc mới làm ➔ Được gọi là “Tinh thần tiên phong” (Trái ngược với tư tưởng đối phó)" — (tr.33).
- Tiêu chuẩn liên kết mục tiêu dự án với tổ chức: PM bắt buộc phải hiểu nhiệm vụ, tầm nhìn của tổ chức và vị trí chiến lược của dự án trong tổ chức để lèo lái dự án mang lại lợi ích thực tế cho tổ chức — "Hiểu nhiệm vụ và tầm nhìn của tổ chức; Vị trí của dự án mình đang quản lý trong tổ chức; Lèo lái dự án, đảm bảo dự án mang lại lợi ích cho tổ chức" — (tr.34).
- Bản chất phi kỹ thuật của quản lý dự án: Quản lý dự án không phải là công việc kỹ thuật thuần túy mà trọng tâm nằm ở năng lực xử lý vấn đề con người — "Quản lý dự án không phải là công việc kỹ thuật." — (tr.35).
- Tiêu chuẩn kỹ năng nhân văn: PM phải lấy "Các kỹ năng nhân văn" làm kỹ năng hàng đầu nhằm điều khiển công việc đạt mục tiêu và khích lệ nhân viên cống hiến vượt trên "mức tối thiểu chấp nhận được" — "Kỹ năng đầu tiên, “Các kỹ năng nhân văn”" — (tr.35).
- Quy tắc định hướng con người (Human-oriented): Căn nguyên mọi rắc rối lớn của dự án bắt nguồn từ việc PM tiếp cận theo "định hướng vật chất" thay vì "định hướng con người" (`$$$ > Con người`) — "Đây là “căn nguyên của mọi rắc rối lớn”. Nhiều PM tiếp cận theo “định hướng vật chất” chứ không phải “định hướng con người”" — (tr.35).
- Nguyên lý thực tế về quyền hạn của PM: Về mặt hình thức PM gánh rất nhiều trách nhiệm nhưng thường không được trao quyền hành chính thức tương xứng ("Không có quyền hành gì") — "PM chịu rất nhiều trách nhiệm; Không có quyền hành gì" — (tr.36).
- Quy tắc mở rộng thẩm quyền chủ động: Thẩm quyền không tự nhiên được ban phát mà do sự tự tin và sẵn sàng gánh vác của chính PM ("bạn sẵn sàng nhận bao nhiêu thẩm quyền thì bạn sẽ có được bấy nhiêu; Ai tin tưởng vào thẩm quyền của mình thì sẽ thực sự có được nó") — "Ai tin tưởng vào thẩm quyền của mình thì sẽ thực sự có được nó" — (tr.36).
- Quy tắc hành động độc lập của PM (Action Rule): Thay vì thụ động xin ý kiến cấp trên trước mọi việc, PM phải tự đưa ra quyết định, chủ động triển khai hành động phù hợp (với điều kiện tiên quyết là không vi phạm chính sách của tổ chức), sau đó báo cáo kết quả đã hoàn thành cho sếp — "Thay vì xin ý kiến sếp, hãy tự đưa ra quyết định, triển khai các hành động phù hợp (không vi phạm chính sách) ➔ thông báo với sếp việc đã làm." — (tr.36).
- Tiêu chuẩn đóng dự án (Phase F. Termination): Checklist đóng dự án bắt buộc hoàn tất đầy đủ 13 nhóm hạng mục từ TimeSheet, Nhật ký thi công, Project Control Document, các báo cáo CI/External/Test/Training, Issues Log, Risk Log, Guide Line, Release Notes, Test Cases & Review Logs, Code Review (kèm frontend, test case, integration review), CM report, MA Form, PPQA Audit report / NCTracking Log đến DAR — "Check list for Closing Phase (F. Termination)" — (tr.31).

---

## Biểu mẫu, cột, trường, ID

### Project Management Process (trang 19-24)
Các tài liệu, biểu mẫu, kế hoạch và cột mốc phê duyệt (tr.22):
- Tài liệu khởi tạo (Initiation Documents):
  - `Business Case` (Hồ sơ kinh doanh)
  - `Project Brief` (Bản tóm tắt dự án)
  - `Project Proposal` (Đề xuất dự án)
  - `ISSC` (Hội đồng/Ban chỉ đạo an toàn thông tin hoặc phê duyệt dự án - Information Systems Steering Committee)
  - `Project Charter` (Điều lệ dự án)
  - Điểm kiểm soát phê duyệt: Ký hiệu `[ V ]`
- Tài liệu và kế hoạch giai đoạn lập kế hoạch (Planning Plans & Baselines):
  - `Project Scrop Baseline` *(Project Scope Baseline - Đường cơ sở phạm vi)*
  - `WBS` (Work Breakdown Structure - Cấu trúc phân rã công việc)
  - `Resource/ Roles Plan` (Kế hoạch vai trò và nguồn lực)
  - `Quality plan` (Kế hoạch chất lượng)
  - `Architectural Review` (Đánh giá kiến trúc kỹ thuật)
  - `Change management plan` (Kế hoạch quản lý thay đổi)
  - `Procument Plan` *(Procurement Plan - Kế hoạch mua sắm)*
  - `Communication plan` (Kế hoạch truyền thông / giao tiếp)
  - `Training Plan` (Kế hoạch đào tạo)
  - `Risk Plan` (Kế hoạch quản lý rủi ro)
  - `Project Plan` (Kế hoạch dự án tổng thể)
  - Cột mốc hoàn thành kế hoạch: `Planning Completion`
- Tài liệu, hoạt động và cột mốc thực thi (Execution Deliverables):
  - `Direct & Manage Project Execution`
  - `Conduct Procurement`
  - `Perform QA` (Đảm bảo chất lượng)
  - `Distribute Project Information`
  - `Manage StakeHolders`
  - Cột mốc thực thi: `Executing & Directing`
- Báo cáo và kiểm soát giai đoạn giám sát (Monitoring & Controlling Reports):
  - `Status Report` (Báo cáo trạng thái)
  - `Administer Procurement` (Quản trị mua sắm hợp đồng)
  - `Report Performance` (Báo cáo hiệu suất)
  - `Monitor & Control risk` (Giám sát và kiểm soát rủi ro)
  - `Quality Control` (Kiểm soát chất lượng)
  - `Change Control` (Kiểm soát thay đổi)
  - `Production Readiness` (Đánh giá sẵn sàng vận hành thực tế)
  - Cột mốc hoàn thành giám sát: `Monitoring & Controlling`
- Tài liệu và cột mốc kết thúc dự án (Closure Documents & Events):
  - `Project Closure Documents` (Hồ sơ đóng dự án)
  - `Close Procurement` (Đóng hợp đồng mua sắm)
  - `Production Deployment` (Triển khai lên môi trường vận hành thực tế / Production)
  - Cuộc họp tổng kết kết thúc: `Project Closure meeting`

Mã định danh quy trình chuẩn PMBOK 4th Edition (tr.23):
- Integration: `4.1`, `4.2`, `4.3`, `4.4`, `4.5`, `4.6`
- Scope: `5.1`, `5.2`, `5.3`, `5.4`, `5.5`
- Time: `6.1`, `6.2`, `6.3`, `6.4`, `6.5`, `6.6`
- Cost: `7.1`, `7.2`, `7.3`
- Quality: `8.1`, `8.2`, `8.3`
- Human Resources: `9.1`, `9.2`, `9.3`, `9.4`
- Communications: `10.1`, `10.2`, `10.3`, `10.4`, `10.5`
- Risk: `11.1`, `11.2`, `11.3`, `11.4`, `11.5`, `11.6`
- Procurement: `12.1`, `12.2`, `12.3`, `12.4`

### Software Development Life Cycle và Check list các Phase (Initiation, Planning/Definition, Execution/Solution, Execution/Construction, Closing/Transition)
Danh mục biểu mẫu, mẫu tài liệu và vị trí dữ liệu được xác định cụ thể trong tài liệu:
1. `TimeSheet`: Biểu mẫu theo dõi thời gian lao động hàng ngày của nhân sự dự án (Mục 0).
2. `Nhật ký thi công`: Mẫu sổ nhật ký ghi nhận tiến trình, công việc thi công/phát triển hàng ngày (Mục 0).
3. `Tailoring Result Template` (hoặc `Tailoring sheet`): Mẫu bảng may đo/tùy biến quy trình dự án theo chuẩn CMMI (Mục 1).
4. `Project Charter`: Tài liệu điều lệ dự án (Mục 2 Phase A).
5. `PM Plan`: Kế hoạch tổng thể quản lý dự án (Mục 2 Phase B), tích hợp các mẫu khảo sát đào tạo (`Training Survey`), yêu cầu đào tạo (`Training Request`) và kế hoạch đào tạo (`Training Plan`).
6. `Project Schedule`: Tiến độ dự án, chứa biểu mẫu trọng tâm:
   - `Project Control Document`: Tài liệu kiểm soát dự án (Thực hành chuẩn Best Practice).
7. `Estimation`: Biểu mẫu ước lượng kích thước/nỗ lực phần mềm:
   - `Estimate UCP`: Mẫu ước lượng theo điểm trường hợp sử dụng (Use Case Points).
   - `Estimate WBS`: Mẫu ước lượng theo cấu trúc phân rã công việc (Work Breakdown Structure).
8. `Project Proposal` & `Proposal Prisentation`: Đề xuất dự án và bài thuyết trình đề xuất dự án (Mục 4 Phase A).
9. `Issues List` / `Issues Log`: Danh sách và sổ theo dõi vấn đề phát sinh dự án (Mục 5 Phase A, Mục 4/5 Phase B, C, D, E).
10. `Risk Management` / `Risk Plan` / `Risk Log`: Kế hoạch quản lý rủi ro và sổ nhật ký rủi ro (Mục 6 Phase A/B, Mục 5 Phase C/D, Mục 4 Phase E).
11. `Supplier Agreement Management`: Bộ tài liệu quản lý mua sắm/nhà cung cấp gồm:
    - `Purchase Request`: Phiếu yêu cầu mua sắm.
    - `Delivery Note`: Biên bản giao nhận hàng hóa/dịch vụ.
12. `Q&A`: Bảng quản lý các câu hỏi thắc mắc và nội dung giải đáp.
13. `Requirement DB (chưa có)`: Cơ sở dữ liệu yêu cầu (kèm mẫu `Non Functional Requirement` - Yêu cầu phi chức năng).
14. `UC`: Tài liệu Use Case, xác định cụ thể tại: **`Sheet UC, file Tổng dự toán`**.
15. `SRS`: Tài liệu đặc tả yêu cầu phần mềm (Software Requirements Specification).
16. `RTM`: Ma trận truy vết yêu cầu (Requirements Traceability Matrix).
17. `SAD (Solution Architec Design)`: Mẫu tài liệu thiết kế kiến trúc giải pháp.
18. `Detail design Document (DDD)`: Mẫu tài liệu thiết kế chi tiết chức năng/module.
19. `DataBase Design`: Mẫu tài liệu thiết kế cơ sở dữ liệu.
20. `installation Guide Line`: Mẫu tài liệu hướng dẫn cài đặt triển khai hệ thống.
21. `Build Plan (Product Integration)` / `Build Request` / `Build Notes` / `Release Notes`: Bộ biểu mẫu phát hành đóng gói gồm Kế hoạch build, Phiếu yêu cầu build, Ghi chú bản build và Ghi chú phát hành phiên bản.
22. `Unit Test Plan` & `Unit Test Case`: Kế hoạch và kịch bản/ca kiểm thử đơn vị.
23. `Test plan` & `Test Cases`: Kế hoạch kiểm thử hệ thống và danh sách ca kiểm thử.
24. `UAT Plan`, `UAT Test Scearios`, `UAT Protocal`, `VAL UAT Report`, `User Manual`: Bộ biểu mẫu phục vụ nghiệm thu người dùng và tài liệu hướng dẫn người sử dụng.
25. `Change Request Form` & `Change Request Log`: Phiếu đề nghị thay đổi và sổ nhật ký theo dõi thay đổi (Mục 9 Phase C, Mục 7 Phase D, Mục 5 Phase E).
26. `Review Plan` & `Review Logs`: Kế hoạch review và biên bản nhật ký review 6 góc độ (Test Plan, Design, Code, Test case, Integration plan, Code review font end).
27. `CM Plan` & `CM report`: Kế hoạch quản lý cấu hình và Báo cáo kiểm toán/hiện trạng cấu hình.
28. `MA Plan (Sheet MA Plan)` & `MA Collection (MA Form)`: Kế hoạch đo lường phân tích xác định tại **`Sheet MA Plan`** và Biểu mẫu thu thập số liệu đo lường **`MA Form`**.
29. `QA Plan`, `Project Audit checklist`, `PPQA Summary Audti report`, `NCTracking Log`: Kế hoạch QA, Bảng kiểm tra đánh giá chất lượng dự án, Báo cáo tổng hợp đánh giá chất lượng quy trình sản phẩm và Sổ nhật ký theo dõi sự không phù hợp (NC).
30. `DAR`: Biểu mẫu phân tích và ra quyết định (Decision Analysis And Resolution).

---

### Check list for Closing Phase (Termination) và Vai trò của nhà quản lý dự án
Danh mục biểu mẫu, hồ sơ và tài liệu được xác định trong phạm vi trang 31 – 36:
1. `TimeSheet`: Biểu mẫu chấm công / theo dõi giờ công dự án (Mục 0).
2. `Nhật ký thi công`: Sổ nhật ký thi công / triển khai công việc hàng ngày (Mục 0).
3. `Project Schedule`: Bảng tiến độ dự án (Mục 1), chứa biểu mẫu chuẩn:
   - `Project Control Document`: Tài liệu kiểm soát dự án (Best practice/Lesson learned cốt lõi).
4. `CI Report`: Báo cáo chỉ số kiểm soát liên tục (Mục 1), tích hợp:
   - `Internal Weekly Report`: Báo cáo nội bộ hàng tuần.
5. `External Weekly Report`: Báo cáo tuần gửi cho các bên liên quan bên ngoài (Mục 2), tích hợp:
   - `Test Report`: Báo cáo kiểm thử hoàn thành.
   - `Training Report summary`: Báo cáo tổng kết đào tạo dự án.
6. `Issues Log`: Sổ nhật ký theo dõi và xử lý các vấn đề dự án (Mục 3).
7. `Risk Log`: Sổ nhật ký ghi nhận và kiểm soát rủi ro (Mục 4).
8. `installation Guide Line`: Tài liệu hướng dẫn cài đặt triển khai phần mềm (Mục 5).
9. `Release Notes`: Tài liệu ghi chú bàn giao và phát hành phiên bản đóng dự án (Mục 6).
10. `Test Cases`: Danh mục kịch bản/ca kiểm thử (Mục 7), tích hợp bộ biên bản xem xét:
    - `Review Logs`: Nhật ký xem xét chất lượng (chữ màu đỏ).
    - `Test Plan review`: Biên bản xem xét kế hoạch kiểm thử (chữ màu đỏ).
    - `Design Review`: Biên bản xem xét thiết kế (chữ màu đỏ).
11. `Code Review`: Hồ sơ xem xét mã nguồn (Mục 8, chữ màu đỏ), tích hợp:
    - `Test case review`: Biên bản xem xét ca kiểm thử (chữ màu đỏ).
    - `Integration plan review`: Biên bản xem xét kế hoạch tích hợp (chữ màu đỏ).
    - `Code review font end`: Biên bản xem xét mã nguồn giao diện frontend (chữ màu đỏ, nguyên văn).
12. `CM report`: Báo cáo quản lý cấu hình tổng kết giai đoạn kết thúc (Mục 9).
13. `MA Collection (MA Form)`: Dữ liệu đo lường thu thập trên biểu mẫu chuẩn `MA Form` (Mục 10).
14. `Project Audit checklist`: Danh mục kiểm tra đánh giá chất lượng dự án (Mục 11), tích hợp:
    - `PPQA Summary Audti report`: Báo cáo tổng kết đánh giá chất lượng quy trình và sản phẩm (nguyên văn chữ "Audti").
    - `NCTracking Log`: Nhật ký theo dõi các điểm không phù hợp (Non-Conformance Tracking Log).
15. `DAR`: Tài liệu phân tích quyết định giải pháp kết thúc dự án (Mục 12).

---

## Liên kết

### Project Management Process (trang 19-24)
- Liên kết với `S05-c003` (trang 13-18):
  - Định nghĩa 5 nhóm quy trình quản trị tại trang 15-16 được phát triển trực tiếp thành sơ đồ quy trình dự án thực tế trang 22 và các chuẩn PMBOK trang 23, 24.
  - Khái niệm vòng đời dự án (`Project Life Cycle`) tại trang 17-18 được đối chiếu với `Project Management Life Cycle` trong mô hình dự án phần mềm tại trang 20.
  - Các đầu ra `Project Charter`, `Project Mgmt Plan (PMP)`, `Accepted Deliverables`, `Archived Documents` tại trang 18 được quy định vị trí cụ thể trong luồng quy trình thực tế ở trang 22.
- Liên kết tương hỗ giữa trang 22, 23 và 24:
  - Trang 22 là mô hình quy trình triển khai dự án thực tế tại doanh nghiệp (có thêm các bước đặc thù như ISSC, Architectural Review, Production Readiness, Production Deployment).
  - Trang 23 (PMBOK 4th Ed) và Trang 24 (PMBOK 5th Ed) là khung lý thuyết chuẩn quốc tế đóng vai trò hệ quy chiếu chuẩn mực. Điểm khác biệt lớn nhất giữa PMBOK 4th và 5th là PMBOK 5th tách `Stakeholder Management` thành một Knowledge Area riêng biệt (nâng từ 9 lên 10 Knowledge Areas và từ 42 lên 47 Processes).

### Software Development Life Cycle và Check list các Phase (Initiation, Planning/Definition, Execution/Solution, Execution/Construction, Closing/Transition)
- **`Sheet UC, file Tổng dự toán` (tr.27):** Hạng mục UC tại phase Planning/Definition liên kết trực tiếp với sheet mang tên `UC` nằm trong file bảng tính `Tổng dự toán` của dự án.
- **`Sheet MA Plan` (tr.26, tr.27):** Kế hoạch đo lường và phân tích (MA Plan) tại phase Initiation và Definition liên kết trực tiếp tới sheet `MA Plan` trong tài liệu/sổ đo lường dự án.
- **`MA Form` (tr.28, tr.29, tr.30):** Hoạt động thu thập số liệu đo lường MA Collection liên kết tới mẫu nhập liệu `MA Form`.
- **`Project Control Document` (tr.27, tr.28, tr.29, tr.30):** Được khoanh tròn đỏ và gắn nhãn liên kết với bài học kinh nghiệm (`Lesson Learned!`) và hướng dẫn chuẩn (`BEST PRACTICE`), liên kết trực tiếp bên trong mục `Project Schedule`.
- **Mối liên kết chu kỳ phát triển (SDLC):** 
  - Đầu ra của `Initiation` (Tailoring Result Template, Project Charter, Estimation) là căn cứ đầu vào cho `Definition` (PM Plan, SRS, SAD).
  - Đầu ra của `Definition` (SRS, SAD, DDD, Test Plan, RTM) là căn cứ bắt buộc cho giai đoạn triển khai `Solution` và `Construction` (Code, Build Plan, Test cases).
  - Đầu ra của `Construction` (Software Package, Build Notes, Release Notes, installation Guide Line) liên kết chuyển giao sang `Transition` để chạy UAT và phát hiện lỗi rò rỉ (`Detect Leakage!`).
- **Liên kết tiếp nối sang phần S05-c006:** Bảng checklist tại trang 30 kết thúc ở Phase E (Transition). Giai đoạn đóng dự án cuối cùng là Phase F (`Termination`) được trình bày tiếp nối ở trang 31 thuộc phần S05-c006.

---

### Check list for Closing Phase (Termination) và Vai trò của nhà quản lý dự án
- **Liên kết tiếp nối với phần S05-c005 (trang 25 – 30):**
  - Trang 31 (Bảng `F. Termination`) là giai đoạn khép lại toàn bộ vòng đời phát triển phần mềm (SDLC) 6 giai đoạn đã mở ra từ sơ đồ tổng thể trang 25 (`Initiation` ➔ `Definition` ➔ `Solution` ➔ `Construction` ➔ `Transition` ➔ `Termination`).
  - Hạng mục `Project Control Document` được đóng dấu `Lesson Learned!` và `BEST PRACTICE` xuất hiện liên tục và nhất quán từ Phase B (Definition, tr.27), C (Solution, tr.28), D (Construction, tr.29), E (Transition, tr.30) cho đến F (Termination, tr.31).
- **Liên kết biểu mẫu `MA Form`:** Thu thập số liệu đo lường tại Phase F liên kết trực tiếp với biểu mẫu `MA Form` và kế hoạch `Sheet MA Plan` đã thiết lập từ các phase trước.
- **Chuyển tiếp nội dung từ Quy trình (Process) sang Con người & Vai trò PM (Section II):**
  - Từ trang 32 trở đi, tài liệu chuyển trọng tâm từ quy chuẩn tài liệu/checklist kỹ thuật sang năng lực lãnh đạo, tâm thế làm việc và thẩm quyền thực tế của người làm PM trong tổ chức.
  - Bộ 4 ràng buộc tại tr.32 liên kết mật thiết với tam giác quản lý dự án kinh điển (Time, Cost, Scope, Quality).

---

## Chỗ chưa rõ

### Project Management Process (trang 19-24)
- Đã mở xem thành công toàn bộ 6/6 hình ảnh (`tr019.jpg` đến `tr024.jpg`), không có hình nào không xem được.
- Lỗi chính tả nguyên văn từ tài liệu nguồn:
  - Trang 19: "phả làm gì?" (thiếu dấu hỏi trong từ "phải").
  - Trang 20: Tiêu đề ghi "Project Management Lifecyle" (thiếu chữ "c" trong Lifecycle).
  - Trang 22:
    - "Project Scrop Baseline" (thay vì "Scope").
    - "Procument Plan" (thay vì "Procurement").
    - "Manage StakeHolders" (viết hoa chữ H).
  - Trang 24: Tiêu đề cột ghi "Communicaton" (thiếu chữ "i").
- Chỗ viết tắt cần chú ý trên thực tế (chưa kiểm chứng ngữ cảnh doanh nghiệp cụ thể):
  - Trang 22: Chữ viết tắt `ISSC` trong luồng phê duyệt giữa `Project Proposal` và `Project Charter` không được chú giải từ đầy đủ trong slide (thường là Information Systems Steering Committee / Hội đồng chỉ đạo hệ thống thông tin).

### Software Development Life Cycle và Check list các Phase (Initiation, Planning/Definition, Execution/Solution, Execution/Construction, Closing/Transition)
- **Hình ảnh:** Đã mở xem đầy đủ và đọc rõ 6/6 hình ảnh (`tr025.jpg` đến `tr030.jpg`). Không có hình ảnh nào không xem được.
- **Lỗi chính tả nguyên văn trong tài liệu gốc cần lưu ý khi đối chiếu mã / biểu mẫu:**
  - `Proposal Prisentation` (tr.26) — viết sai chính tả tiếng Anh từ "Presentation".
  - `Solution Architec Design` (tr.27, tr.28) — viết thiếu chữ cái 't' trong từ "Architect" / "Architectural".
  - `UAT Test Scearios` (tr.27, tr.28, tr.29, tr.30) — viết thiếu chữ cái 'n' trong từ "Scenarios".
  - `Code review font end` (tr.28, tr.29, tr.30) — viết sai chính tả từ "front end".
  - `PPQA Summary Audti report` (tr.28, tr.29, tr.30) — viết sai chính tả từ "Audit".
  - `UAT Protocal` (tr.30) — viết sai chính tả từ "Protocol".
- **Bất thường về đánh số thứ tự trong bảng checklist:**
  - Tại bảng Phase C (Solution, tr.28), số thứ tự của checklist nhảy cóc từ dòng số `17 UAT Plan` sang dòng số `22 Review Logs` (thiếu hoàn toàn các dòng số 18, 19, 20, 21 trong bảng hiển thị).
  - Tại bảng Phase E (Transition, tr.30), mục `RTM` được in màu đỏ và đặt thụt lề dưới dòng `4 Risk Log` (nhiều khả năng do lỗi layout dàn trang của slide, trong khi logic nghiệp vụ RTM thuộc về quản lý yêu cầu/truy vết kỹ thuật).
- **Trạng thái `Requirement DB (chưa có)`:** Tài liệu gốc ghi chú rõ cụm từ `(chưa có)` màu đỏ tại các trang 26, 27, 28; chưa kiểm chứng được thời điểm áp dụng quy trình này thì hệ thống cơ sở dữ liệu yêu cầu tập trung đã được tổ chức triển khai cụ thể bằng phần mềm nào.
- **Cấu trúc file `Tổng dự toán` và các sheet:** Tài liệu chỉ nêu tên `file Tổng dự toán` và `Sheet UC`, `Sheet MA Plan` mà không đính kèm chi tiết các cột/công thức cụ thể của các file Excel/bảng tính này (chưa kiểm chứng chi tiết các trường trong sheet đó).

### Check list for Closing Phase (Termination) và Vai trò của nhà quản lý dự án
- **Hình ảnh:** Đã mở xem đầy đủ và đọc rõ 6/6 hình ảnh (`tr031.jpg` đến `tr036.jpg`). Không có hình ảnh nào không xem được.
- **Lỗi chính tả nguyên văn trong tài liệu gốc cần lưu ý:**
  - `Code review font end` (tr.31) — viết sai chính tả tiếng Anh từ "front end".
  - `PPQA Summary Audti report` (tr.31) — viết sai chính tả tiếng Anh từ "Audit".
  - `tin thần` (tr.33) — lỗi gõ dấu tiếng Việt (đúng ra là "tinh thần").
  - `xung quan` (tr.33) — lỗi gõ chữ tiếng Việt (đúng ra là "xung quanh").
  - `nhắm` (tr.35) — lỗi từ ngữ tiếng Việt (ngữ cảnh: "nhắm đáp ứng" đúng ra là "nhằm đáp ứng").
  - `Thự tế:` (tr.36) — lỗi gõ chữ tiếng Việt (đúng ra là "Thực tế:").
- **Cấu trúc phân cấp trong Bảng F. Termination (tr.31):**
  - Dòng 1 `Project Schedule` gom cả `CI Report` và `Internal Weekly Report` thụt lề làm con.
  - Dòng 2 `External Weekly Report` gom cả `Test Report` và `Training Report summary` thụt lề làm con.
  - Dòng 7 `Test Cases` gom cả `Review Logs`, `Test Plan review`, `Design Review` (chữ đỏ) thụt lề làm con.
  - Dòng 8 `Code Review` (chữ đỏ) gom `Test case review`, `Integration plan review`, `Code review font end` thụt lề làm con.
  - Sự thụt lề này có thể do kỹ thuật dàn trang slide PowerPoint của tác giả chứ không hoàn toàn phản ánh quan hệ phân cấp cây thư mục logic (chưa kiểm chứng ngoài tài liệu).
- **Quy định ranh giới "không vi phạm chính sách" (tr.36):** Tài liệu hướng dẫn PM tự ra quyết định và hành động thay vì xin ý kiến sếp với điều kiện "không vi phạm chính sách", tuy nhiên tài liệu không đính kèm danh mục chính sách cụ thể của công ty/tổ chức tại slide này (chưa kiểm chứng văn bản chính sách đi kèm).
