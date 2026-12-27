---
id: Design:cong-ty-quy-trinh-dong-bo-5-he-thong-task
kind: Design
title: Quy trình khép kín đồng bộ 5 hệ thống khi làm và merge task (Planning/Sprint, GitLab Work Item/MR, MantisBT, TestLink)
owner_role: lead
keywords: gitlab, work item, merge request, closes, mantis, testlink, planning, sprint log, gi, gitid, usp, gsheets, glab, dod, workflow
summary: Quy trình 4 chặng (Trước khi code · Trong lúc code/test · Khi mở MR trước khi merge · Sau khi merge) đồng bộ đủ 5 hệ thống, kèm bẫy thực chiến (widget Development cần Closes trước khi merge, không tự đóng MantisBT, merge ngược hotfix/release về develop, đồng bộ Done/100% Planning và ProjectReports).
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-quy-tac-dien-usp-planning
  - type: related_to
    target: Design:cong-ty-video-agile-scrum
---

> **Loại: chuẩn thực hành (Runbook).** Đúc kết từ quy trình GitFlow/QA/Sprint Log của công ty và thực chiến rà soát Work Item, MR, MantisBT, TestLink và Google Sheet `Planning`/`Sprint_*`.

## 1. Bản đồ 5 hệ thống & Vai trò

| Hệ thống | Vai trò trong vòng đời task | Trường/trạng thái chốt |
|---|---|---|
| **Google Sheet `Planning` / `Sprint_*`** | Theo dõi tiến độ, ước lượng giờ, Point (`USP`/`PPS`) và mã Git (`GI`) | `Start Date`, `Est`, `HG:HN→HS`, `GI`, `USP`, `C=V`, `Remaining=0`, `Status=Done / 100%` |
| **GitLab Work Item (Issue / Task)** | Ticket kỹ thuật gốc gắn với từng mã `BI`/`SI` | Mô tả *As-Is / To-Be / Giải pháp*, link MantisBT, `state=closed` khi hoàn tất |
| **GitLab Merge Request (MR)** | Cổng review code & CI/CD trước khi đưa code vào nhánh chung | Link `Closes #<id>` (trước khi merge), `TestLink`, `≥ 2 reviewer`, CI pass |
| **MantisBT** | Theo dõi Bug / CR từ QA & vận hành | `Resolved` + ghi bản build/nhánh/MR chứa fix *(QA retest & `Closed`)* |
| **TestLink** | Quản lý bộ Test Case và bằng chứng chạy test | Test Case gắn `Keyword = mã BI`, đã chạy Happy Case trên Dev (`Pass/Fail`) |

---

## 2. Quy trình 4 chặng khép kín (End-to-End)

### Chặng 1 — Nhận & tạo task (TRƯỚC khi code)
1. **Trên `Planning`:** Điền ngay `Start Date (H)`, `Est (MH)`, và 4 cột chấm điểm `HG, HI, HK, HM` kèm giải thích ngắn `HH, HJ, HL, HN` để tự ra `HS (PPS)` *(chi tiết xem `Design:cong-ty-quy-tac-dien-usp-planning`)*.
2. **Trên `Sprint_*`:** Cột `J (USP)` dùng công thức `INDEX/MATCH` kéo từ `Planning!$HS:$HS` (không gõ cứng, không đặt `=K<r>` gây circular `#REF!`).
3. **Trên GitLab:** Tạo **Work Item (Issue/Task)** trên repo chính của tính năng trước khi mở MR; mô tả rõ *As-Is / To-Be / Hướng xử lý* và dẫn link MantisBT (nếu là Bug/CR).
4. **Điền ngay cột `C (GI)` trên `Sprint_*`:** Gắn hyperlink tới Work Item vừa tạo ngay từ đầu sprint, tránh dồn cuối sprint mới điền.

### Chặng 2 — Code & Test (TRƯỚC khi mở MR)
1. **Nhánh & Commit:** Tạo nhánh `<type>/<ticket>-<slug>` (`feature/*` tách từ `develop`, `fix/*` từ `release/*`, `hotfix/*` từ `main`; **cấm `bugfix/*`**). Liquibase changeset mới luôn đặt `author: ducnvh`.
2. **TestLink:** Đẩy bộ Test Case lên TestLink (gắn `Keyword = mã BI`), và **chạy Happy Case trên môi trường Dev**, cập nhật kết quả (`Pass`/`Fail`) lên TestLink — không chỉ đẩy case rỗng mà quên ghi nhận kết quả thực thi.

### Chặng 3 — Mở Merge Request (BẮT BUỘC TRƯỚC khi merge)
1. **Bắt buộc ghi từ khóa `Closes` ngay trong Description của MR trước khi merge:**
   - Cùng repo với Work Item: `Closes #<iid>`
   - Khác repo với Work Item (FE, IAM, SDK, API Gateway...): `Closes <group>/<repo>#<iid>`
   - *Lý do:* GitLab chỉ tự hiển thị MR trong widget **`Development` (`closingMergeRequests`)** và tự đóng Work Item khi `Closes ...` có mặt **trước/tại thời điểm merge**.
2. **Đủ 3 phần theo chuẩn MR:**
   - `## Ticket`: link Work Item + link MantisBT (nếu có) + dòng `Closes ...`
   - `## Tóm tắt thay đổi`: phạm vi file/chức năng chính
   - `## Test`: link/Keyword TestLink + bằng chứng test pass
3. **Điều kiện merge:** CI xanh + đủ `≥ 2 reviewer` duyệt.

### Chặng 4 — Sau khi MR được merge (Cổng DoD)
1. **Merge ngược nhánh dùng chung:** Nếu là `hotfix/*` vào `main` hoặc `release/*` vào `main`, **merge ngược về `develop`** ngay để không mất fix ở sprint sau.
2. **Cập nhật MantisBT (nếu là Bug/CR):** Chuyển trạng thái sang **`Resolved`** và comment rõ bản build / nhánh / link MR chứa fix. **KHÔNG tự chuyển sang `Closed`** (để QA retest và đóng theo đúng quy trình QA).
3. **Cập nhật `Sprint_*`:**
   - Tick `C = V` khi task hoàn thành.
   - Cập nhật đủ `Hours Worked` và đưa toàn bộ `Remaining Hours (AB:AM)` về `0` (kiểm tra không bị số âm hoặc `#REF!`).
   - Đảm bảo cột `C (GI)` đã có hyperlink Work Item.
4. **Đồng bộ `Planning`:** Đổi `Status = Done`, `PCT = 100%` cho task lá; nếu mọi task con đã `Done`, đóng luôn cả task cha để không bị đếm nhầm vào thống kê **task quá hạn**.
5. **Cập nhật báo cáo tổng (`ProjectReports-*`):** Khi có đợt release hoặc upgrade hạ tầng, cập nhật trạng thái vào cột sprint mới nhất trên tab báo cáo dự án để PM/quản lý nắm được tiến độ phát hành.

---

## 3. Bẫy thực chiến & Cách phòng ngừa

1. **Ghi `Closes #<id>` sau khi MR đã merge không hiện vào widget `Development`:**
   - GitLab Work Item loại `Task` đọc bảng `closingMergeRequests` được tính lúc mở/merge MR; sửa mô tả sau khi đã merge **không hồi tố** vào widget `Development`.
   - *Cách xử lý chuẩn:* Luôn ghi `Closes ...` **trước khi bấm Merge**. Nếu lỡ merge rồi, phải chèn thêm mục `## Merge Requests liên quan` chứa danh sách URL các MR đã merge thẳng vào phần **`Description` của Work Item** để người đọc mở link thấy ngay.
2. **Một lỗi phát sinh 2 Issue / 2 MR (một MR treo cũ, một hotfix mới đã merge):**
   - Chỉ gắn vào `Sprint_*` bản **đã merge thực tế**. Bản treo cũ ghi chú trỏ sang bản đã merge rồi đóng cho sạch, không cộng dồn hoặc gắn nhầm link chưa merge.
3. **Không tạo GitLab Work Item cho task không có code:**
   - Các dòng họp Scrum (`Demo & Retro`, `Planning`, `Grooming`), release coordination thuần quản lý không cần ép tạo GitLab Issue; chỉ gắn `GI` cho các task có code, cấu hình, script hoặc test kỹ thuật gắn với repo.
4. **Owner Guard khi ghi Google Sheet dùng chung:**
   - Trước khi chạy `gsheets mutate batch`, luôn lọc đúng `Responsible == <tên người dùng>`, đọc trước `FORMULA` và kiểm tra lại sau khi ghi.

---

## 4. Cổng kiểm tra nhanh 8 điểm trước khi báo xong (DoD Checklist)

- [ ] GitLab Work Item đã tạo, mô tả rõ và có link MantisBT (nếu Bug/CR).
- [ ] Cột `C (GI)` trên `Sprint_*` đã có hyperlink Work Item.
- [ ] TestLink đã có Test Case gắn `Keyword = mã BI` và đã chạy ghi nhận kết quả Dev (`Pass`).
- [ ] Mọi MR liên quan (kể cả repo FE/SDK/IAM) đều có `Closes ...` trong Description **trước khi merge**.
- [ ] Đã merge ngược `hotfix/*` / `release/*` về `develop` (nếu có).
- [ ] MantisBT đã chuyển `Resolved` kèm note build/nhánh/MR (không tự `Closed`).
- [ ] `Sprint_*`: `C = V`, `Remaining Hours = 0` (không âm / `#REF!`), `USP` đúng công thức `INDEX/MATCH` từ `Planning!HS`.
- [ ] `Planning`: `Status = Done`, `PCT = 100%` (kể cả task cha) và đã cập nhật `ProjectReports-*` nếu là đợt release.
