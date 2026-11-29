---
id: Design:cong-ty-release-train-sdlc
kind: Design
title: Release Train và vòng đời phát triển phần mềm (tài liệu công ty)
owner_role: lead
keywords: release train sdlc vòng đời phát triển giai đoạn phát hành
summary: Quy trình Release Train và các giai đoạn SDLC theo tài liệu công ty.
version: 1
relations:
  - type: related_to
    target: Source:company-process
---

# Release Train và vòng đời phát triển phần mềm (tài liệu công ty)

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/S03/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx

## 1. Quy tắc, quy trình, tiêu chuẩn

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 1-8
1. **Quản lý Phạm vi qua DoR và DoD**: Yêu cầu nghiệp vụ trước khi đưa vào thực hiện phải đạt DoR (mô tả, nguyên nhân gốc rễ, thay đổi phạm vi, thiết kế giải pháp) và khi hoàn thành phải đạt DoD (đổi tên issue chuẩn, hoàn thành TDD, ATDD) — (slide 3).
2. **Quy tắc thời gian làm việc (Working Time Rule)**: Thời gian viết mã nguồn (coding time) tối thiểu 6 giờ/ngày; 2 giờ còn lại dành cho họp hành, trao đổi, review code — (slide 5, Presenter Notes).
3. **Quy tắc ước lượng công việc (Estimation Rules)**:
   - Ước lượng task theo dãy Fibonacci, giá trị ước lượng tuyệt đối không được lớn hơn 34 giờ — (slide 5, Presenter Notes).
   - Áp dụng quy tắc 08/80 (rule 08/80): công việc phân rã phải có thời lượng từ 8 giờ đến tối đa 80 giờ — (slide 5, Presenter Notes).
   - Kích thước task không được vượt quá 20% dung lượng của một Sprint (ví dụ: Sprint 1 tháng thì task tối đa là 4 ngày làm việc) — (slide 5, Presenter Notes).
4. **Quy tắc lập kế hoạch cá nhân (Personal Planning)**: Mỗi thành viên bắt buộc phải có kế hoạch làm việc cụ thể trên Timeline và Calendar của Jira cho ít nhất 1 tuần tới; EPIC Leader chịu trách nhiệm phân rã và điều phối xung đột nguồn lực — (slide 5, Presenter Notes).
5. **Tiêu chuẩn Cổng phê duyệt Phân rã CDD (Approval of breakdown CDD and scope before start)**: Trước khi chuyển ticket từ `Ready for Development` sang `To Do`, bắt buộc phải có sự phê duyệt đồng thuận từ PM, TA, QA, UX, Assigned Developer, Technical Writer, đảm bảo đủ DoR, DoD, TDD, ATDD — (slide 4, slide 6).
6. **Mô hình V-Model đối ứng nghiêm ngặt**: Unit Test do Dev team viết đối ứng với Low Level Design; Integration Test do Dev team viết đối ứng với System Design; System Test do Quality team viết đối ứng với System Requirements Analysis; UAT Test Cases do Quality/BA team viết đối ứng với Requirements Analysis — (slide 4).
7. **Làm việc theo cặp (Work in pair)**: Áp dụng bắt buộc hai hình thức làm việc theo cặp trong SDLC: `Solution - Pair` khi rà soát giải pháp thiết kế nội bộ và `Code - Pair` khi thực hiện rà soát mã nguồn nội bộ — (slide 6, slide 8).
8. **Chu trình TDD bắt buộc**: Luôn bắt đầu bằng việc viết test case thất bại (Red), sau đó mới viết code tối thiểu để vượt qua test (Green), và tái cấu trúc (Refactor) trước khi chuyển sang test case tiếp theo — (slide 7).
9. **Tách biệt và Truy vết Backlog An toàn (Safety Backlog Traceability)**: Trong các hệ thống an toàn cao (RAMS), phải tách riêng `Safety product backlog` (giữ ổn định) và `Functional product backlog`, đồng thời duy trì truy vết bắt buộc (`Trace` / `RTM`) giữa yêu cầu, tính năng và mã nguồn — (slide 7, slide 8).
10. **Quy trình 11 bước vận hành chuẩn**: Quy trình thực thi nhiệm vụ phải đi tuần tự qua 11 bước: Phân tích yêu cầu -> Thiết kế chi tiết -> Rà soát giải pháp theo cặp -> Phân rã công việc -> Viết test case -> Cập nhật RTM -> Họp phê duyệt -> Lập trình -> Review mã nguồn nội bộ -> Review mã nguồn chính thức với Repo Owner/TA -> Đóng gói và chạy kiểm thử — (slide 8).
11. **Tiêu chuẩn nhân sự QA/QC**: Nhân sự QA/QC phải có chứng chỉ hoặc làm theo khung tiêu chuẩn quốc tế ISTQB (`have/ follow ISTQB certification`) — (slide 5).

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 9-16
1. **Quy tắc Vàng về Chi phí và Chất lượng Thiết kế**: "Quality is good if 50% of defect are found in Design". Việc phát hiện lỗi ở giai đoạn Yêu cầu/Kiến trúc chỉ tốn chi phí 1x, trong khi phát hiện ở giai đoạn Coding tốn 5x, Integration Testing tốn 10x, System/UAT tốn 15x, và khi đã ra Production tốn tới ~30x chi phí để sửa chữa — (slide 12, slide 14, `s012_image61.png`).
2. **Quy tắc Trách nhiệm Hỗ trợ của SA/TL trong Kiểm thử Cấp cao**: Ở cấp độ kiểm thử tích hợp và kiểm thử hệ thống (Integration Testing và System Testing), bắt buộc phải có sự tham gia trực tiếp hoặc hỗ trợ chuyên sâu của Kiến trúc sư giải pháp hoặc Trưởng nhóm kỹ thuật theo nguyên tắc: "SA/ TL does or supports !!!" — (slide 12, slide 13).
3. **Quy trình 6 bước ATDD (Acceptance Test Driven Development)**: Phát triển tính năng theo chu trình ATDD bắt buộc đi qua 6 bước: Select User story -> Write Acceptance Test (Red) -> Implement User Story -> Run Acceptance Test (Green) -> (Refactor) -> Get Sign-Off — (slide 11, `s011_image55.png`).
4. **Quy trình Quản lý và Cải tiến Chất lượng 7 Yếu tố**: Quá trình nâng cao chất lượng phần mềm phải thực thi đồng bộ 7 yếu tố: (1) Kiểm thử sớm & thường xuyên với Automation; (2) Tập trung Phân tích yêu cầu & Kiểm soát chất lượng; (3) Thúc đẩy đổi mới; (4) Dùng công cụ quản lý test chuyên nghiệp; (5) Đào tạo; (6) Phân tích & quản lý lỗi; (7) Rà soát, cải tiến, thay đổi & bài học kinh nghiệm — (slide 14).
5. **Quy tắc Phân định Trách nhiệm Tài liệu Nghiệp vụ và Kỹ thuật**:
   - `PM/PO/BA` chịu trách nhiệm viết tài liệu đặc tả use-cases để người mới dễ dàng tiếp cận và hiểu toàn bộ nghiệp vụ.
   - `SA/TA/TL` chịu trách nhiệm toàn bộ về sơ đồ luồng nghiệp vụ (Business flow diagram), mô hình kiến trúc (Architectural model), mối quan hệ giữa các thành phần và phân tích tác động thay đổi (Impact analysis) — (slide 12, slide 13).
6. **Chu trình EPIC 4 miền độc lập**: Vòng đời EPIC bắt buộc phải đi tuần tự qua 4 miền chức năng: Business Analysis (Phân tích, Wireframe, Userflow qua Framer) -> Technical Architect (Thiết kế chi tiết SRS, User Journey, Coding Guideline) -> Development (Chuẩn bị, Lập trình, QA nội bộ và họp review) -> Release (Chạy Live Robot và thu thập phản hồi) — (slide 10, `s010_image54.png`).
7. **Đảm bảo tính truy vết RTM xuyên suốt quá trình Code**: Mọi ca kiểm thử (Test Case Template) và file đóng gói (Build Request) từ pha chuẩn bị phải được cập nhật ngay vào RTM File; trong quá trình viết code (Coding), tiến độ và độ phủ cũng phải được cập nhật đồng thời vào RTM File — (slide 9, slide 10).
8. **Quy tắc Rà soát Mã nguồn 2 Cấp độ**:
   - Cấp 1: Rà soát nội bộ theo cặp (`Code - Pair`) sử dụng bảng kiểm tra chuẩn gồm 3 hạng mục (Module code review, Frontend code review, Code review guideline).
   - Cấp 2: Rà soát chính thức với `SA - TA - Repo Owner`, ghi nhận toàn bộ lỗi và kinh nghiệm vào `Issue log & lesson learn` — (slide 9, slide 10).
9. **Tuân thủ Tuyệt đối 12 Nguyên tắc Agile và Khung Scrum**: Đo lường tiến độ dựa trên phần mềm chạy được (working software), duy trì nhịp độ ổn định (sustainable pace), giao tiếp mặt đối mặt và trao quyền cho nhóm tự tổ chức — (slide 15, slide 16).

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 17-24
- Thời gian làm việc chuẩn: Làm việc 8h/ngày và 40h/tuần — "work 8h/ day & 40h/ week" — (slide 17).
- Tập trung công việc: Phải thực sự tập trung vào nhiệm vụ được giao — "Really focus on assigned tasks" — (slide 17).
- Phân công nhiệm vụ: Giao việc dựa theo năng lực và nguyện vọng của thành viên — "Assign task according to abilities and wishes" — (slide 17).
- Chia sẻ tri thức: Thực hiện chia sẻ kiến thức cả chủ động và bị động — "Share knowledge actively and passively" — (slide 17).
- Hình thành thói quen: Một hành động lặp lại sau 60 ngày sẽ tạo thành thói quen; duy trì sự trì trệ lâu dài sẽ tạo thói quen xấu; để thay đổi một thói quen xấu cần 60 ngày — "An action repeated after 60 days will form a habit. Maintaining a long term stagnation will form bad habits; To change a bad habit: it takes 60 days." — (slide 17).
- Triết lý thất bại nhanh: Thất bại nhanh - Học hỏi nhanh hơn trong chu kỳ ngắn — "Fail fast - Learn faster (in a short cycle)" — (slide 17, 18).
- Nhân sự dự phòng: Đảm bảo không chỉ có duy nhất một người biết về một tác vụ — "Backup resource: not only one member know about a task" — (slide 17, 18).
- Lập kế hoạch Sprint: Dựa trên các ticket giao cho nhóm, tái lập kế hoạch hàng tuần và kiểm tra kế hoạch hàng ngày/hàng tuần — "Based on Tickets (testing ticket, Support tickets…) assigned to team, replanning every week and check plan daily/ weekly" — (slide 18).
- Độ sâu của kế hoạch: Ước lượng mọi ticket, đảm bảo nhóm luôn có kế hoạch chi tiết đủ dùng cho 2 tuần hoặc 1 tháng tiếp theo (ticket có yêu cầu và giải pháp rõ ràng) — "Estimate every tickets, make sure team has enough detail plan (tickets with clear requirement and solution) for two weeks or one month next." — (slide 18).
- Hoạt động Grooming & Pair: Demo kết quả, thảo luận yêu cầu, thiết kế chi tiết, ý tưởng/giải pháp hoặc những điểm cần thay đổi; chia cặp giải pháp (Solution Pair) và chia cặp duyệt mã (Code review Pair) — "Demo result, discuss about requirement, detail design, idea/ solution or something could be changed on current solution/ design; Solution Pair; Code review Pair" — (slide 18).
- Phân tích số liệu Retrospective: Xác định vấn đề từ các con số báo cáo, thảo luận tìm nguyên nhân gốc rễ và giải pháp, lập to-do list, đánh giá mục tiêu đã hoàn thành — "Define issues/ problem from report’s numbers; Discuss and find root cause, solutions; Make to do list; Review archived objectives" — (slide 18).
- Phối hợp với CoP: Thảo luận với nhóm CoP về các hoạt động hoặc khóa đào tạo nội bộ tiếp theo cần triển khai — "Discuss with the CoP team about the next activities or internal training that should be implemented." — (slide 18).
- Họp 1-1 định kỳ: Huấn luyện quy trình, theo dõi thời gian, rà soát/giám sát tác vụ, hướng dẫn làm báo cáo, chia sẻ thông tin — "1 - 1 meeting: Process coaching, Time tracking, Task review/ monitoring, Guide to make report, Share info" — (slide 18).
- Tiêu chuẩn đầu ra: Tập trung vào chất lượng đầu ra với DoR, Tiêu chí nghiệm thu (AC), Danh sách DoD và Báo cáo — "Focus on quality of output: DoR, AC (Acceptance Criteria), DoD list, Report" — (slide 19).
- Trách nhiệm vai trò PM: Chịu trách nhiệm Business Cases và AC — "PM: Business Cases, AC" — (slide 19).
- Trách nhiệm vai trò TA/SA/TL: Chịu trách nhiệm Integration, Môi trường (Dev, Test, UAT), Tech stacks required, AC — "TA/ SA/ TL: Integration, Environment (Dev, Test, UAT), Tech stacks required, AC" — (slide 19).
- Trách nhiệm vai trò Front-end: UI Design (làm rõ các trường dữ liệu sử dụng), Tích hợp theo luồng UI, Test-Case, API/Services yêu cầu — "Front-end: UI Design (make clear used fields …), Integration based on UI Flow, Test-Case, Required API/ Services" — (slide 19).
- Trách nhiệm vai trò QA: Use-case để kiểm thử, Môi trường UAT, Kịch bản/bộ test case/test scenario, Kiểm thử tích hợp — "QA: Use-case to test, UAT environment, Test-cases, test-suite, test scenario, Integration test" — (slide 19).
- Trách nhiệm vai trò Dev (EPIC Leader): Lập Stakeholder list, Reviewer list (cho solution và code; code tìm trong Repo owners), Yêu cầu môi trường, Thiết kế (FDD, DDD, AC), Danh sách task (WBS) kèm mô tả chi tiết & AC, Test-cases (Function test, Unit Test, Integration test), Kế hoạch, Giám sát và Kiểm soát, Dữ liệu cần cho UAT/DIT và kịch bản khởi tạo khi bật/khởi động lại môi trường — "Dev: (EPIC Leader): Stakeholder list, Reviewer list, Requirement Environments, Design (FDD, DDD, AC), Task list (WBS) with detail description, AC, Test - cases, Plan, Monitor and Control, Data needed for UAT, DIT and script to init" — (slide 19).
- Vai trò EM dự phòng: EM đóng vai trò nhân sự dự phòng (backup) cho tất cả các EPIC Leader — "EM will work as backup for all EPIC Leaders" — (slide 19).
- Văn hóa ghi chép: Phải viết ra giấy/tài liệu tất cả mọi thứ để đảm bảo sự thấu hiểu thông suốt và giải phóng áp lực tâm trí (Mental clarity) — "Write down all these things to make sure the understanding." — (slide 19).
- Giảm thiểu họp hành: Kỳ vọng tối đa là không cần họp, thay vào đó xác nhận trực tiếp trên mô tả/tài liệu ở Jira và Confluence; họp chỉ phục vụ thảo luận nhanh, hỏi đáp và quản lý danh sách Q&A — "Reduce the number of meeting (expectation: no meeting, instead, we’ll confirm on Description/ doc in jira and confluences. Meeting is only for quick discussion/ question & answer and manage Q&A list)" — (slide 19).
- Duy trì ma trận RTM: Tạo, cập nhật và duy trì file ma trận truy vết yêu cầu (Requirement Traceability Matrix - RTM) — "Create, Update and maintain RTM (requirement traceability matrix) file" — (slide 19).
- Thiết kế từ dưới lên: Thu thập tri thức và xây dựng tài liệu thiết kế chi tiết từ dưới lên — "Collect Knowledge and build Detail Design from Bottom up" — (slide 19).
- Quy trình ITTO cho Yêu cầu & Kế hoạch: Quản lý kế hoạch Epic bằng Plan Add-on trên Jira — "EPIC’s plan --> use Plan Add-on in Jira" — (slide 21).
- Quy trình ITTO cho Lỗi kiểm thử: Phải liên kết bug phát hiện với Epic tương ứng trên Jira — "Bug tracker: Jira --> link bug with EPIC" — (slide 21).
- Vòng lặp cải tiến báo cáo: Báo cáo hiệu suất -> Kiến nghị -> Nhật ký vấn đề (Issues log) -> Danh sách việc cần làm (Todo list) và Kế hoạch — "Recommend --> Issues log --> todo list and plan" — (slide 21).
- Lịch tuần Release: Chiều Thứ Hai (14:00 - 17:30) kiểm thử gói phát hành (Test the Release packages); Chiều Thứ Ba (14:00 - 23:00) thực hiện Sprint release; Chiều Thứ Sáu (16:00 - 16:30) Free Code chuẩn bị cho Release Thứ Ba tuần kế tiếp — (slide 22, s022_image65.png).
- Lịch Standup hàng ngày: Diễn ra cố định cuối mỗi ngày từ 17:30 đến 18:00 (Thứ Hai đến Thứ Năm; riêng Thứ Sáu tuần normal kết hợp Demo & Standup từ 16:30 - 18:00) — (slide 22, s022_image65.png, s022_image79.png).
- Lịch Code Review & COP: Thứ Năm (16:30 - 17:30) review mã Front-end; Thứ Sáu (11:30 - 12:30 hoặc 15:30 - 16:30) review kiến trúc/Back-end; Thứ Sáu (16:30 - 17:30) sinh hoạt COP — (slide 22, s022_image65.png, s022_image79.png).
- Quy trình đường ống CI/CD: Bắt buộc tuân thủ tuần tự 5 chặng: Code → Build → Test → Deploy → Monitor — "CI/CD pipeline: Code → Build → Test → Deploy → Monitor" — (slide 23).
- Chỉ số đo lường tiến độ: Vận tốc (Velocity - Story points/sprint), Biểu đồ Burndown (Công việc còn lại theo thời gian), Biểu đồ luồng tích lũy CFD (Độ ổn định của luồng công việc) — (slide 24).

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 25-29
- Định nghĩa nợ kỹ thuật: Nợ kỹ thuật là chi phí làm lại phát sinh do việc đi đường tắt trong quá trình phát triển — "DEFINITION: COST OF ADDITIONAL REWORK CAUSED BY SHORTCUTS" — (slide 25).
- Chiến lược kiểm soát nợ kỹ thuật: Áp dụng đồng thời 3 chiến lược cốt lõi: Tái cấu trúc mã nguồn (Refactoring), Kiểm thử tự động (Automated testing), Chuẩn mực mã hóa (Code standards) — "STRATEGIES: REFACTORING, AUTOMATED TESTING, CODE STANDARDS" — (slide 25).
- Cân bằng phát triển phần mềm: Bắt buộc duy trì sự cân bằng giữa tốc độ bàn giao tính năng và sức khỏe dài hạn của hệ thống — "BALANCE BETWEEN DELIVERY SPEED AND SYSTEM HEALTH" — (slide 25).
- Phân định trọng tâm Agile và DevOps: Agile tập trung vào khâu phát triển phần mềm (software development); DevOps mở rộng phạm vi sang khâu triển khai (deployment) và vận hành hệ thống (operations) — "Agile focuses on software development; DevOps extends to deployment and operations" — (slide 26).
- Mục tiêu hợp lực Agile + DevOps: Đồng thuận hướng tới 3 mục tiêu chung: Rút ngắn thời gian đưa sản phẩm ra thị trường (Faster time-to-market), Nâng cao chất lượng (quality), Tối đa hóa sự hài lòng của khách hàng (customer satisfaction) — "Shared goals: Faster time-to-market, quality, customer satisfaction" — (slide 26).
- Tiêu chuẩn hạ tầng dưới dạng mã (IaC): Bắt buộc định nghĩa toàn bộ hạ tầng bằng mã nguồn thông qua các công cụ chuyên dụng (Terraform, Ansible) — "DEFINE INFRASTRUCTURE USING CODE (TERRAFORM, ANSIBLE)" — (slide 27).
- Quản lý phiên bản hạ tầng: Mã nguồn hạ tầng phải được lưu trữ và kiểm soát thay đổi bằng hệ thống quản lý phiên bản (Version Control) tương tự như mã ứng dụng — "VERSION CONTROL FOR INFRASTRUCTURE" — (slide 27).
- Tiêu chí chất lượng hạ tầng: Hạ tầng thiết lập phải đảm bảo tính khả lặp (Repeatability) và khả năng co giãn/mở rộng quy mô (Scalability) — "REPEATABILITY AND SCALABILITY" — (slide 27).
- Ba trụ cột giám sát và quan sát (Observability): Hệ thống giám sát bắt buộc phải bao quát đủ 3 trụ cột: Nhật ký (Logging), Chỉ số đo lường (Metrics), Truy vết phân tán (Tracing) — "Three pillars: Logging, Metrics, Tracing" — (slide 28).
- Bộ công cụ quan sát chuẩn: Sử dụng hệ sinh thái công cụ gồm Prometheus, Grafana, và ELK Stack — "Tools: Prometheus, Grafana, ELK Stack" — (slide 28).
- Mục tiêu giám sát: Đảm bảo phát hiện sớm và giải quyết kịp thời mọi sự cố kỹ thuật của hệ thống — "Early detection and resolution of issues" — (slide 28).
- Mô hình phản ứng sự cố Swarming: Khi xảy ra sự cố, toàn bộ nhóm đa chức năng (cross-functional team) cùng tập hợp và phối hợp đồng bộ để xử lý dứt điểm — "Swarming model: cross-functional team works together" — (slide 29).
- Văn hóa rút kinh nghiệm không đổ lỗi: Biên bản tổng kết sau sự cố phải tuyệt đối tuân thủ nguyên tắc không đổ lỗi/không truy cứu trách nhiệm cá nhân — "Blameless post-mortem" — (slide 29).
- Phân tích nguyên nhân gốc rễ: Mọi sự cố đều phải thực hiện phân tích tìm nguyên nhân gốc rễ (RCA) — "Root Cause Analysis (RCA)" — (slide 29).
- Cải tiến liên tục: Kết quả phân tích sự cố và bài học kinh nghiệm phải được đưa trực tiếp vào vòng lặp cải tiến liên tục của dự án — "Continuous improvement loop" — (slide 29).

---

## 2. Biểu mẫu, cột, trường, ID

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 1-8
- **Biểu mẫu và Mẫu tài liệu chuẩn (Templates)**:
  - `SRS-Template`: Mẫu đặc tả yêu cầu phần mềm — (slide 4).
  - `Design Template`: Mẫu tài liệu thiết kế chi tiết gồm các phần:
    - *Business Flow Diagram* (Sơ đồ luồng nghiệp vụ)
    - *UI Design* (Thiết kế giao diện)
    - *Module/ Function Design* (Thiết kế chức năng/module)
    - *ERD, Activities, classes ... diagrams* (Sơ đồ quan hệ thực thể, sơ đồ hoạt động, sơ đồ lớp) — (slide 8).
  - `Test-cases template`: Mẫu danh sách ca kiểm thử — (slide 8).
  - `RTM Template` (Requirements Traceability Matrix): Mẫu ma trận truy vết yêu cầu — (slide 8).
  - `Checklist code review`: Mẫu bảng kiểm tra rà soát mã nguồn, bao gồm:
    - *Module code review*
    - *Frontend code review*
    - *Code review guideline* — (slide 8).
  - `Issue log & lesson learn`: Mẫu nhật ký theo dõi lỗi và bài học kinh nghiệm — (slide 8).
  - `Build request`: Mẫu phiếu yêu cầu đóng gói bản dựng — (slide 8).
  - `CheckList (tailoring)`: Danh mục bảng kiểm thích ứng quy trình cho dự án — (slide 8).
  - `Stakeholder list`: Danh sách các bên liên quan — (slide 8).
- **Mã định danh (ID) và Phiếu công việc trong ví dụ thực tế**:
  - `CIS-101316`: Mã ticket Jira về yêu cầu hỗ trợ Table Valued Parameters (TVP) trong ADO.NET Driver và TDV Server layers — (slide 6, `s006_image45.png`).
  - `CIS-61405`: Mã issue Jira thực thi kỹ thuật liên quan đến TVP Stored Procedure — (slide 6, `s006_image45.png`).
  - Các bước xử lý TVP: `S1`, `S2`, `S3`, `S4` (tại ADO.NET Driver) và `I`, `II`, `III` (tại TDV Server: Server Channel Connection, Query Engine, DataSource Module) — (slide 6, `s006_image45.png`).
- **Các trường dữ liệu quản trị trên Jira**:
  - `Estimation` (Ước lượng thời gian)
  - `Remaining time` (Thời gian còn lại)
  - `Log work` (Ghi nhận thời gian làm việc thực tế)
  - `Timeline` & `Calendar` (Lịch biểu và dòng thời gian phân bổ nguồn lực) — (slide 3, slide 5).

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 9-16
- **Biểu mẫu và Mẫu tài liệu quy định (Templates)**:
  - `Design Template (SRS)`: Mẫu tài liệu thiết kế chi tiết bao gồm Business Flow Diagram, UI Design, Module/Function Design, ERD, Activities, classes diagrams — (slide 9, slide 10).
  - `User Journey`: Biểu mẫu hành trình trải nghiệm người dùng — (slide 10).
  - `Coding guideline`: Tài liệu quy chuẩn lập trình — (slide 9, slide 10).
  - `Test-cases template` / `Test Case Template`: Mẫu danh sách ca kiểm thử chi tiết — (slide 9, slide 10).
  - `RTM Template` / `RTM File` (Requirements Traceability Matrix): Ma trận truy vết yêu cầu phần mềm — (slide 9, slide 10).
  - `Build request` / `Build Request`: Mẫu phiếu yêu cầu đóng gói bản dựng phần mềm — (slide 9, slide 10).
  - `Checklist code review`: Bảng kiểm tra rà soát mã nguồn gồm:
    - *Module code review*
    - *Frontend code review*
    - *Code review guideline* — (slide 9, slide 10).
  - `Issue log & lesson learn`: Mẫu nhật ký theo dõi lỗi và bài học kinh nghiệm — (slide 9, slide 10).
  - `CheckList (tailoring)`: Bảng kiểm may đo quy trình cho đặc thù dự án — (slide 9).
  - `WBS` (Work Breakdown Structure): Tài liệu phân rã cấu trúc công việc — (slide 12).
- **Công cụ phần mềm và Hệ thống liên kết**:
  - `GitLab`: Quản lý kho lưu trữ mã nguồn `Code files (gitlab)` — (slide 9).
  - `Framer`: Công cụ thiết kế trực quan luồng người dùng và giao diện cuối cùng (`Draw Userflow / Final Design`) — (slide 10).
  - `Test management tool`: Hệ thống quản lý kiểm thử (quản lý Test plan, Test execution, Test reports, Estimate test-cases) — (slide 14).
  - `Live Robot`: Hệ thống môi trường chạy thực tế / bot kiểm thử tự động trực tiếp — (slide 10).

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 17-24
### 1. Biểu mẫu Lịch trình tuần làm việc Sprint (Sprint Week Schedule Template)
Trích từ `s022_image65.png` và `s022_image79.png`:
- **Các cột**: Khung giờ, Thứ Hai (Monday), Thứ Ba (Tuesday), Thứ Tư (Wednesday), Thứ Năm (Thursday), Thứ Sáu (Friday).
- **Các khối sự kiện định hình**:
  - `Sprint Report`: Thứ Hai 09:00 - 09:30.
  - `Retrospective`: Thứ Hai 09:30 - 10:30.
  - `Planning meeting`: Thứ Hai 10:30 - 13:00.
  - `Test the Release packages`: Thứ Hai 14:00 - 17:30.
  - `Sprint release`: Thứ Ba 14:00 - 23:00.
  - `Small release`: Thứ Ba 14:00 - 17:30.
  - `Front-end code review`: Thứ Năm 16:30 - 17:30.
  - `Solution/ Back-end Code Review`: Thứ Sáu 11:30 - 12:30 hoặc 15:30 - 16:30.
  - `Free Code for Tuesday Release`: Thứ Sáu 16:00 - 16:30 (hoặc 15:00 - 15:30).
  - `COP (Internal Training/ Knowledge sharing/ Ask Anything You Want)`: Thứ Sáu 16:30 - 17:30.
  - `Prepare for next Sprint`: Thứ Sáu 11:30 - 12:30.
  - `Demo & Standup Meeting`: Thứ Sáu 16:30 - 18:00.
  - `Standup Meeting`: 17:30 - 18:00 các ngày trong tuần.

### 2. Biểu mẫu Đánh giá Radar Retrospective (Dartboard / Radar Retrospective Template)
Trích từ `s022_image62.png`:
- **5 trục đánh giá**:
  1. `I am happy with the quality of our product`
  2. `DoR` (*"Our sprint meetings are well-prepared"*)
  3. `Commitment` (*"The sprint goal we set for this Sprint get worked on and solved?"*)
  4. `Do we focus?`
  5. `I am satisfied with the last sprint`
- **3 cấp độ đánh giá (đồng tâm)**:
  - Vòng ngoài: `Awesome` (Màu xanh lá)
  - Vòng giữa: `good, but need addressing` (Màu vàng)
  - Vòng tâm: `crappy, need to be improved` (Màu đỏ/hồng)

### 3. Biểu mẫu Bảng hành động Retrospective (Retrospective Action Board Template)
Trích từ `s022_image70.png`:
- **Cột 1**: `What did we do well?` (Thẻ việc đã làm tốt)
- **Cột 2**: `What should we do differently?` (Thẻ vấn đề cần thay đổi/nguyên nhân)
- **Cột 3**: `Actions` (Thẻ hành động khắc phục cụ thể)
- **Cơ chế liên kết**: Mũi tên từ thẻ ở Cột 2 ánh xạ sang thẻ hành động ở Cột 3 (hỗ trợ liên kết 1-1 hoặc nhiều vấn đề gộp vào 1 hành động kèm đào tạo tri thức).

### 4. Biểu mẫu ITTO (Input - Tools/Technique - Output Table)
Trích từ Slide 19 & 21:
- Các trường: `Input`, `Tools/Technique`, `Output`.
- Cấu hình công cụ:
  - Jira: Quản lý task list, EPIC's plan (qua Plan Add-on), Bug tracker (link với EPIC).
  - Confluence: Quản lý tài liệu kỹ thuật, DDD, BDD, RTM.
  - Test Link: Hệ thống quản lý Test Case (Test case management system).

### 5. Ma trận phân công trách nhiệm RACI/Roles & Responsibilities
Trích từ Slide 19:
- Các vai trò định danh: `PM`, `TA/ SA/ TL`, `Front-end`, `QA`, `Dev: (EPIC Leader)`, `EM`.
- Các trường sản phẩm bàn giao: `Business Cases`, `AC`, `UI Design`, `UI Flow`, `Required API/ Services`, `Test-cases`, `Use-case`, `UAT environment`, `Stakeholder list`, `Reviewer list`, `FDD`, `DDD`, `Task list (WBS)`, `Data needed for UAT/DIT & init script`.

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 25-29
Phần này không chứa bảng tính số liệu hay form mẫu nhập liệu trực tiếp, nhưng thiết lập các bộ trường và khung cấu trúc kỹ thuật chuẩn:
- **Khung phân loại quản lý nợ kỹ thuật (Technical Debt Management Framework)**:
  - `Definition`: Khái niệm chi phí làm lại do đường tắt.
  - `Strategies`: Danh mục 3 biện pháp kỹ thuật (`Refactoring`, `Automated Testing`, `Code Standards`).
  - `Trade-off KPI`: Tỷ lệ cân đối giữa `Delivery Speed` và `System Health`.
- **Khung ba trụ cột hệ thống quan sát (Observability 3 Pillars Schema)**:
  - Trụ cột 1: `Logging` (Lưu vết sự kiện hệ thống).
  - Trụ cột 2: `Metrics` (Thông số định lượng hiệu năng/tài nguyên).
  - Trụ cột 3: `Tracing` (Truy vết luồng request xuyên suốt các microservices/thành phần).
  - Bộ công cụ tương ứng: `Prometheus` (Metrics scraper & TSDB), `Grafana` (Dashboard visualize), `ELK Stack` (Elasticsearch - Logstash - Kibana cho Logging/Analytics).
- **Quy trình xử lý sự cố trong Agile (Agile Incident Management Protocol)**:
  - Cơ chế ứng phó: `Swarming model` (Huy động `cross-functional team`).
  - Biên bản đánh giá: `Blameless post-mortem`.
  - Phương pháp phân tích: `Root Cause Analysis (RCA)`.
  - Khâu hồi tiếp: `Continuous improvement loop`.

---

## 3. Liên kết với phần, sheet, mục khác

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 1-8
- **Liên kết sang phần S03-c002**:
  - Tiếp nối từ Slide 8 (Quy trình vận hành, Sprint & TDD) sang Slide 9-16 chi tiết hóa về luồng CI/CD, cơ chế rẽ nhánh Git (Branching Strategy), quy trình tạo Pull Request/Merge Request và các tiêu chuẩn kiểm thử tự động.
- **Liên kết hệ thống công cụ**:
  - `Jira`: Quản lý Backlog, EPIC, User Story, Task, Sub-task, Timeline, Calendar, trạng thái luồng công việc từ New đến Release.
  - `Confluence`: Quản lý tài liệu chia sẻ tri thức (`Knowledge sharing`), `SRS-Template`, tài liệu thiết kế chi tiết (`Detail Design Document`).
  - `Git / GitOps`: Quản lý mã nguồn, quy trình review mã nguồn (`Code review`), đóng gói bản dựng và phát hành.

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 9-16
- **Liên kết với phần S03-c001**:
  - Kế thừa trực tiếp cấu trúc mục tiêu quản lý (Slide 3) và mô hình phân rã yêu cầu (Slide 4-8).
  - Bổ sung chi tiết về cơ chế ATDD 6 bước, ma trận trách nhiệm phân công tài liệu/kiểm thử (Slide 12-13), và biểu đồ chi phí sửa lỗi tương đối theo thời điểm phát hiện lỗi (Slide 12, 14).
  - Hoàn thiện bức tranh chu trình EPIC 4 cột từ khâu Business Analysis qua Framer, Technical Architect qua SRS, Development qua GitLab/RTM, tới Release qua Live Robot (Slide 10).
- **Liên kết công cụ thực thi dự án**:
  - `GitLab`: Lưu trữ code files, phục vụ review mã nguồn nội bộ và chính thức.
  - `Framer`: Xây dựng mockup tương tác và Userflow trước khi bàn giao cho Dev.
  - `Jira / Test Management Tools`: Theo dõi tiến độ Sprint, ước lượng test case, thực thi test và báo cáo chất lượng.

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 17-24
- **Liên kết nội tại tài liệu S03**:
  - Kế thừa từ các phần trước: `S03-c001` và `S03-c002` (mô hình V-Model, cấu trúc Scrum và vòng đời Release Train).
  - Kết nối trực tiếp với phần tiếp theo: `S03-c004` (chi tiết triển khai kỹ thuật hạ tầng CI/CD, cơ chế trigger build, nhánh Git và luồng deployment).
- **Liên kết giữa các công cụ trong quy trình phát triển**:
  - `Jira Plan Add-on` trỏ tới các `EPIC` và danh sách công việc `WBS / Task list`.
  - `Jira Bug tracker` liên kết trực tiếp với mã định danh của `EPIC` (`link bug with EPIC`).
  - `Confluence` lưu trữ `DDD, BDD, Technical Docs, RTM`.
  - `Repo owners` là căn cứ để Epic Leader lựa chọn danh sách người xét duyệt mã nguồn (`Reviewer list for code`).
  - `Test Link` đồng bộ test case và kết quả kiểm thử tương ứng với tài liệu đặc tả yêu cầu và nghiệm thu (`AC / DoR`).
  - Ma trận `RTM` truy vết hai chiều từ Requirement (PM) -> Design (TA/SA/EL) -> Code (Dev) -> Test Cases (QA).

---

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 25-29
- **Liên kết chuỗi quy trình trong tài liệu S03**:
  - Tiếp nối trực tiếp từ `S03-c003`: Slide 23 ở c003 thiết lập quy trình CI/CD tổng quát (`Code → Build → Test → Deploy → Monitor`). Phần `S03-c004` (Slide 25–29) đi sâu vào tầng kỹ thuật và vận hành của chặng cuối này:
    - Chặng *Deploy/Infrastructure*: Triển khai tự động hóa hạ tầng IaC (Slide 27) bằng Terraform/Ansible và Version Control.
    - Chặng *Monitor*: Xây dựng hệ thống quan sát với 3 trụ cột Logging, Metrics, Tracing bằng Prometheus, Grafana, ELK Stack (Slide 28).
    - Khâu *Vận hành & Ứng phó sự cố*: Quy trình Swarming, Blameless post-mortem và RCA (Slide 29).
    - Khâu *Quản trị mã nguồn & Kiến trúc dài hạn*: Quản lý nợ kỹ thuật (Slide 25) để bảo đảm System Health song hành với Delivery Speed.
  - Kết nối với `S03-c001` và `S03-c002`: Bổ sung toàn diện các mảnh ghép DevOps, hạ tầng và giám sát vào mô hình Release Train và khung kiểm thử V-Model.
- **Liên kết công cụ và hạ tầng kỹ thuật**:
  - `Terraform`, `Ansible`: Công cụ IaC chịu sự quản lý của `Version Control` (như Git repository).
  - `Prometheus`, `Grafana`, `ELK Stack`: Hệ sinh thái công cụ hỗ trợ trực tiếp cho khâu `Monitor` của đường ống CI/CD.
  - Các phát hiện từ `Incident Management` và `RCA` hồi tiếp trực tiếp vào `Retrospective meeting`, `Issues log` và `Planning meeting` (được định nghĩa ở slide 18, 21 thuộc phần `S03-c003`).

---

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- Khung làm việc và Phương pháp**:
- `SDLC` (Software Development Life Cycle)
- `Agile`, `Scrum`, `Sprint`, `Sprint Planning Meeting`, `Sprint Backlog`, `Daily Stand Up`, `Sprint Review`, `Sprint Retrospective`
- `V-Model`, `Verification`, `Validation`
- `Continuous Delivery Pipeline`, `Agile Release Train`, `Continuous Exploration`, `Continuous Integration`, `Continuous Deployment`, `Release on Demand`
- `TDD` (Test-Driven Development), `ATDD` (Acceptance Test-Driven Development)
- `RAMS` (Reliability, Availability, Maintainability, Safety), `RAMS V & V`
- `PDCA` (Plan - Do - Check - Act)
- Quy tắc và Tiêu chí**:
- `DoR` (Definition of Ready)
- `DoD` (Definition of Done)
- `rule 08/80`, `fibonacci rules`
- `CDD` (Approval of breakdown CDD)
- `RTM` (Requirements Traceability Matrix)
- Vai trò và Đội ngũ**:
- `PO` (Product Owner), `PM` (Product Manager)
- `BA` (Business Analyst)
- `SA` (Solution Architect), `TA` (Technical Architect)
- `Dev` (Developer), `De-team`
- `QA/ QC` (Quality Assurance / Quality Control)
- `TL` (Team Leader), `EM` (Engineering Manager)
- `Scrum Master`
- `Epic Leader`, `EPIC Team`, `Domain Team`
- `Extended Stakeholder (ES)`
- `Release owner`, `GPO -> RPM`, `DEV -> GitOps`
- `Repo Owner`
- `Solution - Pair`, `Code - Pair`
- Trạng thái vòng đời tính năng (Jira Workflow States)**:
- `Product Discovery`
- `Backlog`
- `New`
- `Ready for Technical Architect`
- `Ready for Development`
- `To Do`
- `In Progress`
- `In Quality Assurance`
- `Release`
- `Scrum`, `Sprint`, `Sprint Planning`, `Daily Scrum`, `Sprint Review`, `Retrospective`
- `TDD` (Test-Driven Development), `ATDD` (Acceptance Test Driven Development)
- `12 Agile Principles`
- `Working software`
- `Self-organizing teams`
- Quy trình và Tạo tác**:
- `Product Backlog`, `Sprint Backlog`, `Increment`
- `Product Discovery (Idea)`
- `User Story`, `Use-cases`, `User Journey`, `Userflow`, `Wireframe`
- `DoD`, `DoR`
- `WBS` (Work Breakdown Structure)
- `Sign-Off`
- Vai trò và Phân nhóm**:
- `Product Owner`, `Scrum Master`, `Development Team`
- `PO/ PM`, `BA`
- `SA/ TA`, `TL`
- `Dev`, `De-team`, `Feature Team`, `Repo Owner`
- `QA team`, `Quality Assurance`, `Quality team`
- `Epic Leader`, `EPIC Team`
- `EM` (Engineering Manager)
- `CS`
- Cấp độ Kiểm thử**:
- `Unit testing`
- `Integration testing`, `Component Testing`
- `System testing`
- `User acceptance testing` (UAT)
- `Automation`
- Agile Activities**: Standup meeting, Planning meeting, Retrospective meeting, Sprint Report, Grooming meeting, Work in pair, Solution Pair, Code review Pair, 1 - 1 meeting.
- Agile Concepts & Rules**: Fail fast - Learn faster, in a short cycle, PDCA, Logwork, Remaining, Estimation, Performance Report, Alanize and Solution, Backup resource, Process coaching, Time tracking, Task review/ monitoring.
- Standards & Artifacts**: DoD (Definition of Done), DoR (Definition of Ready), AC (Acceptance Criteria), DoD list, Business Cases, FDD, DDD, BDD, RTM (requirement traceability matrix), WBS (Work Breakdown Structure), Technical Docs, Simulation Task list.
- Testing & Environments**: Dev, Test, UAT, DIT (Developer Integration Test), Function test, Uni Test (Unit test), Integration test, Test-cases, test-suite, test scenario, ISTQB, TDD, ATDD, Secure Code, Coding standard.
- Roles**: PM, TA (Technical Architect), SA (Solution Architect), TL (Team Leader / Tech Lead), Front-end, QA, Dev, EPIC Leader (EL), EM (Engineering Manager), CoP team (Community of Practice).
- Tools**: Jira, Confluence, Plan Add-on in Jira, Test case management system, Test Link, Bug tracker, Repo owners.
- Release & Progress Metrics**: Velocity, Story points, Burndown chart, Cumulative Flow Diagram, Flow stability, Release packages, Sprint release, Small release, Free Code for Tuesday Release, CI/CD pipeline (Code → Build → Test → Deploy → Monitor).
- Technical Debt & Engineering Health**: Managing Technical Debt, SHORTCUTS, REFACTORING, AUTOMATED TESTING, CODE STANDARDS, DELIVERY SPEED, SYSTEM HEALTH.
- Agile & DevOps**: Agile + DevOps Synergy, software development, deployment, operations, Faster time-to-market, quality, customer satisfaction.
- Infrastructure as Code (IaC)**: Infrastructure as Code (IaC), DEFINE INFRASTRUCTURE USING CODE, TERRAFORM, ANSIBLE, VERSION CONTROL, REPEATABILITY, SCALABILITY.
- Monitoring & Observability**: Monitoring and Observability, Three pillars, Logging, Metrics, Tracing, Prometheus, Grafana, ELK Stack, Early detection, resolution of issues.
- Incident Management**: Incident Management in Agile, Swarming model, cross-functional team, Blameless post-mortem, Root Cause Analysis (RCA), Continuous improvement loop.

## 5. Chỗ chưa rõ, chưa kiểm chứng

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 1-8
- **Hình ảnh xem được**: Đã mở và phân tích thành công toàn bộ 25 ảnh đi kèm trong phần S03-c001 (`s001_image24.png`, `s001_image26.png`, `s001_image34.png`, `s001_image27.png`, `s003_image25.png`, `s003_image23.png`, `s004_image36.png`, `s004_image30.png`, `s005_image32.png`, `s005_image28.png`, `s006_image48.png`, `s006_image39.png`, `s006_image35.png`, `s006_image38.png`, `s006_image45.png`, `s006_image31.png`, `s006_image44.png`, `s007_image37.png`, `s007_image40.png`, `s007_image48.png`, `s007_image53.png`, `s008_image32.png`, `s008_image41.png`, `s008_image48.png`, `s008_image37.png`). Không có ảnh nào bị lỗi không xem được.
- **Chỗ chưa rõ / chưa kiểm chứng trong tài liệu gốc**:
  - Thuật ngữ viết tắt `CDD` trong "Approval of breakdown (CDD) and scope before start" (slide 4, 6): tài liệu không giải thích rõ viết tắt của từ gì (có thể là Component Design Document, Component Breakdown Definition hoặc Customer Delivery Document - chưa kiểm chứng).
  - Thuật ngữ `CS` trong danh sách vai trò tại cuộc họp phê duyệt ("PO/ PM, SA/ TA, CS, Epic Leader, EM" ở slide 8): tài liệu không có định nghĩa cụ thể cho `CS` (có thể là Customer Success hoặc Cybersecurity - chưa kiểm chứng).
  - Thuật ngữ `GPO -> RPM` (slide 4, 6): tài liệu không định nghĩa đầy đủ viết tắt (thường là Group Product Owner -> Release Program Manager - chưa kiểm chứng).

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 9-16
- **Hình ảnh xem được**: Đã mở và xem xét đầy đủ toàn bộ 22 ảnh đính kèm của phần S03-c002 (`s009_image49.png`, `s009_image28.png`, `s009_image32.png`, `s009_image46.png`, `s009_image42.png`, `s009_image68.png`, `s009_image53.png`, `s010_image54.png`, `s011_image36.png`, `s011_image48.png`, `s011_image53.png`, `s011_image55.png`, `s012_image36.png`, `s012_image32.png`, `s012_image61.png`, `s013_image36.png`, `s013_image32.png`, `s014_image36.png`, `s014_image61.png`, `s016_image51.png`, `s016_image59.png`, `s016_image64.png`). Không có ảnh nào bị lỗi không xem được.
- **Chỗ chưa rõ / chưa kiểm chứng trong tài liệu gốc**:
  - Thuật ngữ `Live Robot` ở cột Release (slide 10, `s010_image54.png`): tài liệu không có văn bản giải thích chi tiết Robot ở đây là hệ thống tự động hóa kiểm thử/triển khai hay thiết bị phần cứng robot thực tế (chưa kiểm chứng).
  - Thuật ngữ `CS` trong danh sách vai trò tại cuộc họp phê duyệt (`PO/ PM, SA/ TA, CS, Epic Leader, QA` ở slide 9): tài liệu không nêu định nghĩa cụ thể (có thể là Customer Success hoặc Cybersecurity - chưa kiểm chứng).
  - Điểm khác biệt thành phần cuộc họp phê duyệt: Ở slide 8 (c001) thành phần là `PO/ PM, SA/ TA, CS, Epic Leader, EM`, còn ở slide 9 (c002) thành phần là `PO/ PM, SA/ TA, CS, Epic Leader, QA` (vai trò EM được thay bằng QA - ghi nhận nguyên văn theo tài liệu).

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 17-24
- **Tình trạng xem hình ảnh**: Đã mở và phân tích thành công toàn bộ 18/18 hình ảnh đính kèm (không có hình ảnh nào bị lỗi không xem được).
- **Lỗi chính tả nguyên văn từ tài liệu gốc**:
  - Slide 17 & 18: Tài liệu ghi `"Alanize and Solution"` (chưa kiểm chứng: có thể tác giả muốn viết là `Analyze and Solution`).
  - Slide 18: Ghi `"Review archived objectives"` (chưa kiểm chứng: trong ngữ cảnh họp Retrospective, có thể là `achieved objectives` - đánh giá các mục tiêu đã đạt được).
  - Slide 18: Ghi `"Learn how the make reports"` (chưa kiểm chứng: lỗi ngữ pháp tiếng Anh của tác giả, có thể là `how to make reports`).
  - Slide 19: Ghi `"Uni Test"` (chưa kiểm chứng: lỗi gõ của tác giả, chính là `Unit Test`).
  - Slide 22 (`s022_image70.png`): Các thẻ sticky note có lỗi gõ phím của người viết: `"featrue"` (feature), `"tickects"` (tickets), `"enought"` (enough).
  - Slide 22 (`s022_image79.png`): Khung chuẩn bị sprint ghi `"Discuss on Tasks asseigned to next sprint"` (lỗi gõ phím: `assigned`).
- **Nguồn gốc nội dung slide**:
  - Slide 20 có dòng ghi chú bản quyền: `"© Copyright 2023 Cloud Software Group, Inc."` (chưa kiểm chứng: chưa rõ đây là tài liệu được biên soạn nội bộ dựa trên tài liệu chuyển giao của Cloud Software Group / TIBCO / Citrix hay sử dụng mẫu template bên ngoài).

### Release Train and SDLC With Scrum - V_Model - CI_CD Processes (1).pptx slide 25-29
- **Tình trạng xem hình ảnh**: Đã mở và phân tích thành công 6/6 hình ảnh icon đính kèm (`s025_image75.png`, `s025_image66.png`, `s025_image69.png`, `s027_image72.png`, `s027_image67.png`, `s027_image77.png`).
- **Đặc điểm định dạng và mức độ chi tiết của tài liệu nguồn**:
  - Các slide từ 25 đến 29 chỉ chứa các gạch đầu dòng định nghĩa nguyên lý/khái niệm tóm lược ở mức cao (High-level concepts), không kèm theo sơ đồ kiến trúc chi tiết, đoạn mã cấu hình IaC cụ thể hay ngưỡng cấu hình cảnh báo thực tế (chưa kiểm chứng: tài liệu gốc chỉ dừng ở mức khung định hướng).
  - Slide 25 và Slide 27 sử dụng định dạng chữ hoa toàn bộ (ALL CAPS) ở các dòng chi tiết: `"DEFINITION: COST OF ADDITIONAL REWORK CAUSED BY SHORTCUTS"`, `"DEFINE INFRASTRUCTURE USING CODE (TERRAFORM, ANSIBLE)"` (được giữ nguyên văn trong phần trích để đảm bảo tính xác thực).
