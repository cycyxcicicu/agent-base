---
id: T-10
size: medium
status: review
owner: dev
epic: E04
phase: GĐ4
outputs: []
branch: fix/10-khoa-file-chinh-sach-cho-dev
requirements: []
slice_type: tracer-bullet
blast_radius: high
blocked_by: []
scope_edit:
  - agents/quyen-theo-vai.json
  - agents/quyen-theo-vai.schema.json
  - scripts/ep-quyen-theo-vai.py
  - tests/test_policy_file_lock.py
  - tasks/e04/**
  - tasks/EPICS.md
scope_deny:
  - agents/vung-tri-thuc.json
---

# T-10: Khóa file chính sách khỏi vai dev tự sửa

## 1. Bản chất bài toán
- **Hiện trạng (As-Is)**: Vai dev được sửa mọi file và ở kho trung tâm không có lớp chặn bổ sung, nên dev tự sửa được file quyền, vùng tri thức, tệp luật các công cụ AI và mã hook, tức tự nới quyền cho chính mình.
- **Mong muốn (To-Be)**: Mọi vai đều bị chặn sửa nhóm file chính sách này, trừ người dùng hoặc vai được khai báo rõ. Các vai khác giữ nguyên quyền cũ.
- **Giải pháp**: Khai báo một danh sách file chính sách dùng chung cho mọi vai, thêm các file đó vào danh sách cấm riêng của dev, và để hook kiểm tra danh sách này trước các quy tắc còn lại.

- [x] Plan Approved by lead — người dùng: "Thực hiện đi" sau khi chốt hướng B (chặn + ghi log + cổng nhất quán, cảnh báo trước rồi mới --enforce) và ma trận co_the_giao.

## Tiêu chí xong
- [x] AC-01 Dev bị chặn sửa từng file chính sách trong danh sách (Edit, Write, ghi qua Bash).
- [x] AC-02 Mọi vai bị chặn trừ vai trong danh sách miễn hoặc khi người dùng bật cờ cho phiên.
- [x] AC-03 Lead và reviewer giữ nguyên quyền cũ; dev vẫn sửa được file thường.
- [x] AC-04 Test cũ không hỏng thêm (2 lỗi sẵn có của test_bi_danh_skill giữ nguyên).

## Kết quả test
- Trước: 925 tests, FAILED (failures=2, test_bi_danh_skill).
- Sau: 933 tests, failures=3: 2 lỗi cũ + test_skill_graph cần thư mục quarantine chỉ có ở máy gốc (không liên quan thay đổi).

- Sau vòng sửa theo review: 939 tests, failures=3, đều là lỗi nền: 2 lỗi test_bi_danh_skill và test_skill_graph. Lỗi test_skill_graph đã tái hiện trên bản main sạch (worktree tách mới, không sửa gì): cùng thông báo thiếu thư mục quarantine.

## Giới hạn còn lại (không giả vờ chặn được)
- Lệnh ghi mà hook không phân tích được đích thì vẫn lọt nếu không nhắc tên hay glob khớp file chính sách: chạy script python hoặc node tự ghi, `bash file.sh`, `ln -sf`, `curl -o`, `rsync`, và các đích ghép chuỗi lúc chạy.
- Biến thể đường dẫn qua liên kết tượng trưng (symlink) chưa được chuẩn hóa.
- Chặn dựa trên chuỗi lệnh: tên file chính sách xuất hiện ở lệnh có đích ghi không xác định sẽ bị chặn, kể cả khi chỉ đọc.

## Việc chưa xong
- Pha 2 trở đi chưa làm. Chưa áp trunk_paths rộng (scripts/**, agents/**) cho dev vì dev phải sửa các file đó ở kho trung tâm.

## Nhật ký phiên
- Tạo worktree bằng git worktree vì task-branch.py đòi .deploy.json và worktree-manager.py không biết service agent-base.

## Kế hoạch commit
- `git add agents/quyen-theo-vai.json agents/quyen-theo-vai.schema.json scripts/ep-quyen-theo-vai.py tests/test_policy_file_lock.py tasks/e04 tasks/EPICS.md`
- `git commit -m "fix(hooks): chặn vai dev sửa file chính sách và hook"`
