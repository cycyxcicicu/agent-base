---
id: Design:cong-ty-video-tdd-atdd
kind: Design
title: Quy trình kiểm thử TDD và ATDD cho Dev (video đào tạo)
owner_role: lead
keywords: quy trinh kiem thu tdd va atdd happy path happy case testlink mantis backend test multi-agent mock data
summary: Tổng hợp buổi đào tạo nội bộ về quy trình kiểm thử TDD/ATDD cho Dev, gồm kiểm thử hộp đen giao diện, thực hành TestLink/Mantis, kỹ thuật thiết kế ca test, và kiểm thử tự động backend đa Agent bằng mock data và Full Happy Path.
version: 1
---

> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

# Quy trình kiểm thử phần mềm TDD và ATDD cho Dev

## 1. Chủ đề và đối tượng
- **Chủ đề**: Kiểm thử phần mềm cho Dev (TDD & ATDD), gồm test hộp đen giao diện, công cụ TestLink/Mantis, thiết kế ca test, và auto test backend đa Agent (Agentic AI Orchestrator) [0:04, 50:28].
- **Đối tượng**: Kỹ sư phát triển (Dev frontend, backend, AI) và QA [2:31, 50:37].
- **Mục tiêu**: Chuẩn hóa 7 bước từ nhận task đến đóng lỗi; bù đắp thiếu sót khi Dev backend không có UI để test; chuẩn bị mock data, viết test độc lập từng node/hàm và test tự động thông luồng (Happy path) [50:45 - 54:09].

## 2. Các phần của video kèm mốc thời gian bắt đầu
- `[0:04]` Phần 1: Tổng quan quy trình kiểm thử từ nhận task đến đóng lỗi (7 bước, phân công vai trò).
- `[3:26]` Phần 2: Cách tạo một Happy case (Flow → Path → Case; Chi phí lỗi; V-Model; Hộp đen vs Hộp trắng; 4 kỹ thuật thiết kế test; 4 thành phần & 5 quy tắc viết test case).
- `[20:11]` Phần 3: Giới thiệu công cụ TestLink và Mantis (Phân định công cụ; 6 bước TestLink; Pass/Fail/Block; Severity; Test Report; Vòng đời lỗi và các trường Mantis).
- `[26:08]` Phần 4: Demo thực hành TestLink và Mantis (Tạo suite, gán keyword, tạo test case, xử lý quyền build, tạo build, assign execute, sự cố sập kết nối TestLink sang Mantis, tạo bug thủ công trên Mantis).
- `[50:13]` Phần 5: Unit test & Auto test cho Backend / Multi-Agent (Thách thức test backend không UI; Rủi ro runtime Python; Bóc tách Use Case / Story; Activity Diagram, ERD, 7 endpoint; Mock Data HTML5; Ngắt lặp chống burn token; Script test thông luồng >500 dòng; Tích hợp CI/CD; Bản chất hộp đen ở tầng code).

## 3. Mọi quy tắc, quy trình, bước làm đúng thứ tự người giảng nói
1. **Quy trình 7 bước kiểm thử** `[0:48]`:
   - B1: Đọc đặc tả → viết Solution Design, Happy case.
   - B2: Xác định Happy path, viết Happy case trên TestLink.
   - B3: Lập trình (kèm unit test, scenario, report).
   - B4: Chạy Happy case dev, ghi nhận kết quả và báo cáo lỗi.
   - B5: Log lỗi lên Mantis (phát hiện khi dev thì log ngay để fix sau).
   - B6: QA test đầy đủ, log bug Mantis, Dev confirm fix.
   - B7: QA retest và đóng lỗi (Dev chỉ resolve, cấm tự ý đóng lỗi).
2. **Phân công trách nhiệm** `[2:21]`: Đọc đặc tả: BA, QA, Dev (QA tham gia từ đầu); Viết Happy case: Feature owner viết, QA check; Code & chạy test dev: Dev; Log bug: Người phát hiện; Test đầy đủ & đóng bug: QA; Fix bug: Dev.
3. **Chuyển hóa đặc tả sang test case** `[3:33]`: Flow (đủ nhánh) → Path (1 nhánh thuận lợi) → Case (kịch bản cụ thể) → Bộ ca test. Ưu tiên Happy case vì luồng chính gãy thì ca phụ thuộc tê liệt [3:56]. Sửa lỗi sớm ở khâu code tối ưu chi phí và thời gian [4:18].
4. **4 điều kiện Happy path** `[10:41]`: Dữ liệu hợp lệ; Đủ quyền; Hệ thống ổn định; Người dùng không đổi ý.
5. **Phân định cấp độ tài liệu** `[4:46]`: Rẽ nhánh ("nếu... thì...") là Flow; Đi thẳng là Path; Đủ điều kiện, dữ liệu, bước, kết quả là Case.
6. **Mô hình chữ V (V-Model)** `[6:07]`: Nhánh xuống (Verification), nhánh lên (Validation); Lỗi tầng nào truy ngược tài liệu tầng đó; Happy case ở đáy (Unit test); Unit test bám Detail Design; Integration test bám Component Design; Security & Performance bám SRS.
7. **5 quy tắc viết test case** `[17:41]`: (1) 1 bước - 1 hành động; (2) Mỗi hành động chỉ 1 kết quả; (3) Ghi rõ đối tượng, dữ liệu; (4) Tránh câu nghi vấn; (5) Kết quả quan sát được cụ thể trên màn hình.
8. **6 bước trên TestLink** `[20:45, 29:03]`: B1: Chọn Project; B2: Tạo Test Suite, gán Keyword (mã task/sprint); B3: Tạo Test Case; B4: Tạo Steps; B5: Tạo Build, add ca test; B6: Execute, chấm Pass/Fail/Block, bắt buộc ghi Notes khi Fail/Block [22:09].
9. **Xử lý lỗi trên Mantis** `[24:37, 46:40]`: Báo lỗi New (Summary, Description, Steps, Severity, Priority, file) → Confirm → Assign Dev fix (Resolved) → QA retest (Closed/Reopen).
10. **Kiểm thử Backend Multi-Agent Orchestrator** `[54:11 - 1:12:43]`: Bóc tách User Story / DoD / DoR → Activity Diagram, Data Flow, ERD, Endpoint Detail Design; Mock Data JSON chuẩn HTML5 trong `tests/mock_data/`; Test độc lập từng Worker Node; Điểm neo sau 2 lần sinh kịch bản (lấy bản điểm cao nhất) chống loop vô tận và tiết kiệm token; Script test thông luồng >500 dòng tích hợp CI/CD.

## 4. Thuật ngữ và định nghĩa người giảng dùng
- **Business flow, Happy path, Happy case**: Flow là toàn bộ luồng đủ nhánh rẽ (Bắt đầu, Hành động, Quyết định, Nhánh, Kết thúc) [4:58, 8:11]. Path là 1 nhánh thuận lợi nhất không lỗi [5:05, 10:32]. Case là ca test cụ thể cho Path (Tiền điều kiện, Dữ liệu, Bước, Kết quả) [5:12, 16:44].
- **Hộp đen vs Hộp trắng**: Hộp đen test chức năng theo đặc tả, đo bằng nhánh nghiệp vụ (QA) [11:38, 1:16:16]. Hộp trắng test cấu trúc theo mã nguồn, đo bằng coverage (Dev) [11:47, 1:16:25].
- **4 kỹ thuật thiết kế ca test**: EP (chia nhóm input cùng kết quả) [13:54]; BVA (test ranh giới nhỏ hơn, bằng, lớn hơn biên) [14:35]; Bảng quyết định (tổ hợp điều kiện sinh $2^n$ ca test) [15:07]; Chuyển trạng thái (test đổi trạng thái qua sự kiện) [15:57].
- **Trạng thái TestLink**: Pass (đúng mong đợi), Fail (sai trong phạm vi case), Block (bị chặn từ bên ngoài) [21:16].
- **Severity Mantis**: Crash (sập/mất dữ liệu), Major (sai chức năng chính), Mid (sai chức năng phụ/ca hiếm), Minor (sai hiển thị/chính tả) [22:27].
- **Keep Human in the Loop & AI-evaluates-AI**: Human-in-the-loop bắt buộc người dùng xác nhận tại điểm chốt [54:19]. AI-evaluates-AI là Agent thẩm định và chấm điểm kịch bản của Agent khác [1:02:29].
- **Mock Data**: Bộ dữ liệu JSON giả lập chuẩn hóa giúp test cô lập từng node không chờ nhau [1:05:51].

## 5. Ví dụ và con số cụ thể
- **Luồng đăng nhập** `[8:28 - 12:21]`: Mở trang → Email tồn tại? → Khóa tạm? → Mật khẩu đúng? (bộ đếm sai: ngưỡng **5 lần** [9:40], sai < 5 thử tiếp, ≥ 5 khóa tạm và gửi mail) → Hoạt động? → Dashboard trong **3 giây** [19:16].
- **4 kỹ thuật form đăng nhập**: EP (3 ca email: đúng, sai, rỗng) [14:11]; BVA (3 ca lần sai: 4, 5, 6) [14:58]; Bảng quyết định (3 biến nhị phân ra **8 ca test** $2^3$) [15:15]; Chuyển trạng thái (Chưa đăng nhập → Đang đăng nhập → Bị khóa → Mở sau **30 phút**) [16:05]. Lỗi không để lộ email tồn tại [19:44].
- **Hệ thống AI Chat tạo video** `[52:15 - 1:15:33]`: UI bóc tách thành **7 endpoint** backend [59:31]; Happy Path gồm **10 bước**; Form động HTML5 có **>20 input types** [1:06:51]; Kịch bản đạt khi **≥ 8.0/8.5** thang 10 (demo đạt **9.0 điểm**) [1:07:44]; Script test thông luồng dài **>500 dòng code** [1:10:21]; Mock data dài **100–200 dòng** [1:12:49]; Coverage hộp trắng tối thiểu **90% code** [1:16:33].

## 6. Công cụ nhắc tới và cách dùng
- **TestLink** `[20:18, 26:08]`: Quản lý test case, plan, build, execution; gán Keyword (mã task/sprint) [30:58]; chấm Pass/Fail/Block (mặt cười giữ case, bánh răng sang case tiếp [42:52]); icon con bọ bắn bug sang Mantis [44:36].
- **Mantis Bug Tracker** `[20:27, 46:40]`: Quản lý vòng đời lỗi; tạo issue qua Report Issue đủ thông tin, tái hiện, severity; quản lý qua My View [49:25].
- **Excel** `[24:01]`: Làm mẫu Test Report tổng hợp (Pass, Fail, Block, Not Run, tỷ lệ) khi TestLink lỗi.
- **cURL / Postman** `[50:54, 1:00:21]`: Gửi request test API backend (/chat/send), kiểm tra format JSON.
- **VS Code & Python** `[53:40, 1:11:15]`: Code backend; tìm tham chiếu Python dễ sót nên cần chạy full test script.
- **CI/CD Pipeline** `[1:11:38]`: Tự động chạy test script quét lỗi toàn bộ hệ thống khi build/deploy.

## 7. Lưu ý, lỗi thường gặp
- **Viết test case**: Gom nhiều thao tác vào 1 bước; viết câu nghi vấn; lộ thông tin nhạy cảm ở thông báo lỗi (báo email không tồn tại giúp hacker dò tài khoản) [17:41 - 19:52].
- **Quy trình & công cụ**: Quên gắn Keyword khiến không xuất báo cáo theo task/sprint [23:36]; Không điền Notes khi Fail/Block [22:09]; Dev tự ý đóng bug Mantis [2:21, 25:19]; Tester thiếu quyền tạo build/execute [34:49]; TestLink timeout/sập database và mất nút bắn bug sang Mantis khi demo [43:20 - 46:33].
- **Backend & multi-agent**: Ỷ lại test UI bỏ quên backend [50:45]; Python lỗi runtime chỉ phát nổ khi gọi đến nên thiếu test dễ lọt bug lên production [53:40]; Vòng lặp thẩm định vô tận giữa 2 agent làm cạn tài nguyên và burn token [1:03:09 - 1:03:37]; Lạm dụng AI gen code không kiểm soát cấu trúc dữ liệu [1:17:12]; Ngộ nhận test gọi hàm I/O là test hộp trắng (thực chất vẫn là hộp đen) [1:16:16].

## 8. Chỗ video nói khác slide
1. **Sự cố công cụ thực tế vs slide**: Slide (slide 18, 22, 23) nêu báo cáo TestLink và nút bắn bug 1-click sang Mantis mượt mà; Video `[23:44, 43:20 - 46:33]` TestLink lỗi xuất báo cáo (dùng Excel) và sập database/mất nút liên kết Mantis (tạo bug thủ công).
2. **Phân quyền TestLink**: Slide (slide 18) quy trình tuần tự; Video `[34:40 - 37:38]` Tester bị chặn quyền tạo build/execute, phải mượn admin cấp gấp.
3. **Cơ chế ngắt vòng lặp Agent**: Slide (slide 29, 31, 35) vẽ luồng tuần tự; Video `[1:02:29 - 1:04:10]` nhấn mạnh điểm neo sau 2 lần sinh kịch bản (lấy bản điểm cao nhất) để ngắt loop, chống burn token LLM.
4. **Bản chất test code backend**: Slide (slide 9, 12) xếp Unit test vào hộp trắng; Video `[1:16:09 - 1:16:49]` đính chính test I/O backend thực chất vẫn là hộp đen; hộp trắng thực sự đòi hỏi đo coverage ≥ 90% và rà soát từng nhánh code.
5. **Động lực đào tạo**: Slide không ghi bối cảnh; Video `[50:28 - 50:45]` giải thích buổi học xuất phát từ phản hồi dev backend lúng túng khi không có UI để test.

## 9. Chỗ nghe không rõ hoặc đoán
- `[0:11]` "phầnenda" → **Agenda**; `[1:12, 5:05]` "Happy B/P", "Visit Flow" → **Happy Path**, **Business Flow**; `[1:12, 3:26]` "Happy C/Cy/K" → **Happy Case**.
- `[1:20, 50:54]` "test scanario", "postb" → **Test Scenario**, **Postman**; `[1:12, 20:45]` "test link", "testing" → **TestLink**; `[1:15, 20:11]` "mantis", "Matis" → **Mantis**.
- `[1:48, 18:20]` "lock on Mantis", "lck b lock lỗi" → **Log bug** trên Mantis; `[1:57]` "trên mép phát triển" → **trên môi trường dev**; `[2:21, 24:50]` "chỉ rest", "resone" → **Resolved**.
- `[6:15]` "verification ấy" → **Verification**; `[7:29, 4:06]` "SAS" → **SRS**; `[14:35]` "Powy P" → **Boundary / Happy Path**.
- `[22:27]` "grass", "maor", "mid", "mir" → **Crash, Major, Mid, Minor**; `[23:36, 30:58]` "theo thuần/screen", "spring 5" → tuần/**Sprint** (Sprint 5).
- `[27:56, 40:49]` "X XQ", "c exc", "excuse" → **Execute**; `[29:19, 31:44]` "test stể/swit", "zit cửa hàng" → **Test Suite** ("cửa hàng").
- `[33:07, 34:06]` "tạo thêm test", "trang boss" → tạo **steps**, trang **dashboard**; `[34:26]` "ảnh sắp khếu" → **Save & Exit**; `[44:30]` "hai hình con bọ" → **Icon con bọ** bắn bug sang Mantis.
- `[50:54, 53:27]` "tầng fan", "fanel", "swit", "speit" → **Frontend**, **Service / Endpoint**; `[53:40]` "Python phát hiện sống chết" → Runtime error của Python; `[54:19]` "kip kip human loop" → **Keep Human in the Loop**.
- `[56:15]` "con legion", "conion" → **Agent / Worker node**; `[56:44]` "mỗi lens là object cher", "load ở dưới" → Swimlane là **Object/Controller**, node là activity; `[1:00:21]` "CRU CURL" → Lệnh **curl** test API.
- `[1:02:45]` "script do kịch..." → **Script Drafting Agent**; `[1:03:29]` "bớn rất nhiều token" → **Burn token** LLM; `[1:06:51]` "HTL5", "HT5" → Chuẩn **HTML5**.
- `[1:07:44]` "tạch" → Trượt điểm; `[1:11:11]` "alert và as từng cái" → Câu lệnh **assert**; `[1:16:29]` "Cage code top", "backdo" → **Code coverage**, **Backdoor**.
