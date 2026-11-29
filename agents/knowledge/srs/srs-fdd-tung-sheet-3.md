> **Loại: tham khảo.**
> Nguồn: tách từ srs-fdd-writing-standard.md mục B (từ WBS_Planning đến sheet mở rộng)

# Chuẩn viết từng sheet SRS_FDD — Phần 3: Kế hoạch WBS, RTM, Actor & Kiểm thử

### `WBS_Planning` (hoặc WBS gọn)
- Nhập: `No`/ `STT`, `Task`, `Notes/ Assumptions`, `Est (MH)`, `Pre`, `Assignee`, `Status`, `PCT`. **Không ghi đè ô công thức** (E, H, I, J, M, timeline, tổng dòng cha).
- Một task = **một kết quả nghiệm thu được** (file/ test/ hành vi) trong **≤ ~1 ngày công** (6,4 giờ = 1 MD); ghi **Mục tiêu/ Kết quả mong đợi** và **Liên kết**: use-case/ user-story, mục `Component_Detail_Design`/ tài liệu, số RTM.
- Task phụ thuộc → điền `Pre`. Giả định/ ngoài phạm vi ghi ở đầu sheet. Ước lượng là **đề xuất**, người dùng chốt.

### `Function_RTM`
- **Mỗi file code/ hàm/ service chính một dòng** (cấp lá); dòng cha là nhóm chức năng.
- **Đầu sheet:** ô A2 là mã yêu cầu chung (mẫu `P-06-002`), ô A3 là `Người thực hiện / EPIC Leader`.
- **Hai tầng tiêu đề (hàng 5 nhóm, hàng 6 tên cột):** hàng 5 gồm `Layer` (A5), `Requirement and Design Documents` (I5), `Coding` (M5), `Testing` (O5), `Bổ sung: Truy vết & Quản trị` (S5). Dữ liệu dùng cột A đến W.
- **Cột theo thứ tự (mẫu Copilot, đã đối chiếu nguồn):** A–E `Layer` 1.0 đến 5.0: đánh `x` để thụt dòng theo **cấp cây chức năng** (cột A nhóm lớn như `I Front-End`, cột B nhóm con như `I.1`, cột C chức năng lá như `1.0`), KHÔNG phải tầng kiến trúc phần mềm → F `No.` (I, I.1, 1.0, 1.1…) → G `Yêu cầu` → H `Description/ GitLab Project's link` → I `BRD Reference` → J `SRS Reference/ Sheet URL` → K `UI Reference` → L `SS Reference` → M `PS Reference` (L, M để trống trong mẫu, viết tắt không được giải thích trong nguồn) → N `Code Reference` → O `Unit Test Reference` → P `Integration Test Reference` → Q `System Test Reference` → R `User Acceptance Test Reference` → S `ADR Reference` → T `Risk Reference (Risk_Register)` → U `Trạng thái dòng` → V `Xác nhận của con người (File-based) (Yes/No)` → W `Ngày xác nhận`.
- Điền đủ chuỗi: `BRD/ SRS Reference` (mục SRS, `AC-xx`) → `UI Reference` (màn hình/ mockup) → `Code Reference` (**đường dẫn file thật**) → `Unit/ Integration/ System/ UAT Test Reference` (**tên lớp test/ ID test case thật**). Chưa có → để `-` và ghi lý do, **không bịa đường dẫn/ ID**.
- Sheet nối nhau bằng **ID dạng chữ, không có công thức liên sheet**: `Risk_Register#RISK-02`, `ADR_Log#ADR-02`, `TDD_TestCases#80`, `TDD-TestScenario mục IX`. Mẫu có hai kiểu tham chiếu dòng RTM (`#1.1` theo cột `No.` và `Function_RTM#1-2` theo số thứ tự dòng lá): chọn một kiểu cho cả tệp.
- Mẫu chưa có dropdown. Ngày trong mẫu lẫn nhiều kiểu (`20/08/2026`, `2026-10-09 00:00:00`): dùng một kiểu `dd/mm/yyyy`.
- Chi tiết từng ô và ví dụ: nút `Design:cong-ty-mau-srs-fdd-copilot-function-rtm`.
- `Trạng thái dòng` do người đối soát với git cập nhật; `Xác nhận` (Yes/No + ngày) **chỉ người dùng**.

### `Actors_Peronas`
- Mỗi khối: `Name` (vai trò thật: Kế toán, Mess-seller, Telesale, CSKH, Kho, ADS…), `Description` (làm gì trên hệ thống, quyền gì — lấy từ ma trận chức năng SRS mục 2.3). **Cấm để "Lorem ipsum".**

### `TDD-TestScenario`
- Mỗi chức năng/ task một khối: **Happy Path trước**, rồi dữ liệu sai/ lỗi hệ thống. Bảng `No, Thứ tự luồng, Test Case ID, Hành động của người dùng, Kết quả mong đợi (góc nhìn người dùng)`.
- Ngôn ngữ **giao diện** (nút, ô, thông báo hiển thị), **một hành động một bước**, kết quả quan sát được — theo `qa-process.md`. Có phần "Test planning & Assignment" khi cần chia việc.

### `TDD_TestCases`
- ID: `HP_xx` (happy), `EC_xx` (biên/ lỗi), `UT_xx` (unit). Cột: `Name` ("Kiểm tra …"), `Summary`, `Step` (đánh số 1., 2.), `Expected results`, `Trạng thái test` (**dropdown `Pass/Fail/Not run`**; AI **không tự ghi Pass** khi chưa chạy), `Trạng thái dev xử lý`, `Use-Case Reference`, `Acceptance Criteria Ref`.
- Mỗi A/C có **ít nhất một** test case (happy), case lỗi cho nhánh ngoại lệ. Xuất sang TestLink bằng mẫu XML ở `agents/knowledge/quy-trinh/templates/`.

### Sheet mở rộng (dùng khi người dùng đồng ý) **[ĐỀ XUẤT]**
- `Test_Execution_Report`: một dòng mỗi lần chạy thật (ngày, loại, ID, kết quả, đường dẫn log) — chỉ ghi kết quả **đã chạy thật**.
- `Risk_Register`: `RISK-xx`, liên kết task/ use-case, ảnh hưởng/ xác suất, mitigation, rủi ro thứ cấp, người phụ trách.
- `ADR_Log`: `ADR-xx`, bối cảnh, **≥ 2 phương án có điểm + tiêu chí có trọng số**, lựa chọn, lý do, hệ quả; "xác nhận con người" để trống.
