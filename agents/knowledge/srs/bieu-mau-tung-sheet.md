---
# **Loại: tham khảo.** (chú thích YAML, để kiểm nhãn đọc được)
id: Design:bieu-mau-tung-sheet
kind: Design
title: Biểu mẫu điền từng sheet SRS_FDD và thứ tự làm cho một chức năng
owner_role: ba
keywords: biểu mẫu form điền sheet excel WBS_Planning Function_RTM Use-Case user story AC TDD_TestCases xlsx-dien-mau
summary: Ô nào nhập, ô nào công thức, mỗi sheet một biểu mẫu, điền bằng xlsx-dien-mau.py, vẽ được gì bằng ve-so-do.py và còn thiếu gì.
version: 1
relations:
  - type: related_to
    target: Design:chuan-mau-sheet-va-so-do
  - type: related_to
    target: Design:chon-huong-phan-tich
---
# Biểu mẫu từng sheet

> Trạng thái: **ĐỀ XUẤT, chờ người dùng duyệt**. Địa chỉ ô lấy từ file Excel; cách điền ở cột "Viết thế nào" là đề xuất.

Ký hiệu: **v3** = `SRS_FDD_Template-v3.0.xlsx`, **CP** = `_SRS_FDD_AI-Agent-Copilot.xlsx` (đều ở `agents/templates/srs-fdd/`).

## 0. Thứ tự làm cho một chức năng

1. Phân tích trước theo `quy-trinh/chon-huong-phan-tich.md`, rồi chạy `srs/checklist-phan-tich-va-man-hinh.md` mục 1 đến 4. Chưa mở Excel.
2. `DauMucTaiLieuCanLam`: chọn mục làm.
3. Tab Use case (việc phức tạp) hoặc chỉ Story và AC (việc thường).
4. Vẽ sơ đồ. Chức năng có giao diện: mỗi màn một `wireframe` kèm bảng thành phần, thao tác, trạng thái (checklist mục 5).
5. WBS.
6. `TDD-TestScenario`, `TDD_TestCases`.
7. `Function_RTM`: điền cuối, khi đã có mã thật.
8. `NhatKyThayDoi`: một dòng cho mỗi lần sửa.

Chỗ chưa biết ghi vào câu hỏi mở, không điền số hay tên đoán. Ô người duyệt, ngày duyệt để trống.

## 1. `DauMucTaiLieuCanLam` (v3)

| Cột | Viết thế nào |
|---|---|
| `D` Sử dụng | `Yes` hoặc `No` cho từng mục |
| `E` Hiệu chỉnh so với mẫu | `Yes` nếu làm khác mẫu |
| `F` Lý do | Bắt buộc khi `E` là `Yes` hoặc `D` là `No` |
| `G`, `H` | Người duyệt điền |

Dòng 25 và 24 là hai lựa chọn User-Story và Use-Case.

## 2. Tab Use case (CP `Use-Case01-…`; v3 `Functions_Services_Detail_Desig`)

### 2.1. Bảng mô tả (dòng 4–5 là tiêu đề, dữ liệu từ dòng 6)

| Cột | Ô | Viết thế nào |
|---|---|---|
| `B` | TT | Mã use case, chỉ ở dòng đầu |
| `C` | Tên | Động từ + đối tượng, một mục tiêu |
| `D` | Mô tả | Ai làm gì để được gì |
| `E`, `F` | Tác nhân chính, phụ | Vai thật; hệ thống ngoài ở phụ |
| `G` | Tiền điều kiện | Đúng trước khi bắt đầu |
| `H` | Luồng chính | Mỗi bước một dòng `1.1`, `2.1`; chủ ngữ rõ; không có "nếu" |
| `I` | Luồng thay thế | Ghi số bước gốc; vẫn đạt mục tiêu |
| `J` | Luồng ngoại lệ | Ghi số bước gốc; mục tiêu không đạt hoặc phải xử lý lỗi |
| `K` | Điều kiện sau | Đúng khi xong |
| `L` | Mức cần thiết | `A`, `B`, `C` |
| `M` | Mức độ UC | **Công thức**, không gõ (≤3 bước đơn giản, 4–7 trung bình, trên 7 phức tạp) |
| `N` | Phân loại | Nhãn từng bước |

### 2.2. Các khối bên dưới (vị trí theo CP)

| Khối | Ô bắt đầu | Nội dung |
|---|---|---|
| Sơ đồ | `A9` | Sequence (`C10`), Activity (`C69`), Data flow (`C120`), cột ghi chú bên phải |
| User Story | `A170` | `D171` ID, `D172` Title, `D173` As a, `D174` I want to, `D175` So that, `D176` Story Points |
| AC | `A178` | `B179…` tên AC trong ngoặc, `D179…` điều kiện kiểm được |
| DoR, DoD | `A186` trở đi | Điều kiện bắt đầu và hoàn thành |

Mẫu CP chỉ có chỗ cho **một** story mỗi tab. Một use case cắt ra nhiều story thì lặp khối story và AC, hoặc ghi ở sheet riêng và dẫn mã. Chưa chốt cách nào.

AC viết theo: *Cho … khi … thì …*, không ghi tên hàm, mã HTTP, tên cột.

## 3. WBS

### 3.1. v3 `WBS_Planning` (dữ liệu từ dòng 13)

| Cột | Nhập hay công thức | Viết thế nào |
|---|---|---|
| `A` No | Nhập | Mã **không trùng**, dạng cây `US01`, `US01-1.1` |
| `B` Task | Nhập | Dòng cha là Story, dòng con là việc |
| `C` Notes | Nhập | Kết quả mong đợi, AC đáp ứng, tầng (FE, BE, DB) |
| `D` Est MH | Nhập ở dòng con; cha là `=SUM` | Giờ công do người làm ước |
| `E`, `H`, `I`, `J`, `M`, từ `N` | **Công thức** | Không gõ đè |
| `F` Pre | Nhập | Một mã ở cột `A`, không trỏ vào chính nó |
| `G`, `K`, `L` | Nhập | Người làm, trạng thái, phần trăm (1 = 100%) |

Đầu sheet: `A2` trong phạm vi, `A4` ngoài phạm vi, `A6` giả định, `A8` đầu vào.

**Đừng chép dữ liệu ví dụ của mẫu:** dòng 20 có mã `Cawling_2` trùng dòng 16 và `Pre` trỏ vào chính nó.

### 3.2. CP sheet `WBS` (bản gọn, có cột nối Story)

`A–E` đánh dấu cấp bằng `x`, `F` isTask, `G` STT, `H` nhóm chức năng, `I` task, `J` ước lượng, `K` giả định, `L` kết quả mong đợi, `M` liên kết Component Design, `N` **User-Story/Use-Case**, `O` liên kết Function_RTM, `P` trạng thái, `Q` người duyệt, `R` ngày duyệt.

Cần Gantt và phụ thuộc thì dùng 3.1. Cần nối Story và duyệt thì dùng 3.2.

## 4. `Function_RTM` (v3, tiêu đề dòng 5–6, dữ liệu từ dòng 7)

`A2` mã yêu cầu, `A3` người phụ trách.

| Cột | Viết thế nào |
|---|---|
| `A–E` | Ghi số cấp `1.0`…`5.0` vào đúng cột cấp của dòng |
| `F` No, `G` Yêu cầu, `H` Mô tả hoặc link repo | Một chức năng một dòng ở cấp lá |
| `I` BRD, `J` SRS hoặc link sheet, `K` UI, `L` SS | Mã tài liệu, mã màn |
| `M` PS, `N` Code | Tên file, đường dẫn hoặc commit thật |
| `O` UT, `P` IT, `Q` ST, `R` UAT | Mã test thật |

Ô chưa có thì để trống, không ghi mã đoán.

## 5. `TDD-TestScenario` và `TDD_TestCases`

Kịch bản (v3): `I` yêu cầu kiểm thử (`B3` trình tự, `B26` site map), `II` phân công từ dòng 73: `No`, `Module`, `Note`, `Estimate`, `Assign`, `Note`.

Test case: `A` ID issue, `B` ID testcase (`HP_`, `EC_`, `UT_`), `C` tên, `D` tóm tắt, `E` bước đánh số, `F` kết quả nhìn thấy được, `G` trạng thái (`Pass`, `Fail`, `Not run`), `H` dev xử lý, `I` ghi chú. Danh sách chọn ở `G` của mẫu v3 chỉ phủ `G1:G5`.

Mỗi AC ít nhất một ca đúng; mỗi nhánh ở cột `I`, `J` của use case ít nhất một ca.

## 6. `Component_Detail_Design` (v3)

`B4…` yêu cầu nghiệp vụ (gạch đầu dòng), `A11` business flow, `B57…` yêu cầu chức năng, `A72` luồng màn hình, `A94` wireframe, sau đó user story map hoặc use case, component, deployment, bảng công nghệ (tiêu đề dòng 366).

## 7. Điền vào file Excel

Hồ sơ một chức năng (use case, story, AC, WBS, test case, RTM) thì dùng skill `dien-ho-so` (`scripts/dien-ho-so.py`), không ghép ô tay. Lệnh dưới đây chỉ cho sheet mà công cụ đó chưa lo.

```bash
python3 scripts/xlsx-dien-mau.py inspect <mẫu.xlsx>
python3 scripts/xlsx-dien-mau.py fill <mẫu.xlsx> <ra.xlsx> --data data.json   # {"Sheet": {"B3": "chữ"}}
python3 scripts/xlsx-dien-mau.py verify <mẫu.xlsx> <ra.xlsx>
```

- Luôn ghi ra **file mới**. Không lưu mẫu bằng `openpyxl` vì mất hình.
- Ô công thức không bị ghi đè nếu không thêm `--force-formula`.
- Dữ liệu ví dụ xóa bằng lệnh `clear` trước khi điền.
- Công cụ không có lệnh chèn dòng: dài hơn mẫu thì chèn tay.

## 8. Vẽ được gì bằng `ve-so-do.py`

| Cách đánh dấu của mẫu | Công cụ hiện tại |
|---|---|
| Nhánh lỗi màu đỏ trên đường (lưu đồ, swimlane) | Có (`color: red`) |
| Khung bao nhóm ở sơ đồ thành phần | Có (`boundaries`) |
| Màu bảng và cột làm nổi ở ERD | Có (`color`, `hot`) |
| Khung đỏ khoan sâu sang hình khác | **Chưa thấy** |
| Màu theo khối cho viền và đường đi | **Chưa thấy** ở component, package |
| Vòng số mã task, số API gắn trên hình | **Chưa thấy**; ghi số trong nhãn |
| Mockup màn hình gắn API | Có khung đánh số và bảng API (`wireframe`); không gắn lên ảnh chụp màn thật |

Phần "chưa thấy" là kết quả tìm trong mã, chưa vẽ thử. Cần thì bổ sung vào công cụ, không sửa XML bằng tay.

Quy trình vẽ: `diagrams/quy-trinh-ve-so-do-bang-json.md`; lấy khuôn bằng `ve-so-do.py --mau <loại>`, kiểm bằng `--check-only`, mở ảnh PNG xem.

## 9. Chưa chốt

- Use case và Story cùng một tab, hay chọn một (mẫu v3 cho chọn một, CP có cả hai).
- Nhiều story cho một use case ghi ở đâu.
- Dùng WBS bản 3.1 hay 3.2.
