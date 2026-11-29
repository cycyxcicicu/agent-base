---
id: Design:cong-ty-video-quan-ly-du-an
kind: Design
title: Quy trình quản lý dự án (video đào tạo nội bộ)
owner_role: lead
keywords: quản lý dự án project management kế hoạch WBS tiến độ rủi ro stakeholder scrum jira đường găng critical path video đào tạo
summary: Tóm tắt video đào tạo nội bộ về quy trình quản lý dự án: lập kế hoạch, phân tích stakeholder, ma trận Need-Want, bóc tách WBS và SRS, dung sai ước lượng và kiểm soát tiến độ trên đường găng (Critical Path).
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-quan-ly-du-an
---
> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

## 1. Chủ đề và đối tượng
- **Chủ đề**: Quản lý dự án phần mềm theo PMBOK và thực tế: lập kế hoạch, quản trị stakeholder, bóc tách WBS gắn với SRS, ước lượng và kiểm soát tiến độ qua đường găng (Critical Path / CPM).
- **Đối tượng**: PM, Tech Lead, SA/TA, BA, Dev và QA trong dự án.

## 2. Các phần của video kèm mốc thời gian bắt đầu
- `[0:07]` Khái niệm dự án, hàm 4 tham số và thống kê thất bại phần mềm.
- `[2:50]` Vòng đời 5 giai đoạn và 4 giai đoạn hành động (Chiến lược, Chiến thuật, Hậu cần).
- `[5:09]` 5 nhóm quy trình PMBOK, bẫy Working PM và 10 lĩnh vực tri thức.
- `[10:45]` Bản chất Agile/Scrum qua hàm 4 biến và chi phí thay đổi.
- `[14:28]` Phân tầng PLC (kỹ thuật) vs PMLC (quản lý); đóng dự án.
- `[17:43]` Bảng trắng: Stakeholder, Need-Want, bóc tách Process/Function/Infra; Case study Link Driver .NET.
- `[37:13]` Phân rã WBS (7-10 tầng) sang Jira (4 tầng) và chuẩn tài liệu A4 (<= 4 tầng).
- `[54:47]` Lập kế hoạch: 12 thành tố, họp duyệt, Scope Creep, Bộ tứ Vấn đề - Tầm nhìn - Nhiệm vụ - Mục tiêu.
- `[1:14:36]` Tê liệt phân tích, dung sai ước lượng, sơ đồ mạng PDM và đường găng (Critical Path).

## 3. Quy tắc, quy trình và bước làm theo lời giảng
- `[0:27, 0:44]` **Hàm 4 biến và thất bại phần mềm**: Dự án là hàm $Cost = f(Quality, Time, Scope)$. Standish Group: 17% thành công, 50% đổi mục tiêu, 33% hủy bỏ; 30% chi phí sửa sai. Phê phán lối "Cứ làm rồi sửa", bẫy "Ready... Fire! Aim..." (Bắn trước rồi mới ngắm).
- `[1:35]` **Chu kỳ tiêu cực 8 bước**: Khởi động -> Hưng phấn -> Vỡ mộng -> Hỗn loạn -> Tìm lỗi -> Phạt người vô tội -> Bổ nhiệm người ngoài -> Định nghĩa lại yêu cầu.
- `[2:50, 3:38]` **Vòng đời và 4 giai đoạn hành động**: Vòng đời 5 giai đoạn: Khái niệm -> Định nghĩa -> Kế hoạch -> Thực thi -> Kết thúc. 4 giai đoạn: Xác nhận nhiệm vụ -> Kế hoạch (Chiến lược, Chiến thuật, Hậu cần) -> Thực thi & kiểm soát -> Kết thúc.
- `[4:14, 5:31]` **Kiểm soát và 5 nhóm quy trình**: Bám sát kế hoạch; chệch hướng phải sửa sai hoặc đổi kế hoạch được duyệt. 5 nhóm: Khởi tạo, Kế hoạch, Thực thi, Giám sát & Kiểm soát, Đóng dự án.
- `[6:47, 6:58, 7:55]` **Lập kế hoạch và vai trò PM**: Người làm trực tiếp phải tham gia lập kế hoạch. Bẫy Working PM: PM mải code sẽ quên quản lý. 10 lĩnh vực PMBOK: 4 cốt lõi (Scope, Time, Cost, Quality), 4 hỗ trợ (Resource, Communication, Risk, Procurement), Stakeholder bao quanh, Integration kết nối.
- `[8:39, 9:44, 10:45]` **Scrum và chi phí thay đổi**: Sprint 2 tuần cố định Cost và Time, Quality tối đa -> chỉ Scope co kéo. Murphy: Rủi ro tiềm ẩn chắc chắn xảy ra. Chi phí thay đổi tăng vọt về cuối.
- `[11:10, 11:36]` **Phân tầng PLC vs PMLC và đóng dự án**: Tách biệt PLC (kỹ thuật: Design/Code/Test) và PMLC (quản lý: 5 nhóm); mỗi phase PLC đều chạy đủ 5 nhóm PMLC. Đóng dự án: "Trước khi bắt đầu, hãy học cách kết thúc nó" — dự phòng kịch bản xấu nhất.
- `[12:44, 14:48, 28:08]` **Quy trình phân tích yêu cầu từ Stakeholder**:
  1. Xác định Stakeholder (khách hàng, BOD, dev, QA; lưu ý nhóm tự cho bị ảnh hưởng do động cơ ngầm).
  2. Phân loại Need (bắt buộc đóng dự án) và Want (kỳ vọng thêm).
  3. Khảo sát song song Nghiệp vụ (Process -> vùng tự động hóa -> Function) và Hạ tầng (hiện có vs cần mới).
  4. Phối hợp 2 chiều: BA nghiệp vụ tương tác liên tục với SA/Tech Lead kiến trúc/hạ tầng.
  5. Soạn SRS tích hợp (nghiệp vụ, hạ tầng, SAD, TAD, code mẫu, UI/UX). Từ SRS lập WBS -> Kế hoạch -> Giám sát -> Bàn giao.
- `[37:54, 42:43, 44:48]` **Phân rã WBS và chuẩn tài liệu A4**: WBS sâu 7-10 tầng: Program -> Project -> Flow -> Task -> Subtask -> Work Package -> Module/Form. Chỉ mục A4 sâu tối đa 4 tầng (<= 4), mỗi tầng <= 9 mục. Ánh xạ Jira 4 tầng: Release Version -> Epic -> Story -> Subtask. Bẫy "Không có thời gian lập kế hoạch": Kế hoạch là bắt buộc; không chuẩn bị là chuẩn bị thất bại. Task WBS phải khớp bước quy trình.
- `[48:00, 52:45]` **Phê duyệt kế hoạch, Scope Creep và Bộ tứ**: Kế hoạch đủ 12 thành tố; họp trực tiếp ký duyệt và phản biện (cấm duyệt qua email/văn bản). Scope Creep: Cần minh bạch mục tiêu nghiên cứu công nghệ mới vào task dự án. Kế hoạch lập ra để sẵn sàng thay đổi; kế hoạch quá cứng nhắc là tồi. Bộ tứ: Vấn đề (khoảng cách thực tế vs mong đợi), Tầm nhìn (DoD), Nhiệm vụ (100% cột PHẢI, tối đa hóa MUỐN/VUI LÒNG), Mục tiêu (SMART).
- `[57:07, 58:50]` **Ước lượng, PDM và đường găng (Critical Path)**: Dừng phân rã khi task đủ nhỏ để ước lượng chính xác. Dung sai: Khảo sát ban đầu sai số 75% - 200%; giao dev chỉ cho phép 5% - 10%. Consensus Estimation: Ít nhất 3 người độc lập rồi thống nhất. Sơ đồ PDM: Xác định quan hệ (FS, SS, FF, SF, Lag). Tính ES, EF (tiến) và LS, LF (lùi). Đường găng (Critical Path / "đường Gantt"): Tuyến dài nhất qua mạng có Float = 0; trễ đường găng làm trễ cả dự án. Điều chuyển nguồn lực từ task có Float sang cứu đường găng. Giám sát hàng ngày qua Timesheet và Nhật ký thi công. Áp dụng luật 80/20 và KISS.

## 4. Thuật ngữ và định nghĩa người giảng dùng
- **Hàm 4 tham số** `[0:27]`: $Cost = f(Quality, Time, Scope)$ (chi phí, chất lượng, thời gian, phạm vi).
- **Ready... Fire! Aim...** `[0:54]`: Làm ngược — bắn trước mới ngắm, làm vội khi chưa rõ mục tiêu.
- **Working PM** `[6:58]`: PM kiêm kỹ thuật, sa đà code/chi tiết mà xao nhãng quản lý.
- **Integration Management** `[7:55]`: Quản lý tích hợp, kết nối 10 lĩnh vực tri thức PMBOK.
- **PLC vs PMLC** `[11:10]`: Vòng đời kỹ thuật (Design/Code/Test) vs Vòng đời quản lý (5 nhóm).
- **Stakeholder** `[12:44]`: Bên liên quan (tác động, chịu tác động, hoặc tự cho là bị tác động).
- **Need vs Want** `[20:00, 52:45]`: Need là bắt buộc để đóng dự án (PHẢI); Want là kỳ vọng thêm (MUỐN).
- **Top-down & Bottom-up** `[21:18, 45:00]`: Phân tích từ trên xuống (dễ sót) và từ dưới lên (dễ thừa).
- **SRS & WBS** `[22:36, 28:08]`: SRS là đặc tả yêu cầu; WBS là cấu trúc phân rã công việc dạng cây.
- **Scope Creep** `[1:08:25]`: Phạm vi phình to ngoài kiểm soát (lời giảng đọc "Scope Skip").
- **Analysis Paralysis** `[1:14:50]`: Hội chứng tê liệt do phân tích mổ xẻ quá chi tiết ban đầu.
- **Consensus Estimation** `[1:19:45]`: Ước lượng đồng thuận từ ít nhất 3 người độc lập.
- **Critical Path** `[1:20:25, 1:21:59]`: Tuyến dài nhất qua mạng PDM có dự trữ Float = 0.
- **ES, EF, LS, LF, Float** `[1:20:16, 1:21:59]`: Mốc sớm/muộn và thời gian trễ cho phép của task.
- **Parkinson & Murphy** `[9:44, 1:19:05]`: Việc tự nở ra lấp đầy thời gian; rủi ro tiềm ẩn chắc chắn xảy ra.
- **Nguyên tắc KISS** `[1:23:26]`: "Keep It Simple, Stupid" — giữ mọi thứ đơn giản, thực tế.

## 5. Ví dụ và con số cụ thể
- **Standish Group** `[0:44]`: 17% thành công, 50% đổi mục tiêu, 33% hủy bỏ; 30% chi phí sửa sai.
- **Quy mô team cho PM** `[7:21]`: Team 3-4 người PM có thể kiêm kỹ thuật; lớn hơn phải chuyên trách quản lý.
- **Sprint & Vận tốc** `[11:09, 57:43]`: Sprint 2 tuần; velocity tính theo trung bình 3-4 Sprint gần nhất.
- **Ngưỡng chờ đợi (Google)** `[36:08]`: Chờ tối đa 9-10s, kỳ vọng 3-5s; quá 10s sẽ bỏ đi; hiếm ai sang trang 2-3.
- **Phân tầng WBS & A4** `[38:09, 39:33]`: WBS sâu 7-10 tầng; tài liệu A4 chỉ đánh chỉ mục sâu tối đa 4 tầng (<= 4), mỗi tầng <= 9 mục.
- **Jira 4 tầng** `[41:54]`: Release Version -> Epic -> User Story -> Subtask.
- **Case study dự án 3 tháng** `[1:03:08]`: Hợp đồng 3 tháng (1 tháng khảo sát, 2 tháng code); nhờ SRS có chữ ký từng trang của phó tổng và 5-6 trưởng phòng nên nghiệm thu thành công.
- **Dung sai ước lượng** `[1:18:04, 1:19:13]`: Khảo sát đầu sai số 75% - 200%; giao dev chỉ cho phép 5% - 10% (lệch > 10% là lỗ; 2-3% bị nghi làm khống).
- **Thời lượng task** `[1:17:41]`: Không quá 4-6 tuần; với phần mềm nên từ 1-3 tuần.

## 6. Công cụ nhắc tới và cách dùng
- **Jira** `[37:13, 41:46]`: Quản lý tiến độ Epic -> Story -> Subtask; plugin Structure xem cây WBS.
- **Aha!** `[37:44]` (phụ đề "ah"): Lập roadmap sản phẩm và phân bổ công việc cấp cao.
- **Biểu đồ Gantt** `[37:30, 1:21:19]`: Trực quan hóa tiến độ theo thời gian, theo dõi Milestone.
- **Sơ đồ mạng PDM** `[1:20:07, 1:21:42]`: Mô hình hóa quan hệ phụ thuộc (FS, SS, FF, SF), tính ES/EF/LS/LF và tìm đường găng.
- **Timesheet & Nhật ký thi công** `[1:06:33, 1:19:53, 1:23:17]`: Ghi nhận giờ công hàng ngày; cấm khai dồn tuần.
- **Bảng trắng (Whiteboard)** `[17:43 - 54:47]`: Phân tích Stakeholder, ma trận Need-Want, bóc tách quy trình và chức năng.
- **Biểu mẫu CMMI 3**: Project Risk Log, Control Document, Tailoring Sheet, MA Form, PPQA Checklist.

## 7. Lưu ý, lỗi thường gặp
- **"Cứ làm rồi sửa"** `[0:54, 13:25]`: Bỏ kế hoạch và yêu cầu ban đầu dẫn tới chu kỳ tiêu cực 8 bước và chi phí sửa sai lớn.
- **Bẫy Working PM** `[6:58]`: PM ham code trực tiếp, bỏ quên giám sát, điều phối tổng thể.
- **Bẫy "Không có thời gian lập kế hoạch"** `[42:43, 1:02:43]`: Nại lý do gấp để bỏ kế hoạch và SRS dẫn đến trôi dạt yêu cầu, không thể nghiệm thu.
- **Lệch pha Quy trình và WBS** `[6:30, 44:40]`: Quy trình một đằng chức năng một nẻo, không chỉ ra chức năng nằm ở bước nào.
- **Analysis Paralysis** `[1:14:50]`: Sa đà phân tích quá chi tiết ngay từ đầu khiến dự án đình trệ, tê liệt.
- **Nhầm Vấn đề với Giải pháp** `[52:45]`: Nhầm giữa mô tả khoảng cách thực tế vs mong đợi với giải pháp (nói "phải tìm chỗ ở" thay vì "chưa có chỗ ở").
- **Scope Creep ngầm** `[1:08:25]`: Không minh bạch việc đưa công nghệ mới vào task dự án.
- **Phê duyệt qua email/văn bản** `[48:00]`: Kế hoạch bắt buộc họp trực tiếp với các bên để ký duyệt và phản biện.
- **Khai Timesheet dồn tuần** `[1:20:00, 1:23:17]`: Không ghi chép hàng ngày mà dồn cuối tuần tạo ra số liệu ảo, mất tác dụng kiểm soát.

## 8. Chỗ video nói khác slide
- **"Đường Gantt" vs "Critical Path"**: Slide (tr.95-98) dùng "Đường Gantt" để chỉ Critical Path. Video `[1:20:25, 1:21:59]` dùng lẫn hai thuật ngữ; giải thích đúng bản chất là tuyến dài nhất có Float = 0 nhưng vẫn quen gọi theo slide.
- **Scope Creep vs Scope Skip**: Slide tr.64 viết nhầm "Scope Sceep"; video `[1:08:25, 1:09:19]` phát âm "Scope Skip" và liên hệ việc đưa mục tiêu nghiên cứu công nghệ mới vào task.
- **Lược bỏ Cơ cấu tổ chức**: Slide dành trọn chương III (tr.37-54) cho cơ cấu Functional, Matrix, Projectized; video `[56:18]` chủ động bỏ qua để tập trung vào Lập kế hoạch.
- **Gắn kết Agile/Scrum và Jira**: Slide theo PMBOK cổ điển; video phân tích sâu cách ánh xạ sang Scrum: Sprint là dự án con, biến thiên Scope, phân rã Epic -> Story -> Subtask trên Jira.
- **Bổ sung Case study thực tế**: Video bổ sung ví dụ ngoài slide: Case study Link Driver .NET Core/.NET Standard 2.0 vs Entity Framework `[49:25 - 54:40]`, ký SRS từng trang đóng dự án 3 tháng `[1:03:00 - 1:04:44]`, và nhận diện stakeholder ngầm cản trở đóng dự án `[16:00 - 16:53]`.

## 9. Chỗ nghe không rõ hoặc đoán
- `[37:44]`: Phụ đề "ah", ngữ cảnh nói về công cụ roadmap ngoài Jira, đoán là Aha! (Aha.io).
- `[44:34, 47:49, 56:10]`: Tên riêng nội bộ "Điệp", "Travel", "Travel Pais" (hoặc Trevor / đối tác Mỹ review), đoán là nhân sự/đối tác dự án nội bộ.
- `[49:25 - 54:00]`: Thuật ngữ kỹ thuật bị méo: "NT FW", "NTG", "entity mình" (Entity Framework), "Net Standard 2.0", "bác Salư / bác Sư" (kiến trúc sư trưởng đối tác), "Link Driver" (driver kết nối dữ liệu).
- `[1:14:19 - 1:14:36]`: Khách hàng đòi chứng chỉ ngân hàng ("ISO 27001... làm banh / bank"), âm thanh bị lẫn tiếng cười nói.
- `[1:15:59 - 1:16:07]`: Phụ đề "máy tính chuyện sẽ cặp người mạnh tính tấn công", đoán là lỗi phiên âm câu ví dụ về rủi ro tấn công mạng.
