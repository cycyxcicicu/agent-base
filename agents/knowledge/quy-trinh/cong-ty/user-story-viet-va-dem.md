---
id: Design:cong-ty-user-story-viet-va-dem
kind: Design
title: Quy tắc viết và đếm User Story
owner_role: ba
keywords: user story, đếm user story, INVEST, Given When Then, Definition of Ready, DoR, WBS, CRUD, Happy case, Happy path, SRS FDD Copilot
summary: Quy tắc viết User Story kết hợp khung SRS_FDD Copilot công ty và chuẩn quốc tế (INVEST, Given/When/Then, DoR); công thức đếm Story từ WBS 6 tầng và ví dụ chi tiết.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Quy tắc viết và đếm User Story

> **Loại: tham khảo.**

Tài liệu chuẩn hóa phương pháp viết và định lượng (đếm) User Story cho BA và nhóm dự án, tích hợp khung mẫu bảng tính công ty (sheet `UserStories` mẫu SRS_FDD Copilot, WBS 6 tầng S05) với chuẩn quốc tế (INVEST, Gherkin, DoR).

Thuật ngữ chuẩn: **Business flow (Luồng nghiệp vụ) → Happy path (Đường dẫn thành công) → Happy case (Ca kiểm thử thành công)**.

---

## 1. Quy tắc viết User Story

### 1.1. Cấu trúc câu chuẩn
Áp dụng mẫu chuẩn quốc tế:
> **"Là một <vai trò>, tôi muốn <hành vi/tính năng> để <lợi ích>"**
- **<vai trò>**: Actor/Persona cụ thể (ví dụ: Thủ kho, Kế toán), không ghi chung chung "Người dùng".
- **<hành vi/tính năng>**: Thao tác cần thực hiện trên hệ thống.
- **<lợi ích>**: Giá trị nghiệp vụ thu được sau thao tác.

### 1.2. Tiêu chí chấp nhận (AC) dạng Given/When/Then
AC xác định ranh giới hoàn thành theo cú pháp Gherkin:
- **Given**: Bối cảnh hoặc điều kiện tiền đề.
- **When**: Thao tác kích hoạt của người dùng.
- **Then**: Kết quả quan sát, đo lường được của hệ thống.
- **Quy tắc ánh xạ**: Mỗi AC trên Happy path chuyển đổi trực tiếp thành đúng một **Happy case** trong tài liệu kiểm thử.

### 1.3. Tiêu chuẩn chất lượng INVEST
- **I (Independent - Độc lập)**: Story tự khép kín, hạn chế phụ thuộc chéo.
- **N (Negotiable - Thương lượng)**: Là cơ sở trao đổi, không phải hợp đồng đóng băng.
- **V (Valuable - Giá trị)**: Mang lại giá trị quan sát được cho người dùng/nghiệp vụ.
- **E (Estimable - Ước lượng được)**: Đội ngũ hiểu rõ để ước lượng nỗ lực.
- **S (Small - Nhỏ gọn)**: Hoàn thành trong Sprint, định mức ≤ 1 ngày công (6,4 giờ).
- **T (Testable - Kiểm thử được)**: Có AC rõ ràng để kiểm thử pass/fail.

### 1.4. Checklist Definition of Ready (DoR)
Story chỉ đưa vào Sprint Planning khi đạt đủ:
- [ ] Đúng cú pháp câu: "Là một <vai trò>, tôi muốn... để...".
- [ ] AC viết đủ Given/When/Then, bao phủ Happy path và lỗi chính.
- [ ] Có giao diện mẫu (mockup/wireframe) hoặc luồng màn hình.
- [ ] Quy tắc xác thực (validation) và phân quyền (RBAC) đã xác định.
- [ ] Làm rõ phụ thuộc kỹ thuật (API ngoài, service nền).
- [ ] Ước lượng quy mô ≤ 1 ngày công (6,4 giờ).

### 1.5. 6 kỹ thuật chia nhỏ User Story
1. **Bước quy trình (Workflow steps)**: Tách theo từng chặng (Nhập liệu → Duyệt → Thông báo).
2. **Thao tác CRUD**: Tách thành Tạo mới (C), Xem/Tìm (R), Sửa (U), Xóa (D).
3. **Quy tắc nghiệp vụ (Business rules)**: Tách theo nhánh chính sách (giảm giá theo %, theo tiền).
4. **Biến thể dữ liệu (Data variations)**: Tách theo kiểu dữ liệu (text thô → đính kèm ảnh → video).
5. **Vai trò người dùng (Roles)**: Tách theo đối tượng (Khách vãng lai, Thành viên, Quản trị).
6. **Luồng đơn giản trước (Happy path first)**: Làm luồng thành công trước, tách ngoại lệ sau.

---

## 2. Quy tắc đếm User Story từ một Task

### 2.1. Căn cứ WBS 6 tầng công ty (S05 tr.87–89)
WBS phân rã: Cấp 1 (Chương trình) → Cấp 2 (Dự án) → Cấp 3 (Tác vụ/Phân hệ) → Cấp 4 (Tiểu tác vụ/Package lớn) → Cấp 5 (Gói công việc/Package nhỏ) → Cấp 6 (Mức độ nỗ lực: Modules, Form/Page). Tầng mở rộng 7 là Thao tác chức năng CRUD.

### 2.2. Công thức đếm Story
$$\text{Số Story} = (\text{Số Form/Page} \times \text{Thao tác CRUD}) + \text{Hành vi ngoài CRUD}$$

- **CRUD cơ sở**: Create, Read/Search, Update, Delete.
- **Hành vi ngoài CRUD**: Lọc nâng cao (Filter), Phân trang (Pagination), Xuất Excel (Export), Nhập dữ liệu (Import), Đổi trạng thái (State change), Phân quyền (Permission), Job nền/Thông báo (Background job).

### 2.3. Bảng ví dụ đếm: Màn hình "Danh mục sản phẩm"
Một màn hình Danh mục gồm 4 CRUD + Lọc nâng cao + Xuất Excel = **6 Story**:

| Mã Story | Thao tác | Tên User Story | Vai trò | Happy Case tương ứng |
| :--- | :--- | :--- | :--- | :--- |
| **US-01** | Create (C) | Thêm mới sản phẩm | Thủ kho | Lưu thành công, hiển thị bản ghi mới trên bảng. |
| **US-02** | Read/Search (R) | Tra cứu & xem chi tiết | Thủ kho | Tìm theo mã/tên, trả kết quả đúng trong <2s. |
| **US-03** | Update (U) | Cập nhật thông tin | Thủ kho | Sửa giá/số lượng, lưu thành công tức thì. |
| **US-04** | Delete (D) | Xóa/Vô hiệu hóa | Quản lý | Xác nhận cảnh báo, chuyển trạng thái ngừng bán. |
| **US-05** | Filter | Lọc theo ngành hàng/giá | NV Bán hàng | Chọn ngành/giá, bảng hiển thị đúng dữ liệu. |
| **US-06** | Export | Xuất danh sách ra Excel | Kế toán | Nhấn xuất, tải file .xlsx đủ dữ liệu. |

### 2.4. 5 câu hỏi kiểm tra tính đầy đủ
1. **Vai trò**: Mỗi vai trò có Story chưa?
2. **Màn hình**: Mỗi màn hình/chức năng thuộc ít nhất một Story chưa?
3. **Quy tắc & lỗi**: Mỗi quy tắc nghiệp vụ và nhánh lỗi có AC chưa?
4. **Happy case**: Mỗi Story một vai trò một kết quả quan sát được và viết thành một Happy case chưa?
5. **Quy mô**: Mỗi Story ≤ 1 ngày công (6,4 giờ), nếu lớn hơn thì chia tiếp?

### 2.5. Lưu ý khi dùng công thức CRUD (đã đối chiếu nguồn ngoài, 29/11/2026)
- Công thức trên là quy ước của công ty (WBS tầng 6 và 7), dùng để **ước lượng số đầu việc**, không thay cho việc kiểm story có giá trị với người dùng.
- Agile Alliance (trang User Stories) nêu: nhãn của story **ít hoặc không nhắc tới thành phần kỹ thuật** ("database", "screen", "dialog") mà nói về **mục tiêu của người dùng cuối**. Vì vậy đặt tên story theo mục tiêu ("Kế toán tìm nhanh đơn cần xử lý"), không theo thao tác kỹ thuật ("Màn tìm kiếm đơn").
- Cùng trang đó nêu lỗi kinh điển: suy story thẳng từ cấu trúc tài liệu yêu cầu, ví dụ một story cho mỗi mục của tài liệu. Do đó dùng công thức để đếm và soát sót, rồi gộp hoặc tách theo giá trị người dùng và tiêu chí INVEST (chữ V: Valuable, hoặc vertical).
- Story phải cắt dọc xuyên các tầng (giao diện, API, nghiệp vụ, dữ liệu), không chia theo tầng.

---

## 3. Khung biểu mẫu: Sheet `UserStories` (SRS_FDD Copilot)

Sheet `UserStories` gồm 9 cột từ A đến I:
- **A**: `STT` (Mã cấp 1: `1.0`, `2.0`).
- **B**: `Link Use-Case` (Mã Use Case: `Use-Case01-ProductCatalog`).
- **C**: `Chức năng chính và mã US/UC` (`US/UC-1.2: Tra cứu danh mục`).
- **D**: `Kịch bản tương tác người dùng / Mô tả tình huống`.
- **E**: `AI-Agent bên thứ 3 (Grok/Gemini/OpenAI) đảm nhiệm gì?` (The Brain).
- **F**: `Tỷ lệ % do bên thứ 3` (`0.3` / `30%`).
- **G**: `AI-Agent tự phát triển (team) đảm nhiệm gì?` (The Pilot).
- **H**: `Tỷ lệ % tự phát triển` (`0.7` / `70%`).
- **I**: `Ghi chú cho MVP` (Tiêu chí chấp nhận AC, SLA).

### 3.1. Mẫu một dòng đã điền (ví dụ minh họa tự soạn, KHÔNG phải dữ liệu của mẫu công ty)

| Cột | Tên cột biểu mẫu | Dữ liệu điền mẫu |
| :--- | :--- | :--- |
| **A** | STT | `1.0` |
| **B** | Link Use-Case | `Use-Case01-ProductCatalog` |
| **C** | Chức năng chính | `US/UC-1.2: Tra cứu và lọc danh mục sản phẩm` |
| **D** | Kịch bản tương tác | Là một Chuyên viên kho, tôi muốn tra cứu và lọc sản phẩm theo ngành để kiểm tra tồn kho.<br>*Tình huống:* User nhập từ khóa hoặc chọn bộ lọc và nhấn "Tìm kiếm". |
| **E** | AI bên thứ 3 (Brain) | Parse intent ngôn ngữ tự nhiên từ khóa tìm kiếm, gợi ý từ khóa khi user gõ sai. |
| **F** | % bên thứ 3 | `0.3` |
| **G** | AI tự phát triển (Pilot) | Nhận input FE, truy vấn DB, áp dụng phân trang (20 mục/trang), đồng bộ lên bảng. |
| **H** | % tự phát triển | `0.7` |
| **I** | Ghi chú cho MVP | **AC:**<br>- *Given:* Đã đăng nhập, ở trang Danh mục sản phẩm.<br>- *When:* Nhập tên sản phẩm hợp lệ và bấm "Tìm kiếm".<br>- *Then:* Danh sách trả về trong <2s kèm phân trang.<br>**SLA:** API <500ms; Tải trang <2s. |

### 3.2. Mẫu AC Given/When/Then chi tiết
```gherkin
Scenario: Thêm mới sản phẩm thành công (Happy Case HC-01)
  Given Thủ kho đang ở form "Tạo mới sản phẩm"
  When Nhập đúng thông tin bắt buộc: Mã "SP01", Tên "Cà phê", Giá "100.000"
  And Bấm nút "Lưu"
  Then Hệ thống ghi bản ghi vào cơ sở dữ liệu
  And Hiển thị thông báo "Thêm mới thành công"
  And Chuyển hướng về trang Danh sách và làm mới dữ liệu
```
*Ánh xạ*: Chuyển thành **Happy Case HC-01** trong bộ kiểm thử. Nhập trùng mã hoặc thiếu trường chuyển thành các Negative Case.

---

## 4. Căn cứ và nguồn trích dẫn

### 4.1. Nguồn công ty
1. **Mẫu Excel SRS_FDD Copilot (`_SRS_FDD_AI-Agent-Copilot.xlsx`):** Sheet `UserStories` (ô A1:I1, C2:I13, D31:I34, D59, G59). Nút: `mau-srs-fdd-copilot-14-sheet-sheet/userstories.md`.
2. **Quy trình quản lý dự án (`Project Management Process.pdf` - S05):** Tác giả Mai Văn Hà (RnD Center), tr.87–89 (WBS 6 tầng, cấp 6 module/form/page, cấp 7 CRUD); tr.90 (nguyên tắc dừng phân rã); tr.86–93 (định mức ngày công 6,4 giờ).
3. **Chuỗi thuật ngữ (S04 `Detail Design v3.5`, S07 `Test Process`):** Chuẩn hóa `Business flow → Happy path → Happy case`.

### 4.2. Chuẩn quốc tế (đã đọc nguồn thật ngày 29/11/2026; trang tải về ở `doc/governance/standards/13-nguon-ngoai/`)
1. **Agile Alliance, "User Stories"** (https://www.agilealliance.org/glossary/user-stories/): story là "functional increments"; nhãn thẻ nên nói về mục tiêu người dùng chứ ít nhắc thành phần kỹ thuật; lỗi kinh điển là suy story từ cấu trúc tài liệu yêu cầu. Lịch sử mẫu viết nêu trên trang: template Role-feature-benefit (2001), 3 C's (2001), INVEST (2003), Given-When-Then (2006).
2. **Agile Alliance, "INVEST"** (https://www.agilealliance.org/glossary/invest/): Independent, Negotiable, Valuable (or vertical), Estimable, Small, Testable; nguồn gốc bài của Bill Wake 2003 và sách "User Stories Applied" của Mike Cohn 2004.
3. **Cucumber, Gherkin Reference** (https://cucumber.io/docs/gherkin/reference/): từ khóa chính Feature, Rule, Example hoặc Scenario, Given, When, Then, And, But, Background, Scenario Outline.
4. **Scrum Guide 2020** (https://scrumguides.org/scrum-guide.html): Product Backlog item làm xong được trong một Sprint thì "deemed ready for selection" ở Sprint Planning; hướng dẫn **không có danh sách DoR chính thức**, nên checklist DoR ở mục 1.4 là quy ước của dự án. Hướng dẫn dùng "Developers", không dùng "Development Team" và không nhắc vai trò Business Analyst.
- Chưa tra được: bài chia nhỏ story của Richard Lawrence (trang bị Cloudflare chặn). Sáu kỹ thuật chia ở mục 1.5 vì vậy chưa có nguồn ngoài xác nhận.
- Câu "Là một…, tôi muốn…, để…" là dạng Role-feature-benefit; nguồn đã đọc không ghi nguyên văn mẫu tiếng Anh "As a… I want… so that…".
