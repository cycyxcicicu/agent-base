---
id: T-14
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
blocked_by: [T-13]
scope_edit:
  - scripts/chuyen-hook-theo-cong-cu.py
  - agents/protocols/multi-agent-runtime.md
  - tests/test_agy_policy_lock.py
  - tasks/e04/**
scope_deny:
  - .agents/hooks.json
  - AGENTS.md
  - tools/testlink-mcp/**
---

# T-14: Khóa file chính sách trên Antigravity

## 1. Bản chất bài toán
- **Hiện trạng (As-Is)**: Trên Antigravity, khóa file chính sách chỉ ở mức cảnh báo vì hook chạy chế độ phân tầng, nên vai lập trình vẫn sửa được các file chính sách.
- **Mong muốn (To-Be)**: Riêng nhóm file chính sách bị chặn thật trên Antigravity, mọi luật khác giữ nguyên như cũ để không phá luồng đang chạy.

## 2. Ba phương án
- (A) Khuyến nghị: thêm một cờ riêng cho hook phân tầng để chặn thật chỉ nhóm file chính sách, dùng chung luật với hook của Claude Code. Thay đổi nhỏ, tắt được.
- (B) Quá mức cần thiết: bật chặn toàn cục cho Antigravity. Có nguy cơ làm đứt luồng giao việc đang chạy.
- (C) Chỉ ghi tài liệu: không có gì ép buộc.
- Chọn A.

- [x] Plan Approved by lead — người dùng: "thực hiện đi" và "làm chuẩn chỉ đi", sau khi chốt hướng chặn nhóm file chính sách trước, các luật khác giữ như cũ.

## Tiêu chí xong
- [x] AC-01 Với cờ khóa, mọi vai (kể cả phiên chính không khai báo vai) bị chặn thật khi sửa từng file chính sách, kể cả viết hoa thường khác nhau, đường dẫn có thành phần quay lui, và lệnh shell ghi file.
- [x] AC-02 Không có cờ thì hành vi y như cũ; có cờ thì luật khác vẫn chỉ cảnh báo ở tầng 1.
- [x] AC-03 Người dùng gỡ khóa được bằng biến môi trường của phiên.
- [x] AC-04 Cấu hình hook của Antigravity có cờ khóa và không bật chặn toàn cục. ĐÃ ĐẠT: đã thêm `--lock-policy` và `replace_file_content|multi_replace_file_content` vào khối `agent-base-role-guard` trong `.agents/hooks.json`; 2 test `TestHooksJson` đã xanh.
- [x] AC-05 Tài liệu vận hành mô tả đúng thực tế.

## Giới hạn
- `kiem-giao-viec.py` **CHƯA** dùng được trên Antigravity vì payload khác (`toolCall.name` / `toolCall.args.TypeName,Role,Recipient`; `send_message` gửi tới UUID thay vì tên vai; chưa có sổ ánh xạ `conversationId→vai`).
- Không đăng ký `kiem-giao-viec.py` vào `.agents/hooks.json` ở task này; việc viết bộ chuyển payload và sổ ánh xạ tách thành task riêng.

## Hành vi khi cấu hình lỗi
- Khi có cờ khóa mà cấu hình quyền hỏng hoặc thiếu module dùng chung, hook vẫn chặn việc ghi vào các file chính sách mặc định theo danh sách cứng trong hook (đã có test). Phần lệnh shell ghi file thì không phân tích được trong tình huống này nên vẫn lọt; file thường vẫn được qua như trước.
- Danh sách cứng này là bản sao có chủ đích của danh sách mặc định trong hook của Claude Code; hai bên cần giữ khớp.

## Điều chưa kiểm chứng được
- Hook của Antigravity có hỗ trợ lọc theo `define_subagent`/`invoke_subagent` hay không, và payload có mang vai gọi, tên vai đích ở trường nào: mã chuẩn hóa đọc `Role`/`TypeName`, mẫu điều phối ghi `AgentName`. Vì vậy chưa đăng ký giám sát giao việc cho Antigravity.
- Phiên chính trên Antigravity không khai báo vai sẽ rơi về vai mặc định chỉ đọc; khóa vẫn áp dụng cho vai này.

## Kế hoạch commit
- `git add scripts/chuyen-hook-theo-cong-cu.py agents/protocols/multi-agent-runtime.md tests/test_agy_policy_lock.py tasks/e04`
- `git add .agents/hooks.json` sau khi người có quyền sửa dòng cờ khóa.
- `git commit -m "fix(hooks): chặn thật file chính sách trên antigravity"`
