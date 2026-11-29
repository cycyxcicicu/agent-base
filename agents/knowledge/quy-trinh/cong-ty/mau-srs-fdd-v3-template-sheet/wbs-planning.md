---
id: Design:cong-ty-mau-srs-fdd-v3-wbs-planning
kind: Design
title: Sheet WBS_Planning trong Mẫu SRS_FDD v3 của công ty (template trống)
owner_role: ba
keywords: sheet WBS_Planning srs fdd v3 template layer wbs planning rtm yêu cầu epic
summary: Sheet WBS_Planning của Mẫu SRS_FDD v3 của công ty (template trống): quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-v3
---
# Sheet WBS_Planning

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-v3-template.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet WBS_Planning phần 1/31
- Quy tắc cấu trúc tài liệu WBS & Planning: Bắt buộc phân định rõ 4 khối thông tin nền tảng trước khi lập lịch chi tiết gồm: Trong phạm vi (`Trong phạm vị`), Ngoài phạm vi (`Ngoài phạm vi`), Giả định (`Giả định`) và Đầu vào từ Stakeholders/BA (`Đầu vào từ Stakeholders/ BA ...`) — (sheet WBS_Planning, ô A1:A8).
- Quy chuẩn định mức quy đổi ngày công: Định mức quy đổi chuẩn của dự án là `1 Man-Day (MD) = 6.4 Man-Hours (MH)`, công thức tính MD bắt buộc là `=Est_MH / 6.4` — (sheet WBS_Planning, ô E13).
- Tiêu chuẩn lịch làm việc 5 ngày/tuần: Lịch dự án quy ước chỉ tính các ngày làm việc hành chính từ Thứ Hai đến Thứ Sáu (`M`, `T`, `W`, `R`, `F`), hoàn toàn loại trừ Thứ Bảy và Chủ Nhật — (sheet WBS_Planning, ô N12:BU12).
- Quy tắc tự động sinh lịch biểu làm việc: Sử dụng công thức nhảy ngày tự động `=IF(WEEKDAY(Prev_Date + 1) = 7, Prev_Date + 3, IF(WEEKDAY(Prev_Date + 1) = 1, Prev_Date + 2, Prev_Date + 1))` để khi gặp Thứ Bảy sẽ tự cộng 3 ngày và khi gặp Chủ Nhật sẽ tự cộng 2 ngày để chuyển tiếp sang Thứ Hai — (sheet WBS_Planning, ô O11:BU11).
- Quy tắc đồng bộ mốc khởi động dự án: Ngày đầu tiên của trục thời gian trên Gantt Chart (ô N11) bắt buộc tham chiếu trực tiếp từ tham số ngày khởi tạo dự án `=PJT_Definition!B2` — (sheet WBS_Planning, ô N11).
- Quy tắc tính toán dòng tổng hợp WBS cấp 1 (Parent task / Milestone):
  - Giờ công ước lượng `Est (MH)` bằng tổng các task con: `=SUM(D_subtasks)` — (sheet WBS_Planning, ô D13).
  - Ngày công ước lượng `Est (MD)` quy đổi theo định mức: `=D13/6.4` — (sheet WBS_Planning, ô E13).
  - Ngày bắt đầu `Start Date` lấy theo ngày bắt đầu sớm nhất của các task con: `=min(H_subtasks)` — (sheet WBS_Planning, ô H13).
  - Ngày đến hạn `Due Date` lấy theo ngày kết thúc muộn nhất của các task con: `=max(I_subtasks)` — (sheet WBS_Planning, ô I13).
  - Thời lượng `Duration` lấy bằng đúng số ngày công ước lượng: `=E13` — (sheet WBS_Planning, ô J13).
- Quy tắc hiển thị thanh tiến độ biểu đồ Gantt Chart: Mỗi ô ngày trên thanh Gantt sử dụng công thức điều kiện kiểm tra `=IF(AND($H <> "", Date >= $H, Date <= $I), if($M <> "", $M, "0"), "")` để trả về mã màu task `$M` nhằm kích hoạt quy tắc tô màu có điều kiện (Conditional Formatting) — (sheet WBS_Planning, ô N13:BL13).
- Quy chuẩn phân nhiệm RACI: Ma trận RACI được tích hợp song song ngay trên bảng tiến độ với danh sách nhân sự định danh tại hàng tiêu đề (Mai Hà, Vũ, Đông, Linh, Nam, V.Phong, N.Phong, Hương) — (sheet WBS_Planning, ô BW10:CD11).

---

### sheet WBS_Planning phần 2/31
- Quy tắc tự động xác định ngày bắt đầu (`Start Date`) từ công việc tiền nhiệm (`Predecessor`):
  - Khi task có chỉ định mã tiền nhiệm `Pre` (cột F), ngày bắt đầu tự động tính bằng: `=if(ISBLANK(B...), "", if(ISBLANK(F...), PJT_Definition!$B$3, Workday(vlookup(F..., $A$5:$H$1074, 8, false), vlookup(F..., $A$5:$J$1074, 10, false))))`. Nghĩa là tra cứu ngày bắt đầu của task tiền nhiệm (cột 8) cộng thời lượng Duration của task tiền nhiệm (cột 10) qua hàm `WORKDAY()` để ra ngày làm việc tiếp theo — (sheet WBS_Planning, ô H16, H17).
  - Nếu task không có tiền nhiệm (F trống), ngày bắt đầu tự động lấy mốc khởi động dự án từ `PJT_Definition!$B$3` — (sheet WBS_Planning, ô H16, H17).
- Quy tắc tính toán ngày đến hạn (`Due Date`):
  - Ngày đến hạn được tính toán nghiêm ngặt theo lịch làm việc bằng công thức: `=if(LEN(TRIM(H...)) = 0, "", workday(H..., if(J... >= 1, J... - 1, J...)))`.
  - Khi `Duration >= 1`, thời gian kết thúc phải trừ 1 ngày trong tham số hàm `WORKDAY` vì ngày bắt đầu đã được tính là một ngày làm việc trọn vẹn — (sheet WBS_Planning, ô I14, I16, I17).
- Tiêu chuẩn quy đổi định mức nhân công chuẩn: Định mức quy đổi bắt buộc áp dụng xuyên suốt là `1 Man-Day (MD) = 6.4 Man-Hours (MH)`. Mọi dòng công việc đều tính ngày công theo công thức `=Est_MH / 6.4` — (sheet WBS_Planning, ô E14, E15, E16, E17).
- Quy chuẩn gán thời lượng thực hiện (`Duration`): Thời lượng làm việc của từng task (`Duration`) mặc định đồng nhất với số ngày công ước lượng (`Est (MD)`), thể hiện qua công thức `=E...` — (sheet WBS_Planning, ô J14, J15, J16, J17).
- Quy tắc kế thừa mã màu tiến độ (`Task Color`):
  - Task con có thể được ấn định mã màu riêng (ví dụ ô M14=`3.0`, M17=`1.0`) — (sheet WBS_Planning, ô M14, M17).
  - Task cha hoặc task phụ thuộc tự động kế thừa mã màu từ task tiền nhiệm thông qua công thức tra cứu: `=if(B... <> "", if(F... <> "", VLOOKUP(F..., $A$13:$M$1008, 13, False), 0), "")` — (sheet WBS_Planning, ô M16).
- Quy chuẩn kiến trúc kỹ thuật thu thập dữ liệu (Crawling Engine & Consumer Scaling):
  - Giải pháp mở rộng quy mô consumer xử lý dữ liệu từ hàng đợi (Message Queue) khi chịu tải lớn phải tham chiếu kiến trúc Auto Scaling Group dựa trên Amazon SQS (`Scaling an Auto Scaling Group based on SQS`) nhằm tránh nghẽn cổ chai (bottleneck) — (sheet WBS_Planning, ô C14).
  - Áp dụng cơ chế Autoscale nội bộ của Celery Worker Guide để quản lý và tối ưu tài nguyên máy chủ — (sheet WBS_Planning, ô C14).
  - Tham khảo giải pháp Judoscale để tự động co giãn tài nguyên cho Python Task Queues (Celery/RQ) khi không muốn vận hành cụm Kubernetes (K8S) phức tạp — (sheet WBS_Planning, ô C14).
  - Tiêu chuẩn tái sử dụng module phân tích HTML bằng AI (`html_ai_analize`): Bóc tách logic phân tích HTML từ module cào ảo (Virtual Web) và module cào bằng Proxy/Libs thành một thư viện độc lập dùng chung (`libs`) cho toàn hệ thống — (sheet WBS_Planning, ô B17).

---

### sheet WBS_Planning phần 3/31
- Quy tắc phân rã cấu trúc công việc WBS & chuẩn đặt mã task:
  - Task con được đánh mã phân cấp theo định dạng `<Mã_Nhóm>-<Số_Nhóm>.<Số_Thứ_Tự_Task>` (ví dụ: `Cawling_2-2.2`, `Cawling_2-2.3`, `Cawling_3-3.1`) — (sheet WBS_Planning, ô A18, A19, A21).
  - Tên task con trong nhóm kỹ thuật thường gắn kèm tiền tố chỉ số WBS tương ứng: `WBS_2: ...`, `WBS_3: ...` — (sheet WBS_Planning, ô B18, B19).
- Bất thường trong định danh mã task cấp 1:
  - Ô A20 đặt mã `Cawling_2` trùng hoàn toàn với ô A16 (`Cawling_2` — Solution Design), nhưng mang tên công việc `Setup environment` và làm tiền nhiệm cho các task con của nhóm `Cawling_3` (`Cawling_3-3.1`) — (sheet WBS_Planning, ô A16, A20, A21).
- Quy chuẩn định mức nhân công chuẩn:
  - Định mức quy đổi bắt buộc: `1 Man-Day (MD) = 6.4 Man-Hours (MH)`. Công thức quy đổi tại cột E luôn là `=D.../6.4` — (sheet WBS_Planning, ô E18, E19, E20, E21).
  - Biểu diễn giờ công ước lượng có thể dùng số thực trực tiếp (ví dụ `6.4`) hoặc biểu thức số học `=6.4*2` đại diện cho 2 ngày làm việc chuẩn — (sheet WBS_Planning, ô D18, D19, D21).
- Quy tắc tính toán tiến độ tự động (Start Date / Due Date / Duration):
  - Kế thừa ngày bắt đầu từ task tiền nhiệm (`Predecessor`): Nếu có task tiền nhiệm tại cột F, ngày bắt đầu tự động tính bằng `=Workday(vlookup(F..., $A$5:$H$1074, 8, false), vlookup(F..., $A$5:$J$1074, 10, false))`. Nghĩa là ngày làm việc tiếp theo sau khi hoàn thành thời lượng của task tiền nhiệm — (sheet WBS_Planning, ô H18, H19, H20).
  - Thiết lập ngày bắt đầu từ mốc dự án: Nếu không có task tiền nhiệm (ô F để trống), Start Date tự động lấy mốc khởi động dự án từ biến toàn cục `PJT_Definition!$B$3` — (sheet WBS_Planning, ô H21).
  - Tính ngày đến hạn (`Due Date`): Áp dụng công thức `=if(LEN(TRIM(H...)) = 0, "", workday(H..., if(J... >= 1, J... - 1, J...)))`. Khi thời lượng `>= 1` ngày, thời gian kết thúc phải trừ 1 ngày trong hàm `WORKDAY` để không tính trùng ngày bắt đầu làm việc — (sheet WBS_Planning, ô I18, I19, I20, I21).
  - Đồng nhất thời lượng thực hiện: `Duration` (cột J) luôn được gán tự động bằng giá trị ngày công ước lượng `Est (MD)` qua công thức `=E...` — (sheet WBS_Planning, ô J18, J19, J20, J21).
- Quy tắc quản lý màu sắc thanh Gantt Chart (`Task Color`):
  - Tự động kế thừa mã màu theo chuỗi phụ thuộc: Task con kế thừa mã màu của task tiền nhiệm F qua công thức `=if(B... <> "", if(F... <> "", VLOOKUP(F..., $A$13:$M$1008, 13, False), 0), "")` — (sheet WBS_Planning, ô M18, M19).
  - Đặt mã màu cố định cho nhóm công việc: Task `Setup environment` (dòng 20) được ấn định trực tiếp mã màu `0.0` — (sheet WBS_Planning, ô M20).
- Quy tắc cuộn chi phí công việc (Rollup / Aggregation):
  - Nhóm task cấp 1 tổng hợp giờ công của task con bằng hàm `SUM`, ví dụ ô D20 tính `=SUM(D23)` — (sheet WBS_Planning, ô D20).
- Tiêu chuẩn kiến trúc kỹ thuật trích xuất dữ liệu (Data Crawling Engine):
  - Tách biệt module AI: Xây dựng riêng module phân tích HTML bằng AI thành một tiến trình chạy độc lập (`independent job`) để giải phóng tài nguyên và tăng tốc độ xử lý — (sheet WBS_Planning, ô B18).
  - Tối ưu hóa đa nền tảng: Hiệu chỉnh và nâng cấp cơ chế crawl data phối hợp linh hoạt giữa trình duyệt tự động (browser automation), công cụ chuyên dụng (tools) và trí tuệ nhân tạo (AI) — (sheet WBS_Planning, ô B19).
  - Quản trị kho mã nguồn: Thiết lập cấu trúc repository trước khi phân công nhân sự bước vào coding (`Prepare repo for coding`) — (sheet WBS_Planning, ô B21).

---

### sheet WBS_Planning phần 4/31
- Quy tắc phân rã giai đoạn phát triển phần mềm (`Development`):
  - Giai đoạn lập trình chính được định danh là task cấp 1 `Cawling_4` — `Development` — (sheet WBS_Planning, ô A24, B24).
  - Quy chuẩn cuộn chi phí diện rộng: Task cha tổng hợp giờ công từ một tập hợp lớn các task con bằng công thức phạm vi liên tục `=SUM(D27:D42)` (tổng cộng 16 dòng công việc) — (sheet WBS_Planning, ô D24).
- Quy trình chuẩn bị môi trường phát triển (Environment Setup Workflow):
  - Bước 1: Chuẩn bị kho mã nguồn (`Prepare repo for coding` - `Cawling_3-3.1`) — (sheet WBS_Planning, ô B21).
  - Bước 2: Thiết lập môi trường phát triển cục bộ (`setup local environment` - `Cawling_3-3.2`). Bước 2 phụ thuộc trực tiếp vào bước 1 (ô F22=`Cawling_3-3.1`) — (sheet WBS_Planning, ô B22, F22).
  - Phân công trách nhiệm: Toàn bộ chuỗi thiết lập môi trường được giao cho một nhân sự phụ trách duy nhất (`Tien`) — (sheet WBS_Planning, ô G21, G22).
- Tiêu chuẩn quy đổi định mức nhân công chuẩn:
  - Định mức quy đổi xuyên suốt: `1 Man-Day (MD) = 6.4 Man-Hours (MH)`. Công thức quy đổi: `=D.../6.4` — (sheet WBS_Planning, ô E22, E23, E24).
- Quy tắc tự động tính tiến độ (Start Date / Due Date / Duration):
  - Tính ngày bắt đầu (`Start Date`): Tra cứu ngày bắt đầu và thời lượng của task tiền nhiệm qua hàm VLOOKUP trên các bảng `$A$5:$H$1074` và `$A$5:$J$1074`, sau đó cộng ngày qua hàm `WORKDAY()` — (sheet WBS_Planning, ô H22, H23, H24).
  - Tính ngày kết thúc (`Due Date`): Dùng hàm `WORKDAY(H..., if(J... >= 1, J... - 1, J...))` để trừ 1 ngày khi `Duration >= 1` — (sheet WBS_Planning, ô I22, I23, I24).
  - Đồng nhất thời lượng: `Duration` luôn gán bằng `Est (MD)` qua công thức `=E...` — (sheet WBS_Planning, ô J22, J23, J24).
- Tiêu chuẩn thiết kế template với dòng dự phòng (Placeholder Row Pattern):
  - Dòng 23 giữ vai trò là dòng dự phòng, được cài đặt sẵn 100% công thức nghiệp vụ (E23, H23, I23, J23, M23) và dải Gantt Chart (N23:BU23) để người dùng có thể chèn thêm task con mà không phá vỡ logic tính toán — (sheet WBS_Planning, dòng 23).
- Quy tắc quản lý mã màu tiến độ (`Task Color`):
  - Phân cấp màu theo nhóm task: Nhóm chuẩn bị repo/môi trường mang mã màu `2.0` (ô M21), nhóm phát triển `Development` mang mã màu `4.0` (ô M24) — (sheet WBS_Planning, ô M21, M24).
  - Kế thừa màu tiến độ: Task con `Cawling_3-3.2` kế thừa màu `2.0` từ tiền nhiệm `Cawling_3-3.1` qua công thức `=if(B22 <> "", if(F22 <> "", VLOOKUP(F22, $A$13:$M$1008, 13, False), 0), "")` — (sheet WBS_Planning, ô M22).

---

### sheet WBS_Planning phần 5/31
- Quy ước chuẩn quy đổi nỗ lực (Effort) sang ngày công (Man-day): 1 ngày làm việc chuẩn tương đương 6.4 giờ làm việc; công thức tính Man-day là `=D{row}/6.4` — (sheet WBS_Planning, ô E25, E26, E27).
- Quy tắc xác định ngày bắt đầu công việc (Start Date): Nếu tên công việc trống (`ISBLANK(B...)`) trả về rỗng; nếu không có task tiền nhiệm (`ISBLANK(F...)`) lấy ngày khởi tạo dự án tại `PJT_Definition!$B$3`; nếu có task tiền nhiệm thì dùng hàm `Workday` cộng ngày bắt đầu của task tiền nhiệm (cột H / vị trí 8 trong vùng `$A$5:$H$1074`) với số ngày thực hiện của task tiền nhiệm (cột J / vị trí 10 trong vùng `$A$5:$J$1074`) — (sheet WBS_Planning, ô H25, H26, H27).
- Quy tắc xác định ngày kết thúc công việc (End Date): Nếu Start Date rỗng thì để rỗng; nếu Duration >= 1 thì End Date là `Workday(Start_Date, Duration - 1)`; nếu Duration < 1 thì End Date là `Workday(Start_Date, Duration)` — (sheet WBS_Planning, ô I25, I26, I27).
- Quy tắc kế thừa giá trị theo dõi tiến độ (cột M): Nếu có tên công việc và có mã task tiền nhiệm, thực hiện `VLOOKUP` lấy giá trị cột thứ 13 (cột M) của task tiền nhiệm trong bảng `$A$13:$M$1008`, nếu không có tiền nhiệm thì trả về 0 — (sheet WBS_Planning, ô M25, M26, M27).
- Quy tắc hiển thị thanh tiến độ Gantt chart: Đối chiếu ngày của cột tại dòng 11 với khoảng thời gian thực tế `[Start Date, End Date]` (`$H{row} <= <cột>$11 <= $I{row}`); nếu nằm trong khoảng thì hiển thị giá trị ô `$M{row}` (hoặc "0" nếu M rỗng), nếu ngoài khoảng thì trả về chuỗi rỗng `""` — (sheet WBS_Planning, ô AB24:BU24, N25:BU25, N26:BU26, N27:AF27).
- Quy trình kỹ thuật task WBS_1.4.1 (Tách module crawl dữ liệu proxy/list từ POC sang repo chính):
  1. Giải quyết import package
  2. Tích hợp Stragery và Adapter Design Pattern vào cấu trúc code đang có
  3. Hiệu chỉnh code để tương thích
  — (sheet WBS_Planning, ô C25).
- Quy trình kỹ thuật task WBS_1.4.2 (Thay thế thư viện proxy + request cũ sang proxy + httpclient mới):
  1. Tìm nhánh code crawl data của site theo 3 loại: VWB, API, Proxy + lib
  2. Replace request => httpclient
  — (sheet WBS_Planning, ô C26).
- Tiêu chuẩn hoàn thành ghi nhận trên môi trường: Giá trị trạng thái cụ thể ghi nhận tại ô L25 là `Completed for Test Environment` — (sheet WBS_Planning, ô L25).

### sheet WBS_Planning phần 6/31
- Quy ước chuẩn quy đổi nỗ lực (Effort) sang ngày công (Man-day): 1 Man-day = 6.4 giờ làm việc chuẩn; công thức tính Man-day là `=D{row}/6.4` — (sheet WBS_Planning, ô E28, E29, E30).
- Quy tắc xác định ngày bắt đầu công việc (Start Date): Nếu tên công việc trống (`ISBLANK(B...)`) trả về rỗng; nếu không có task tiền nhiệm (`ISBLANK(F...)`) lấy ngày khởi tạo dự án tại `PJT_Definition!$B$3`; nếu có task tiền nhiệm thì dùng hàm `Workday` lấy ngày bắt đầu của Predecessor (cột H) cộng số ngày làm việc của Predecessor (cột J) tìm qua `VLOOKUP` trên vùng dữ liệu `$A$5:$H$1074` và `$A$5:$J$1074` — (sheet WBS_Planning, ô H28, H29, H30).
- Quy tắc xác định ngày kết thúc công việc (End Date): Nếu Start Date rỗng thì để rỗng; nếu Duration >= 1 thì End Date là `Workday(Start_Date, Duration - 1)`; nếu Duration < 1 thì End Date là `Workday(Start_Date, Duration)` — (sheet WBS_Planning, ô I28, I29, I30).
- Quy tắc kế thừa giá trị theo dõi tiến độ (cột M): Tra cứu giá trị cột thứ 13 (cột M) của task tiền nhiệm trong bảng `$A$13:$M$1008` nếu có tên task và mã tiền nhiệm, ngược lại trả về 0 — (sheet WBS_Planning, ô M28, M29, M30).
- Quy tắc hiển thị thanh tiến độ Gantt chart: Đối chiếu ngày của cột tại dòng 11 với khoảng thời gian `[Start Date, End Date]` (`$H{row} <= <cột>$11 <= $I{row}`); hiển thị giá trị ô `$M{row}` (hoặc "0" nếu M rỗng), nếu ngoài khoảng thì trả về chuỗi rỗng `""` — (sheet WBS_Planning, ô AG27:BU27, N28:BU28, N29:BU29, N30:T30).
- Quy trình kỹ thuật task WBS_1.4.3 (Bổ sung cơ chế xử lý đa luồng cho chức năng Crawl data sử dụng Trình duyệt ảo):
  1. Bổ sung cơ chế đẩy job sang crawl data sử dụng Proxy + Lib song song với gửi job sang Queue để kích hoạt trình duyệt ảo.
  2. Kiểm tra mã lỗi trả về; nếu thành công thì kiểm tra tiếp độ dài trung bình của html (đồng thời sửa lại cho VWB nếu vẫn chưa có).
  — (sheet WBS_Planning, ô C28).
- Quy trình kỹ thuật task WBS_1.4.4 (Phân tách code chức năng AI Analyzer cho Proxy + Lib):
  1. Rà soát logic AI Analyzer hiện tại: Xem xét toàn bộ luồng xử lý AI Analyzer để hiểu rõ trách nhiệm, input/output và các điểm đang gắn chặt với crawler.
  2. Xác định phần phụ thuộc crawler: Liệt kê các thành phần phụ thuộc trực tiếp vào browser, HTTP client, logging hoặc context của crawler để chuẩn bị tách rời.
  3. Định nghĩa boundary cho thư viện: Xác định rõ phạm vi trách nhiệm của AI Analyzer (nhận HTML + metadata → trả về kết quả phân tích), đảm bảo module độc lập.
  — (sheet WBS_Planning, ô C29).
- Quy trình kỹ thuật và lộ trình tái cấu trúc 3 bước kèm kiểm soát rủi ro task WBS_1.4.5 (Xây dựng thư viện bóc tách dữ liệu HTML cho các trang không nằm trong danh sách hỗ trợ):
  - **Bước 1: Chấp nhận trùng lặp code**: Tạo 2 mã nguồn giống hệt nhau ở 2 module độc lập (`Virtual Web Browser` và `Proxy và lib`) để chạy được ngay.
    - *Rủi ro*: Khi có thay đổi, sẽ phải sửa code ở 2 nơi.
  - **Bước 2: Tái cấu trúc code (Refactoring) thành thư viện dùng chung**: Tái cấu trúc chức năng phân tích HTML dùng AI trong module Virtual Web Browser thành thư viện dùng chung (`libs`, `refeences code`...).
  - **Bước 3: Thay thế code trùng lặp**: Tái cấu trúc code trong cả 2 module ban đầu, gọi thư viện dùng chung đã tạo ở bước 2 để thay thế đoạn code trùng lặp của bước 1, đảm bảo tính nhất quán và hiệu chỉnh 1 lần.
  — (sheet WBS_Planning, ô C30).

### sheet WBS_Planning phần 7/31
- Quy ước chuẩn tính ngày công (Man-day) từ nỗ lực (Effort giờ công): 1 Man-day = 6.4 giờ làm việc chuẩn; công thức tính Man-day là `=D{row}/6.4` — (sheet WBS_Planning, ô E31, E32, E33).
- Quy tắc xác định ngày bắt đầu công việc (Start Date): Nếu tên công việc trống (`ISBLANK(B...)`) trả về rỗng `""`; nếu không có task tiền nhiệm (`ISBLANK(F...)`) lấy ngày khởi tạo dự án tại `PJT_Definition!$B$3`; nếu có task tiền nhiệm thì dùng hàm `Workday` lấy ngày bắt đầu của Predecessor (cột H) cộng số ngày làm việc của Predecessor (cột J) tìm qua `VLOOKUP` trên vùng dữ liệu `$A$5:$H$1074` và `$A$5:$J$1074` — (sheet WBS_Planning, ô H31, H32, H33).
- Quy tắc xác định ngày kết thúc công việc (End Date): Nếu Start Date rỗng thì trả về rỗng `""`; nếu Duration >= 1 thì End Date là `workday(Start_Date, Duration - 1)`; nếu Duration < 1 thì End Date là `workday(Start_Date, Duration)` — (sheet WBS_Planning, ô I31, I32, I33).
- Quy tắc kế thừa giá trị theo dõi tiến độ (cột M): Tra cứu giá trị cột thứ 13 (cột M) của task tiền nhiệm trong bảng `$A$13:$M$1008` nếu có tên task và mã tiền nhiệm, ngược lại trả về 0; nếu tên task trống trả về rỗng `""` — (sheet WBS_Planning, ô M31, M32, M33).
- Quy tắc hiển thị thanh tiến độ Gantt chart: Đối chiếu ngày của cột tại dòng 11 với khoảng thời gian `[Start Date, End Date]` (`$H{row} <= <cột>$11 <= $I{row}`); hiển thị giá trị ô `$M{row}` (hoặc "0" nếu M rỗng), nếu ngoài khoảng thì trả về chuỗi rỗng `""` — (sheet WBS_Planning, ô U30:BU30, N31:BU31, N32:BU32, N33:AA33).
- Quy trình triển khai kỹ thuật task WBS_1.4.5.1 (Bước 1: Clone code của chức năng phân tích nội dung trang web từ module "Crawl data với Virtualweb" sang module "crawl data sử dụng Proxy + Lib"):
  1. Chấp nhận trùng lặp code: Duy trì 2 mã nguồn giống hệt nhau ở 2 module độc lập để chạy ngay, chấp nhận rủi ro khi có thay đổi sẽ phải sửa code ở 2 nơi.
  2. Thêm code vào module Crawl data sử dụng Proxy và lib dựa trên chức năng phân tích HTML có trong Module Crawl Data sử dụng Virtual Web Browser.
  3. Build và chạy thử code bên module Crawl Data sử dụng Proxy và lib xem code mới có tương thích không.
  — (sheet WBS_Planning, ô B31, C31).
- Quy chuẩn định danh giai đoạn/phiên bản phát triển (Version-2 / Cawling_4-4.2): Định nghĩa mục tiêu phiên bản là "Xây dựng lib rành riêng cho chức năng phân tích HTML với AI" — (sheet WBS_Planning, ô A33, B33, C33).

### sheet WBS_Planning phần 8/31
- Quy ước chuẩn tính ngày công (Man-day) từ nỗ lực (Effort giờ công): 1 Man-day = 6.4 giờ làm việc chuẩn; công thức tính Man-day là `=D{row}/6.4` — (sheet WBS_Planning, ô E34, E35, E36).
- Quy tắc xác định ngày bắt đầu công việc (Start Date): Nếu tên công việc trống (`ISBLANK(B...)`) trả về rỗng `""`; nếu không có task tiền nhiệm (`ISBLANK(F...)`) lấy ngày khởi tạo dự án tại `PJT_Definition!$B$3`; nếu có task tiền nhiệm thì dùng hàm `Workday` lấy ngày bắt đầu của Predecessor (cột H) cộng số ngày làm việc của Predecessor (cột J) tìm qua `VLOOKUP` trên vùng dữ liệu `$A$5:$H$1074` và `$A$5:$J$1074` — (sheet WBS_Planning, ô H34, H35, H36).
- Quy tắc xác định ngày kết thúc công việc (End Date): Nếu Start Date rỗng thì trả về rỗng `""`; nếu Duration >= 1 thì End Date là `workday(Start_Date, Duration - 1)`; nếu Duration < 1 thì End Date là `workday(Start_Date, Duration)` — (sheet WBS_Planning, ô I34, I35, I36).
- Quy tắc kế thừa giá trị theo dõi tiến độ (cột M): Tra cứu giá trị cột thứ 13 (cột M) của task tiền nhiệm trong bảng `$A$13:$M$1008` nếu có tên task và mã tiền nhiệm, ngược lại trả về 0; nếu tên task trống trả về rỗng `""` — (sheet WBS_Planning, ô M34, M35, M36).
- Quy tắc hiển thị thanh tiến độ Gantt chart: Đối chiếu ngày của cột tại dòng 11 với khoảng thời gian `[Start Date, End Date]` (`$H{row} <= <cột>$11 <= $I{row}`); hiển thị giá trị ô `$M{row}` (hoặc "0" nếu M rỗng), nếu ngoài khoảng thì trả về chuỗi rỗng `""` — (sheet WBS_Planning, ô AB33:BU33, N34:BU34, N35:BU35, N36:Y36).
- Quy trình triển khai kỹ thuật task WBS_1.4.5.2 (Bước 2: Xây dựng thư viện dùng chung về chức năng "Phân tích HTML Page sử dụng AI" cho cả 2 module Crawl):
  1. Tải xuống các package đã có trong repo `headless-crawler`.
  2. Đưa `ProductExtraction` thành một model riêng.
  3. Đưa các biến môi trường của OpenAI từ repo `headless-crawler` vào repo riêng và sử dụng chúng.
  — (sheet WBS_Planning, ô B35, C35).
- Quy trình kỹ thuật và chuẩn hóa kiến trúc task WBS_1.4.5.2.1 (Refactor OpenAI logic từ repo Headless Browser thành core service trong thư viện/repo html_ai_analyzer):
  1. Tách `OpenAICaller` thành service độc lập, sử dụng lại các method và hiệu chỉnh lại các tham số có trong method, loại bỏ đi các logging trong repo `Headless Crawler` cũ.
  2. Chuẩn hóa các exception do: OpenAI, timeout, Parse; throw các exception đó ra để các nơi gọi service đó có thể bắt được lỗi.
  — (sheet WBS_Planning, ô B36, C36).
- Phân tầng phân rã công việc (WBS Decomposition):
  - Cấp 1 (Epic): `WBS_1` — Xây dựng thư viện code phân tích HTML bằng AI với các trang không có cấu trúc ban đầu.
  - Cấp 2/3 (Action Item / Milestone): `WBS_1.4.5.2` — Bước 2 trong lộ trình tái cấu trúc tạo thư viện dùng chung.
  - Cấp chi tiết (Sub-task): `WBS_1.4.5.2.1` — Tách và refactor OpenAICaller thành core service của thư viện `html_ai_analyzer`.
  — (sheet WBS_Planning, ô A34, A35, A36).

### hình của sheet WBS_Planning (1-3)
- Quy tắc điều hướng thu thập dữ liệu theo loại URL: Khi nhận một URL, ưu tiên kiểm tra xem URL có nằm trong danh sách hỗ trợ hay không; nếu hỗ trợ API thì ưu tiên gọi qua API chuyên dụng; nếu cần proxy/thư viện thì qua Proxy + Lib; nếu là web phức tạp/chưa hỗ trợ thì dùng Scraper/Virtual Web — `URL -> In list url support? (Yes -> Using API / Proxy +Lib; No -> Scaper Anything / Call Virtual Web)` — (Hình 1, 2, 3).
- Tiêu chuẩn phân rã mã công việc WBS: Các cấu phần kỹ thuật trong kiến trúc pipeline phải được gán mã WBS cụ thể để quản lý tiến độ và phân công nhân sự — `WBS 4.3 (Proxy +Lib), WBS 4.4 (Call Virtual Web), WBS 4.5.1 (Receive message), WBS 4.5.2.1 (Producer nhánh 1), WBS 4.5.2.2 (Producer nhánh 2)` — (Hình 2, 3).
- Quy trình xử lý bất đồng bộ qua hàng đợi hai tầng (Two-phase Queue Processing): Công việc cào web nặng (Virtual Web / Browser) được đưa vào hàng đợi cấp 1 để Worker crawl xử lý; sau khi lấy được mã nguồn HTML, kết quả được đóng gói thành message chuẩn đẩy qua hàng đợi cấp 2 để Worker AI phân tích độc lập — `Call Virtual Web (4.4) -> Queue 1 -> Consumer/Job Processing -> Producer (4.5.2.2) -> Queue 2 -> Receive message (4.5.1)` — (Hình 2, 3).
- Tiêu chuẩn cấu trúc Payload tin nhắn hàng đợi: Mọi tin nhắn đẩy vào hàng đợi phân tích AI bắt buộc phải chứa đủ 3 trường thông tin: Mã lô/đợt, Phương thức thu thập, Nội dung mã HTML — `Payload message has: +Batch id, + Method Crawling, + HTML Content` — (Hình 2, 3).
- Quy tắc phân nhánh xử lý HTML: Nếu trang web có cấu trúc xác định (Has Structure/Has struture) thì chuyển thẳng sang bộ bóc tách cấu trúc (Parse HTML) để tối ưu chi phí và tốc độ; nếu trang không có cấu trúc hoặc không bóc tách được thì mới đưa qua thư viện AI phân tích (html_ai_analyze) — `Has structure? (Yes -> Parse HTML; No -> Producer / html_ai_analyze)` — (Hình 1, 2, 3).
- Tiêu chuẩn kiểm tra trạng thái bất đồng bộ qua Redis: Quá trình phân tích AI lưu trạng thái/kết quả trung gian vào Redis; hệ thống kiểm tra trạng thái theo chu kỳ (Polling redis) cho đến khi đạt trạng thái hoàn thành (Success/Check status = Success) mới chuyển tiếp đến Result manager — `html_ai_analyze -> Polling redis -> State/Check status -> Success -> Result manager` — (Hình 1, 2, 3).
- Tiêu chuẩn quản lý tài nguyên trình duyệt cào dữ liệu (Browser Pool Pattern): Đối với các trang web ảo/phức tạp, không khởi tạo trình duyệt mới tùy tiện mà phải quản lý qua `Browser pool`, điều phối bởi `Manage Browser & tool`, đồng thời cấu hình kịch bản hành vi (`Behaviors`) và dấu vân tay (`User FingerPrinter`) để chống chặn bot — `Manage Browser & tool <-> Browser pool <- Manage Scenarios (- Behaviors, - User FingerPrinter)` — (Hình 3).
- Tiêu chuẩn mở rộng quy mô công nhân (Worker Scale Management): Hệ thống tiêu thụ hàng đợi và phân tích dữ liệu phải có module quản lý công nhân tập trung (`Manage Consumer/ Workers`) để điều tiết tài nguyên xử lý — `Manage Consumer/ Workers` — (Hình 3).

---

## Biểu mẫu, cột, trường, ID

### sheet WBS_Planning phần 1/31
Chi tiết các cột, trường thuộc biểu mẫu WBS Planning tại phần 1/31:

| Cột | Tên trường / Nhãn | Kiểu ô | Ràng buộc / Validation | Giá trị mẫu / Công thức | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A | `No` | Nhập liệu / Định danh | Text / Mã phân rã | `Cawling_1` | Mã định danh phân rã công việc WBS |
| B | `Task ` | Nhập liệu | Text | `Define Requirements` | Tên nhiệm vụ / công việc |
| C | `Notes/ Assumptions/ Description/ Result/ Links ` | Nhập liệu | Text / URL | *(ô trống ở task cha)* | Ghi chú, giả định, link tham chiếu |
| D | `Est ⏎ (MH)` | Công thức (task cha) / Số (task con) | Số thực >= 0 | `=SUM(D14:D15)` | Ước lượng Man-Hours |
| E | `Est ⏎ (MD)` | Công thức | Số thực | `=D13/6.4` | Ước lượng Man-Days (MH / 6.4) |
| F | `Pre` | Nhập liệu | Mã Task ID | *(ô trống ở task cha)* | Task tiền nhiệm (Predecessor) |
| G | `Assignee` | Nhập liệu | Tên nhân sự | *(ô trống ở task cha)* | Nhân sự thực hiện |
| H | `Start Date` | Công thức (task cha) / Date | Ngày tháng (YYYY-MM-DD) | `=min(H14:H15)` | Ngày bắt đầu thực hiện |
| I | `Due Date` | Công thức (task cha) / Date | Ngày tháng (YYYY-MM-DD) | `=max(I14:I15)` | Ngày đến hạn hoàn thành |
| J | `Duration` | Công thức | Số ngày làm việc | `=E13` | Thời lượng thực hiện tính theo MD |
| K | `Status` | Nhập liệu | Trạng thái tiến độ | *(ô trống)* | Trạng thái thực hiện |
| L | `PCT of Task Complete` | Nhập liệu | Tỷ lệ % (0.0 đến 1.0) | *(ô trống)* | Tỷ lệ hoàn thành công việc |
| M | `Task Color` | Công thức / Số | Mã định danh màu | `=if(B13 <> "",if(F13<>"", VLOOKUP(F13, $A$13:$M$1008, 13, False),0),"")` | Mã màu cho thanh tiến độ Gantt |
| N | Lịch ngày bắt đầu | Công thức | Ngày tháng | `=PJT_Definition!B2` | Mốc ngày đầu tiên của dự án |
| O:BU | Trục ngày Gantt Chart | Công thức | Ngày tháng (bỏ T7, CN) | `=IF(WEEKDAY(N11 + 1) = 7, N11 + 3, IF(WEEKDAY(N11 + 1) = 1, N11 + 2, N11 + 1))` | Chuỗi ngày làm việc liên tục |
| BW:CD | RACI Person Columns | Cột đánh dấu vai trò | Tên nhân sự thành viên | `Mai Hà`, `Vũ`, `Đông`, `Linh`, `Nam`, `V.Phong`, `N.Phong`, `Hương` | Phân công trách nhiệm RACI |
| CF | `Objectives` | Tiêu đề khối | Text | `Objectives` | Khối liên kết mục tiêu dự án |

---

### sheet WBS_Planning phần 2/31
Chi tiết các cột, trường thuộc biểu mẫu WBS Planning tại phần 2/31:

| Cột | Tên trường / Nhãn | Kiểu ô | Ràng buộc / Validation | Giá trị thực tế / Công thức | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A | `No` | Nhập liệu / Định danh | Text / Mã phân rã | `Cawling_1-1.1`, `Cawling_2`, `Cawling_2-2.1` | Mã định danh phân rã công việc WBS |
| B | `Task ` | Nhập liệu | Text | Mô tả công việc chi tiết | Tên công việc (Level 1 và Level 2) |
| C | `Notes/ Assumptions/ Description/ Result/ Links ` | Nhập liệu | Text / Hyperlink | Giải pháp AWS SQS, Celery Autoscale, Judoscale (kèm link AWS) | Mô tả kỹ thuật và liên kết tài liệu |
| D | `Est ⏎ (MH)` | Nhập liệu / Công thức | Số thực >= 0 | `12.8`, `=SUM(D17:D18)`, `6.4` | Ước lượng Man-Hours |
| E | `Est ⏎ (MD)` | Công thức | Số thực | `=D14/6.4`, `=D15/6.4`, `=D16/6.4`, `=D17/6.4` | Ước lượng Man-Days (MH / 6.4) |
| F | `Pre` | Nhập liệu / Tham chiếu | Mã Task ID | `Cawling_1`, `Cawling_1-1.1` | Task tiền nhiệm (Predecessor) |
| G | `Assignee` | Nhập liệu | Tên nhân sự | `Ha` | Nhân sự được phân công thực hiện |
| H | `Start Date` | Ngày nhập / Công thức | Ngày tháng | `2026-01-21 00:00:00`, `=if(ISBLANK(B...), "", if(ISBLANK(F...), PJT_Definition!$B$3, Workday(...)))` | Ngày bắt đầu thực hiện |
| I | `Due Date` | Công thức | Ngày tháng | `=if(LEN(TRIM(H...)) = 0, "", workday(H..., if(J... >= 1, J... - 1, J...)))` | Ngày đến hạn hoàn thành |
| J | `Duration` | Công thức | Số ngày làm việc | `=E14`, `=E15`, `=E16`, `=E17` | Thời lượng thực hiện tính theo MD |
| K | `Status` | Nhập liệu | Trạng thái tiến độ | *(ô trống)* | Trạng thái thực hiện |
| L | `PCT of Task Complete` | Nhập liệu | Tỷ lệ % (0.0 đến 1.0) | `1.0` (ở task Cawling_1-1.1) | Tỷ lệ hoàn thành công việc |
| M | `Task Color` | Số / Công thức | Mã định danh màu | `3.0`, `1.0`, `=if(B16 <> "", if(F16 <> "", VLOOKUP(...), 0), "")` | Mã màu cho thanh tiến độ Gantt |
| N:BU | Dải ô ngày Gantt Chart | Công thức | Chuỗi điều kiện | `=IF(AND($H... <> "", Col_Date >= $H..., Col_Date <= $I...), if($M... <> "", $M..., "0"), "")` | Kích hoạt màu thanh tiến độ |

---

### sheet WBS_Planning phần 3/31
Chi tiết các cột, trường thuộc biểu mẫu WBS Planning tại phần 3/31:

| Cột | Tên trường / Nhãn | Kiểu ô | Ràng buộc / Validation | Giá trị thực tế / Công thức | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A | `No` | Nhập liệu / Định danh | Text / Mã phân rã | `Cawling_2-2.2`, `Cawling_2-2.3`, `Cawling_2`, `Cawling_3-3.1` | Mã định danh phân rã công việc WBS |
| B | `Task ` | Nhập liệu | Text | Mô tả công việc chi tiết | Tên công việc (Level 1 và Level 2) |
| C | `Notes/ Assumptions/ Description/ Result/ Links ` | Nhập liệu | Text / Hyperlink | *(các ô trong phần này để trống)* | Mô tả kỹ thuật, tài liệu tham khảo |
| D | `Est ⏎ (MH)` | Nhập liệu / Công thức | Số thực >= 0 / Công thức tính | `6.4`, `=SUM(D23)`, `=6.4*2` | Ước lượng Man-Hours |
| E | `Est ⏎ (MD)` | Công thức | Số thực | `=D18/6.4`, `=D19/6.4`, `=D20/6.4`, `=D21/6.4` | Ước lượng Man-Days (MH / 6.4) |
| F | `Pre` | Nhập liệu / Tham chiếu | Mã Task ID | `Cawling_2-2.1`, `Cawling_2-2.2`, `Cawling_2`, *(trống ở dòng 21)* | Task tiền nhiệm (Predecessor) |
| G | `Assignee` | Nhập liệu | Tên nhân sự | `Ha`, `Tien`, *(trống ở dòng 20)* | Nhân sự được phân công thực hiện |
| H | `Start Date` | Công thức | Ngày tháng | `=if(ISBLANK(B...), "", if(ISBLANK(F...), PJT_Definition!$B$3, Workday(...)))` | Ngày bắt đầu thực hiện |
| I | `Due Date` | Công thức | Ngày tháng | `=if(LEN(TRIM(H...)) = 0, "", workday(H..., if(J... >= 1, J... - 1, J...)))` | Ngày đến hạn hoàn thành |
| J | `Duration` | Công thức | Số ngày làm việc | `=E18`, `=E19`, `=E20`, `=E21` | Thời lượng thực hiện tính theo MD |
| K | `Status` | Nhập liệu | Trạng thái | *(các ô để trống)* | Trạng thái thực hiện |
| L | `PCT of Task Complete` | Nhập liệu | Tỷ lệ % (0.0 đến 1.0) | *(các ô để trống)* | Tỷ lệ hoàn thành công việc |
| M | `Task Color` | Số / Công thức | Mã định danh màu | `=if(B... <> "", if(F... <> "", VLOOKUP(...), 0), "")`, `0.0` | Mã màu cho thanh tiến độ Gantt |
| N:BU | Dải ô ngày Gantt Chart | Công thức | Chuỗi điều kiện | `=IF(AND($H... <> "", Col$11 >= $H..., Col$11 <= $I...), if($M... <> "", $M..., "0"), "")` | Kích hoạt mã màu hiển thị tiến độ trên biểu đồ Gantt |

---

### sheet WBS_Planning phần 4/31
Chi tiết các cột, trường thuộc biểu mẫu WBS Planning tại phần 4/31:

| Cột | Tên trường / Nhãn | Kiểu ô | Ràng buộc / Validation | Giá trị thực tế / Công thức | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A | `No` | Nhập liệu / Định danh | Text / Mã phân rã | `Cawling_3-3.2`, `Cawling_4` | Mã định danh phân rã công việc WBS |
| B | `Task ` | Nhập liệu | Text | `setup local environment`, `Development` | Tên công việc chi tiết |
| C | `Notes/ Assumptions/ Description/ Result/ Links ` | Nhập liệu | Text / Hyperlink | *(các ô để trống)* | Ghi chú, giải pháp, liên kết ngoài |
| D | `Est ⏎ (MH)` | Nhập liệu / Công thức | Số thực >= 0 / Công thức | `6.4`, `=SUM(D27:D42)` | Ước lượng Man-Hours |
| E | `Est ⏎ (MD)` | Công thức | Số thực | `=D22/6.4`, `=D23/6.4`, `=D24/6.4` | Ước lượng Man-Days (MH / 6.4) |
| F | `Pre` | Nhập liệu / Tham chiếu | Mã Task ID | `Cawling_3-3.1`, `Cawling_2` | Task tiền nhiệm (Predecessor) |
| G | `Assignee` | Nhập liệu | Tên nhân sự | `Tien` | Nhân sự được phân công thực hiện |
| H | `Start Date` | Công thức | Ngày tháng | `=if(ISBLANK(B...), "", if(ISBLANK(F...), PJT_Definition!$B$3, Workday(...)))` | Ngày bắt đầu thực hiện |
| I | `Due Date` | Công thức | Ngày tháng | `=if(LEN(TRIM(H...)) = 0, "", workday(H..., if(J... >= 1, J... - 1, J...)))` | Ngày đến hạn hoàn thành |
| J | `Duration` | Công thức | Số ngày làm việc | `=E22`, `=E23`, `=E24` | Thời lượng thực hiện tính theo MD |
| K | `Status` | Nhập liệu | Trạng thái | *(các ô để trống)* | Trạng thái thực hiện |
| L | `PCT of Task Complete` | Nhập liệu | Tỷ lệ % (0.0 đến 1.0) | *(các ô để trống)* | Tỷ lệ phần trăm hoàn thành |
| M | `Task Color` | Số / Công thức | Mã định danh màu | `2.0`, `4.0`, `=if(B... <> "", if(F... <> "", VLOOKUP(...), 0), "")` | Mã màu cho thanh tiến độ Gantt |
| N:BU | Dải ô ngày Gantt Chart | Công thức | Chuỗi điều kiện | `=IF(AND($H... <> "", Col$11 >= $H..., Col$11 <= $I...), if($M... <> "", $M..., "0"), "")` | Kích hoạt màu thanh tiến độ |

---

### sheet WBS_Planning phần 5/31
### Bảng tính mẫu WBS_Planning:
- Cột A: Mã định danh công việc (WBS ID / Task ID) — Ô nhập chuỗi (vd: `WBS_1.4.1`, `WBS_1.4.2`, `Cawling_4-4.1`).
- Cột B: Tên tóm tắt công việc (Task Name) — Ô nhập chuỗi.
- Cột C: Chi tiết triển khai / Hành động cụ thể (Task Description) — Ô nhập chuỗi văn bản nhiều dòng (multi-line text).
- Cột D: Effort ước lượng (Giờ công) — Ô nhập số (vd: `1.0`, `2.0`).
- Cột E: Effort tính theo ngày công (Man-day) — Ô công thức: `=D{row}/6.4`.
- Cột F: Mã công việc tiền nhiệm (Predecessor) — Ô nhập chuỗi (vd: `Cawling_3-3.2`, `WBS_1.4.1`).
- Cột G: Người phụ trách thực hiện (Assignee / PIC) — Ô nhập chuỗi (vd: `Tien`).
- Cột H: Ngày bắt đầu (Start Date) — Ô công thức: `=if(ISBLANK(B...), "",if(ISBLANK(F...), PJT_Definition!$B$3, Workday(vlookup(F..., $A$5:$H$1074, 8, false) , vlookup(F..., $A$5:$J$1074, 10, false))))`.
- Cột I: Ngày kết thúc (End Date) — Ô công thức: `=if(LEN(TRIM(H...)) = 0, "",workday(H..., if(J... >= 1, J... - 1, J...)))`.
- Cột J: Số ngày công làm việc (Duration) — Ô công thức: `=E{row}`.
- Cột L: Trạng thái công việc (Status) — Ô nhập chuỗi (vd: `Completed for Test Environment`).
- Cột M: Giá trị theo dõi tiến độ kế thừa — Ô công thức: `=if(B... <> "",if(F...<>"", VLOOKUP(F..., $A$13:$M$1008, 13, False),0),"")`.
- Cột N đến BU: Trục tiến độ Gantt chart tương ứng từng ngày/tuần theo dòng 11 — Ô công thức: `=IF(AND( $H... <> "", <cột>$11 >= $H..., <cột>$11 <= $I...), if($M... <> "", $M..., "0"), "")`.
- Dropdown / Data Validation: Không có trong phạm vi dữ liệu này.

### sheet WBS_Planning phần 6/31
### Bảng tính mẫu WBS_Planning:
- Cột A: Mã định danh công việc (WBS ID / Task ID) — Ô nhập chuỗi (vd: `WBS_1.4.3`, `WBS_1.4.4`, `WBS_1.4.5`).
- Cột B: Tên tóm tắt công việc (Task Name) — Ô nhập chuỗi.
- Cột C: Chi tiết triển khai / Hành động cụ thể (Task Description) — Ô nhập chuỗi văn bản nhiều dòng (multi-line text).
- Cột D: Effort ước lượng (Giờ công) — Ô nhập số (vd: `2.0`, `1.0`; ô D30 để trống trong trích đoạn này).
- Cột E: Effort tính theo ngày công (Man-day) — Ô công thức: `=D{row}/6.4`.
- Cột F: Mã công việc tiền nhiệm (Predecessor) — Ô nhập chuỗi (vd: `WBS_1.4.2`, `WBS_1.4.3`, `WBS_1.4.4`).
- Cột G: Người phụ trách thực hiện (Assignee / PIC) — Ô nhập chuỗi (vd: `Tien`).
- Cột H: Ngày bắt đầu (Start Date) — Ô công thức: `=if(ISBLANK(B...), "",if(ISBLANK(F...), PJT_Definition!$B$3, Workday(vlookup(F..., $A$5:$H$1074, 8, false) , vlookup(F..., $A$5:$J$1074, 10, false))))`.
- Cột I: Ngày kết thúc (End Date) — Ô công thức: `=if(LEN(TRIM(H...)) = 0, "",workday(H..., if(J... >= 1, J... - 1, J...)))`.
- Cột J: Số ngày công làm việc (Duration) — Ô công thức: `=E{row}`.
- Cột M: Giá trị theo dõi tiến độ kế thừa — Ô công thức: `=if(B... <> "",if(F...<>"", VLOOKUP(F..., $A$13:$M$1008, 13, False),0),"")`.
- Cột N đến BU: Trục tiến độ Gantt chart tương ứng từng ngày/tuần theo dòng 11 — Ô công thức: `=IF(AND( $H... <> "", <cột>$11 >= $H..., <cột>$11 <= $I...), if($M... <> "", $M..., "0"), "")`.
- Dropdown / Data Validation: Không có trong phạm vi dữ liệu này.

### sheet WBS_Planning phần 7/31
### Bảng tính mẫu WBS_Planning:
- Cột A: Mã định danh công việc / Giai đoạn (WBS ID) — Ô nhập chuỗi (vd: `WBS_1.4.5.1`, `Cawling_4-4.2`).
- Cột B: Tên công việc / Tên phiên bản (Task Name) — Ô nhập chuỗi (vd: `Bước 1: Clone code của chức năng phân tích nội dung trang web...`, `Version-2`).
- Cột C: Mô tả chi tiết hành động / Rủi ro kỹ thuật (Task Description) — Ô nhập chuỗi văn bản nhiều dòng (multi-line text).
- Cột D: Effort ước lượng (Giờ công) — Ô nhập số (vd: `3.0` tại ô D31; D32 và D33 để trống trong trích đoạn này).
- Cột E: Effort tính theo ngày công (Man-day) — Ô công thức: `=D{row}/6.4`.
- Cột F: Mã công việc tiền nhiệm (Predecessor) — Ô nhập chuỗi (vd: `WBS_1.4.5` tại ô F31; F32 và F33 để trống trong trích đoạn này).
- Cột G: Người phụ trách thực hiện (Assignee / PIC) — Ô nhập chuỗi (vd: `Tien` tại ô G31; G32 và G33 để trống).
- Cột H: Ngày bắt đầu (Start Date) — Ô công thức: `=if(ISBLANK(B...), "",if(ISBLANK(F...), PJT_Definition!$B$3, Workday(vlookup(F..., $A$5:$H$1074, 8, false) , vlookup(F..., $A$5:$J$1074, 10, false))))`.
- Cột I: Ngày kết thúc (End Date) — Ô công thức: `=if(LEN(TRIM(H...)) = 0, "",workday(H..., if(J... >= 1, J... - 1, J...)))`.
- Cột J: Số ngày công làm việc (Duration) — Ô công thức: `=E{row}`.
- Cột M: Giá trị theo dõi tiến độ kế thừa — Ô công thức: `=if(B... <> "",if(F...<>"", VLOOKUP(F..., $A$13:$M$1008, 13, False),0),"")`.
- Cột N đến BU: Trục tiến độ Gantt chart tương ứng từng ngày/tuần theo dòng 11 — Ô công thức: `=IF(AND( $H... <> "", <cột>$11 >= $H..., <cột>$11 <= $I...), if($M... <> "", $M..., "0"), "")`.
- Dropdown / Data Validation: Không có trong phạm vi dữ liệu này.

### sheet WBS_Planning phần 8/31
### Bảng tính mẫu WBS_Planning:
- Cột A: Mã định danh công việc (WBS ID) — Ô nhập chuỗi (vd: `WBS_1`, `WBS_1.4.5.2`, `WBS_1.4.5.2.1`).
- Cột B: Tên công việc (Task Name) — Ô nhập chuỗi (vd: `Xây dựng thư viện code phân tích HTML...`, `Bước 2: Xây dựng thư viện dùng chung...`, `Code chức năng phân tích HTML dùng AI...`).
- Cột C: Mô tả chi tiết hành động / Hướng dẫn kỹ thuật (Task Description) — Ô nhập chuỗi văn bản nhiều dòng (multi-line text; ô C34 để trống).
- Cột D: Effort ước lượng (Giờ công) — Ô nhập số (vd: `3.0` tại ô D35, `6.0` tại ô D36; D34 để trống trong trích đoạn này).
- Cột E: Effort tính theo ngày công (Man-day) — Ô công thức: `=D{row}/6.4`.
- Cột F: Mã công việc tiền nhiệm (Predecessor) — Ô nhập chuỗi (vd: `Cawling_6-6.1.3` tại ô F35 và F36; F34 để trống trong trích đoạn này).
- Cột G: Người phụ trách thực hiện (Assignee / PIC) — Ô nhập chuỗi (các dòng 34, 35, 36 để trống trong trích đoạn này).
- Cột H: Ngày bắt đầu (Start Date) — Ô công thức: `=if(ISBLANK(B...), "",if(ISBLANK(F...), PJT_Definition!$B$3, Workday(vlookup(F..., $A$5:$H$1074, 8, false) , vlookup(F..., $A$5:$J$1074, 10, false))))`.
- Cột I: Ngày kết thúc (End Date) — Ô công thức: `=if(LEN(TRIM(H...)) = 0, "",workday(H..., if(J... >= 1, J... - 1, J...)))`.
- Cột J: Số ngày công làm việc (Duration) — Ô công thức: `=E{row}`.
- Cột M: Giá trị theo dõi tiến độ kế thừa — Ô công thức: `=if(B... <> "",if(F...<>"", VLOOKUP(F..., $A$13:$M$1008, 13, False),0),"")`.
- Cột N đến BU: Trục tiến độ Gantt chart tương ứng từng ngày/tuần theo dòng 11 — Ô công thức: `=IF(AND( $H... <> "", <cột>$11 >= $H..., <cột>$11 <= $I...), if($M... <> "", $M..., "0"), "")`.
- Dropdown / Data Validation: Không có trong phạm vi dữ liệu này.

### hình của sheet WBS_Planning (1-3)
- **Bảng mã WBS (Work Breakdown Structure IDs)**:

| Mã WBS | Tên thành phần / Tác vụ | Vai trò / Nhóm thực hiện | Mô tả kỹ thuật |
| :--- | :--- | :--- | :--- |
| `4.3` | `Proxy +Lib` | Đội ngũ kỹ thuật | Xử lý yêu cầu crawl qua hạ tầng Proxy và thư viện HTTP cơ sở |
| `4.4` | `Call Virtual Web` | Đội ngũ kỹ thuật (icon Team) | Khởi chạy và điều khiển phiên duyệt web ảo cho các trang phức tạp |
| `4.5.1` | `Receive message` | Đội ngũ kỹ thuật (icon Team) | Tiếp nhận tin nhắn từ Queue 2 và gọi thư viện AI phân tích HTML |
| `4.5.2.1` | `Producer` | Hệ thống thành phần | Đóng gói dữ liệu HTML không có cấu trúc từ Proxy + Lib đẩy vào Queue 2 |
| `4.5.2.2` | `Producer` | Hệ thống thành phần | Đóng gói dữ liệu HTML cào được từ Worker crawl đẩy vào Queue 2 |

- **Cấu trúc dữ liệu Payload tin nhắn (Message Payload Specification)**:

| Tên trường | Kiểu dữ liệu ngụ ý | Bắt buộc | Diễn giải |
| :--- | :--- | :--- | :--- |
| `+Batch id` | String / UUID | Có | Mã định danh đợt/lô thu thập dữ liệu |
| `+ Method Crawling` | String / Enum | Có | Phương thức/cơ chế đã dùng để cào dữ liệu (ví dụ: API, Proxy, Virtual Web) |
| `+ HTML Content` | String / Text | Có | Toàn bộ nội dung mã nguồn HTML thu thập được |

- **Các trạng thái kiểm tra (State / Status values)**:
  - `Success`: Trạng thái xử lý thành công.
  - `Fail` / `Error`: Trạng thái xử lý thất bại / lỗi.

---

## Liên kết

### sheet WBS_Planning phần 1/31
- **Liên kết với sheet `PJT_Definition`**:
  - Ô **N11** trỏ trực tiếp đến `PJT_Definition!B2` để lấy ngày bắt đầu dự án (`Project Start Date` = `2026-01-12`). Mọi tính toán lịch trình trên Gantt Chart của sheet `WBS_Planning` đều phụ thuộc vào mốc thời gian này.
- **Liên kết nội bộ dòng cha - con trong sheet `WBS_Planning`**:
  - Dòng 13 (`Cawling_1`) liên kết chặt chẽ với các task con ở dòng 14 và dòng 15:
    - Ô D13 tính tổng giờ công từ `=SUM(D14:D15)`.
    - Ô H13 lấy ngày bắt đầu sớm nhất từ `=min(H14:H15)`.
    - Ô I13 lấy ngày kết thúc muộn nhất từ `=max(I14:I15)`.
  - Công thức cột M (Task Color) tra cứu ngược lại các task tiền nhiệm trong bảng `$A$13:$M$1008`.
- **Liên kết với phần 2/31 tiếp theo (T03-c006)**:
  - Dòng 13 tiếp tục trải dài từ cột BM13 đến BU13 trong phần c006.
  - Các dòng 14 (`Cawling_1-1.1`), dòng 15, dòng 16 (`Cawling_2`) và dòng 17 (`Cawling_2-2.1`) được phân tích chi tiết tại `T03-c006`.

---

### sheet WBS_Planning phần 2/31
- **Liên kết với sheet `PJT_Definition`**:
  - Ô **H16** và **H17** chứa công thức tham chiếu đến `PJT_Definition!$B$3` (biến `StartDate`) để làm mốc ngày bắt đầu mặc định khi một task không có tiền nhiệm trực tiếp (`ISBLANK(F...)`).
- **Liên kết nội bộ tiền nhiệm - kế nhiệm (Predecessor Chain)**:
  - Task con `Cawling_1-1.1` (dòng 14) là tiền nhiệm trực tiếp của task con `Cawling_2-2.1` (dòng 17, ô F17=`Cawling_1-1.1`).
  - Nhóm task cha `Cawling_1` (dòng 13) là tiền nhiệm của nhóm task cha `Cawling_2` (dòng 16, ô F16=`Cawling_1`).
  - Hàm `VLOOKUP` quét toàn bộ vùng dữ liệu `$A$5:$H$1074` để lấy Start Date (cột 8) và vùng `$A$5:$J$1074` để lấy Duration (cột 10) từ task tiền nhiệm.
  - Hàm `VLOOKUP` quét vùng `$A$13:$M$1008` (cột 13) để truy vết mã màu Task Color kế thừa.
- **Liên kết tính toán cha - con**:
  - Dòng 16 (`Cawling_2`) tính tổng MH từ các task con `=SUM(D17:D18)`.
  - Dòng 13 (`Cawling_1`) ở phần trước tính tổng MH từ `=SUM(D14:D15)`.
- **Liên kết ngoài (Hyperlink)**:
  - Ô C14 chứa siêu liên kết trực tiếp tới tài liệu chính thức của AWS: `https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-using-sqs-queue.html`.
- **Liên kết với phần trước và sau**:
  - Nối tiếp phần 1/31 (`T03-c005`) từ cột BM13 đến BU13.
  - Chuyển tiếp sang phần 3/31 (`T03-c007`) từ các cột BS17 trở đi và các task thuộc dòng 18 trở đi.

---

### sheet WBS_Planning phần 3/31
- **Liên kết với sheet `PJT_Definition`**:
  - Ô **H18**, **H19**, **H20**, **H21** tham chiếu tới `PJT_Definition!$B$3`. Khi task không có tiền nhiệm (như ô F21 để trống), công thức chọn nhánh `PJT_Definition!$B$3` làm mốc ngày bắt đầu khởi động dự án.
- **Chuỗi phụ thuộc nội bộ tiền nhiệm - kế nhiệm (Predecessor Chain)**:
  - `Cawling_2-2.1` (dòng 17) -> làm tiền nhiệm cho `Cawling_2-2.2` (dòng 18, ô F18=`Cawling_2-2.1`).
  - `Cawling_2-2.2` (dòng 18) -> làm tiền nhiệm cho `Cawling_2-2.3` (dòng 19, ô F19=`Cawling_2-2.2`).
  - `Cawling_2` (dòng 16: Solution Design) -> làm tiền nhiệm cho task `Cawling_2` (dòng 20: Setup environment, ô F20=`Cawling_2`).
  - `Cawling_3-3.1` (dòng 21) không có tiền nhiệm (F21 trống), độc lập bắt đầu từ ngày khởi động dự án.
- **Vùng dữ liệu tra cứu liên kết (`VLOOKUP`)**:
  - Tra cứu ngày bắt đầu của task tiền nhiệm từ cột 8 trong vùng `$A$5:$H$1074`.
  - Tra cứu thời lượng Duration của task tiền nhiệm từ cột 10 trong vùng `$A$5:$J$1074`.
  - Tra cứu mã màu tiến độ từ cột 13 trong vùng `$A$13:$M$1008`.
- **Liên kết tính toán tổng hợp (Rollup)**:
  - Ô D20 chứa công thức `=SUM(D23)`, liên kết với dòng 23 phía dưới.
- **Liên kết giữa các phần chia nhỏ**:
  - Nối tiếp phần 2/31 (`T03-c006`) tại 3 cột cuối dải Gantt Chart của dòng 17 (BS17, BT17, BU17).
  - Chuyển tiếp sang phần 4/31 (`T03-c008`) tại cột M21 (Task Color) và dải Gantt Chart N21:BU21 của dòng 21 (`Cawling_3-3.1`).

---

### sheet WBS_Planning phần 4/31
- **Liên kết với sheet `PJT_Definition`**:
  - Các công thức Start Date tại ô H22, H23, H24 đều có nhánh mặc định trỏ tới `PJT_Definition!$B$3` khi trường tiền nhiệm F để trống.
- **Chuỗi phụ thuộc tiền nhiệm - kế nhiệm (Predecessor Chain)**:
  - `Cawling_3-3.1` (dòng 21) -> làm tiền nhiệm trực tiếp cho `Cawling_3-3.2` (dòng 22, ô F22=`Cawling_3-3.1`).
  - `Cawling_2` -> làm tiền nhiệm cho giai đoạn phát triển `Cawling_4` (dòng 24, ô F24=`Cawling_2`).
- **Liên kết tính toán tổng hợp (Rollup Links)**:
  - Dòng 20 (ở c007) có công thức `=SUM(D23)` trỏ xuống dòng 23.
  - Dòng 24 có công thức `=SUM(D27:D42)` trỏ xuống phạm vi 16 task con phía dưới.
- **Vùng dữ liệu tra cứu liên kết (`VLOOKUP`)**:
  - Tra cứu ngày bắt đầu từ cột 8 trong `$A$5:$H$1074`.
  - Tra cứu thời lượng Duration từ cột 10 trong `$A$5:$J$1074`.
  - Tra cứu mã màu tiến độ từ cột 13 trong `$A$13:$M$1008`.
- **Chuyển tiếp giữa các phần chia nhỏ**:
  - Nối tiếp phần 3/31 (`T03-c007`) tại ô M21 và dải Gantt Chart N21:BU21 của task `Cawling_3-3.1`.
  - Chuyển tiếp sang phần 5/31 (`T03-c009`) tại các cột từ AB24 đến BU24 của task `Cawling_4`.

---

### sheet WBS_Planning phần 5/31
- Liên kết sang sheet `PJT_Definition`: Ô H25, H26, H27 tham chiếu trực tiếp đến `PJT_Definition!$B$3` để lấy ngày bắt đầu toàn dự án khi công việc không có tiền nhiệm.
- Liên kết nội bộ trong sheet `WBS_Planning`:
  - Vùng dữ liệu `$A$5:$H$1074` (tra cứu ngày bắt đầu của Predecessor ở cột H).
  - Vùng dữ liệu `$A$5:$J$1074` (tra cứu thời lượng ngày làm việc của Predecessor ở cột J).
  - Vùng dữ liệu `$A$13:$M$1008` (tra cứu giá trị cột M của Predecessor).
  - Task `WBS_1.4.1` trỏ Predecessor đến task `Cawling_3-3.2` (thuộc các phần trước của WBS).
  - Task `WBS_1.4.2` trỏ Predecessor đến task `WBS_1.4.1`.
  - Task dòng 27 `Cawling_4-4.1` tiếp tục nội dung sang phần c010.
- Hyperlink ngoài: Ô C14 chứa link tài liệu AWS Auto Scaling SQS Queue: `https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-using-sqs-queue.html`.

### sheet WBS_Planning phần 6/31
- Liên kết sang sheet `PJT_Definition`: Ô H28, H29, H30 tham chiếu trực tiếp đến `PJT_Definition!$B$3` để lấy ngày bắt đầu dự án chung khi công việc không có tiền nhiệm.
- Liên kết nội bộ trong sheet `WBS_Planning`:
  - Vùng dữ liệu `$A$5:$H$1074` (tra cứu ngày bắt đầu của Predecessor ở cột H).
  - Vùng dữ liệu `$A$5:$J$1074` (tra cứu thời lượng ngày làm việc của Predecessor ở cột J).
  - Vùng dữ liệu `$A$13:$M$1008` (tra cứu giá trị cột M của Predecessor).
  - Chuỗi phụ thuộc liên hoàn giữa các task:
    - Task `WBS_1.4.3` trỏ Predecessor sang `WBS_1.4.2` (thuộc phần c009).
    - Task `WBS_1.4.4` trỏ Predecessor sang `WBS_1.4.3`.
    - Task `WBS_1.4.5` trỏ Predecessor sang `WBS_1.4.4`.
  - Dòng 27 tiếp nối các cột AG27:BU27 từ phần c009.
  - Dòng 30 bị ngắt tại cột T30, phần còn lại từ U30 trở đi tiếp tục ở phần c011.
- Hyperlink ngoài: Ô C14 chứa link tài liệu AWS Auto Scaling SQS Queue: `https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-using-sqs-queue.html`.

### sheet WBS_Planning phần 7/31
- Liên kết sang sheet `PJT_Definition`: Ô H31, H32, H33 tham chiếu trực tiếp đến `PJT_Definition!$B$3` để lấy ngày bắt đầu dự án chung khi công việc không có tiền nhiệm (`ISBLANK(F...)`).
- Liên kết nội bộ trong sheet `WBS_Planning`:
  - Dòng 30 tiếp nối các cột timeline U30:BU30 từ phần c010 (thuộc task `WBS_1.4.5`).
  - Task `WBS_1.4.5.1` (dòng 31) liên kết tiền nhiệm (`Predecessor` tại F31) trỏ về task `WBS_1.4.5` (dòng 30 thuộc phần c010).
  - Vùng dữ liệu `$A$5:$H$1074` (tra cứu ngày bắt đầu của Predecessor ở cột H).
  - Vùng dữ liệu `$A$5:$J$1074` (tra cứu thời lượng ngày làm việc của Predecessor ở cột J).
  - Vùng dữ liệu `$A$13:$M$1008` (tra cứu giá trị cột M của Predecessor).
  - Dòng 33 bị ngắt tại cột AA33, phần timeline còn lại từ cột AB33 đến BU33 tiếp tục ở phần c012.
- Hyperlink ngoài: Ô C14 chứa link tài liệu AWS Auto Scaling SQS Queue: `https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-using-sqs-queue.html`.

### sheet WBS_Planning phần 8/31
- Liên kết sang sheet `PJT_Definition`: Ô H34 tham chiếu trực tiếp đến `PJT_Definition!$B$3` khi không có tiền nhiệm (`ISBLANK(F34)`).
- Liên kết nội bộ trong sheet `WBS_Planning`:
  - Dòng 33 tiếp nối các cột timeline AB33:BU33 từ phần c011 (thuộc task/nhóm `Cawling_4-4.2`).
  - Cả hai task `WBS_1.4.5.2` (dòng 35) và `WBS_1.4.5.2.1` (dòng 36) đều có Predecessor trỏ đến mã `Cawling_6-6.1.3` (nằm ở vị trí khác trong sheet WBS_Planning).
  - Vùng dữ liệu `$A$5:$H$1074` (tra cứu ngày bắt đầu của Predecessor ở cột H).
  - Vùng dữ liệu `$A$5:$J$1074` (tra cứu thời lượng ngày làm việc của Predecessor ở cột J).
  - Vùng dữ liệu `$A$13:$M$1008` (tra cứu giá trị cột M của Predecessor).
  - Dòng 36 bị ngắt tại cột Y36, phần timeline còn lại từ cột Z36 đến BU36 tiếp tục ở phần c013.
- Hyperlink ngoài: Ô C14 chứa link tài liệu AWS Auto Scaling SQS Queue: `https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-using-sqs-queue.html`.

### hình của sheet WBS_Planning (1-3)
- Liên kết với sheet `WBS_Planning`: Các mã WBS `4.3`, `4.4`, `4.5.1`, `4.5.2.1`, `4.5.2.2` liên kết trực tiếp với các dòng công việc tương ứng trong bảng kế hoạch WBS của sheet `WBS_Planning` để ước lượng nỗ lực (Effort/Manday) và phân bổ nhân sự.
- Liên kết với sheet `Component_Detail_Design`: Khối thư viện `<<Library>> html_ai_analyze` và các module `Result Manager`, `Call Virtual Web` liên kết với tài liệu thiết kế chi tiết thành phần hệ thống.
- Liên kết giữa các phiên bản thiết kế (Version Evolution Link):
  - Hình 1 là bản thiết kế luồng xử lý dữ liệu tổng quan (Level 1 Flow).
  - Hình 2 ánh xạ cụ thể mã công việc WBS và chuẩn hóa cấu trúc tin nhắn truyền thông liên tiến trình (IPC / Message Queue).
  - Hình 3 hoàn thiện hạ tầng quản lý tài nguyên chuyên sâu (Trình duyệt, Kịch bản hành vi, Bộ công nhân).

---

## Chỗ chưa rõ

### sheet WBS_Planning phần 1/31
- **Chỗ không xem được hình**: Phần này không có ảnh đính kèm (theo ghi nhận của file nguồn). Sheet gốc có 3 ảnh nhúng nhưng nằm ở các phần khác của sheet `WBS_Planning`.
- **Chỗ chưa kiểm chứng**:
  - Các công thức mảng tại hàng 10 (các ô N10, S10, X10, AC10, AH10, AM10, AR10, AW10, BB10, BG10, BL10, BQ10): File trích xuất ghi nhận đối tượng mảng openpyxl `<openpyxl.worksheet.formula.ArrayFormula object...>`, chưa rõ nội dung công thức mảng cụ thể bên trong các ô này hiển thị nhãn tuần (ví dụ `W01`, `W02` hay khoảng ngày) như thế nào.
  - Lỗi chính tả nguyên bản trong tài liệu gốc:
    - Ô A2: Viết là `"Trong phạm vị"` (lỗi chính tả của "Trong phạm vi").
    - Ô A13: Viết là `"Cawling_1"` (lỗi chính tả của "Crawling_1").
  - Phạm vi dòng 13 bị phân tách: Hàng 13 bị chia đôi giữa phần 1/31 (kết thúc tại BL13) và phần 2/31 (bắt đầu từ BM13).
  - Vùng dữ liệu toàn sheet rất lớn (`A1:DA1022` với 55 ô gộp và 6581 ô có giá trị), phần c005 chỉ bao quát các dòng định nghĩa khung sườn từ 1 đến 13.

### sheet WBS_Planning phần 2/31
- **Chỗ không xem được hình**: Phần này không có ảnh đính kèm (theo ghi nhận của file nguồn).
- **Chỗ chưa kiểm chứng**:
  - Dòng 15 trống tên task và số liệu: Dòng 15 chỉ chứa sẵn công thức tại E15 (`=D15/6.4`) và J15 (`=E15`), trong khi các ô A15, B15, D15, H15, I15 đều trống; chưa kiểm chứng được đây là dòng placeholder dự phòng hay là task con đã bị xóa bớt trong quá trình lập kế hoạch (dù dòng 13 vẫn tính `=SUM(D14:D15)`).
  - Task `Cawling_2` (dòng 16) có công thức `=SUM(D17:D18)` nhưng trong phần trích c006 chỉ mới xuất hiện dòng 17; dòng 18 nằm ở phần tiếp theo c007 nên chưa kiểm chứng được toàn bộ các task con của `Cawling_2`.
  - Các lỗi chính tả và ngữ pháp kỹ thuật trong văn bản gốc:
    - Ô A14, A16, A17 viết là `"Cawling"` (lỗi chính tả của từ `Crawling`).
    - Ô B14: `"Cài thiện"` (Cải thiện), `"consummer"` (consumer), `"llượng"` (lượng), `"trành lỗi botlennake"` (tránh lỗi bottleneck).
    - Ô C14: `"chúng tâ muốn"` (chúng ta muốn).
    - Ô B17: `"html_ai_analize"` (lỗi chính tả của `html_ai_analyze`).
  - Dòng 17 mới trích xuất đến cột BR17 (`BR17: =IF(...)`), các cột từ BS17 đến BU17 chưa xuất hiện trong phần 2/31 này mà chuyển tiếp sang phần 3/31 (c007).

### sheet WBS_Planning phần 3/31
- **Chỗ không xem được hình**: Phần này không có ảnh đính kèm (theo ghi nhận của file nguồn).
- **Chỗ chưa kiểm chứng**:
  1. *Bất thường về mã Task ID tại dòng 20 (`A20`)*: Ô A20 đặt mã là `Cawling_2`, trùng hoàn toàn với mã tại ô A16 (`Cawling_2` — Solution Design). Tuy nhiên, task dòng 20 có tên là `Setup environment`, tiền nhiệm trỏ tới `Cawling_2` (F20=`Cawling_2`), và ngay sau đó dòng 21 là `Cawling_3-3.1`. Chưa kiểm chứng được đây là lỗi gõ nhầm mã (đáng lẽ phải là `Cawling_3`) hay là thiết kế cố ý tạo một phase phụ `Cawling_2`.
  2. *Bất thường trong công thức tính tổng của `Cawling_2` dòng 16 đối chiếu dòng 19*: Tại phần 2/31 (c006), ô D16 có công thức `=SUM(D17:D18)` chỉ cộng 2 dòng con 17 và 18. Tuy nhiên dòng 19 tại phần này lại là `Cawling_2-2.3` (WBS_3: hiệu chỉnh, nâng cấp crawl data...). Như vậy giờ công của task con dòng 19 (6.4 MH) đang bị bỏ sót, không được cộng dồn vào task cha D16; chưa kiểm chứng được đây là do người lập kế hoạch thêm dòng 19 sau mà quên cập nhật công thức SUM ở D16, hay dòng 19 thuộc nhóm khác.
  3. *Bất thường trong công thức tính tổng tại dòng 20 (`D20`)*: Ô D20 có công thức `=SUM(D23)`, chỉ tham chiếu đến ô D23, trong khi các dòng 21 và 22 là các task con cụ thể (`Cawling_3-3.1` và `Cawling_3-3.2`). Cần đối chiếu với phần 4/31 (c008) để xem dòng 23 thực chất chứa dữ liệu gì.
  4. *Phân chia dữ liệu task dòng 21 (`Cawling_3-3.1`)*: Dữ liệu của dòng 21 bị chia cắt giữa phần 3/31 (c007, chứa các cột A đến J) và phần 4/31 (c008, chứa cột M và dải Gantt N..BU).
  5. *Lỗi chính tả nguyên bản trong tài liệu*:
     - Từ `"Cawling"` xuất hiện xuyên suốt tại các mã A18, A19, A20, A21, F18, F19, F20 (lỗi chính tả của `Crawling`).
     - Ô B19 có khoảng trắng đặt sai vị trí trước dấu phẩy: `"hiệu chỉnh ,nâng cấp"`.

### sheet WBS_Planning phần 4/31
- **Chỗ không xem được hình**: Phần này không có ảnh đính kèm (theo ghi nhận của file nguồn).
- **Chỗ chưa kiểm chứng**:
  1. *Nguy cơ xung đột tham chiếu tiền nhiệm do trùng mã `Cawling_2` (ô F24)*: Ô F24 đặt tiền nhiệm là `Cawling_2`. Tuy nhiên trong bảng tính tồn tại hai dòng có mã `Cawling_2`: dòng 16 (`Solution Design`) và dòng 20 (`Setup environment`). Hàm `VLOOKUP(F24, $A$5:$H$1074, 8, false)` trong Excel sẽ luôn trả về kết quả của dòng đầu tiên khớp điều kiện từ trên xuống (tức dòng 16). Do đó, ngày bắt đầu của task `Development` (dòng 24) sẽ được tính theo ngày hoàn thành của `Solution Design` (dòng 16), hoàn toàn bỏ qua thời gian thực hiện của task `Setup environment` (dòng 20) và các task chuẩn bị cục bộ dòng 21, 22. Chưa kiểm chứng được đây là thiết kế phát triển song song có chủ đích hay là lỗi sai sót khi đặt trùng mã Task ID.
  2. *Bất thường về dòng 23 đối chiếu công thức ô D20*: Tại dòng 20 (c007), ô D20 tính tổng `=SUM(D23)`. Tuy nhiên tại dòng 23, các ô dữ liệu (A23, B23, D23) đều để trống và chỉ có sẵn các công thức mẫu. Trong khi đó, các task thực tế là dòng 21 (`Cawling_3-3.1`) và dòng 22 (`Cawling_3-3.2`) lại không nằm trong phạm vi tính của D20 hay bất kỳ task tổng hợp nào. Chưa kiểm chứng được dòng 23 là dòng dự phòng chưa dùng đến hay cấu trúc phân rã công việc đã bị xóa bớt task.
  3. *Khoảng trống dữ liệu giữa dòng 24 và dòng 27*: Công thức tại D24 là `=SUM(D27:D42)`, bắt đầu từ dòng 27. Hiện chưa kiểm chứng được nội dung của hai dòng 25 và 26 (liệu có phải là tiêu đề nhóm, dòng trống hay task khác) do dữ liệu dừng lại ở dòng 24.
  4. *Dữ liệu dòng 24 bị ngắt ngang*: Dải công thức Gantt Chart của dòng 24 mới xuất hiện từ N24 đến AA24, phần còn lại (AB24 đến BU24) chuyển tiếp sang phần 5/31 (c009).
  5. *Lỗi chính tả nguyên bản*: Từ `"Cawling"` xuất hiện tại các mã A22, A24, F22, F24 (lỗi chính tả của `Crawling`).

### sheet WBS_Planning phần 5/31
- Không xem được hình: Không có ảnh đi kèm trong phần c009 (`(không có ảnh)`).
- Dòng 24: Chỉ có các cột timeline từ AB24 đến BU24, các cột từ A24 đến AA24 (mã task, tên task, mô tả, ngày bắt đầu...) nằm ở file c008, chưa kiểm chứng được thông tin đầy đủ của task dòng 24 nếu chỉ đọc c009.
- Dòng 27: Chỉ có các cột A27, B27, C27, E27, H27, I27, J27, M27 và timeline N27:AF27. Các cột D27 (Effort), F27 (Predecessor), G27 (Assignee) bị khuyết trong trích đoạn này; các cột timeline từ AG27:BU27 nằm ở file c010 (chưa kiểm chứng trọn vẹn thông tin dòng 27 nếu đứng độc lập ở c009).
- Định mức 6.4: Công thức `=D25/6.4` phản ánh 1 Man-day = 6.4 giờ làm việc chuẩn; tuy nhiên chưa có thuyết minh cụ thể lý do chọn hệ số 6.4 thay vì 8.0 giờ tiêu chuẩn thông thường (chưa kiểm chứng tài liệu quy định định mức dự án).
- Lỗi chính tả nguyên bản trong file gốc: `Stragery` (ô C25), `Poxy` (ô B27), `Cawling_3-3.2` và `Cawling_4-4.1` (ô F25, A27); giữ nguyên văn theo tài liệu gốc.

### sheet WBS_Planning phần 6/31
- Không xem được hình: Không có ảnh đi kèm trong phần c010 (`(không có ảnh)`).
- Dòng 27: Chỉ có các cột timeline từ AG27 đến BU27, các cột A27:AF27 nằm ở phần c009 trước đó.
- Dòng 30:
  - Cột D30 (Effort) bị để trống trong trích đoạn này, dẫn đến công thức `=D30/6.4` tại ô E30 chưa có giá trị đầu vào cụ thể (chưa kiểm chứng giá trị D30).
  - Dòng 30 bị ngắt tại cột T30, các cột timeline từ U30 đến BU30 nằm ở phần c011 tiếp theo.
- Cột L (Status) cho các dòng 28, 29, 30: Không xuất hiện trong trích đoạn (để trống hoặc chưa cập nhật trạng thái).
- Lỗi chính tả nguyên bản trong file gốc: `rủii ro`, `refeences code`, `trung lặp` (ô C30); giữ nguyên văn bản gốc.

### sheet WBS_Planning phần 7/31
- Không xem được hình: Không có ảnh đi kèm trong phần c011 (`(không có ảnh)`).
- Dòng 30: Chỉ có các cột timeline từ U30 đến BU30, các cột A30:T30 nằm ở phần c010 trước đó.
- Dòng 32:
  - Hoàn toàn không có dữ liệu tại các cột A, B, C, D, F, G (để trống), chỉ có các công thức tại E32, H32, I32, J32, M32, N32:BU32 được kéo sao chép công thức (fill down); chưa kiểm chứng được đây là dòng phân cách giao diện hay dòng chờ nhập liệu bị bỏ quên.
- Dòng 33 (`Cawling_4-4.2`):
  - Cột D33 (Effort), F33 (Predecessor), G33 (Assignee) để trống trong trích đoạn này, dẫn đến công thức tính `=D33/6.4` tại E33 chưa có số giờ đầu vào (chưa kiểm chứng giá trị).
  - Do F33 trống, công thức H33 mặc định trỏ về ngày khởi tạo của dự án tại `PJT_Definition!$B$3`.
  - Cột mã A33 mang tiền tố `Cawling_4-4.2` thay vì cấu trúc `WBS_...`, chưa kiểm chứng được đây là một milestone, nhóm chức năng, hay task thông thường.
  - Dòng 33 bị ngắt tại cột AA33, các cột timeline từ AB33 đến BU33 nằm ở phần c012 tiếp theo.
- Lỗi chính tả nguyên bản trong file gốc: `HTML analize`, `rủii ro`, `Crawl Data sử dung`, `rành riêng`, `Cawling`; giữ nguyên văn bản gốc.

### sheet WBS_Planning phần 8/31
- Không xem được hình: Không có ảnh đi kèm trong phần c012 (`(không có ảnh)`).
- Dòng 33: Chỉ có các cột timeline từ AB33 đến BU33, các cột A33:AA33 nằm ở phần c011 trước đó.
- Dòng 34 (`WBS_1`):
  - Cột C34 (Description), D34 (Effort), F34 (Predecessor), G34 (Assignee) để trống trong trích đoạn này.
  - Do D34 trống, công thức tính Man-day tại E34 chưa có giá trị số giờ đầu vào (chưa kiểm chứng giá trị).
- Dòng 35 và dòng 36:
  - Cột G35, G36 (Assignee) để trống trong trích đoạn này (chưa kiểm chứng người thực hiện).
  - Mã tiền nhiệm tại F35 và F36 là `Cawling_6-6.1.3`, chưa xuất hiện trong các dòng 1 đến 36 đã duyệt (chưa kiểm chứng vị trí và nội dung của task này trong sheet).
- Dòng 36: Bị ngắt tại cột Y36, các cột timeline từ Z36 đến BU36 nằm ở phần c013 tiếp theo.
- Lỗi chính tả nguyên bản trong file gốc: `Craw sử dụng Virtual Web`, `refeences code`, `Cawling_6-6.1.3`; giữ nguyên văn bản gốc.

### hình của sheet WBS_Planning (1-3)
- Đã mở và xem rõ ràng toàn bộ 3 ảnh: `WBS_Planning_01.jpg`, `WBS_Planning_02.jpg`, `WBS_Planning_03.jpg`.
- Các điểm lỗi chính tả hoặc ký hiệu chưa chuẩn xác nguyên văn từ tài liệu gốc:
  - Lỗi chính tả tiếng Anh trong các sơ đồ:
    - Hình 1, 2, 3: `Scaper Anything` (thiếu chữ 'r' trong Scraper).
    - Hình 1, 2, 3: `Comsumer/Job Processing crawl data` (viết chữ 'm' thay vì 'n' trong Consumer).
    - Hình 1: `Pooling redis` (dùng chữ Pooling thay vì Polling, đến hình 2 và 3 đã đổi lại thành `Polling redis`).
    - Hình 1: `Is succes` (thiếu chữ 's' ở cuối).
    - Hình 2, 3: `Has struture?` (thiếu chữ 'c' trong structure).
    - Hình 3: `User FingerPrinter` (dùng danh từ FingerPrinter thay vì Fingerprint).
  - Ký hiệu sơ đồ: Biểu tượng hàng đợi màu vàng 3 vạch đứng tương đương RabbitMQ hoặc Kafka, nhưng trong hình không ghi rõ tên sản phẩm Message Queue cụ thể nào.
