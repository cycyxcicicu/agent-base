---
id: Design:cong-ty-mau-srs-fdd-copilot-actors-peronas
kind: Design
title: Sheet Actors_Peronas trong Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID
owner_role: ba
keywords: sheet Actors_Peronas srs fdd copilot excel rtm function_rtm userstories use-case tdd testscenario testcases risk register adr log test execution report wbs component detail design nhật ký thay đổi
summary: Sheet Actors_Peronas của Mẫu Excel SRS_FDD Copilot: từng sheet, cột và cách các sheet liên kết bằng ID: quy tắc điền, cột và ID, liên kết sang sheet khác, chỗ chưa rõ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-mau-srs-fdd-copilot
---
# Sheet Actors_Peronas

> **Loại: tham khảo.** Tách từ `mau-srs-fdd-copilot-14-sheet.md`. Bản trích đầy đủ nằm ở thư mục phân tích.

## Quy tắc

### sheet Actors_Peronas phần 1/1
- Cấu trúc định nghĩa Actor / Persona — Phải gồm 3 tầng thuộc tính: `Avatar` (hàng 2), `Name` (hàng 3), và `Description` (hàng 4) — (sheet Actors_Peronas, ô A2:A4)
- Danh mục 5 vai trò / tác nhân cốt lõi của hệ thống — Hệ thống bao gồm 5 tác nhân chính tham gia tương tác: `User`, `AI-Agent-Service`, `AI-Generator-Services`, `Memory-Storage-System`, và `Business-Services/ Functions` — (sheet Actors_Peronas, ô B3:R3)
- Định dạng mô tả chuẩn — Phần mô tả của mỗi persona được tổ chức thành 1 đoạn văn tổng quát kèm 4 gạch đầu dòng liệt kê tiêu chí/đặc tính — (sheet Actors_Peronas, ô B4)

## Biểu mẫu, cột, trường, ID

### sheet Actors_Peronas phần 1/1
- Bảng hồ sơ Actor/Persona:
  - Cột A: Tiêu đề thuộc tính gồm các hàng:
    - `Avatar` (hàng 2): Ô dành cho hình ảnh đại diện của Actor.
    - `Name` (hàng 3): Tên định danh của Actor.
    - `Description` (hàng 4): Mô tả trách nhiệm, hành vi, vai trò của Actor.
  - Cột B: Actor `User` (Người dùng cuối).
  - Cột F: Actor `AI-Agent-Service` (Dịch vụ Agent điều phối / Pilot).
  - Cột J: Actor `AI-Generator-Services` (Các dịch vụ sinh nội dung AI / Brain / Third-party LLM).
  - Cột N: Actor `Memory-Storage-System` (Hệ thống lưu trữ bộ nhớ ngắn hạn & dài hạn: Redis, Vector DB, RAG).
  - Cột R: Actor `Business-Services/ Functions` (Các dịch vụ nghiệp vụ / Workers / Tools nội bộ).
  - Tọa độ các ô gộp: Có 17 ô gộp phân bổ đều cho các khối thông tin của từng Actor (chiếm khoảng 4 cột cho mỗi khối: B-E, F-I, J-M, N-Q, R-U).

## Liên kết

### sheet Actors_Peronas phần 1/1
- Liên kết với sheet `UserStories`:
  - `User`: Tương ứng tác nhân gửi input, chat, duyệt kịch bản trong các Use Cases (US/UC-1.1 đến 9.4).
  - `AI-Agent-Service`: Tương ứng với vai trò "AI Agent của Team (The Pilot)" điều phối workflow, quản lý state, rule injection.
  - `AI-Generator-Services`: Tương ứng với vai trò "AI-Agent bên thứ 3 (The Brain)" phụ trách NLP, reasoning, generation.
  - `Memory-Storage-System`: trong sheet gốc chỉ có tên định danh và mô tả giữ chỗ (Lorem ipsum), chưa có định nghĩa hạ tầng cụ thể.
  - `Business-Services/ Functions`: trong sheet gốc chỉ có tên định danh và mô tả giữ chỗ (Lorem ipsum), chưa có định nghĩa hạ tầng cụ thể.

## Chỗ chưa rõ

### sheet Actors_Peronas phần 1/1
- Tiêu đề sheet trong file Excel gốc ghi là `Actors_Peronas` (thiếu chữ "s" trong "Personas").
- Hàng Avatar (A2) để trống, không chứa hình ảnh hay đường dẫn file ảnh nào.
- Toàn bộ nội dung tại hàng `Description` (B4, F4, J4, N4, R4) đều là văn bản giả lập (Lorem ipsum placeholder), chưa được điền mô tả nghiệp vụ thực tế (chưa kiểm chứng nội dung mô tả thực sự của từng Actor).
