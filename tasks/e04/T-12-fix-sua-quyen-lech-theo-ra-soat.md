---
id: T-12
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
blocked_by: [T-11]
scope_edit:
  - agents/quyen-theo-vai.json
  - .claude/agents/security.md
  - tests/test_quyen_theo_vai_audit.py
  - tasks/e04/**
scope_deny:
  - agents/roles/**
  - tools/testlink-mcp/**
---

# T-12: Sửa quyền lệch so với quy tắc chung

## 1. Bản chất bài toán
- **Hiện trạng (As-Is)**: Vai bảo mật vẫn có công cụ tra cứu web dù quy tắc chung chỉ cho vai nghiên cứu dùng. Một số vai được phép chạy lệnh quá rộng (bộ công cụ build, công cụ di trú dữ liệu, tải dữ liệu qua mạng). Vai lập trình thiếu vùng tri thức về kiểm thử dù quy trình bắt buộc viết test trước.
- **Mong muốn (To-Be)**: Chỉ vai nghiên cứu dùng web. Lệnh chạy được của từng vai thu về đúng phần chỉ đọc hoặc kiểm tra. Vai lập trình đọc được vùng kiểm thử.

- [x] Plan Approved by lead — người dùng: "thực hiện đi" sau khi lead đề xuất; bảng rà soát đã được đối chiếu với cấu hình thật trước khi sửa.

## Tiêu chí xong
- [x] AC-01 Chỉ vai nghiên cứu còn quyền web; mọi vai khác bị cấm công cụ web.
- [x] AC-02 Mẫu lệnh quá rộng của vai chạy test, vai dữ liệu và vai vận hành được thu hẹp, có test hành vi cho lệnh nên cho và lệnh nên chặn.
- [x] AC-03 Vai lập trình có vùng tri thức kiểm thử.

## Vá chỗ hở sau thẩm định
- Công cụ di trú dữ liệu của vai dữ liệu: các lệnh cho phép khớp theo tiền tố nên có thể ghép thêm lệnh ghi; đã thêm danh sách chặn cho các lệnh đổi dữ liệu của công cụ này.
- Vai chạy test: lệnh build cho phép theo tiền tố có thể ghép thêm bước phát hành; đã thêm danh sách chặn cho các bước phát hành, cài đặt và chạy mã tùy ý, và bổ sung vài mẫu hợp lệ thường dùng (dọn rồi chạy test, chạy theo module).
- Vai vận hành: lệnh tải dữ liệu qua mạng bị lách bằng cờ viết gộp; đã chuyển sang chặn theo mẫu cờ ghi, gửi, tải về, cấu hình ngoài, và chấp nhận thêm dạng chỉ đọc có theo dõi chuyển hướng.

## Vá lần hai sau thẩm định
- Vai chạy test: chuyển từ chặn theo chuỗi con sang chặn theo bước đứng riêng (phát hành, cài đặt, chạy mã tùy ý, tác vụ phát hành của Gradle và Maven), nên tên kiểm thử hay module có chữ tương tự vẫn chạy được.
- Vai vận hành: bổ sung chặn các cờ ghi tệp (cookie, stderr, etag, hsts, libcurl, tạo thư mục, thư mục đầu ra) và mở rộng chặn cụm cờ viết gộp tới 7 ký tự.
- Các cờ -k, -f, -t, -x bị chặn nhầm là có chủ đích: chữ cái trùng với cờ ghi khi không phân biệt hoa thường, và mẫu khớp không tách được.
- Giới hạn: cụm cờ gộp dài hơn 7 ký tự chưa chặn; cách chắc hơn là danh sách cờ đứng riêng nhưng mẫu khớp của hook không biểu diễn gọn được.

## Điểm không sửa
- Lệnh chạy qua công cụ gói đầu ra: không thêm vào danh sách của vai chỉ đọc vì công cụ này chạy lệnh tùy ý và hook không phân tích lệnh con, sẽ thành đường vòng qua danh sách lệnh. Có test chặn.
- Mô tả vai bảo mật trong thư mục vai vẫn ghi quyền web mức hỏi; thư mục đó cấm vai lập trình sửa, cần người dùng hoặc lead cập nhật cho khớp.
- Vùng hạ tầng chứa tài liệu kiểm thử giao diện bằng trình duyệt chưa thêm cho vai lập trình vì cả vùng gồm hạ tầng đám mây; vai này hỏi vai vận hành khi cần.

## Giới hạn còn lại
- Chặn lệnh tải dữ liệu theo mẫu cờ nên cờ gộp tới bốn chữ cái đầu đã bị chặn; cụm dài hơn hoặc cờ không phân biệt hoa thường như dạng bỏ qua chứng chỉ, chỉ dùng khi lỗi mới thấy, bị chặn nhầm.
- Chặn theo tên: đường dẫn có chứa từ như phát hành hay cài đặt cũng bị chặn nhầm.
- Danh sách chặn của công cụ di trú chỉ phủ công cụ đã nêu; các công cụ khác cùng nhóm vẫn dựa vào danh sách cho phép hẹp.

## Kế hoạch commit
- `git add agents/quyen-theo-vai.json .claude/agents/security.md tests/test_quyen_theo_vai_audit.py tasks/e04`
- `git commit -m "fix(policy): giới hạn web và lệnh bash theo quy tắc chung"`
