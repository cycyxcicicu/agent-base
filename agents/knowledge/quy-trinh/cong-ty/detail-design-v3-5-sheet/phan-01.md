---
id: Design:cong-ty-detail-design-v35-phan-01
kind: Design
title: Phần phan-01 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-01 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-01 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-01

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 1-6
- Quy tắc phân loại yêu cầu: Phải phân tách rõ 4 cấp độ: Business Requirement (high-level, dài hạn toàn tổ chức), Stakeholder Requirement (need cụ thể của từng bên), Solution Requirement (Functional & Non-Functional), Transition Requirement (áp dụng giải pháp vào tổ chức) — "Business Requirement: là những yêu cầu rất high-level... Solution Requirement: gồm Functional và Non-Functional" — (tr.2).
- Chu trình kỹ thuật SDLC: Gồm 5 pha tuần hoàn khép kín: Requirement Analysis -> Design -> Implementation -> Testing -> Evolution — "SDLC Software/System Development Life Cycle" — (tr.2).
- Chu trình quản lý dự án chuẩn: Gồm 5 nhóm quy trình tuần tự: Initiation -> Planning -> Execution -> Monitoring & Control -> Close — "Project Management Process" — (tr.3).
- Tiêu chuẩn lồng ghép vòng đời quản lý vào vòng đời kỹ thuật: Mỗi giai đoạn kỹ thuật (Design, Code, Test, Train, Implement) đều bắt buộc thực hiện đủ 5 bước quản lý (Initiating, Planning, Executing, Monitoring & Controlling, Closing) — "Project Lifecycle và Project Management Lifecycle" — (tr.4).
- Cân bằng quản trị dự án theo tam giác ràng buộc CMMI: Chất lượng (Quality) đặt tại trung tâm, chi phối bởi Phạm vi (Scope), Chi phí (Cost), Thời gian (Time); được liên kết bởi Tích hợp (Integration) trên nền tảng 4 yếu tố: Nhân sự, Giao tiếp, Rủi ro, Mua sắm — "Software Development Life Cycle / Triangle" — (tr.5).
- Vị trí của tài liệu thiết kế chi tiết (DDD): DDD thuộc nhóm quy trình Engineering -> Design, được khởi tạo chính ở giai đoạn Solution (Sol1, Sol2) song song với SAD, ADD, DBD và tiếp tục hoàn thiện/sử dụng ở giai đoạn Construction (Con1, Con2, Con3) — "Design: SAD, ADD, DDD, DBD ... DDD" — (tr.5).
- Ràng buộc ma trận truy vết RTM: RTM phải được lập từ giai đoạn Definition (cùng UC, SRS), duy trì liên tục qua Solution, Construction và Transition để đảm bảo kiểm soát độ bao phủ yêu cầu — "Requirement Development: UC, SRS, RTM -> RTM" — (tr.5).
- 4 phong cách quản trị dự án: Tùy tính chất dự án mà áp dụng Predictive/Sequential, Overlap, Iterative, hoặc Adaptive/agile — "Project Management Styles" — (tr.6).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 7-12
- Quy tắc lựa chọn mô hình dự án: Câu hỏi cốt lõi là “How can we be most successful?” — Không có mô hình cố định duy nhất, cùng một mục tiêu có thể áp dụng nhiều cách tiếp cận (One Goal - Multiple Approach) bao gồm Predictive, Agile hoặc Hybrid — (tr.7).
- Nguyên lý bàn giao giá trị liên tục kiểu Agile: Tránh cách tiếp cận thác nước bàn giao thành phần không thể dùng được cho tới pha cuối (ví dụ bánh xe -> trục xe -> khung xe -> ô tô); áp dụng tiếp cận gia tăng giá trị dùng được ngay qua từng chặng (ván trượt -> xe trượt -> xe đạp -> xe máy -> ô tô) — (tr.7).
- Tiêu chuẩn cơ cấu tổ chức: Phải nhận diện rõ cơ cấu dự án là Functional, Projectized, Matrix hay Composite để xác định đúng thẩm quyền phân công và điều phối nguồn lực giữa PM và Functional Manager — (tr.8).
- Trách nhiệm của BA qua 6 pha phát triển phần mềm:
  - Pha Analysis: Làm Project Definition và Management.
  - Pha Design: Làm Design system và lập tài liệu SDD/FDD.
  - Pha Develop: Hỗ trợ Development Team.
  - Pha Test: Chuẩn bị Test Case và lập ma trận truy vết yêu cầu (RTM).
  - Pha Deploy: Biên soạn User Manual và đào tạo người dùng (Train user).
  - Pha Maintain: Hỗ trợ Bug fixing, Upgrade, Enhancement và lập Activity sheet — (tr.9).
- Đối ứng kiểm thử trong mô hình chữ V (V-Model):
  - UAT kiểm thử đối ứng với Requirements Analysis dựa trên UAT Plan.
  - System Testing kiểm thử đối ứng với Functional Specifications dựa trên System Test Plan.
  - Integration Testing kiểm thử đối ứng với High Level Design dựa trên Integration Test Plan.
  - Unit Testing / Component Testing kiểm thử đối ứng với Detailed Level Design dựa trên Unit Test Plan — (tr.10).
- Vị trí của BA trong Scrum: BA đóng vai trò là một thành viên của Development Team ("BA is team member"), làm việc trực tiếp cùng ScrumMaster và Product Owner — (tr.10).
- Trình tự 4 bước tư duy phân tích: Bắt đầu từ Business Analysis -> Logic Analysis -> System Analysis -> UI/UX — (tr.11).
- 3 trụ cột trách nhiệm của BA: (1) Làm việc với khách hàng; (2) Chuyển giao thông tin nội bộ cho Dev/QC/PM; (3) Quản lý sự thay đổi yêu cầu qua các phiên bản tài liệu — (tr.11).
- Tiêu chuẩn mô hình 6 khái niệm cốt lõi BACCM: Mọi hoạt động phân tích nghiệp vụ đều phải xem xét và cân bằng đồng thời 6 yếu tố: Change, Need, Solution, Context, Stakeholder, Value — (tr.12).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 13-18
- Quy trình lập kế hoạch và giám sát hoạt động phân tích nghiệp vụ gồm 5 tác vụ: tiếp cận, gắn kết bên liên quan, quản trị, quản lý thông tin, và xác định cách cải tiến hiệu suất — "Lập kế hoạch và giám sát hoạt động phân tích nghiệp vụ" — (tr.13).
- Kỹ thuật phân tích nghiệp vụ ban đầu không cố định: danh sách có thể thay đổi khi BA đạt hiểu biết sâu hơn về sự thay đổi và bên liên quan — "Danh sách này có thể thay đổi khi sáng kiến được tiến hành và BA đạt được hiểu biết sâu hơn về sự thay đổi cũng như các bên liên quan" — (tr.13).
- Độ phức tạp tương tác bên liên quan tăng không đồng nhất: khi số lượng bên liên quan tăng từ vài người lên hàng chục, hàng trăm, hàng nghìn người thì cần kỹ thuật quản lý mới hoặc khác biệt — "các kỹ thuật mới hay khác biệt để quản lý các bên liên quan có thể được yêu cầu k hi sự cam kết này thay đổi từ hợp tác với một vài bên liên quan thành hàng chục, hàng trăm thậm chí hàng nghìn người" — (tr.13).
- Quy trình quản trị BA phải rõ ràng trước khi ra quyết định: phải xác định rõ người đưa ra quyết định, quy trình và thông tin cần thiết để phê duyệt và ưu tiên yêu cầu — "BA đảm bảo rằng một quy trình quản trị đã được chuẩn bị sẵn sàng và làm rõ những điểm còn mơ hồ trong quy trình ấy" — (tr.13).
- Cải tiến hiệu suất phân tích nghiệp vụ phải thực hiện xuyên suốt dự án để làm nguyên tắc hướng dẫn cho lần thực hiện tác vụ kế tiếp — "Phân tích hiệu suất nên diễn ra xuyên suốt sáng kiến/ dự án. Một khi cách cải tiến hiệu suất được xác định, chúng sẽ trở thành những nguyên tắc hướng dẫn cho lần thực hiện tác vụ tiếp theo" — (tr.13).
- Quy trình khơi gợi và hợp tác gồm 5 tác vụ: Chuẩn bị khơi gợi, Tiến hành khơi gợi, Xác nhận kết quả khơi gợi, Truyền đạt thông tin phân tích nghiệp vụ, Quản lý sự hợp tác của bên liên quan — "Khơi gợi và hợp tác bao gồm các tác vụ sau" — (tr.14).
- 3 phương thức tiến hành khơi gợi thông tin: Hợp tác (trực tiếp với stakeholder), Nghiên cứu (khám phá có hệ thống qua tài liệu/nguồn gián tiếp), Thử nghiệm (thử nghiệm có kiểm soát: nghiên cứu quan sát, POC, prototype) — "Tiến hành khơi gợi: dẫn xuất, khám phá và nhận diện các thông tin liên quan đến sự thay đổi" — (tr.14).
- Quy tắc xác định nguồn yêu cầu: phải lập danh sách tài liệu, hệ thống, con người liên quan đến dữ liệu đầu vào ban đầu — "Đưa ra các danh sách về các tài liệu, hệ thống, con người có liên quan đến dữ liệu đầu vào ban đầu trong dự án" — (tr.15).
- Nguồn Stakeholder đòi hỏi BA phải chủ động tìm kiếm và đối thoại: trả lời 5 câu hỏi cốt lõi và chủ động hỏi xung quanh, hỏi sếp, PM, BA khác — "phải đi hỏi xung quanh, hỏi sếp, hỏi quản lý dự án, BA khác…" — (tr.15).
- Bắt buộc BA phải đọc toàn bộ tài liệu nguồn: tài liệu chức năng, thị trường, sản phẩm — "Không có cách nào khác, BA phải đọc hết tất cả những tài liệu đó" — (tr.15).
- Sử dụng nguồn hệ thống (System resources) khi thiếu tài liệu hoặc khi có xung đột giữa các bên liên quan — "dùng khi không ai biết và cũng không có tài liệu nào mô tả đầy đủ cách thức hoạt động của hệ thống. Hoặc đôi khi bạn cần nó để xác nhận lại những gì mà các stakeholder đã nói khi có xung đột xảy ra…" — (tr.15).
- Phân định trách nhiệm rõ ràng bằng mô hình RACI (Responsible, Accountable, Consulted, Informed) cho từng hoạt động viết, duyệt, phê duyệt yêu cầu — "Mô hình RACI" — (tr.15).
- Phân loại và ứng xử với stakeholder theo ma trận Power Interest: High Power/High Interest cần chăm sóc đặc biệt và giao tiếp thường xuyên; High Power/Low Interest cần giữ cho hài lòng và giao tiếp ít thường xuyên hơn; Low Power/High Interest cần giao tiếp thường xuyên; Low Power/Low Interest cần theo dõi và xử lý khi có vấn đề — "Mô hình Power Interest" — (tr.15).
- Bản mô tả phạm vi dự án (Project Scope) bắt buộc phải xác định cả phần công việc thuộc dự án và phần công việc KHÔNG thuộc dự án để quản lý kỳ vọng khách hàng — "Phần công việc không thuộc dự án: giúp quản lí mong đợi của khách hàng" — (tr.16).
- Kiểm soát Scope Creep chặt chẽ để tránh hiệu ứng hòn tuyết lăn (The Snowball Effect); nhận diện 4 nguồn gốc phát sinh và phân biệt rõ Technical scope creep (gold plating do chiều khách) với Business scope creep (do yếu tố thị trường ngoài tầm kiểm soát của PM) — "Technical scope creep... thực hiện quá yêu cầu (gold plating)... Business scope creep xảy ra do các yếu tố bên ngoài vượt quá phạm vi quản lý của PM" — (tr.16).
- Phân biệt bản chất 2 nhóm sơ đồ UML: Structure diagrams thiên về kỹ thuật/thành phần tĩnh, Behavioral diagrams mô tả tương tác động/hành vi hoạt động — "Structure diagrams: mô hình hóa những thành phần trong hệ thống... Behavioral diagrams: cho chúng ta thấy những gì đang xảy ra trong hệ thống" — (tr.18).

## Biểu mẫu, cột, trường, ID

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 1-6
Các sản phẩm bàn giao (Deliverables) và biểu mẫu chuẩn theo CMMI SDLC (tr.5):
1. **Nhóm Management**:
   - `Tailoring sheet` (Bảng tùy biến quy trình)
   - `Project Charter` (Điều lệ dự án)
   - `Estimation` (Bảng ước lượng)
   - `PM Plan` (Kế hoạch quản lý dự án)
   - `Project Schedule` (Tiến độ dự án)
   - `Issue list` (Danh sách vấn đề phát sinh)
   - `Issue Log` (Nhật ký theo dõi vấn đề)
   - `Report` (Báo cáo định kỳ/báo cáo tiến độ)
   - `Risk Mgmt` / `Risk Plan` / `Risk Log` (Kế hoạch và nhật ký quản lý rủi ro)
   - `Supplier Agreement Management` (Thỏa thuận và quản lý nhà cung cấp)
2. **Nhóm Engineering**:
   - `Q&A` (Bảng câu hỏi và giải đáp yêu cầu)
   - `Req DB` (Cơ sở dữ liệu yêu cầu)
   - `UC` (Use Case specification)
   - `SRS` (Software Requirement Specification - Đặc tả yêu cầu phần mềm)
   - `RTM` (Requirement Traceability Matrix - Ma trận truy vết yêu cầu)
   - `SAD` (System/Software Architecture Document - Tài liệu kiến trúc)
   - `ADD` (Architectural Design Document)
   - `DDD` (Detail Design Document - Tài liệu thiết kế chi tiết)
   - `DBD` (Database Design Document - Tài liệu thiết kế cơ sở dữ liệu)
   - `Unit test plan` (Kế hoạch kiểm thử đơn vị)
   - `Unit test case` (Kịch bản kiểm thử đơn vị)
   - `Software Package` (Gói phần mềm phát hành)
   - `Build Plan` (Kế hoạch đóng gói/bản dựng)
   - `PI` (Product Integration - Bàn giao tích hợp sản phẩm)
   - `Installation` (Tài liệu/Gói cài đặt)
   - `Test Plan` / `Test cases` / `Test reports` / `Test Report` (Bộ hồ sơ kiểm thử)
   - `UAT plan & Test Scenarios` (Kế hoạch và kịch bản nghiệm thu người dùng)
   - `Test result, Execute UAT & Detect Leakage` (Kết quả UAT và dò lỗi rò rỉ)
   - `Review Plan` / `Review Report` (Kế hoạch và báo cáo rà soát/đánh giá)
3. **Nhóm Support**:
   - `CM Plan` / `CM Report` (Kế hoạch và báo cáo quản lý cấu hình)
   - `MA Plan` / `MA Collection` (Kế hoạch và thu thập số liệu đo lường - phân tích)
   - `QA Plan` / `Audit Report` (Kế hoạch đảm bảo chất lượng và báo cáo kiểm toán)
   - `DAR` (Decision Analysis and Resolution - Phân tích và giải quyết quyết định)

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 7-12
Các tài liệu, sản phẩm bàn giao (Artifacts) của BA được định danh trong quy trình:
1. `SDD/ FDD` (System Design Document / Functional Design Document): Sản phẩm bàn giao của BA ở pha Design (tr.9).
2. `Requirement Traceability Matrix (RTM)`: Ma trận truy vết yêu cầu được chuẩn bị ở pha Test để bảo đảm toàn bộ yêu cầu đều có kịch bản kiểm thử (tr.9).
3. `User Manual`: Tài liệu hướng dẫn sử dụng bàn giao ở pha Deploy (tr.9).
4. `Activity sheet`: Bảng ghi nhận hoạt động phục vụ giai đoạn vận hành bảo trì Maintain (tr.9).
5. Hồ sơ kiểm thử trong V-Model (tr.10):
   - `UAT Plan`
   - `System Test Plan`
   - `Integration Test Plan`
   - `Unit Test Plan`
6. Tài liệu và danh mục trong Scrum (tr.10):
   - `Product Backlog`
   - `Sprint Backlog`
   - `Finished Work`

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 13-18
### 1. Ma trận phân công trách nhiệm RACI (tr.15)
- Các cột:
  - `Stakeholder`: Người hoặc vai trò bên liên quan (ô nhập text).
  - `Write Requirements`: Trách nhiệm viết yêu cầu (ô giá trị ký hiệu: R, A, C, I).
  - `Review Requirements`: Trách nhiệm rà soát yêu cầu (ô giá trị ký hiệu: R, A, C, I).
  - `Approve Requirements`: Trách nhiệm phê duyệt yêu cầu (ô giá trị ký hiệu: R, A, C, I).
- Bảng giá trị mẫu:
  | Stakeholder | Write Requirements | Review Requirements | Approve Requirements |
  |---|---|---|---|
  | Don Hussley | R | *(trống)* | *(trống)* |
  | Jane Doe | A | R | A |
  | John Doe | C | R | I |
  | Susan Doe | C | R | I |
- Ý nghĩa các giá trị (ký hiệu):
  - `R` (Responsible): Người trực tiếp thực hiện công việc.
  - `A` (Accountable): Người chịu trách nhiệm cuối cùng / người phê duyệt.
  - `C` (Consulted): Người được tham vấn ý kiến trước khi thực hiện hoặc ra quyết định.
  - `I` (Informed): Người được thông báo kết quả hoặc tiến độ.

### 2. Ma trận Power / Interest (tr.15)
- Trục tung (Y): Mức quyền lực `Power` (Low -> High).
- Trục hoành (X): Mức độ quan tâm `Interest` (Low -> High).
- 4 góc phần tư hành động:
  - `High Power, High Interest`: "Take special care of them", "Communicate frequently"
  - `High Power, Low Interest`: "Keep them happy", "Communicate less frequently"
  - `Low Power, High Interest`: "Keep them happy", "Communicate frequently"
  - `Low Power, Low Interest`: "Keep an eye on them", "Address any issues"

### 3. Cấu trúc nội dung bản mô tả phạm vi dự án (Project Scope) (tr.16)
Gồm 6 trường / mục bắt buộc:
1. `Mô tả phạm vi sản phẩm`: Chi tiết tính chất, đặc điểm của sản phẩm, dịch vụ, kết quả.
2. `Các tiêu chuẩn về chất lượng sản phẩm`: Tiêu chuẩn để qua khâu kiểm duyệt trước khi đưa ra thị trường.
3. `Các đầu ra của dự án`: Sản phẩm/dịch vụ và kết quả bổ trợ (tài liệu, báo cáo PM).
4. `Phần công việc không thuộc dự án`: Phạm vi loại trừ để quản lý mong đợi khách hàng.
5. `Những ràng buộc của dự án`: Ngân sách, thời gian, tiến độ các hạng mục chính.
6. `Các giả định dự án`: Giả định sự cố ảnh hưởng và phương pháp giải quyết.

### 4. Bảng phân loại sơ đồ UML (UML Diagram Types) (tr.18)
Phân loại 14 loại sơ đồ UML chuẩn thành 2 nhóm:
| Nhóm lớn | Tên sơ đồ tiếng Anh |
|---|---|
| **Structural Diagrams** (7 sơ đồ) | Composite Structure Diagram |
| | Deployment Diagram |
| | Package Diagram |
| | Profile Diagram |
| | Class Diagrams |
| | Object Diagram |
| | Component Diagrams |
| **Behavioral Diagrams** (7 sơ đồ) | State Machine Diagram |
| | Communication Diagram |
| | Use Case Diagram |
| | Activity Diagram |
| | Sequence Diagram |
| | Timing Diagram |
| | Interaction Overview Diagram |

## Liên kết

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 1-6
- Liên kết trực tiếp tới tài liệu chính: Vị trí của `DDD` (Detail Design Document) được xác định tại giai đoạn `Solution` (Sol1, Sol2) và `Construction` (Con1, Con2, Con3) thuộc nhánh `Engineering -> Design` (tr.5).
- Liên kết với phần sau S04-c002:
  - Phong cách quản lý dự án `Predictive vs Agile` tại tr.6 được so sánh chi tiết tiếp tục ở Slide 7 (S04-c002).
  - Khái niệm yêu cầu và các sản phẩm bàn giao kỹ thuật (`SRS`, `RTM`, `SDD/DDD`, `UAT`) liên kết chặt chẽ với vai trò và hoạt động của Business Analyst (BA) tại Slide 9, 10, 11 (S04-c002).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 7-12
- Liên kết với phần trước S04-c001:
  - Khái niệm các loại yêu cầu (Business, Stakeholder, Solution, Transition) ở tr.2 kết nối trực tiếp với 6 khái niệm BACCM ở tr.12.
  - Mô hình phong cách quản lý dự án (tr.6) được mở rộng thành bài toán so sánh `Predictive vs Agile` và `Hybrid lifecycles` ở tr.7.
  - Ma trận CMMI SDLC (tr.5) liên kết trực tiếp với vòng đời 6 pha và các sản phẩm bàn giao của BA ở tr.9 (`RTM`, `SDD/FDD`, `Test Plan`, `UAT`).
- Tài liệu thiết kế chi tiết (DDD) trong bộ tài liệu: Vị trí của tài liệu thiết kế chi tiết (Detailed Level Design) được định vị rõ nét ở đáy chữ V của V-Model (tr.10), là cơ sở đối ứng trực tiếp với Unit Test Plan và Unit Testing/Component Testing.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 13-18
- **Liên kết phía trước:** Tiếp nối các nội dung nền tảng về vai trò của BA và quy trình thiết kế phần mềm ở các trang 1-12 (S04-c001, S04-c002).
- **Liên kết phía sau:** Cung cấp khung phân loại sơ đồ UML (tr.17-18) và kỹ thuật phân tích làm tiền đề trực tiếp cho nội dung trang 19-24 (S04-c004) - nơi đi sâu vào chi tiết cách vẽ Business Process Diagram, Flowchart, Activity Diagram, Use Case Diagram, Sequence Diagram...
- **Liên kết nghiệp vụ nội tại:** Quy trình xác định stakeholder (tr.15) liên kết trực tiếp với lập kế hoạch gắn kết bên liên quan (tr.13); Quản trị yêu cầu và phạm vi (tr.13, tr.16) kết nối chặt chẽ để ngăn chặn Technical/Business scope creep; Việc nắm vững các loại sơ đồ cấu trúc và hành vi (tr.17, tr.18) là cơ sở để chọn giao phẩm mô hình hóa cho từng dự án.

## Chỗ chưa rõ

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 1-6
- Toàn bộ 6 ảnh (`tr001.jpg` đến `tr006.jpg`) đều mở và xem được đầy đủ, không có hình nào không xem được.
- Lỗi chính tả nguyên bản trong tài liệu gốc:
  - Trang 3: "thỏa mã" thay vì "thỏa mãn", "Mornitoring" thay vì "Monitoring", "kế hoạc" thay vì "kế hoạch".
- Chỗ chưa kiểm chứng:
  - Tại bảng CMMI SDLC (tr.5): Chữ viết tắt `ADD` trong ô "SAD, ADD, DDD, DBD" chưa được văn bản slide định nghĩa chi tiết (thông thường là Architectural Design Document - chưa kiểm chứng).
  - Tên đầy đủ của chữ viết tắt `PI` ở giai đoạn Construction trong dòng Product Integration chưa có chú giải (ngầm hiểu theo ngữ cảnh CMMI là Product Integration - chưa kiểm chứng).
  - Tên đầy đủ của `DAR` ở chân bảng Support chưa được diễn giải bằng lời trong slide (ngầm hiểu là Decision Analysis and Resolution theo CMMI - chưa kiểm chứng).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 7-12
- Toàn bộ 6 ảnh (`tr007.jpg` đến `tr012.jpg`) đều mở và xem được đầy đủ, rõ nét.
- Lỗi hiển thị và che khuất đồ họa trên slide gốc:
  - Trang 9 (tr009.jpg):
    - Hộp văn bản dưới pha Analysis ghi `Management...` có chữ `Qu...` bị cắt góc (chưa kiểm chứng, có thể là Quality Management).
    - Hộp văn bản dưới pha Develop ghi `Support Dev Te...` bị cắt góc (ngữ cảnh đầy đủ là Support Dev Team).
    - Khối văn bản màu tím có đuôi `...tion` bị che lấp một phần bởi hộp màu vàng `SDD/ FDD` (chưa kiểm chứng, có thể là Communication hoặc Documentation).
    - Góc dưới cùng bên phải có chữ `loy` bị rớt dòng từ chữ Deploy ở trục trên.
  - Trang 10 (tr010.jpg):
    - Dòng chữ `Component Testing` được đặt đè trực tiếp lên trên khối mũi tên của `Unit Testing` và `Integration Testing`.
    - Số trang hiển thị ở góc phải dưới bị lỗi font/cắt thành `.0` thay vì `10`.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 13-18
- Đã xem đầy đủ toàn bộ 6 hình ảnh từ `tr013.jpg` đến `tr018.jpg`, không có hình ảnh nào bị lỗi không xem được.
- **Điểm bất thường cần lưu ý trong tài liệu gốc:**
  - Ở trang 13 (`tr013.jpg`): Phần nội dung cột bên phải trên slide gốc bị lỗi hiển thị đè chữ (các đoạn văn bản của 5 mục lập kế hoạch bị in chồng lên nhau trên ảnh). Văn bản đầy đủ đã được trích xuất chính xác nhờ tệp text nguồn `c003.md`.
  - Ở trang 15 (`tr015.jpg`): Trong sơ đồ ma trận Power/Interest, ô góc phần tư dưới-phải (Low Power, High Interest) ghi nhãn là "Keep them happy / Communicate frequently" (thay vì thường là "Keep informed" như lý thuyết quản trị kinh điển). Trích xuất giữ nguyên văn bản của slide gốc.
  - Ở trang 17 (`tr017.jpg`): Tiêu đề mục số 3 ghi là "3. Use Case Diagram", nhưng bên dưới lại thụt đầu dòng liệt kê tất cả các loại sơ đồ UML (Class Diagram, Object Diagram, Sequence Diagram, State Machine Diagram...). Sang trang 18 (`tr018.jpg`) tài liệu mới chuẩn hóa lại sơ đồ cây phân loại UML thành 2 nhánh "Structural Diagrams" và "Behavioral Diagrams".
  - Một số lỗi chính tả nhỏ của tài liệu gốc được giữ nguyên văn trong trích dẫn: "k hi sự cam kết" (tr.13), "thu thập thiếu thông tin từ của khách hàng" (tr.16).

## Đính chính của người rà soát (28/11/2026)

- Slide gốc tr.3 viết nhầm "Mornitoring & Control" (đúng: Monitoring & Controlling), "thỏa mã" (thỏa mãn), "kế hoạc" (kế hoạch).
