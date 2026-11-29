---
id: Design:cong-ty-thuat-ngu-chuan
kind: Design
title: Thuật ngữ chuẩn hóa quy trình và kiểm thử phần mềm
owner_role: lead
keywords: business flow happy path happy case rtm user story epic wbs gate 0 gate 1 release train test case test scenario uat quy trình kiểm thử thuật ngữ chuẩn
summary: Bảng thuật ngữ chuẩn hóa quy trình phát triển và kiểm thử phần mềm từ tài liệu công ty, phân định cách gọi cần tránh; các điểm mâu thuẫn đã chốt nằm ở nút quy chuẩn đã chốt.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
---

# Thuật ngữ chuẩn hóa quy trình và kiểm thử phần mềm

> **Loại: tham khảo.** Rút từ bản rà soát đối chiếu tài liệu công ty (R5, S01-S10, T01-T04), chỉ ghi điều tài liệu nói; các điểm mâu thuẫn đã chốt ở nút `Design:quy-chuan-da-chot`.

## 1. Bảng thuật ngữ chuẩn hóa

| STT | Thuật ngữ chuẩn | Định nghĩa một câu | Cách gọi cũ/khác cần tránh | Nguồn trích xuất |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Business flow** | Toàn bộ luồng tiến trình nghiệp vụ hoàn chỉnh của một chức năng hoặc hệ thống, bao gồm điểm bắt đầu, các hành động tuần tự, mọi điểm quyết định và đầy đủ các nhánh rẽ thành công lẫn nhánh rẽ lỗi/ngoại lệ. | Luồng nghiệp vụ, Business Process, Sơ đồ quy trình, User flow, Workflow, Golden Thread (bị dùng lẫn trong agent-base). | `ket-qua/S07/c001.md:78`, `c002.md:54,83`; `ket-qua/S03/c002.md:19,140`; `ket-qua/T03/c006.md:47` |
| **2** | **Happy path** | Một đường đi duy nhất thuận lợi và lý tưởng nhất xuyên qua Business flow khi mọi điều kiện đầu vào đều hợp lệ và mọi điểm quyết định đều rẽ theo nhánh thành công mà không gặp bất kỳ lỗi hay ngoại lệ nào. | Happy case (bị đồng nhất làm một), Luồng chính (Main flow), Luồng cơ bản (Basic flow), Đường đi thuận lợi, Case dễ nhất (bị hiểu sai). | `ket-qua/S07/c001.md:79`, `c002.md:91-109`; `ket-qua/S07/c005.md:121-133`; `ket-qua/T04/c005.md` |
| **3** | **Happy case** | Kịch bản kiểm thử cụ thể hóa từ Happy path có thể thực thi và chạy lại được độc lập, bắt buộc có đủ 4 thành phần: Tiền điều kiện, Dữ liệu test cụ thể, Các bước thực hiện tuần tự và Kết quả mong đợi quan sát được duy nhất. | Happy path (gọi gộp), Positive test case, Smoke test case, Ca kiểm thử luồng chính, Test case thành công. | `ket-qua/S07/c001.md:80,85`, `c002.md:148-166`; `ket-qua/S07/c004.md:53` |
| **4** | **RTM (Requirements Traceability Matrix)** | Ma trận truy vết yêu cầu hai chiều kết nối liên tục từ Yêu cầu nghiệp vụ (BRD/SRS) sang Thiết kế kiến trúc/giao diện, Mã nguồn, Phiếu đóng gói (Build Request) và các tầng Ca kiểm thử (Unit, Integration, System, UAT). | Ma trận truy vết yêu cầu, Function_RTM (tên sheet Excel), Ma trận yêu cầu, Traceability Matrix, Bảng phân công task (bị nhầm với WBS). | `ket-qua/S03/c001.md:34`, `c002.md:32,83`; `ket-qua/S04/c001.md:30`; `ket-qua/S05/c001.md:39`; `ket-qua/S02/c003.md:51,55`; `ket-qua/T04/c005.md` |
| **5** | **User Story** | Bản mô tả ngắn gọn yêu cầu tính năng từ góc nhìn của người dùng cuối theo cấu trúc `As a <role>, I want <goal>, So that <benefit>`, thỏa mãn 6 tiêu chí INVEST kèm bộ Tiêu chí chấp nhận (Acceptance Criteria - AC). | Use Case (bị dùng lẫn phổ biến), Câu chuyện người dùng, Backlog item, Yêu cầu người dùng, Feature ticket. | `ket-qua/S04/c001.md:43,74-90`; `ket-qua/S03/c001.md:103`, `c002.md:115`; `ket-qua/S07/c004.md:121-128`; `ket-qua/T03/c006.md:65` |
| **6** | **Epic** | Khối yêu cầu tính năng lớn cấp chiến lược trải dài qua 4 miền chức năng (Business Analysis -> Technical Architect -> Development -> Release) do Epic Leader làm chủ, được phân rã thành nhiều User Stories hoặc Tasks trong các Sprint. | Tính năng lớn (Feature), Gói chức năng (Package), Dự án con (Sub-project), Phân hệ lớn, Module lớn. | `ket-qua/S03/c001.md:119`, `c002.md:54-98`, `c003.md:125-136`; `ket-qua/S04/c001.md:63,464`; `ket-qua/T03/c006.md:31` |
| **7** | **WBS (Work Breakdown Structure)** | Cấu trúc phân rã công việc phân cấp hướng tới kết quả bàn giao (Deliverable-oriented) từ Dự án -> Gói công việc -> Tác vụ -> Tiểu tác vụ, chia nhỏ tới mức đủ để ước lượng chính xác thời gian và chi phí theo quy tắc 08/80. | Bảng phân rã công việc, Task list (danh sách task Jira), Bảng tiến độ (Schedule), Biểu đồ Gantt, WBS_Planning (sheet Excel). | `ket-qua/S05/c001.md:156`, `c002.md:230-260`; `ket-qua/S03/c001.md:133`; `ket-qua/T03/c003.md:165`; `ket-qua/T04/c004.md` |
| **8** | **GATE 0** | Cổng kiểm soát đầu vào bắt buộc trước mọi hoạt động trong Sprint: kiểm tra trạng thái phê duyệt yêu cầu trong file `RTM.xlsx` (trạng thái `Approved`), cấm tuyệt đối bắt đầu thực hiện nếu yêu cầu chưa được duyệt chính thức. | Cổng 0, Cổng phê duyệt yêu cầu, DoR của Sprint, Duyệt task qua chat (bị cấm tuyệt đối). | `ket-qua/S02/c002.md:52`, `c003.md:55` (`AI in SDLC.pdf: tr.12, tr.13`) |
| **9** | **GATE 1** | Cổng kiểm soát phê duyệt phân rã kỹ thuật: kiểm tra cấu trúc WBS và kế hoạch thực thi trong file `RTM.xlsx` đã có đầy đủ người duyệt, ngày duyệt và giá trị phê duyệt hợp lệ trước khi cho phép lập trình. | Cổng 1, Duyệt WBS, Cổng phê duyệt thiết kế, Approval of breakdown CDD, Gate 2 (bị nhầm với cổng thẩm định chéo kỹ thuật trong agent-base). | `ket-qua/S02/c003.md:56` (`AI in SDLC.pdf: tr.13`); đối chiếu `ket-qua/S03/c001.md:30` |
| **10** | **Release Train (Agile Release Train)** | Cơ chế điều phối phát hành phần mềm liên tục theo nhịp điệu cố định (cadence-based) như một đoàn tàu chạy đúng giờ: Chiều Thứ Hai test gói phát hành, Chiều Thứ Ba triển khai lên Production, Chiều Thứ Sáu đóng băng code chuẩn bị đợt kế tiếp. | Đoàn tàu phát hành, Lịch release, Release Cycle, Đợt phát hành, CI/CD Pipeline Deploy, Sprint Release. | `ket-qua/S03/c001.md:41-45`, `c003.md:85` (`Release Train and SDLC...pptx: slide 1, 22`) |
| **11** | **Test Case** | Tập hợp có cấu trúc gồm mã định danh, điều kiện tiên quyết, dữ liệu đầu vào cụ thể, các bước thao tác tuần tự (một bước - một hành động) và kết quả mong đợi duy nhất quan sát được, dùng để xác minh một hành vi cụ thể của phần mềm. | Ca kiểm thử, Test Step (bị nhầm với bước thực hiện), Test Script (bị nhầm với mã tự động), Kịch bản kiểm thử (bị nhầm với Scenario). | `ket-qua/S07/c001.md:85`, `c002.md:148-166`, `c003.md:18,24`; `ket-qua/S05/c001.md:43` |
| **12** | **Test Scenario** | Tài liệu hoặc phát biểu bao quát mô tả một tình huống/kịch bản nghiệp vụ người dùng từ đầu đến cuối (User Perspective), đóng vai trò khung phân loại để từ đó phân rã thành nhiều Test Case chi tiết. | Kịch bản kiểm thử, Kịch bản tổng thể, Test Case (bị đánh đồng làm một), TDD-TestScenario (sheet Excel), Luồng kiểm thử. | `ket-qua/S07/c001.md:34,47`, `c004.md:53`; `ket-qua/S05/c001.md:44`; `ket-qua/T03/c007.md`; `ket-qua/T04/c008.md` |
| **13** | **UAT (User Acceptance Testing)** | Tầng kiểm thử ở đỉnh cao nhất của mô hình chữ V, do người dùng cuối (End-user), đại diện nghiệp vụ (PO/BA) hoặc UAT Tester thực hiện trên góc nhìn nghiệp vụ thực tế nhằm thẩm định phần mềm đối ứng với Requirements Analysis. | Kiểm thử chấp nhận người dùng, Nghiệm thu phần mềm, Client testing, Beta test, Staging test, System Test (bị nhầm tầng). | `ket-qua/S07/c002.md:48-52`, `c002.md:86`; `ket-qua/S03/c001.md:96`, `c003.md:113`; `ket-qua/S05/c001.md:44`; `ket-qua/S08/c001.md:29` |
| *Phụ lục* | *Golden Thread* | Luồng nghiệp vụ chính yếu cốt tử xuyên suốt toàn trình từ đầu đến cuối (End-to-End) qua nhiều phân hệ, dịch vụ và vai trò người dùng mà nếu bị đứt gãy thì toàn bộ chuỗi giá trị của hệ thống sẽ tê liệt. | Khái niệm ngoại lai do agent-base du nhập, hoàn toàn không có trong 10 bộ tài liệu gốc của công ty. Khi giao tiếp chuẩn cần quy đổi về **End-to-End Happy Path**. | `agent-base/agents/protocols/test-cases.md:15`, `task-execution-cycle.md:23`, `uat-handoff-va-sign-off.md:18` |

---

## 2. Các điểm tài liệu mâu thuẫn nhau

Đã chốt ngày 28/11/2026 (vòng đời dự án, WBS, vai trò BA trong Scrum): xem nút `Design:quy-chuan-da-chot`.
