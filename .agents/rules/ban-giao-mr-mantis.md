---
trigger: model_decision
description: "Bàn giao đa repo: MantisBT, TestLink, GitLab Work Item và MR."
---

# Quy tắc Bàn Giao Đa Repo, MantisBT, TestLink & GitLab MR

> Quy trình chi tiết 7 bước nằm ở skill `delivery-handover-gdt`. Áp dụng rule này mỗi khi commit đa repo, tạo/sửa MantisBT, TestLink hoặc GitLab Work Item / Merge Request.

## 1. Chốt tên chuẩn từ Planning trước khi tạo ticket/suite/MR
- Trước khi tạo MantisBT, TestLink Suite, GitLab Work Item hoặc MR, tra Google Sheet `Planning` (Sprint hiện hành) bằng `gsheets` để lấy đúng mã `[C.I.xxx]` và tên task chuẩn.
- **Tên task phải rõ nghĩa cho người đọc:** Luôn giữ đúng mã `[C.I.xxx]` từ `Planning` để truy vết, nhưng nếu tên trên `Planning` viết tắt, quá ngắn hoặc người đọc ngoài (PM/QA/Dev khác) đọc không hiểu phạm vi thì **chủ động sửa/làm rõ bằng tiếng Việt nghiệp vụ** (vẫn bám sát ý gốc) rồi dùng thống nhất tên đã chuẩn hóa đó cho MantisBT, TestLink, Work Item và MR.

## 2. Quy chuẩn MantisBT
- **Thuần chữ 100%:** Cấm dùng Markdown (`###`, `**`, backtick) trong `description`, `additional_information` và `note`. Dán URL đầy đủ (`https://...`) để MantisBT tự chuyển thành link bấm được.
- **Ngôn ngữ nghiệp vụ:** Viết theo khung `As-Is (Hiện trạng)` / `To-Be (Mong muốn)` / `Phạm vi thực hiện`, không nhồi tên class/hàm/file code trừ khi thật sự là cấu hình triển khai.
- **Người xử lý (`handler`) & Project:** Mặc định gán `handler: ducnvh` (không gán nhầm sang tài khoản API `ducnvhdev`). Liệt kê các project API nhìn thấy để chốt đúng nơi tạo trước khi mở ticket.

## 3. Quy chuẩn GitLab Work Item & Merge Request
- Khi thay đổi trải trên ≥ 2 repo: tạo **1 Work Item tổng hợp** làm đầu mối duy nhất (chứa Planning `[C.I.xxx]`, link MantisBT, TestLink Suite, danh sách MR theo thứ tự merge và lưu ý DevOps).
- **Bảo toàn template MR:** Luôn đọc `.gitlab/merge_request_templates/Default.md` của repo trước khi tạo/sửa MR; giữ nguyên 100% cấu trúc, emoji, comment và Checklist (ghi file scratch + `--description "$(cat ...)"` để không hỏng ký tự `$` trong công thức màu LaTeX).
- **Không nhồi thừa vào từng MR:** Chỉ điền gọn `Why / What / How to Test / Review` cho đúng repo đó; link Work Item đặt đúng dòng `- Related Issue / Task:` (dùng `Relates to #<id>` ở MR cùng repo thay vì `Closes #<id>` nếu còn MR ở repo khác).

## 4. Commit sạch đa repo (nhắc lại quy tắc an toàn)
- Tách commit theo nhóm nghiệp vụ với message tiếng Việt có dấu (`<type>(scope): <tóm tắt ≤ 72 ký tự>` + body giải thích rõ).
- Chỉ `git add <từng đường dẫn cụ thể>`; file đang `MM` cần dời sang commit sau dùng `git restore --staged <path>`; bỏ qua `app.pid` và `.local/`.
- **Đặt tên nhánh đúng hook GitLab:** Luôn dùng tiền tố `feature/<mã>-<mô-tả>` (hoặc `fix/` / `release/` / `hotfix/`); **không** dùng `feat/*` vì hook GitLab sẽ từ chối khi push.
- **Kiểm tra nhánh đích MR trước khi tạo:** Luôn chỉ định `--target-branch develop` (GitLab mặc định chọn `main` dễ làm MR dư hàng trăm file ngoài phạm vi).
- **Gộp gọn Liquibase trước khi push MR:** Trong cùng một task/nhánh mới chưa merge lên `develop`, gộp các file SQL migration phát sinh thành 1 file gọn (`author: ducnvh`) thay vì để rải rác nhiều file vá nhỏ.
