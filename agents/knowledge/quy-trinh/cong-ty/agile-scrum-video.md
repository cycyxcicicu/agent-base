---
id: Design:cong-ty-video-agile-scrum
kind: Design
title: Đào tạo nội bộ về Agile và Scrum (từ video)
owner_role: lead
keywords: agile, scrum, sprint, product owner, scrum master, development team, product backlog, sprint backlog, user story, planning poker, use case point, burndown chart, kanban, pomodoro, pareto, daily standup, sprint review, retrospective, refactoring, tdd
summary: Tóm tắt đào tạo nội bộ về Agile/Scrum từ phụ đề video (1 giờ 26 phút): bối cảnh chuyển từ CMMI sang Agile, 3 vai trò, quy trình Sprint, quy tắc 8/80, Planning Poker, Use Case Point trên Excel, Burndown Chart, Kanban, Pomodoro, Pareto 80/20, kiểm thử sớm và đối chiếu tài liệu công ty.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-release-train-sdlc
  - type: related_to
    target: Design:cong-ty-ground-rules-agile-team
  - type: related_to
    target: Design:cong-ty-quan-ly-du-an
  - type: related_to
    target: Design:cong-ty-user-story-viet-va-dem
---

> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

## 1. Chủ đề và đối tượng
- **Chủ đề:** Lý thuyết, lịch sử và cách áp dụng Agile/Scrum tại công ty: so sánh Waterfall/CMMI, 3 vai trò, quy trình Sprint, User Story, ước lượng (Planning Poker, Use Case Point trên Excel), Burndown Chart, Kanban, Pomodoro, Pareto 80/20, kiểm thử sớm và tái cấu trúc mã `[0:00]`–`[0:52]`.
- **Đối tượng:** Thành viên dự án phần mềm (dev, tester, PM, trưởng nhóm kỹ thuật) `[0:44]`, `[3:47]`, `[19:15]`, `[25:23]`.

## 2. Các phần của video
- `[0:00]` Bối cảnh chuyển từ CMMI sang Agile, độ phức tạp dự án.
- `[2:48]` Lịch sử Agile/Scrum, tiến trình thực nghiệm, nợ kỹ thuật.
- `[7:22]` So sánh Waterfall và Sprint; tỷ lệ thành công dự án.
- `[11:23]` 4 giá trị cốt lõi Tuyên ngôn Agile.
- `[13:38]` Khung Scrum: 3 trụ cột (Minh bạch, Thanh tra, Thích nghi).
- `[18:24]` 3 vai trò Scrum (PO, SM, nhóm) và cách ra quyết định.
- `[28:49]` Quy trình Sprint, quy tắc 8/80, độ dài Sprint, 3 câu hỏi tiến độ.
- `[32:20]` Viết User Story và Backlog Grooming.
- `[34:49]` Planning Poker (Fibonacci) và hạn chế giữa các nhóm.
- `[38:51]` Thực hành tách Backlog và chấm UCP trên Excel.
- `[57:23]` Burndown Chart, Kanban Board và định nghĩa hoàn thành.
- `[1:04:38]` Các buổi họp Scrum, Parkinson, Pomodoro, hiệu suất 80%.
- `[1:17:40]` Pareto 80/20, kiểm thử sớm (CI, TDD/ATDD/BDD), chi phí lỗi.
- `[1:21:56]` Refactoring và văn hóa trao đổi nhóm.

## 3. Quy tắc, quy trình và bước làm (theo thứ tự trình bày)
1. **Tiến trình thực nghiệm:** Tri thức đến từ kinh nghiệm; làm lặp, tăng trưởng để dự đoán tốt, kiểm soát rủi ro, trả dần nợ kỹ thuật `[4:20]`–`[6:50]`.
2. **Vòng lặp Sprint:** Thay cho Waterfall tuần tự, mỗi Sprint là vòng đời thu nhỏ đủ bước: yêu cầu → phân tích → kế hoạch → thiết kế → code → test → bàn giao, xác nhận với khách hàng `[7:31]`–`[10:12]`.
3. **4 giá trị Agile:** Vế trái quan trọng hơn vế phải (vẫn giữ deadline, chi phí, kế hoạch): cá nhân & tương tác > quy trình & công cụ; phần mềm chạy được > tài liệu đầy đủ; cộng tác khách hàng > đàm phán hợp đồng; phản hồi thay đổi > bám kế hoạch `[11:32]`–`[13:12]`.
4. **3 trụ cột Scrum:** *Minh bạch* (thông tin, thiết kế, issue dùng chung) `[14:27]`; *Thanh tra* (kiểm tra tại mốc để phát hiện bất thường sớm) `[14:51]`; *Thích nghi* (thấy sai lệch là điều chỉnh ngay) `[15:31]`.
5. **3 vai trò và ra quyết định:**
   - *PO:* 1 người, quản lý/ưu tiên Product Backlog, tối ưu giá trị, duyệt/từ chối kết quả `[18:24]`–`[19:46]`.
   - *SM:* Phục vụ PO, nhóm, tổ chức; gỡ vướng mắc, huấn luyện Scrum; không phải PM ép tiến độ hay kiến trúc sư trưởng `[20:01]`–`[23:08]`; lắng nghe cả cảm nhận để dừng kiểm tra kịp thời `[23:25]`–`[24:45]`.
   - *Development Team:* Tự quản, liên chức năng (dev, tester), 3–9 người, cố định trong Sprint `[25:06]`–`[27:46]`.
   - *Ra quyết định:* Đồng thuận (100%), bỏ phiếu (quá bán), hoặc người chịu trách nhiệm cuối cùng chốt phương án an toàn nhất `[27:54]`–`[28:49]`.
6. **Quy trình Sprint & quy tắc 8/80:**
   - PO gặp khách hàng lập Product Backlog → đầu Sprint chọn Sprint Backlog, ước lượng → chạy Sprint cố định (1–2 tuần, tối đa 4 tuần) → cập nhật hằng ngày, refine backlog → cuối Sprint bàn giao, Review và Retrospective `[17:08]`, `[28:58]`–`[31:19]`.
   - *Quy tắc 8/80:* Gói việc/báo cáo ≤ 80 giờ; mỗi task ≤ 8 giờ (việc 2–3 ngày tách sub-task ≤ 8 giờ) `[30:09]`–`[30:57]`.
   - *3 câu hỏi tiến độ:* Đã dùng bao nhiêu, còn lại bao nhiêu, cần bao lâu nữa để xong (trọng tâm là thời gian còn lại) `[31:35]`–`[32:20]`.
7. **User Story & Grooming:** Viết theo góc nhìn người dùng (*"tôi là ai, muốn làm gì, để giải quyết gì"*), không nhồi kỹ thuật; gắn tiêu chí kiểm thử; họp Grooming làm rõ, ưu tiên, tách Epic `[32:51]`–`[34:49]`.
8. **Ước lượng:**
   - *Planning Poker:* Chọn 1 story mốc 1 điểm; chọn điểm Fibonacci (`1/2, 1, 2, 3, 5, 8, 13...`). Chênh lớn thì người thấp nhất/cao nhất giải thích rồi chọn lại đến khi hội tụ `[34:56]`–`[36:35]`.
   - *UCP trên Excel:* Tách việc từ thiết kế, kiến trúc, biểu mẫu; chấm 4 yếu tố (tương tác, quy tắc nghiệp vụ, thao tác dữ liệu, tác nhân) + hệ số môi trường/team `[40:16]`–`[52:48]`. Có 3 chế độ: Point, giờ, hoặc ước lượng Point rồi theo dõi giờ thực tế `[53:50]`–`[54:45]`.
   - *Khóa phạm vi:* Không đổi yêu cầu giữa Sprint; nếu buộc đổi, PO/SM bảo vệ team hoặc chốt lại `[55:46]`–`[56:54]`, `[1:02:57]`–`[1:03:34]`.
9. **Theo dõi tiến độ & DoD:**
   - Đầu Sprint phân tích, gán task, SM duyệt `[58:21]`–`[59:05]`. Cuối ngày cập nhật giờ/điểm còn lại vẽ Burndown Chart (đường thực tế dưới đường kế hoạch là nhanh hơn dự kiến) `[59:05]`–`[1:00:09]`.
   - Kanban Board gồm `To Do`, `Doing`, `Done`, `Unplanned` (việc phát sinh) `[1:01:34]`–`[1:02:20]`.
   - Chỉ tính `Done` khi đã test lại, cập nhật thiết kế chi tiết và test case `[1:03:41]`–`[1:04:21]`.
10. **Họp Scrum & hiệu suất:**
    - Chia nhỏ task theo ngày để tránh định luật Parkinson `[1:05:46]`–`[1:06:22]`.
    - Pomodoro: 25 phút làm / 5 phút nghỉ; sau 4 lần nghỉ 15–30 phút `[1:06:22]`–`[1:09:17]`.
    - Hiệu suất tối đa 8 giờ/ngày là `80%` (`6,4 giờ`); báo quản lý nhân hệ số `1,2` `[1:06:54]`–`[1:08:35]`.
    - *Daily Standup:* 5–15 phút (`0,25 giờ`), đứng họp, 3 câu hỏi (đã làm, sẽ làm, khó khăn), nói cho cả nhóm nghe; vướng mắc ghi Issue/Risk Log `[1:04:45]`, `[1:09:42]`–`[1:13:32]`.
    - *Sprint Review:* Demo phần mềm chạy được, kiểm thử chấp nhận, dự báo ngày xong theo vận tốc `[1:14:06]`–`[1:15:34]`.
    - *Retrospective:* Không phê bình cá nhân; chỉ hỏi *(1) Cái gì làm tốt? (2) Cái gì cần cải thiện?* `[17:42]`, `[1:15:34]`–`[1:16:14]`.
11. **Pareto 80/20, kiểm thử sớm & Refactoring:** Ưu tiên 20% tính năng lõi `[1:17:49]`–`[1:19:11]`; làm cặp, review code, CI, TDD/ATDD/BDD bắt lỗi sớm `[1:19:11]`–`[1:21:10]`; tái cấu trúc bỏ mã trùng lặp `[1:22:06]`–`[1:23:57]`.

## 4. Thuật ngữ và định nghĩa người giảng dùng
- **Tiến trình thực nghiệm:** Học từ kinh nghiệm, kiểm tra và điều chỉnh từng bước `[4:29]`–`[4:45]`.
- **Nợ kỹ thuật:** Phần việc/thiết kế chưa hoàn chỉnh tích tụ, trả dần qua vòng lặp `[6:34]`–`[6:50]`.
- **Sprint:** Vòng lặp cố định (1–4 tuần) đủ phân tích, thiết kế, code, test, bàn giao `[9:06]`–`[9:30]`.
- **Product / Sprint Backlog:** Danh sách yêu cầu toàn sản phẩm / việc cam kết trong Sprint `[28:58]`–`[29:23]`.
- **Epic:** Story quá lớn kéo dài nhiều Sprint, cần tách nhỏ `[34:16]`–`[34:25]`.
- **Burndown Chart:** Biểu đồ so sánh việc còn lại thực tế với đường kế hoạch `[59:05]`–`[59:21]`.
- **Kanban Board:** Bảng `To Do`, `Doing`, `Done`, `Unplanned` `[1:01:34]`–`[1:02:20]`.
- **Định luật Parkinson:** Công việc tự giãn chiếm hết thời gian được giao `[1:05:46]`–`[1:06:13]`.

## 5. Ví dụ và con số cụ thể
- Lịch sử & quy mô: số liệu `2010` `[1:12]`; bài báo Scrum `1986` `[3:14]`; `12` nguyên tắc `[3:30]`; dự án > `500 triệu USD` `[4:20]`.
- Thống kê `2017`: Agile `42%` thành công, `49%` đổi yêu cầu, `9%` thất bại `[10:20]`–`[10:37]`.
- Nhóm `3–9` người `[26:54]`; Sprint `1–2 tuần` (tối đa `4 tuần` / `30 ngày`) `[17:08]`, `[30:09]`–`[31:19]`; quy tắc `8/80` (`≤ 80 giờ` gói việc, `≤ 8 giờ` mỗi task) `[30:09]`–`[30:57]`.
- Ví dụ UCP nhập liệu: tuổi `> 18`, nữ, có CMND, hộ khẩu Hà Nội → `4` quy tắc `[46:41]`–`[47:03]`.
- Ví dụ Burndown: `189 point` / `2 tuần` `[58:29]`; `50 point`, ngày 1 còn `48 point` `[1:17:07]`.
- Dồn lỗi cuối tháng khi bỏ qua cập nhật thiết kế/test: sửa `100–300` lỗi/case `[1:04:29]`.
- Pomodoro `25/5` (nghỉ `15–30 phút` sau 4 lần; Shakespeare tập trung ~`35 phút`) `[1:06:30]`–`[1:09:17]`.
- Hiệu suất `80%` trên `8 giờ/ngày` (`6,4 giờ`); ước lượng `10 giờ` báo `12 giờ` (hệ số `1,2`) `[1:06:54]`–`[1:08:12]`.
- Daily `5–15 phút` (`0,25 giờ`) `[1:04:45]`, `[1:12:02]`; họp Issue Log `≤ 40 phút` `[1:13:32]`.
- Pareto `80/20` `[1:17:49]`; Refactoring rút code `200` dòng xuống ngắn gọn hơn `[1:23:16]`–`[1:23:22]`.

## 6. Công cụ nhắc tới và cách dùng
- **Excel nội bộ (Backlog / UCP / Burndown):** Tách task từ thiết kế, chấm UCP (4 yếu tố + hệ số), chọn chế độ Point/Giờ/Kết hợp, điền giờ còn lại hằng ngày vẽ Burndown Chart và tính `0,25 giờ/ngày` cho Daily `[38:57]`–`[40:07]`, `[53:50]`–`[54:45]`, `[59:05]`–`[1:00:24]`, `[1:11:33]`–`[1:12:02]`.
- **Kanban vật lý (giấy/sticky note):** Dán tường theo `To Do`, `Doing`, `Done`, `Unplanned`; đứng quanh bảng họp Daily `[1:01:34]`–`[1:02:57]`, `[1:10:47]`–`[1:11:10]`.
- **Issue / Risk Log:** Ghi vướng mắc từ Daily xử lý ngoài buổi họp `[1:13:15]`–`[1:13:32]`.
- **CI & máy chủ kiểm thử:** Chạy test tự động liên tục khi có thay đổi mã `[1:19:38]`–`[1:20:02]`.

## 7. Lưu ý và lỗi thường gặp
- Nghĩ Agile là bỏ tài liệu, bỏ kế hoạch hoặc cắt nhân sự `[3:47]`, `[11:00]`–`[12:11]`.
- Đổi yêu cầu giữa Sprint `[55:46]`–`[56:54]`, `[1:02:57]`–`[1:03:34]`.
- Báo `Done` khi mới code xong, bỏ qua test lại và cập nhật thiết kế/test case `[1:03:41]`–`[1:04:38]`.
- Làm màn hình dễ trước, đẩy `20%` nghiệp vụ lõi ra cuối `[1:18:19]`–`[1:18:52]`.
- So sánh Story Point giữa hai nhóm khác trình độ `[36:51]`–`[37:51]`.
- Daily thành báo cáo riêng cho PM; Retrospective thành phê bình cá nhân `[17:51]`, `[1:09:58]`.
- Nhóm quá yên tĩnh, thiếu trao đổi, làm theo cảm tính `[1:24:37]`–`[1:25:32]`.
- Sửa lỗi kiểu "viết một ít - sửa một ít" tạo mã trùng lặp `[1:22:06]`–`[1:22:44]`.

## 8. Chỗ video nói khác tài liệu/slide công ty
- **Quy tắc 8/80:** Slide (`Design:cong-ty-release-train-sdlc`, slide 5) ghi task `8–80 giờ` (Fibonacci ≤ 34 giờ). Video giải thích gói việc/báo cáo `≤ 80 giờ`, nhưng mỗi task **`≤ 8 giờ`** `[30:09]`–`[30:57]`.
- **Daily Standup:** Slide 22 quy định họp cuối ngày `17:30–18:00` (`30 phút`). Video nêu Daily `5–15 phút` (`0,25 giờ`) `[1:04:45]`, `[1:12:02]`.
- **Ước lượng:** Tài liệu User Story (`Design:cong-ty-user-story-viet-va-dem`) đếm theo `Form/Page × CRUD + hành vi ngoài CRUD` (`≤ 6,4 giờ`). Video dùng Planning Poker và Excel UCP 4 yếu tố kèm hệ số `1,2` `[34:49]`–`[54:45]`, `[1:07:40]`–`[1:08:12]`.
- **Vai trò & im lặng:** Ground Rules (`Design:cong-ty-ground-rules-agile-team`) dùng `EO/FL`, `PO/SA` và "im lặng là đồng ý". Video dùng 3 vai trò Scrum (`PO`, `SM`, `Development Team`), nêu thực tế hay gộp vào Team Lead `[19:15]`, `[20:01]`, và cảnh báo nhóm quá yên tĩnh là có vấn đề `[1:24:37]`–`[1:25:10]`.

## 9. Chỗ nghe không rõ hoặc đoán từ ngữ cảnh
- `[0:07]`–`[0:22]`: `"xe may"` → đoán **CMMI**; `[0:00]` `"dai"`, `"con trai"` → đoán **Agile**.
- `[6:03]`–`[6:12]`: `"58 phần trăm"` → chưa rõ `5–8%` hay `58%`.
- `[7:31]`–`[7:39]`, `[10:37]`: `"What the phone"`, `"Window Phone"` → đoán **Waterfall**; số liệu Waterfall ở `[10:37]`–`[10:45]` (`"159 người trong 14 năm phần trăm"`) bị vỡ chữ.
- `[9:06]`–`[9:24]`, `[14:42]`: `"pin"`, `"win"`, `"spin"`, `"swim"` → đoán **Sprint**.
- `[14:05]`, `[18:24]`–`[23:08]`: `"sang ăn cơm"`, `"sắp cơm"`, `"Starter"`, `"Webmaster"` → đoán **Scrum** / **Scrum Master**.
- `[16:35]`, `[28:58]`: `"alo"`, `"bao lâu"`, `"báo ơn"` → đoán **PO**; `"khóc lóc"`, `"mái tóc"` → **Backlog**.
- `[17:42]`, `[1:05:08]`: `"service will"`, `"đi Ngô"` → đoán **Sprint Review** và **Demo**.
- `[38:09]`–`[38:17]`: `"user dieukonoi"`, `"ukefied"` → đoán **Use Case Point (UCP)**.
- `[59:05]`: `"bơ matcha"` → đoán **Burndown Chart**.
- `[1:05:46]`–`[1:06:13]`: `"bắt Sơn Sơn"`, `"Vạn Xuân"` → đoán **Định luật Parkinson**.
- `[1:06:22]`–`[1:06:46]`: `"Mario bros"`, `"chuồng khác của chuột"` → đoán **Pomodoro**; `[1:09:17]` `"nhắc quên Spears"` → **Shakespeare**.
- `[1:19:21]`–`[1:19:38]`: `"Glucose"`, `"xếp View"`, `"Syria"` → đoán **Pair Programming / Code Review / CI**; `[1:20:46]` `"3D HD"` → **TDD / ATDD / BDD**.
