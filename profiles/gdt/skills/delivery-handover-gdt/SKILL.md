---
name: delivery-handover-gdt
description: >-
  Quy trình bàn giao 1 lượt trọn bộ cho tính năng/fix đa repo tại gdt-workspace:
  tra Planning -> test & build -> chia commit & push -> MantisBT -> TestLink ->
  GitLab Work Item -> cập nhật hàng loạt MR theo đúng template Default.md.
---

# Quy Trình Bàn Giao 1 Lượt (One-Shot Delivery Runbook)

Kích hoạt skill này khi người dùng muốn chuẩn hóa và đẩy bàn giao trọn bộ từ code đã sửa sang GitLab, MantisBT và TestLink (đặc biệt khi thay đổi liên quan nhiều repo như `ws-iam`, `gdt-ecom-integration`, `accounting-service`, `ws-api-gateway`, `ws-acct-frontend`).

## Bước 0: Đồng bộ nhánh & Chốt tên từ Google Sheet `Planning`
1. Kiểm tra `git status -sb`, `git stash list`, đối chiếu `HEAD` với `origin/<nhánh đích>` trên từng worktree:
   - Nếu nhánh đích vừa có merge mới mà `diff` trước khi sửa rỗng và là ancestor → dùng `git merge --ff-only origin/<nhánh đích>` để giữ nguyên code đang sửa.
2. Dùng skill `gsheets` tìm sheet `Planning` (`gsheets readonly list "Planning"`), đọc Sprint hiện tại để lấy đúng mã `[C.I.xxx]`, task cha và tên gốc. Kiểm tra độ rõ nghĩa của tên: **giữ nguyên mã `[C.I.xxx]`**, nếu tên gốc viết quá vắn tắt/mơ hồ khiến người đọc không hiểu thì diễn đạt lại cho rõ nghiệp vụ (độ dài ≤ 100 ký tự để dùng chung được cho cả TestLink & MantisBT) trước khi đồng bộ sang các bước sau.
3. Chạy build + unit test của từng repo bị chạm (Backend `mvn test`, Frontend `npx tsc --noEmit && npm run build`).

## Bước 1: Chia commit có nghĩa & Push (chỉ thực hiện khi người dùng yêu cầu rõ)
1. Tách các thay đổi thành từng commit độc lập theo mục đích (auth, OAuth, finance/sync, routing/client, UI common, pages).
2. Viết message tiếng Việt có dấu: `<type>(scope): <tóm tắt ≤ 72 ký tự>` + body liệt kê thay đổi & lý do (cấm Co-Authored-By / tên AI).
3. Stage bằng `git add <path>` từng file (bỏ qua `app.pid`, `.local/`; tách file `MM` bằng `git restore --staged <path>`), sau đó `git push -u origin <nhánh>`.

## Bước 2: Tạo / cập nhật MantisBT
1. Gọi `mantisbt:list_projects` và chốt project đích với người dùng (lưu ý tài khoản API có thể chỉ thấy các project được cấp quyền).
2. Viết mô tả **thuần chữ** (không Markdown `###`, `**`, backtick) theo khung `As-Is / To-Be / Phạm vi thực hiện / Lưu ý triển khai`.
3. Tiêu đề chuẩn: `Feature - [C.I.xxx] <Tên trên Planning>` (hoặc `Bug - ...`); đặt `handler: ducnvh`.

## Bước 3: Tạo Test Suite & Test Case trên TestLink (khi có thay đổi luồng/UI)
1. Đọc và tuân thủ 100% skill `testlink-qa-writing` (thuần tiếng Việt nghiệp vụ, HTML chuẩn `<p>`/`<br/>`/`•`, không `\n`, không `<code>`, không `<placeholder>`, tên TC ≤ 100 ký tự).
2. Đặt tên Suite khớp `[C.I.xxx] <Tên trên Planning>` trong project `ACCOUNTING` (`id=17`).
3. Sau khi tạo, gọi `testlink_list_test_cases(..., details="full")` để kiểm chứng định dạng.

## Bước 4: Tạo 1 GitLab Work Item tổng hợp bằng `glab issue create`
- Tiêu đề: `[C.I.xxx] <Tên trên Planning>`, assignee `ducnvh`.
- Nội dung Markdown gồm link bấm được tới:
  1. Planning (`C.I.xxx`), MantisBT (`#<id>`), TestLink (`Suite #<id>` & dải mã `TC_ACC-...`).
  2. Tóm tắt `As-Is / To-Be`.
  3. Danh sách toàn bộ MR theo đúng thứ tự merge (`ws-iam` / `backend` → `ws-api-gateway` → `ws-acct-frontend`).
  4. Lưu ý triển khai DevOps (env, Nginx/webhook, callback URL) & checklist kiểm thử.

## Bước 5: Tạo / cập nhật toàn bộ Merge Request đúng template `Default.md`
1. Đọc nguyên văn `.gitlab/merge_request_templates/Default.md` của repo.
2. Điền gọn nội dung riêng của repo đó vào đúng mục `1. Why`, `2. What`, `3. How to Test`, `4. Review` và tick checklist Author.
3. Tại dòng `- Related Issue / Task:`, chỉ ghim link **Work Item** đã tạo ở Bước 4 (dùng `Relates to #<id>` cho MR cùng repo với Work Item).
4. Ghi nội dung ra file trong thư mục `scratch/` của hội thoại và cập nhật bằng `glab mr update <mr> -R <repo> --description "$(cat <file>)"` để giữ nguyên 100% ký tự `$` trong công thức màu LaTeX.

## Bước 6: Khép vòng liên kết 2 chiều
- Gọi `mantisbt:add_note` vào ticket MantisBT với nội dung thuần chữ chứa URL bấm được của Work Item, tất cả MR theo thứ tự merge và TestLink Suite.
- Kiểm tra lại bằng `glab mr view` trên 1 MR và báo cáo danh sách link tổng hợp cho người dùng.
