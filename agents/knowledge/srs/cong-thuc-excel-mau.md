# Công thức và định dạng trong mẫu SRS_FDD

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc `agents/protocols/` thì theo các nơi đó.

Soi `SRS_FDD_Template-v3.0.xlsx` ngày 30/12/2026 bằng openpyxl (đọc công thức và giá trị lưu sẵn). **Chưa tính lại trong Excel hay Sheets.** Mẫu đổi thì soi lại.

## Công thức đang có

| Sheet | Ô | Việc |
|---|---|---|
| NhatKyThayDoi | `A2:A3` | số thứ tự `=ROW()-1` |
| WBS_Planning | `D` dòng giai đoạn | tổng giờ (MH) của giai đoạn |
| | `E` | ngày công `=D/6.4` |
| | `H` | ngày bắt đầu: không có việc trước thì lấy ngày dự án (`PJT_Definition!B3`), có thì `WORKDAY` theo việc trước |
| | `I` | ngày kết thúc `=WORKDAY(H, J-1)`; `J = E` |
| | `M` | màu Gantt, thừa hưởng từ việc trước (`VLOOKUP`) |
| | `N11` trở đi | dãy ngày, bỏ thứ Bảy, Chủ nhật |
| | lưới Gantt | ghi mã màu khi ngày nằm trong `H..I`; định dạng điều kiện tô màu 0 đến 6 |
| | `D96:D98` | tổng giờ, ngày công (`/6.4`), tuần (`/5`) |
| Functions_Services_Detail_Desig | `M6`, `O7:O10`, `P6` | xếp độ phức tạp use case |
| TDD-TestScenario | `D87`, `F87` | tổng giờ test |
| TDD_TestCases | `G1:G5` | danh sách chọn Pass, Fail, Not run |

`Function_RTM`, `Actors_Peronas`, `Component_Detail_Design`, `DauMucTaiLieuCanLam` không có công thức. File `_SRS_FDD_AI-Agent-Copilot.xlsx` **không có công thức nào**.

## Lỗi trong mẫu

1. **Tổng giờ hỏng:** `D96` chứa ba `#REF!`, kéo `D97`, `D98` hiện `#REF!`. Công thức còn cộng cả dòng tiêu đề `D10`, `D7`.
2. **Dòng giai đoạn cộng thiếu** (đối chiếu với các dòng con):

| Dòng | Giai đoạn | Đang hiện | Tổng con |
|---|---|---|---|
| 13 | Define Requirements | 12,8 | 12,8 |
| 16 | Solution Design | 12,8 | 19,2 |
| 20 | Setup environment | 0 | 19,2 |
| 24 | Development | 30 | 275,8 |
| 63 | Kiểm thử | 3,2 | 48,0 |
| 79 | Bàn giao | 2 | 25,2 |

Cộng các giai đoạn: hiện 60,8 giờ, thật ra 400,2 giờ.

3. **Ngày nghỉ lễ không được trừ:** `WORKDAY` không có danh sách ngày nghỉ; dòng "Nghỉ tết âm lịch" chỉ là chữ.
4. **Độ phức tạp use case không phản ánh nội dung:** `P6` đếm số ô `O7:O10` bằng mã use case, mà bốn ô này chỉ phụ thuộc việc cột `B` để trống. Use case viết theo một mã thì luôn ra 4, tức "Trung bình". Mức "Phức tạp" (trên 7) không bao giờ đạt.
5. **Danh sách Pass, Fail chỉ tới dòng 5.**

## Ảnh hưởng tới `scripts/dien-ho-so.py`

| Lỗi | File do công cụ điền |
|---|---|
| 1, 2 | Đã tránh: công cụ tự viết lại tổng từng story và `D96` |
| 3, 4, 5 | **Còn nguyên** |

Test của công cụ kiểm chuỗi công thức, không tính ra số. `UAT` (`D99`) không nằm trong tổng.

## Soát trước khi nộp

1. Không ô nào hiện `#REF!`, `#VALUE!`, `#N/A`.
2. Tổng mỗi giai đoạn bằng tổng tay các dòng con; thêm dòng thì xem lại vùng `SUM`.
3. Tổng chung bằng tổng các giai đoạn.
4. Ngày bắt đầu, kết thúc không rơi vào ngày nghỉ lễ.
5. Độ phức tạp đối chiếu với số bước thật.
6. Cùng một người không bị xếp hai việc chồng ngày (mẫu không kiểm).
