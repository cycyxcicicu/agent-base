---
id: T-11
size: medium
status: review
owner: dev
epic: E04
phase: GĐ4
outputs: []
branch: fix/10-khoa-file-chinh-sach-cho-dev
requirements: []
slice_type: tracer-bullet
blast_radius: medium
blocked_by: [T-10]
scope_edit:
  - agents/quyen-theo-vai.json
  - agents/quyen-theo-vai.schema.json
  - scripts/kiem-giao-viec.py
  - .claude/settings.json
  - scripts/sync-adapters.py
  - agents/protocols/multi-agent-runtime.md
  - tests/test_kiem_giao_viec.py
  - tests/test_role_skill_matrix.py
  - tasks/e04/**
scope_deny:
  - tools/testlink-mcp/**
---

# T-11: Giám sát việc giao và hỏi giữa các agent

## 1. Bản chất bài toán
- **Hiện trạng (As-Is)**: Các vai gọi nhau tự do, không có quy định ai được giao việc cho ai, và không có nhật ký để biết một vai hỏi vai khác bao nhiêu lần.
- **Mong muốn (To-Be)**: Mỗi vai có danh sách vai được giao việc. Hỏi chỉ trong danh sách được hỏi. Mỗi lần giao hoặc hỏi đều được ghi nhật ký không chứa nội dung. Cùng một cặp vai trong một phiên chỉ hỏi tối đa hai lượt. Ban đầu chỉ cảnh báo, khi dữ liệu đủ tin cậy mới bật chặn.
- **Ma trận giao việc đã chốt**: lead giao mọi vai; architect giao dba và designer; reviewer và qa giao runner; các vai còn lại không giao, chỉ hỏi.

## 2. Ba phương án
- (A) Khuyến nghị: một script kiểm tra chạy trước lời gọi Agent hoặc SendMessage, mặc định cảnh báo, bật chặn bằng cờ riêng. Ít thay đổi, quay lại dễ.
- (B) Quá mức cần thiết: tiến trình nền và cơ sở dữ liệu đếm lượt. Thêm hạ tầng phải bảo trì, không cần ở quy mô hiện tại.
- (C) Chỉ sửa tài liệu: không có gì ép buộc, vai vẫn gọi nhau tự do.
- Chọn A.

- [x] Plan Approved by lead — người dùng: "thực hiện làm chuẩn chỉ đi"; hướng B đã chốt trước đó: chặn, ghi nhật ký, cổng nhất quán, chạy cảnh báo trước rồi mới bật chặn.

## Tiêu chí xong
- [x] AC-01 Mọi vai có khóa danh sách giao việc đúng ma trận.
- [x] AC-02 Giao việc sai vai bị cảnh báo, hoặc bị chặn khi bật chặn; giao đúng vai thì qua.
- [x] AC-03 Hỏi ngoài danh sách được hỏi bị cảnh báo hoặc chặn tương tự.
- [x] AC-04 Hỏi quá hai lượt cho cùng cặp vai trong một phiên bị cảnh báo hoặc chặn.
- [x] AC-05 Nhật ký ghi từng sự kiện, không chứa nội dung tin nhắn.
- [x] AC-06 Khi bật chặn mà cấu hình lỗi thì chặn; ở chế độ cảnh báo vẫn ghi nhật ký và in cảnh báo.
- [x] AC-07 Đã đăng ký hook ở chế độ cảnh báo và có mô tả trong tài liệu vận hành.

## Giới hạn còn lại
- Vai gọi được xác định theo loại agent trong dữ liệu hook, tệp vai cục bộ hoặc vai mặc định; phiên chính không khai báo vai bị coi là lead.
- Đích gửi tin không phải vai (tên đồng đội tự đặt, mã agent) được ghi nhật ký và cho qua.
- Số lượt hỏi chỉ đếm trong nhật ký cục bộ của phiên; xóa nhật ký thì đếm lại từ đầu.
- Đường dẫn khác (lệnh shell gọi công cụ ngoài) không đi qua hook này.

- Vai có quyền giao một vai thì được nhắn vai đó; chỉ lead được miễn giới hạn hai lượt. Thiếu mã phiên thì chỉ cảnh báo, không chặn lượt.

## Điều kiện cần xử lý trước khi bật chế độ chặn
- Đích không phải vai (ví dụ general-purpose) hiện lọt qua, cần danh sách đích hợp lệ hoặc cách xử lý riêng.
- Vai gọi lạ hoặc phiên chính không khai báo vai đang bị coi là lead, cần chốt có giữ hay không.
- Chế độ chặn trả mã thoát 2 kèm thông báo lỗi, khác chuẩn JSON quyết định quyền của các hook cũ; cần thống nhất một chuẩn.
- Nhật ký chưa xoay vòng, sẽ lớn dần và làm chậm việc đếm lượt.

## Kết quả test
- Ghi ở báo cáo bàn giao. Sau vòng sửa theo review: 18 test của hook giao việc đều xanh.

## Kế hoạch commit
- `git add agents/quyen-theo-vai.json agents/quyen-theo-vai.schema.json scripts/kiem-giao-viec.py scripts/sync-adapters.py .claude/settings.json agents/protocols/multi-agent-runtime.md tests/test_kiem_giao_viec.py tasks/e04`
- `git commit -m "feat(hooks): giám sát giao việc và hỏi giữa các agent"`
