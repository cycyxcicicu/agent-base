---
id: Design:cong-ty-detail-design-v35-phan-03
kind: Design
title: Phần phan-03 trong Chuẩn Detail Design v3.5 (tài liệu công ty)
owner_role: architect
keywords: phần phan-03 detail design v3.5 thiết kế chi tiết component sequence api database chuẩn
summary: Phần phan-03 của Chuẩn Detail Design v3.5 (tài liệu công ty): quy tắc, biểu mẫu và ID, liên kết sang mục khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-detail-design-v35
---
# Phần phan-03

> **Loại: tham khảo.** Tách từ `detail-design-v3-5.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 37-42
- Phân biệt User Story và Use Case: User story mô tả nhu cầu/yêu cầu của người dùng ("những gì cần thiết"), Use case mô tả cách phần mềm tương tác với yêu cầu đó — "User story (còn được gọi là Scenario) dùng để mô tả một nhu cầu /yêu cầu của người dùng. Use case là cách thể hiện sự tương tác giữa người dùng và hệ thống." — (tr.37)
- Cấu trúc chuẩn của User Story: Bắt buộc gồm 3 mệnh đề định danh vai trò (Who), hành động (What) và giá trị/lợi ích (Why) — "As a <user> / I want <something> / So that <benefit>" — (tr.37)
- Định tính User Story: Phải hướng người dùng và nghiệp vụ, không đưa chi tiết kỹ thuật hệ thống vào story — "Hướng tới người dùng và nghiệp vụ, không chứa các đặc tính về hệ thống" — (tr.38)
- Tiêu chuẩn đánh giá User Story: Phải thỏa mãn tiêu chuẩn INVEST — "Independent – Độc lập; Negotiable – Đàm phán được; Valuable – Đáng giá; Estimatable – Ước tính được; Sized appropriately – Kích thước phù hợp; Testable – Kiểm thử được" — (tr.38)
- Đặt tên Use Case: Tên của Use Case bắt buộc phải theo cấu trúc Động từ + Danh từ — "Use case: Verb +Noun" — (tr.39)
- Định nghĩa Actor: Tác nhân kích hoạt hoặc tương tác có thể là con người hoặc hệ thống ngoại vi — "Actor: Có thể là người dùng hoặc hệ thống khác" — (tr.39)
- Quan hệ trong sơ đồ Use Case: Sử dụng đường nối truyền thông (Communication link) giữa Actor và Use case, và 3 loại quan hệ giữa các Use case: `<<include>>`, `<<extend>>`, `Generalization` — (tr.39)
- Cấu trúc lập bảng đặc tả Use Case (Use-Case Description): Mỗi use case cần lập bảng gồm STT, Chức năng, Mô tả, Tác nhân chính (Main Actor), Tác nhân phụ (Sub-Actors), Thao tác/ giao dịch/ Transaction, Phân loại, Độ phức tạp — (tr.40)
- Ánh xạ giữa Use-case Description và Sequence Diagram: Từng bước tương tác của người dùng và phản hồi của hệ thống trong cột "Thao tác/ giao dịch/ Transaction" phải được mô hình hóa thành các luồng thông điệp (dispatch / call / trả dữ liệu) giữa Actor, View (Boundary), View Model / Controller (Control), Model và DB trong Sequence Diagram — (tr.40, tr.41)
- Phân tầng đối tượng trong Sequence Diagram: Phải thể hiện ranh giới rõ ràng theo mô hình BCE (Boundary Object cho giao diện người dùng, Control Object cho Controller/ViewModel điều phối logic, Entity Object/DB cho lưu trữ và truy vấn dữ liệu) — (tr.41, tr.42)

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 43-48
- Vị trí và ký hiệu Lifeline: Lifeline phải được đặt ở đỉnh sơ đồ, vẽ bằng một hình hộp chữ nhật chứa tên và một đường nét đứt hạ từ tâm cạnh đáy xuống — "When drawing a sequence diagram, lifeline notation elements are placed across the top of the diagram. Lifelines represent either roles or object instances that participate in the sequence being modeled... Lifelines are drawn as a box with a dashed line descending from the center of the bottom edge" — (tr.43)
- Cú pháp tên Lifeline: Phải biểu diễn theo cú pháp `<tên-instance> : <Tên-Class>` (hoặc `role : Class`, ví dụ `freshman : Student`, `buyersBank : Bank`) — (tr.43)
- Thứ tự vẽ Message: Message đầu tiên luôn bắt đầu từ phía trên cùng bên trái sơ đồ; các message tiếp theo được đặt thấp dần xuống theo trục thời gian — "The first message of a sequence diagram always starts at the top and is typically located on the left side of the diagram for readability. Subsequent messages are then added to the diagram slightly lower then the previous message." — (tr.43)
- Phân biệt kiểu mũi tên Message: Mũi tên đầu tam giác đặc cho Synchronous Message (gọi đồng bộ); mũi tên đầu mở cho Asynchronous Message (gọi bất đồng bộ); mũi tên nét đứt cho Return Message (phản hồi dữ liệu) — (tr.43)
- Quy tắc khối Alternatives (`alt`): Dùng để mô hình hóa logic rẽ nhánh loại trừ lẫn nhau ("if-then-else"). Mỗi nhánh có một điều kiện guard trong ngoặc vuông `[condition]`, nhánh mặc định là `[else]`. Tại thời điểm thực thi chỉ duy nhất một nhánh được chạy — "Alternatives are used to designate a mutually exclusive choice between two or more message sequences... Alternatives allow the modeling of the classic 'if then else' logic" — (tr.44)
- Quy tắc khối Option (`opt`): Dùng để mô hình hóa nhánh điều kiện đơn ("if-then"). Khối chỉ thực thi chuỗi message bên trong nếu điều kiện guard `[condition]` thỏa mãn, ngược lại thì bỏ qua — "The option combination fragment is used to model a sequence that, given a certain condition, will occur; otherwise, the sequence does not occur. An option is used to model a simple 'if then' statement" — (tr.45)
- Quy tắc khối Loop (`loop`): Dùng để mô hình hóa chuỗi message lặp lại kèm điều kiện guard `[condition]` kiểm tra điều kiện lặp — "Occasionally you will need to model a repetitive sequence. In UML 2, modeling a repeating sequence has been improved with the addition of the loop combination fragment." — (tr.46)
- Quy tắc tham chiếu sơ đồ con bằng Interaction Occurrence (`ref`): Cho phép tái sử dụng các sơ đồ tuần tự độc lập thành các khối đơn vị logic trong một sơ đồ phức tạp lớn hơn bằng cách đóng khung có nhãn `ref` và ghi tên sơ đồ kèm tham số — "Interaction occurrences add the ability to compose primitive sequence diagrams into complex sequence diagrams. With these you can combine (reuse) the simpler sequences to produce more complex sequences." — (tr.47)
- Quy tắc truyền thông tin qua Gates: Dùng để chuyển tiếp message giữa sequence diagram với ngữ cảnh bên ngoài thông qua mép khung (frame edge). Entry gate có gốc tại mép khung và mũi tên trỏ vào lifeline; Exit gate có gốc tại lifeline và mũi tên nét đứt trỏ ra mép khung — "Gates can be an easy way to model the passing of information between a sequence diagram and its context. A gate is merely a message that is illustrated with one end connected to the sequence diagram's frame's edge and the other end connected to a lifeline." — (tr.48)

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 49-54
- Quy tắc vẽ khung break trong Sequence Diagram: Frame có nhãn "break", khi thông điệp trong break thực thi thì toàn bộ các thông điệp còn lại của tương tác bao ngoài sẽ không được thực thi (thoát khỏi tương tác bao ngoài) — "First, a break's frame has a namebox with the text "break" instead of "option." Second, when a break combined fragment's message is to be executed, the enclosing interaction's remainder messages will not be executed because the sequence breaks out of the enclosing interaction." — (tr.49).
- Quy tắc vẽ khung parallel trong Sequence Diagram: Phải sử dụng khung tổ hợp "par" khi hệ thống thực hiện các tác vụ xử lý song song, các nhánh song song được ngăn cách bởi đường nét đứt nằm ngang — "The parallel combination fragment element needs to be used when creating a sequence diagram that shows parallel processing activities." — (tr.50).
- Tiêu chuẩn 10 thành phần cơ bản của Activity Diagram: Phải thể hiện đúng 10 thành phần gồm Start, Transition, Activity, Decision, Branch, Merge, Synchronization bar, Join, Fork, End — (tr.51).
- Tiêu chuẩn phân làn (Swimlane) trong Activity Diagram: Luồng xử lý giao tiếp giữa người dùng và hệ thống phải được phân chia thành 2 làn riêng biệt: "Người dùng" và "System", thể hiện rõ điểm gửi lệnh, trả dữ liệu, hiển thị form và xử lý nghiệp vụ — (tr.51).
- Quy trình phân tích từ User Story sang thiết kế chi tiết: Bắt đầu từ định hình ý tưởng (Mindmap) -> phân rã cây chức năng (Function Tree / User Story Tree) -> bảng danh mục chức năng chi tiết -> đặc tả từng User Story cụ thể -> thảo luận logic luồng dữ liệu (Whiteboard) — (tr.52, tr.53).
- Quy trình 4 bước thiết kế CSDL: Bài toán thực tế -> Mô hình thực thể ER -> Mô hình CSDL Quan hệ -> Database — (tr.54).
- Tiêu chuẩn biểu diễn thuộc tính ERD:
  - Thuộc tính đơn trị: hình elip nét đơn — (tr.54).
  - Thuộc tính đa trị: hình elip viền kép (double oval) — (tr.54).
  - Thuộc tính dẫn xuất: hình elip nét đứt (dashed oval) — (tr.54).
  - Thuộc tính khóa: gạch chân tên thuộc tính — (tr.54).
  - Thuộc tính chứa (composite): hình elip nối với các thành phần — (tr.54).
- Tiêu chuẩn biểu diễn bản số quan hệ: Cặp số (min, max) đặt tại đầu mối nối với thực thể (ví dụ: (1,1), (1,n), (n,n)), hình thoi chứa tên quan hệ có thể mang thuộc tính quan hệ riêng — (tr.54).

## Biểu mẫu, cột, trường, ID

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 37-42
### 1. Biểu mẫu User Story (tr.38)
- Cột: `Item`
- Cú pháp giá trị nhập:
  - Dạng chức năng người dùng: `As a <user>, I want <something> [(kèm ghi chú tài liệu/UI nếu có)]`
  - Dạng phi chức năng / kỹ thuật: `Improve <tiêu chí hiệu năng/kỹ thuật> (see target performance metrics on wiki)` hoặc `Investigate solutions for <mục tiêu nghiên cứu> (see target performance metrics on wiki)`

### 2. Biểu mẫu tiêu chuẩn INVEST cho User Story (tr.38)
- Các tiêu chí đánh giá:
  - `Independent` (Độc lập)
  - `Negotiable` (Đàm phán được)
  - `Valuable` (Đáng giá)
  - `Estimatable` (Ước tính được)
  - `Sized appropriately` (Kích thước phù hợp)
  - `Testable` (Kiểm thử được)

### 3. Biểu mẫu đặc tả Use Case — `Use-Case Description` (tr.40)
- Header chính: `Use-Case Description`
- Danh sách cột:
  - `STT`: Mã định danh kịch bản (ví dụ: `B.1`).
  - `Chức năng`: Tên chức năng / use case nghiệp vụ (ví dụ: `Xem danh sách học viên`).
  - `Mô tả`: Ô nhập văn bản mô tả tổng quan chức năng.
  - `Tác nhân chính (Main Actor)`: Danh sách các vai trò kích hoạt use case (ví dụ: `Nhân viên phòng Đào tạo`, `Nhân viên Chăm sóc khách hàng`, `Nhân viên Hỗ trợ đào tạo`).
  - `Tác nhân phụ (Sub-Actors)`: Tác nhân phụ hoặc hệ thống liên quan tham gia hỗ trợ.
  - `Thao tác/ giao dịch/ Transaction`: Các bước thực hiện tuần tự, mô tả rõ hành động của người dùng và phản hồi xử lý của hệ thống.
  - `Phân loại`: Phân loại chức năng (ví dụ giá trị thực tế: `B` - Business/Basic).
  - `Độ phức tạp`: Đánh giá độ phức tạp thực hiện (ví dụ giá trị thực tế: `TB` - Trung bình).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 43-48
### 1. Khung định danh sơ đồ — Diagram Frame Notation (tr.43, tr.48)
- Định dạng nhãn góc trên bên trái:
  - Cú pháp chung: `<tag> <Tên sơ đồ> (<danh sách tham số>) : <kiểu trả về>`
  - Ví dụ thực tế: `sd Balance Lookup (int accountNumber) : int` hoặc `sd Balance Lookup`
- Vùng nội dung: `< Diagram's Content Area >`

### 2. Các phần tử Combined Fragment trong UML 2 (tr.44, tr.45, tr.46, tr.47, tr.48)
- **Hộp `alt` (Alternatives):**
  - Nhãn góc: `alt`
  - Các vùng ngăn cách: Nét đứt ngang (`- - - - - -`)
  - Điều kiện guard: `[<biểu thức điều kiện>]` (ví dụ: `[balance >= amount]`, `[else]`)
- **Hộp `opt` (Option):**
  - Nhãn góc: `opt`
  - Điều kiện guard: `[<biểu thức điều kiện>]` (ví dụ: `[pastDueBalance = 0]`, `[balance > amount]`)
- **Hộp `loop` (Loop):**
  - Nhãn góc: `loop`
  - Điều kiện guard: `[<biểu thức điều kiện>]` (ví dụ: `[hasAnotherReport = true]`)
- **Hộp `ref` (Interaction Occurrence):**
  - Nhãn góc: `ref`
  - Tên tham chiếu và tham số: `<Tên sơ đồ>(<tham số>) : <kiểu>` (ví dụ: `Balance Lookup(accountNumber) : Real`, `Debit Account (accountNumber, amount)`)
- **Cổng giao tiếp Gates:**
  - `Entry gate`: Message gắn từ mép khung (frame edge) vào Lifeline (ví dụ: `getBalance (accountNumber)`).
  - `Exit gate`: Return message gắn từ Lifeline ra mép khung (frame edge) (ví dụ: `balance`).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 49-54
### 1. Biểu mẫu bảng mô tả Use-Case Description (tr.51)
- Các cột:
  - `STT`: Mã số thứ tự (ví dụ: `6.1`)
  - `Chức năng`: Tên chức năng (ví dụ: `Xem danh sách học viên`)
  - `Mô tả`: Mô tả chung chức năng (ô trống)
  - `Tác nhân chính (Main Actor)`: Vai trò chính thao tác (ví dụ: `Nhân viên phòng Đào tạo, Nhân viên Chăm sóc khách hàng, Nhân viên Hỗ trợ đào tạo`)
  - `Tác nhân phụ (Sub-Actors)`: Tác nhân phụ (ô trống)
  - `Use-Case Description: Thao tác/ giao dịch/ Transaction`: Danh sách các bước tuần tự người dùng thao tác và hệ thống phản hồi (14 bước)
  - `Phân loại`: Phân loại nghiệp vụ (giá trị ví dụ: `B`)
  - `Độ phức tạp`: Mức độ phức tạp (giá trị ví dụ: `TB` - Trung bình)

### 2. Biểu mẫu danh mục chức năng phân hệ (tr.52)
- Các cột:
  - `STT`: ID chức năng (`4`, `5`, `6`, `7`, `8`, `9`, `10`, `11`)
  - `Tên chức năng`: Tên nghiệp vụ (`Thêm mới công thức nấu ăn`, `Chỉnh sửa công thức nấu ăn`, `Xóa công thức nấu ăn`, `Chia sẻ công thức lên SNS`, `Danh sách công thức nấu ăn (All)`, `Danh sách công thức nấu ăn (private)`, `Xem chi tiết công thức nấu ăn`, `Tìm kiếm công thức nấu ăn`)
  - `Tên chi tiết`: Tên màn hình/hành động chi tiết

### 3. Biểu mẫu User Story (tr.52)
- Cột tiêu đề nhóm: `Hôm nay ăn gì?`
- Cột nội dung User Story: Cấu trúc câu `Là [role], [hành động] để [mục đích]` (ví dụ: "Là người dùng guest/login...", "Là người dùng login...", "Là hệ thống...")

## Liên kết

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 37-42
- **Liên kết giữa User Story (Mục 7) và Use Case (Mục 8):** User Story là mô tả nhu cầu mức nghiệp vụ và người dùng; Use Case là bước cụ thể hóa tiếp theo thể hiện chi tiết cách phần mềm và hệ thống tương tác để đáp ứng nhu cầu đó.
- **Liên kết giữa Use-Case Description (Mục 8.1) và Sequence Diagram (Mục 8.2):** Cột `Thao tác/ giao dịch/ Transaction` trong bảng mẫu 8.1 (trang 40) là đặc tả trực tiếp đầu vào để vẽ sơ đồ Sequence Diagram ở mục 8.2 (trang 41). Mỗi tương tác của người dùng gửi lệnh và hệ thống trả lời được ánh xạ 1-1 thành thông điệp gửi/nhận giữa các lifeline `Người dùng` -> `View` -> `View Model` -> `Model` -> `DB`.
- **Liên kết giữa Sequence Diagram và Kiến trúc phần mềm (Mục 8.2 trang 42):** Các lifeline trong Sequence Diagram được ánh xạ theo các mẫu kiến trúc phần mềm (MVVM hoặc MVC) và các khuôn mẫu phân tích Robustness/BCE (Boundary Object đại diện cho View/Browser, Control Object đại diện cho Controller/View-Model, Entity Object đại diện cho Model/Database).

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 43-48
- **Liên kết với mục 8.1 và 8.2 (trang 40-42 của phần S04-c007):** Phần c008 mở rộng chi tiết các kỹ thuật biểu diễn nâng cao của Sequence Diagram chuẩn UML 2 (khung diagram `sd`, lifelines, message types, combined fragments `alt`, `opt`, `loop`, tham chiếu `ref`, và cổng `gates`), giải thích cụ thể các ký hiệu được áp dụng trong thiết kế chi tiết luồng nghiệp vụ.
- **Liên kết với Class Diagram:** Tài liệu ghi chú trực tiếp rằng các Lifelines (đối tượng / instances của class) biểu diễn trong Sequence Diagram phải được mô hình hóa và đồng bộ với Class Diagram của hệ thống (`In fully modeled systems the objects (instances of classes) will also be modeled on a system's class diagram`) (tr.43).
- **Liên kết giữa Interaction Occurrence (`ref`) và Gates:** Mục Gates (trang 48) là phương thức hiện thực và truyền dữ liệu thay thế/bổ trợ cho việc gọi `ref` (trang 47) giữa sơ đồ tổng thể và sơ đồ con được trừu tượng hóa.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 49-54
- Liên kết với mục 8.2 (Sequence Diagram các trang trước 47-48) về các combined fragment khác như `alt`, `opt`, `loop`.
- Use-case "Xem danh sách học viên" (STT 6.1, tr.51) làm đầu vào trực tiếp cho Table Relationship Diagram (tr.55) và Mock Design (tr.57) ở phần tiếp theo S04-c010.
- Khái niệm mô hình ER (tr.54) là bước nền tảng lý thuyết dẫn tới Table Relationship Diagram (tr.55) và ERD toàn hệ thống (tr.56).

## Chỗ chưa rõ

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 37-42
- **Kiểm tra hình ảnh:** Đã mở xem thành công toàn bộ 6/6 ảnh đính kèm (`tr037.jpg`, `tr038.jpg`, `tr039.jpg`, `tr040.jpg`, `tr041.jpg`, `tr042.jpg`).
- **Chỗ chưa rõ / chưa kiểm chứng trong tài liệu gốc:**
  - Ở trang 40 (bảng Use-Case Description), các cột `Mô tả` và `Tác nhân phụ (Sub-Actors)` trong dòng ví dụ B.1 bị bỏ trống (chưa có quy định cụ thể khi nào bắt buộc điền).
  - Ở trang 40, mã viết tắt phân loại `B` và độ phức tạp `TB` được ngầm hiểu là "Business" (hoặc "Basic") và "Trung bình", nhưng tài liệu trang 37-42 không có danh mục giải thích mã phân loại và độ phức tạp (chưa kiểm chứng bộ mã chuẩn).
  - Ở trang 41 (Sequence Diagram), bước phản hồi kết thúc của kịch bản 1 ghi text là `Hiển thị danh sách thông tin nhân viên`, trong khi chức năng ở bảng trang 40 là `Xem danh sách học viên` (đây có thể là lỗi nhầm lẫn văn bản copy-paste của tài liệu gốc, ghi nhận đúng nguyên văn ảnh).
  - Ở trang 42, các số thứ tự `1` đến `7` trong sơ đồ MVC bên phải đánh số luồng dữ liệu, nhưng ở sơ đồ bên trái (MVVM) các mũi tên số `1` đến `8` vẽ khá nhỏ giữa các khối View, View-Model và Internet.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 43-48
- **Kiểm tra hình ảnh:** Đã mở xem thành công toàn bộ 6/6 ảnh đính kèm (`tr043.jpg`, `tr044.jpg`, `tr045.jpg`, `tr046.jpg`, `tr047.jpg`, `tr048.jpg`).
- **Chỗ chưa rõ / chưa kiểm chứng trong tài liệu gốc:**
  - Ở trang 44, tài liệu có lưu ý: nếu hai điều kiện guard của các alternative operands đều đồng thời thỏa mãn thì chuẩn UML không định nghĩa nhánh nào sẽ "thắng" (which alternative "wins" in such cases is not defined by the UML standard).
  - Ở trang 46 (sơ đồ loop), tên lifeline thứ sáu là `reportsEnu : Reports` (có thể bị cắt chữ từ `reportsEnum`, ghi nhận đúng nguyên văn chữ trên hình tr046.jpg).
  - Ở trang 48, đoạn văn có nhắc đến "Figures 11 and 12 using gates can be seen in Figures 14 and 15" theo số thứ tự hình của tài liệu gốc/bài báo gốc mà slide trích dẫn, nhưng trên slide không đánh số Figure 11, 12, 14, 15 này mà đặt trực tiếp hình minh họa.

### Document writing - detail design document - Full and for QA and SA- v3.5.pdf trang 49-54
- Đã xem đầy đủ toàn bộ 6 ảnh đính kèm: `tr049.jpg`, `tr050.jpg`, `tr051.jpg`, `tr052.jpg`, `tr053.jpg`, `tr054.jpg`.
- Chỗ chưa rõ / chưa kiểm chứng tại trang 53 (`tr053.jpg`): Ảnh chụp bảng trắng (whiteboard) chữ viết tay khá mờ và nguệch ngoạc. Một số cụm từ chỉ đọc được tương đối: số góc trái `733575,00`, nhãn `ds lại t.đạt các user này`, và `thói quen của người dùng / thói quen hằng ngày`; các liên kết nét đứt giữa các khối trên bảng trắng là ý tưởng thảo luận sơ bộ chưa chuẩn hóa thành biểu đồ kỹ thuật chính thức.
- Từ `Passpost` ở trang 54 (`tr054.jpg`) nguyên văn trong tài liệu viết sai chính tả của từ `Passport`, trích dẫn giữ nguyên gốc `Passpost`.
- "Thuộc tính chứa" ở trang 54 (`tr054.jpg`) nguyên văn tiếng Việt trong slide chỉ vào `Date_Employed`, về mặt lý thuyết ER chuẩn thường gọi là composite attribute (thuộc tính phức hợp) hoặc ngày tháng; tài liệu ghi nguyên văn là "Thuộc tính chứa".
