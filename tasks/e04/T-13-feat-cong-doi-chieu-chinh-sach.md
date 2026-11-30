---
id: T-13
size: medium
status: review
owner: dev
epic: E04
phase: GĐ4
outputs: []
branch: fix/10-khoa-file-chinh-sach-cho-dev
requirements: []
slice_type: tracer-bullet
blast_radius: low
blocked_by: [T-12]
scope_edit:
  - scripts/chinh-sach-check.py
  - scripts/verify-gate.py
  - tests/test_chinh_sach_check.py
  - tasks/e04/**
scope_deny:
  - AGENTS.md
  - agents/roles/**
  - tools/testlink-mcp/**
---

# T-13: Cổng đối chiếu nhất quán chính sách quyền

## 1. Bản chất bài toán
- **Hiện trạng (As-Is)**: Cấu hình quyền, danh sách file chính sách trong mã, vùng tri thức và mô tả vai nằm ở nhiều nơi, lệch nhau không ai phát hiện cho tới khi có sự cố.
- **Mong muốn (To-Be)**: Cổng kiểm hợp nhất tự đối chiếu các nơi này. Lệch nghiêm trọng làm cổng đỏ. Lệch ở mô tả vai mà dev không được sửa thì chỉ cảnh báo.

- [x] Plan Approved by lead — người dùng: "thực hiện làm chuẩn chỉ đi"; hướng đã chốt: chặn, ghi nhật ký, cổng nhất quán.

## Tiêu chí xong
- [x] AC-01 Đủ 21 vai, mỗi vai có danh sách giao việc và hỏi, mọi vai được nêu đều tồn tại.
- [x] AC-02 Vai ngoài ngoại lệ được ghi rõ (nghiên cứu) không có quyền web.
- [x] AC-03 Danh sách file chính sách trong cấu hình nằm trọn trong danh sách cấm của dev, bằng danh sách mặc định trong mã, và các file đều tồn tại.
- [x] AC-04 Mọi vùng tri thức được vai tham chiếu đều tồn tại.
- [x] AC-05 File sinh tự động khớp nguồn.
- [x] AC-06 Mô tả vai lệch cấu hình về web chỉ là cảnh báo.
- [x] AC-07 Cổng được đăng ký trong cổng kiểm hợp nhất.

## Điều kiện cần xử lý trước khi tạo MR
- Cổng code-craft đang đỏ do nợ có sẵn của script đồng bộ adapter: 14 phát hiện ở các hàm cũ của file này, bị tính vì task phải sửa 3 dòng ở đó để đăng ký hook. Không sửa trong task này; cần dọn nợ hoặc có người duyệt bỏ qua có lý do.

## Giới hạn còn lại
- Danh sách mục 22 trong quy tắc chung chưa liệt kê cổng mới; file quy tắc chung không thuộc phạm vi vai lập trình, cần lead hoặc người dùng cập nhật.
- Số vai cố định là 21 trong cổng là có chủ đích; thêm vai mới phải sửa hằng số này.
- Kho trung tâm (có script hook quyền hoặc thư mục lõi) thiếu file cấu hình quyền thì cổng đỏ; chỉ dự án downstream mới được bỏ qua. JSON hợp lệ nhưng không phải đối tượng cũng đỏ.
- Chỉ đối chiếu trường web giữa mô tả vai và cấu hình, chưa đối chiếu danh sách lệnh.

## Kế hoạch commit
- `git add scripts/chinh-sach-check.py scripts/verify-gate.py tests/test_chinh_sach_check.py tasks/e04`
- `git commit -m "feat(gate): đối chiếu nhất quán chính sách quyền theo vai"`
