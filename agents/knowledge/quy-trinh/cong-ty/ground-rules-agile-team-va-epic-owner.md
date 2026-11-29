---
id: Design:cong-ty-ground-rules-agile-team
kind: Design
title: Ground Rules cho đội Agile và cho Epic Owner hoặc Feature Leader (tab Instructions)
owner_role: lead
keywords: ground rules agile team epic owner feature leader definition of done dod peer review traceability pull dont push say no daily stand-up human-in-the-loop documentation first rotation rule raci accountable consulted
summary: Quy tắc làm việc của đội Agile (cam kết và tự chủ, kỹ thuật và chất lượng, giao tiếp, sống cùng AI) và ràng buộc của Epic Owner hoặc Feature Leader (làm chủ scope, trách nhiệm DoD, điều phối, quan hệ với Dev, QA, PO và SA, hoán đổi vai trò).
version: 1
relations:
  - type: related_to
    target: Design:quy-chuan-da-chot
  - type: related_to
    target: Design:cong-ty-ai-trong-du-an
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
---
# Ground Rules cho đội Agile và Epic Owner / Feature Leader

> **Loại: tham khảo.** Đọc từ tab `Instructions` của bảng tính Planning trên Drive ngày 29/11/2026 (chỉ tab này đọc được bằng công cụ; các tab khác chưa đọc). Viết lại ngắn gọn, giữ ý gốc; chữ trong ngoặc kép là nguyên văn. EO/ FL là viết tắt của Epic Owner / Feature Leader.

## 1. Ground Rules cho đội Agile

### I. Cam kết và tự chủ (theo chuẩn PMP)
1. **Definition of Done (DoD):** task chỉ hoàn thành khi đủ code, Unit Test, Documentation và Peer Review. "Không có khái niệm 'xong 99%'."
2. **Pull, don't Push:** thành viên tự chọn việc từ Backlog theo năng lực và cam kết của mình, không đợi Manager, EPIC Owner hay Feature Leader chỉ định.
3. **Quyền "Say No":** team được từ chối yêu cầu phát sinh (ad-hoc) trong Sprint nếu đe dọa Sprint Goal, trừ khi có đồng thuận lập kế hoạch lại.

### II. Kỹ thuật và chất lượng (theo chuẩn CMMI Level 3 đến 5)
1. **Peer Review bắt buộc:** mọi dòng code hoặc thiết kế đều được ít nhất một thành viên khác review. Mục đích là chia sẻ kiến thức và đảm bảo nhất quán (Consistency), không phải soi lỗi.
2. **Traceability:** mọi thay đổi code phải gắn một Task ID trong WBS hoặc Jira. "Không có thay đổi nào là 'vô danh'."
3. **Fail Fast, Learn Faster:** phát hiện lỗi hệ thống hoặc rủi ro kiến trúc thì công khai ngay trong Daily Stand-up, không tự sửa âm thầm.
4. **Team Responsibilities:** sai lầm hoặc thất bại thuộc trách nhiệm cả nhóm, không quy cho cá nhân.

### III. Giao tiếp và cộng tác (mô hình Hybrid/Composite)
1. **Daily Stand-up 15 phút:** tập trung vào Blockers thay vì liệt kê công việc. Vấn đề cần giải thích hơn 2 phút thì dời sang họp "Post-standup" riêng.
2. **Tư duy Solution-Oriented:** đưa ra vấn đề hoặc phản bác thiết kế thì phải kèm ít nhất một phương án đề xuất.
3. **Sự im lặng là sự đồng ý:** họp thiết kế mà không phản hồi nghĩa là cam kết thực hiện theo phương án đó.

### IV. Sống cùng AI và công cụ (AI-Augmented Rules)
1. **Human-In-The-Loop:** được dùng AI sinh code, nhưng người dùng chịu trách nhiệm 100% về logic như chính mình viết.
2. **Documentation First:** trước khi nhờ AI hỗ trợ phải có cấu trúc logic rõ (WBS Layer 5 đến 7); không đưa yêu cầu thô cho AI.

## 2. Ground Rules cho Epic Owner / Feature Leader

### I. Ràng buộc chức năng
1. **Làm chủ Scope:** EO/ FL là người duy nhất có quyền và trách nhiệm giải thích "Tại sao làm tính năng này?" và "Điểm dừng ở đâu?"; bảo vệ team trước yêu cầu phát sinh ngoài WBS đã thống nhất.
2. **Trách nhiệm về DoD:** EO/ FL chịu trách nhiệm cuối cùng về chất lượng đầu ra; task trong EPIC lỗi hoặc thiếu tài liệu thì EO/ FL là người đầu tiên phải giải trình với PM hoặc PO.
3. **Điều phối năng lực (Orchestration):** không làm thay việc người khác nhưng phải giữ luồng công việc chảy liên tục. Ví dụ: Backend Dev đang block Frontend Dev thì EO phải đứng ra tháo gỡ hoặc đề xuất phương án thay thế ngay.
4. **Cập nhật Single Source of Truth:** EO có nghĩa vụ giữ file SRS/WBS chính xác; coi đó là "hợp đồng" giữa EO và phần còn lại của dự án.

### II. EO/ FL và các thành viên trong EPIC
1. **EO/ FL với Dev:** EO/ FL là A (Accountable) của EPIC; Dev hoặc member là A cho task được giao. Member tự chủ về kỹ thuật (cách viết code) nhưng phải tuân thủ thiết kế (Architecture) và tiến độ EO đã hoạch định trong WBS. (Văn bản gốc trên bảng tính bị cắt ở đoạn "EO/ FL không 'quản lý...": phần cuối chưa đọc được.)
2. **EO/ FL với QA/Tester:** phải cung cấp RTM và Detail Design đủ sớm để QA xây dựng kịch bản test. QA có quyền "Reject" kết quả không khớp SRS. EO/ FL không được ép QA "thông qua" khi chưa đạt chất lượng.
3. **EO/ FL với PO/ SA:** EO phải tham vấn SA khi đổi cấu trúc Layer 5 đến 7; SA là C (Consulted).

### III. Cơ chế "Hoán đổi vai trò" (The Rotation Rule)
- **Quy tắc "Chiếc mũ vai trò":** khi ở trong EPIC A, phải tôn trọng quyết định của EO/ FL của A, dù ở EPIC B bạn là "sếp" của họ.

## 3. Chỗ chưa rõ
- Bảng tính còn nhiều tab chưa đọc được bằng công cụ (Planning, các Sprint, Definition of Done, Effort, Timeliness, Staff Management, Quality, Danh muc tai lieu...). Chỉ tab `Instructions` có trong nút này.
- Phần cuối quy tắc "EO/ FL vs. Dev" bị cắt trong bản đọc.
