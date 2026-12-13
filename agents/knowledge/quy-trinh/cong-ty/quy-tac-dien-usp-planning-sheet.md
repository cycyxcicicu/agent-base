---
id: Design:cong-ty-quy-tac-dien-usp-planning
kind: Design
title: Quy tắc điền USP (Story Points) và Kiểm định Google Sheet Planning/Sprint
owner_role: lead
keywords: usp, story point, ucp, planning, sprint, gsheets, carry-over, burndown, watermelon metric, vertical slicing
summary: Quy chuẩn điền nhóm cột HG:HS trên sheet Planning, công thức tính USP sprint đầu và carry-over nhiều sprint, cùng 4 chốt chặn kỹ thuật gsheets tránh circular #REF! và đụng nhầm dữ liệu người khác.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-video-agile-scrum
  - type: related_to
    target: Design:cong-ty-user-story-viet-va-dem
---

> **Loại: chuẩn thực hành (Runbook).** Đúc kết từ quy tắc PM và thực chiến chuẩn hóa Google Sheet `Planning` / `Sprint_*`.

## 1. Quy tắc chấm `Planning!HG:HS` (USP ban đầu)
- Sheet tính `HS` (**PPS / USP gốc**) bằng công thức: `HO = tổng 4 điểm (4..12)` → `HQ = HO × C` (`0.5`) → `HS = HQ × ED / 36` (`ED = 32.25`, nên `HS ≈ 1.79 → 5.38`).
- **4 cột đầu vào (`HG`, `HI`, `HK`, `HM`)** phải khớp **100% chính tả** dropdown trong `'Project Definition'!$D$4:$D$24`:
  - `HG` (Loại tương tác): `Giao diện được định nghĩa rõ ràng` (1) | `Giao diện động` (2) | `Tương tác với con người` (3)
  - `HI` (Quy tắc nghiệp vụ): `1 Quy tắc` (1) | `1-3 Quy tắc` (2) | `> 3 Quy tắc` (3)
  - `HK` (Thực thể): `1 Thực thể` (1) | `1-3 Thực thể` (2) | `> 3 thực thể` (3) *(chú ý chữ **`t` thường** trong `> 3 thực thể`)*
  - `HM` (CRUD): `Đọc, Xóa` (1) | `Tạo` (2) | `Cập nhật` (3)
- **Bẫy công thức:** `HO` dùng `IFERROR(VLOOKUP(...)+..., 0)`. Thiếu hoặc sai chính tả **1 trong 4 ô** sẽ làm `#N/A` và bị ép `HS = 0`. Không ghi đè công thức `HO:HS`.
- **Phân loại task:**
  - *Feature / CR / Code / Bug độc lập*: điền đủ `HG:HN` (kèm giải thích ngắn ở `HH, HJ, HL, HN`).
  - *Subtask tài liệu / sơ đồ / testcase / phân tích tách riêng*: để `HG = Giao diện được định nghĩa rõ ràng` (mức 1) để điểm không vượt quá task code.
  - *Task cha gom nhóm đã có task con*: bỏ trống `HG:HS` (chỉ chấm 1 cấp ở task lá).
  - *Họp Scrum (Planning, Grooming, Demo/Retro) & Release*: không chấm `HG:HS`.

## 2. Quy tắc điền cột `J (USP)` trên sheet Sprint
- **1 cấp duy nhất (chống Double Counting):** Chỉ tính điểm ở task lá; dòng cha gom nhóm hoặc dòng có `Est. Hours = 0` phải đặt `USP = 0`.
- **Sprint đầu tiên có `Est. Hours > 0`:** Lấy **100% `Planning!HS`**:
  `=ROUND(IF(K<r>=0, 0, IFERROR(INDEX(Planning!$HS:$HS, MATCH(D<r>, Planning!$A:$A, 0)), 0)), 2)`
- **Task kéo dài nhiều sprint (carry-over):** Lấy tỷ lệ `%` giờ ước lượng còn lại so với ước lượng gốc (chặn trần `100%` bằng `MIN(1, ...)` hoặc chia trên tổng Est các sprint nếu bị phình giờ):
  `=ROUND(IF(K<r>=0, 0, IFERROR(INDEX(Planning!$HS:$HS, MATCH(D<r>, Planning!$A:$A, 0)) * MIN(1, K<r> / INDEX(Planning!$D:$D, MATCH(D<r>, Planning!$A:$A, 0))), 0)), 2)`

## 3. Chống "Hiệu ứng Dưa Hấu" (cá nhân xanh, dự án `-50%`)
- Đánh `V` (Done) trên Sprint → **đồng bộ ngay `Status = Done`, `PCT = 100%`** trên `Planning` và cập nhật báo cáo tổng (`ProjectReports-*`).
- Điền đúng **`Start Date (H)`** theo tuần Sprint ngay khi thêm task, tuyệt đối không để ngày mặc định `6/15/2026` (làm sai `Timeliness` và `Duration`).
- Tách Epic nhiều màn hình **theo lát cắt dọc** (mỗi màn 1 task `≤ 8h`), không tách ngang `Tài liệu / Test / Code` cho toàn hệ thống.
- Không đánh `V` khi chưa xong hẳn; phát sinh thêm scope phải mở BI/CR mới và không để `Remaining Hours` bị âm (`Est. Hours` < `Hours Worked`).

## 4. Checklist kỹ thuật `gsheets` bắt buộc cho Agent
1. **Chặn vòng lặp `#REF! (Circular dependency)`:** Luôn đọc cột `J:K` với `--value-render-option FORMULA` trước khi ghi. Trên sheet mẫu cũ, cột `K (Est. Hours)` hay chứa `=J<r>`; nếu cho `J` tham chiếu `K`, **bắt buộc ghi giá trị số giờ tĩnh vào `K`** trong cùng batch.
2. **Bảo toàn công thức `Planning!I (Due Date)`:** Cột `I` tự tính `=workday(H, Duration)` — chỉ ghi cột `H (Start Date)`, **cấm ghi đè `I`**.
3. **Owner Guard:** Với file dùng chung nhiều người, bắt buộc kiểm tra 100% dòng sắp sửa có `Responsible == <tên người yêu cầu>` trước khi gọi `gsheets mutate batch`.
4. **Kiểm chứng sau ghi:** Luôn kiểm tra bằng `--value-render-option UNFORMATTED_VALUE` (vì format hiển thị cột `J` có thể làm tròn số nguyên trên CSV/UI), và gọi lại `list-sheets` nếu gặp lỗi `Unable to parse range` (tên tab có thể vừa đổi live).
