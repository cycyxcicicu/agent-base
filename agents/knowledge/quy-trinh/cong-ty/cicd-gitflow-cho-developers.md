---
id: Design:cong-ty-cicd-gitflow
kind: Design
title: CI/CD và quy trình nhánh Git cho Developer (slide bàn giao công ty)
owner_role: lead
keywords: cicd gitlab gitflow nhánh release hotfix tag staging production code review squash rebase force-with-lease flake8 eslint snyk scan-code
summary: Quy tắc CI tự động (flake8, ESLint, Snyk), vai trò từng nhánh, quy trình release và hotfix, review bắt buộc hai vai trò Tech Lead và PM, thời hạn review 24 đến 48 giờ, mức ưu tiên xử lý lỗi quét mã.
version: 1
relations:
  - type: related_to
    target: Source:company-process
---

# CI/CD và quy trình nhánh Git cho Developer (slide bàn giao công ty)

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/S08/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: Slide bàn giao và đào tạo CICD cho developers-ver2.pptx

## 1. Quy tắc, quy trình, tiêu chuẩn

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 1-8
- Quy tắc kiểm tra tự động: Tự động kiểm tra code mỗi khi push lên repository (scan code bằng flake8 cho Python, ESLint; scan bảo mật bằng Snyk) — "Tự động kiểm tra code mỗi khi push lên repository" — (slide 3)
- Quy tắc triển khai môi trường Test/Staging: Tự động build & deploy lên môi trường Test/Staging — "Tự động build & deploy lên môi trường Test/Staging" — (slide 3)
- Quy tắc triển khai Production: Deploy Production bắt buộc yêu cầu phê duyệt thủ công, kiểm soát qua biến `ENABLE_*` và `CI_COMMIT_BRANCH` — "Deploy Production yêu cầu phê duyệt thủ công" — (slide 3)
- Quy tắc phân định vai trò nhánh:
  - `main/master`: Base on (trống), Merge in (trống), Mục đích: "Mã nguồn sẵn sàng deploy cho khách hàng", Môi trường: `production` — (slide 4, s004_image10.png)
  - `release/*`: Base on `develop`, Merge in `main` và `develop`, Mục đích: "Chuẩn bị cho 1 lần release cụ thể. Chỉ các branch fix cho lần release đó mới được merge vào", Môi trường: `staging` — (slide 4, s004_image10.png)
  - `develop`: Base on `main`, Merge in (trống), Mục đích: "Chứa mã nguồn tích hợp từ các tính năng đang phát triển, đại diện cho bản dựng gần đây nhất đã vượt qua kiểm tra cơ bản.", Môi trường: `test/uat` — (slide 4, s004_image10.png)
  - `feature/*`: Base on `develop`, Merge in `develop`, Mục đích: "Phát triển tính năng mới hoặc sửa lỗi nhỏ." — (slide 4, s004_image10.png)
  - `fix/*`: Base on `release`, Merge in `release`, Mục đích: "Fix lỗi trên release" — (slide 4, s004_image10.png)
  - `hotfix/*`: Base on `main`, Merge in `main`, Mục đích: "Khắc phục lỗi nghiêm trọng trên môi trường Production ngay lập tức." — (slide 4, s004_image10.png)
- Quy tắc đặt tên nhánh: Feature bắt buộc đặt dạng `feature/[feature_name]`; Fix bug bắt buộc đặt dạng `hotfix/[hotfix_name]` (hoặc `hotfix/[hostfix_name]`) — "Feature: feature/[feature_name]; Fix bug: hotfix/[hotfix_name]" — (slide 5, slide 7)
- Quy tắc bảo toàn nhánh feature: Các nhánh feature KHÔNG được xóa nhằm mục đích truy vết lịch sử — "Các nhánh feature KHÔNG được xóa (truy vết lịch sử)" — (slide 5, slide 7)
- Tiêu chuẩn thông điệp commit: Định dạng bắt buộc `[account] [feature_name] [message]` (hoặc `[account_commit] [feature_name] [message]`), commit nhỏ, rõ nghĩa — "Format: [account] [feature_name] [message]" — (slide 5, slide 7, slide 8)
- Quy tắc bảo mật mã nguồn: Tuyệt đối không commit thông tin cấu hình riêng tư / nhạy cảm — "Không commit thông tin cấu hình riêng tư / nhạy cảm" — (slide 5, slide 7)
- Tiêu chuẩn Tag phát hành: Format `vMAJOR.MINOR.PATCH` (hoặc `x.x.x`), trong đó MAJOR (1): Breaking changes, thay đổi lớn về architecture; MINOR (2): Thêm features mới, backward compatible; PATCH (3): Bugfixes, không thay đổi functionality. Ví dụ: `v1.0.0-rc`, `v1.0.0` — "Format: vMAJOR.MINOR.PATCH" — (slide 5, slide 7)
- Quy trình chuẩn bị Merge Request: Bắt buộc merge (hoặc rebase) từ Develop vào nhánh đang làm trước khi tạo MR để tự giải quyết triệt để conflicts — "Bắt buộc merge từ Develop vào nhánh đang làm trước khi tạo MR" — (slide 5, slide 7, slide 8)
- Quy trình sau khi tạo MR: Tác giả MR phải chủ động ping reviewer — "Sau khi tạo MR → ping reviewer chủ động" — (slide 5, slide 7)
- Tiêu chuẩn phê duyệt Merge Request: Bắt buộc đủ 2 approvals gồm Tech Lead và Project Manager — "Cần 2 approvals: Tech Lead + Project Manager" — (slide 5)
- Điều kiện bắt buộc để Merge: (1) CI Pipeline scan-code: PASSED; (2) Approvals: 2/2 (Leader + PM); (3) Conflicts: Resolved — "Điều kiện merge: CI Pipeline scan-code: PASSED; Approvals: 2/2 (Leader + PM) · Conflicts: Resolved" — (slide 5)
- Checklist Merge Request đầy đủ trên slide 18 gồm 5 mục (đối chiếu nguồn 29/11/2026; ghi chú người trình bày ở slide 5 chỉ nêu 3 mục đầu): (1) CI Pipeline scan-code PASSED; (2) CI Pipeline scan-security PASSED; (3) Approvals 2/2 (Leader + PM); (4) Conflicts resolved; (5) Đã merge từ Develop vào nhánh làm việc trước khi tạo MR.
- Quy tắc cấm kỵ: Tuyệt đối không bao giờ push trực tiếp lên nhánh main mà chưa được review — "⚠ Không bao giờ push trực tiếp lên nhánh main mà chưa được review" — (slide 5)
- Quy trình triển khai Develop: Tự động build và deploy mỗi khi có thay đổi trên nhánh develop — "Automatically build and deploy whenever there is a change in develop branch" — (slide 7)
- Quy trình triển khai Staging: Sau khi release nhánh develop sang staging, kích hoạt CI process (staging, build, test, scanning); thêm tag vào nhánh và kích hoạt thủ công quy trình deployment — "Add tag to the branch and manually trigger the deployment process" — (slide 7)
- Quy trình triển khai Live: Sau khi release nhánh staging, CI process được kích hoạt (staging, build, test, scanning); thêm tag vào nhánh và kích hoạt thủ công quy trình deployment — "Add tag to the branch and manually trigger the deployment process" — (slide 7)
- Quy trình 6 bước phát triển trên nhánh feature: (1) Code -> (2) Test (local) -> (3) Commit -> (4) Merge from develop to feature -> (5) Fix conflict & test -> (6) Create merge request to dev branch — "Feature n: 1. Code 2. Test 3. Commit 4. Merge from develop to feature 5. Fix conflict & test 6. Create merge request to dev branch" — (slide 7, slide 8)

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 9-16
- Quy tắc code review: Bắt buộc code review, ưu tiên 2 người review trước khi merge để tăng chất lượng code, phát hiện sớm lỗi logic, style và kiến trúc — "Bắt buộc code review, ưu tiên 2 người review trước khi merge" — (slide 9, s009_image14.png)
- Quy tắc dọn dẹp commit: Nên squash hoặc rebase trước khi merge nếu team muốn lịch sử commit gọn — "Nên squash hoặc rebase trước khi merge nếu team muốn lịch sử commit gọn" — (slide 9, s009_image14.png)
- Lựa chọn công cụ làm gọn lịch sử: Dùng Squash (`git rebase -i HEAD~n/<commit-hash>`) khi làm một mình trên 1 branch; dùng Reset soft (`git reset --soft HEAD~n/<commit-hash>`) khi làm chung branch để giữ timeline — "Squash: nhanh, đơn giản... hợp khi làm một mình trên 1 branch... Reset --soft: phức tạp hơn, giữ lại timeline của commit; hợp khi làm chung branch" — (slide 10)
- Quy tắc an toàn khi force push: Khuyến nghị dùng `git push --force-with-lease` (chỉ chấp nhận nếu remote chưa bị người khác push thêm) thay vì `git push --force` thô bạo — "git push --force-with-lease: chỉ chấp nhận nếu remote chưa bị người khác push thêm" — (slide 10)
- Nguyên tắc tạo nhánh release: Chỉ tạo release branch khi feature trên develop đã hoàn tất và ổn định — "Chỉ tạo release branch khi feature trên develop đã hoàn tất và ổn định" — (slide 9, s009_image14.png)
- Quy trình kiểm thử staging: Tag phiên bản release, chạy CI/CD cho staging, thực hiện test kỹ trước khi đẩy production — "Tag phiên bản release, chạy CI/CD cho staging, thực hiện test kỹ trước khi đẩy production" — (slide 9, s009_image14.png)
- Quy trình xử lý lỗi khẩn cấp (Hotfix): Hotfix phải xuất phát từ main, sửa nhanh, test xong thì merge ngược về develop và nếu cần thì về release — "Hotfix phải xuất phát từ main, sửa nhanh, test xong thì merge ngược về develop và nếu cần thì về release" — (slide 9, s009_image14.png)
- Quy tắc gắn Tag version: Tag version sau mỗi lần release hoặc hotfix theo chuẩn `vMAJOR.MINOR.PATCH` (hoặc `<MAJOR>.<MINOR>.<PATCH>`); mỗi lần release = 1 lần tag; deploy Production luôn theo tag; chủ yếu tag trên nhánh main — "Mỗi lần release = 1 lần tag; Deploy Production luôn theo tag; Chủ yếu tag trên nhánh main" — (slide 9, slide 13)
- Quy ước đặt tên nhánh: Phải tuân theo cú pháp `<type>/<type-short-description>` với các type được duyệt: `feature/`, `fix/`, `hotfix/`, `release/`, `chore/`, `refactor/`, `docs/`, `devops/` — "<type>/<type-short-description>" — (slide 12)
- Quy ước tiêu đề commit & Merge Request: Tuân theo cấu trúc `<type>(scope): <short summary>` hoặc `[account_commit] [feature_name] [message]` với các type: `feat`, `fix`, `chore`, `refactor`, `docs`, `test`, `cicd`, `build`, `perf` — "<type>(scope): <short summary>" — (slide 10, slide 12, slide 13)
- Quy tắc nội dung bắt buộc của Merge Request: MR bắt buộc phải có đầy đủ 4 mục: `Description` (mô tả thay đổi), `Ticket link` (liên kết task/issue), `Change summary` (tóm tắt thay đổi), `Test evidence` (link test case, screenshot) — "Must contain: Description, Ticket link, Change summary, Test evidence" — (slide 13)
- Chính sách phân quyền duyệt Merge Request: Mọi thay đổi lên main phải qua MR; tối thiểu ≥ 2 reviewers (PM/TechLead) có role Maintainer nhận review và approve code từ MR của Developer — "Tối thiểu ≥ 2 reviewers (PM/TechLead) có role Maintainer nhận review và approve code từ MR của Developer" — (slide 13)
- Điều kiện kích hoạt toàn bộ Pipeline: `ENABLE_BUILD = "true"` VÀ `CI_COMMIT_BRANCH ∈ {develop | staging | main}` HOẶC `CI_COMMIT_TAG` được tạo — "ENABLE_BUILD = "true" AND CI_COMMIT_BRANCH ∈ {develop | staging | main} OR CI_COMMIT_TAG được tạo" — (slide 14)
- Quy tắc phân tầng Stage CI:
  - Nhánh `feature/*` và `hotfix/*`: CHỈ chạy SCAN ONLY (`scan-code` và `scan-security`), tuyệt đối không build / deploy — (slide 14, slide 15)
  - `scan-code` & `scan-security` chạy trên TẤT CẢ branch/tag — (slide 15)
  - Các stage còn lại (`check-variables`, `build`, `scan-image`, `upload-reports`, `trigger`, `deploy-*`) chỉ chạy trên `develop`, `staging`, `main`, hoặc `tag` — (slide 15)
- Quy trình triển khai môi trường Test/Staging/Production:
  - `develop`: Tự động build & deploy lên môi trường Test (`ENVIRONMENT=test`) — (slide 14)
  - `staging` / `release/*`: Tự động build & deploy lên môi trường Staging (`ENVIRONMENT=stg`) — (slide 14)
  - `main` / tag (`*.*.*`): Triển khai thủ công (Manual Approval) lên Production (`ENVIRONMENT=prod`) qua cổng kiểm soát Manual gate — (slide 14, slide 16)
- Tiêu chuẩn 5 điều kiện Approve triển khai Production:
  1. Unit Test & Integration Test đạt 100%
  2. Báo cáo scan code tải lên S3 không có lỗi Critical / High
  3. Không có lỗi bảo mật mức Critical / High (quét Snyk)
  4. PM/TechLead đã review code và đồng ý phê duyệt
  5. Image deploy phải chính là Image đã test trên Staging (cùng `IMAGE_TAG`) — (slide 16)
- Quy tắc khi Reject Production: Pipeline dừng ngay lập tức, không có bất kỳ thay đổi nào được áp dụng lên Production — "Nếu REJECT: Pipeline dừng ngay lập tức; Không có thay đổi nào được áp dụng lên Production" — (slide 16)

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 17-21
- Tiêu chuẩn công cụ kiểm tra tự động (Automated CI Scan): Python dùng `flake8` kết hợp `Black formatter` để kiểm tra chuẩn `PEP 8` và bắt lỗi cú pháp (syntax errors); JavaScript/TypeScript dùng `ESLint` để bảo đảm best practices và style consistency — "Python: flake8 + Black formatter → PEP 8, syntax errors; JS/TS: ESLint → best practices, style consistency" — (slide 18)
- Điều kiện tiền đề yêu cầu review: Pipeline `scan-code` bắt buộc phải `PASS` trước khi gửi yêu cầu review (request review) cho Tech Lead / PM — "Pipeline scan-code phải PASS trước khi request review" — (slide 18)
- Mức độ ưu tiên xử lý lỗi kiểm tra mã: Lỗi `CRITICAL` bắt buộc Developer phải sửa ngay; Cảnh báo (Warning) tại các thư mục non-core (như tests, scripts) được xem xét sửa — "Lỗi CRITICAL → Developer phải fix ngay; Warning ở thư mục non-core (tests, scripts) → xem xét sửa" — (slide 18)
- SLA thời gian Manual Code Review: Tech Lead thực hiện review trong vòng 24–48 giờ; Project Manager (PM) review song song — "Tech Lead review trong vòng 24–48 giờ; Project Manager (PM) review song song" — (slide 18)
- Vòng lặp phản hồi code review: Developer chỉnh sửa code theo phản hồi/nhận xét của reviewer → push code mới → reviewer thực hiện review lại — "Developer fix nếu có nhận xét → push lại → review lại" — (slide 18)
- Quy tắc định danh người review bắt buộc: Bắt buộc đủ 2 vai trò: Tech Lead (Người dẫn dắt kỹ thuật của team) và Project Manager (Người quản lý dự án); cần ĐỦ 2 approvals (2/2) mới được phép merge — "Cần ĐỦ 2 approvals mới được merge" — (slide 18)
- Tiêu chuẩn 5 tiêu chí Checklist Merge Request bắt buộc đạt (100%):
  1. `PASSED`: CI Pipeline scan-code
  2. `PASSED`: CI Pipeline scan-security
  3. `2/2`: Approvals (Leader + PM)
  4. `DONE`: Conflicts resolved
  5. `DONE`: Merge từ Develop trước khi tạo MR — (slide 18)
- Kiến trúc luồng triển khai GitOps / CI-CD: Mã nguồn sau khi qua kiểm tra `flake8`, `Snyk` được đóng gói Docker image, quét bảo mật qua `Trivy`, đẩy lên AWS ECR; các báo cáo scan được upload lên AWS S3; `Argocd` lắng nghe và đồng bộ thay đổi từ `Helm Repo` để triển khai lên cụm AWS EKS — "sơ đồ luồng GitLab CI -> AWS Cloud" — (slide 17, s017_image11.png)
- Tiêu chuẩn thông tin bắt buộc trong Release Note: Release Note phải bao gồm 10 khối thông tin chính (Project Information, New features/modules/UI, Fixed bugs, Compatibility/Breaking changes cảnh báo, Known issues, Technical changes, Deployment Information, Quality assurance proof, Scope & scale summary, Review/approval confirmation) — "Release Note cần có các thông tin..." — (slide 19)
- Mục tiêu quản trị bản phát hành (Release Note Governance): Chuẩn hóa release process, Tăng khả năng traceability, Hỗ trợ deployment & rollback, Đồng bộ thông tin đa bộ phận (Dev, DevOps, Business), Giảm thiểu rủi ro khi release production — "Những thông tin này nhằm..." — (slide 19)
- Chuỗi 8 bước vòng đời phát triển thực tế theo GitFlow: (1) Tạo feature branch -> (2) Commit theo convention -> (3) Push code lên GitLab -> (4) Tạo Merge Request -> (5) Kích hoạt CI/CD pipeline tự động -> (6) Build, test, scan và deploy -> (7) Merge release lên main -> (8) Tag version release — "Mô phỏng quy trình phát triển và release thực tế theo GitFlow" — (slide 20)

## 2. Biểu mẫu, cột, trường, ID

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 1-8
- Bảng Các nhánh và vai trò của nhánh (slide 4):
  - Cột: `Branch`, `Base on`, `Merge in`, `Purpose`, `Environment`
- Bảng Quy trình phát triển (slide 8):
  - Cột: `STT`, `Công việc cần làm`, `Best Practice`, `Giải thích`
- Mẫu quy ước đặt tên nhánh:
  - Feature: `feature/[feature_name]`
  - Hotfix: `hotfix/[hotfix_name]`
- Mẫu cú pháp commit message:
  - `[account] [feature_name] [message]` (hoặc `[account_commit] [feature_name] [message]`)
- Mẫu định dạng Tag phát hành:
  - `vMAJOR.MINOR.PATCH` (hoặc `x.x.x`), ví dụ: `v1.0.0-rc`, `v1.0.0`, `1.0.0`
- Các biến điều khiển CI/CD:
  - `ENABLE_*`
  - `CI_COMMIT_BRANCH`

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 9-16
- Bảng Quy trình phát triển (STT 7 - 12):
  - Cột: `STT`, `Công việc cần làm`, `Best Practice`, `Giải thích`
- Ma trận phân bổ pipeline:
  - Cột: `Nhánh Git`, `Môi trường`, `Triển khai`, `Stages`, `Ghi chú`
- 10 Stage ID trong pipeline:
  1. `check-variables`
  2. `scan-code`
  3. `scan-security`
  4. `build`
  5. `scan-image`
  6. `upload-reports`
  7. `trigger`
  8. `deploy-lambda`
  9. `deploy-sfn`
  10. `deploy-ocr`
- Biểu mẫu nội dung Merge Request (Template trường nhập):
  - Tiêu đề: `<type>(scope): <short summary>`
  - Trường `Description`: Mô tả thay đổi
  - Trường `Ticket link`: Liên kết task/issue
  - Trường `Change summary`: Tóm tắt thay đổi
  - Trường `Test evidence`: Link test case, screenshot
- Biến môi trường và cờ điều khiển:
  - `ENABLE_BUILD`: Cờ cho phép build (giá trị `"true"`)
  - `CI_COMMIT_BRANCH`: Tên nhánh commit (`develop`, `staging`, `main`)
  - `CI_COMMIT_TAG`: Tag phát hành được gắn
  - `ENVIRONMENT`: Định danh môi trường triển khai (`test`, `stg`, `prod`)
  - `IMAGE_TAG`: Định danh tag của container image trên ECR

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 17-21
- Bảng Checklist Merge Request (slide 18):
  - `CI Pipeline scan-code`: Yêu cầu `PASSED`
  - `CI Pipeline scan-security`: Yêu cầu `PASSED`
  - `Approvals (Leader + PM)`: Yêu cầu `2/2`
  - `Conflicts resolved`: Yêu cầu `DONE`
  - `Merge từ Develop trước khi tạo MR`: Yêu cầu `DONE`
- Mẫu cấu trúc các mục thông tin Release Note (slide 19):
  1. `Project Information` (Thông tin dự án: version, repo, tag, hash...)
  2. `New Features / New Modules / Services / UI/UX enhancements` (Tính năng và giá trị nghiệp vụ mới)
  3. `Bug Fixes` (Danh sách lỗi đã xử lý)
  4. `Breaking Changes / Compatibility Warnings` (API changes, Config changes, Authentication changes...)
  5. `Known Issues / Risks` (Vấn đề tồn đọng)
  6. `Technical & Infrastructure Changes` (Thay đổi kỹ thuật hệ thống)
  7. `Deployment Information` (Hướng dẫn và thông tin deploy/rollback)
  8. `Quality Assurance / Test Evidence` (Bằng chứng đạt kiểm tra chất lượng)
  9. `Scope & Scale Summary` (Phạm vi, quy mô release)
  10. `Approval Confirmation` (Xác nhận phê duyệt từ PM/TechLead)
- Danh mục tài nguyên Kubernetes được quản lý bởi ArgoCD trong EKS (slide 17):
  - `pod`
  - `ing` (Ingress)
  - `svc` (Service)
  - `hpa` (Horizontal Pod Autoscaler)
  - `secret`
  - Deployment / ReplicaSet

## 3. Liên kết với phần, sheet, mục khác

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 1-8
- Liên kết với S08-c002 (slide 9-16): Đi sâu vào Git Rules (Slide 9-11) và cấu trúc CI/CD Pipeline (Slide 12-16) cho từng ngôn ngữ/dịch vụ.
- Liên kết với S08-c003 (slide 17-21): Quy trình phê duyệt thủ công triển khai Production, kiểm soát biến môi trường và hướng dẫn trực quan giao diện GitLab.

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 9-16
- Liên kết với S08-c001 (slide 1-8): Kế thừa định nghĩa nhánh, vai trò nhánh và bảng quy trình phát triển STT 1-6.
- Liên kết với S08-c003 (slide 17-21): Cụ thể hóa cấu hình file `.gitlab-ci.yml`, biến môi trường chi tiết và cách cấu hình CI/CD trên giao diện GitLab.

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 17-21
- Liên kết với S08-c001 (slide 1-8): Kết nối với quy ước chung về nhánh Git Flow, định dạng commit và quy tắc không xóa nhánh feature.
- Liên kết với S08-c002 (slide 9-16): Kết nối trực tiếp với 10 stages trong CI/CD pipeline (đặc biệt là mối liên hệ giữa Stage 2 scan-code, Stage 3 scan-security, Stage 4 build Docker, Stage 5 scan-image Trivy, Stage 6 upload-reports S3, Stage 7 trigger Helm, Stage 10 deploy lên cụm ECS/EKS).

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- CI/CD, Continuous Delivery, Continuous Deployment, Shift Left
- flake8, ESLint, Snyk, Trivy, ArgoCD, Helm, Docker, ECS, EKS, Lambda
- Git Flow, main/master, develop, release/*, feature/*, fix/*, hotfix/*
- Merge Request, approvals, Tech Lead, Project Manager, reviewer
- scan-code, conflicts, PASSED, Resolved
- vMAJOR.MINOR.PATCH, MAJOR, MINOR, PATCH, Breaking changes, backward compatible, Bugfixes
- Vodaplay-WorkFlow.drawio, HostFix n
- test/uat, staging, production, live
- ENABLE_*, CI_COMMIT_BRANCH
- pull, push, add, commit, squash, cherry pick, reset, reset --soft
- git push --force, git push --force-with-lease, git rebase -i HEAD~n, git reset --soft HEAD~n
- Merge, Rebase, base, Merge Request, staging area, timeline
- feature/, fix/, hotfix/, release/, chore/, refactor/, docs/, devops/
- account_commit, feature_name, message, feat, fix, chore, refactor, docs, test, cicd, build, perf
- Semantic Versioning, MAJOR, MINOR, PATCH, Breaking changes, backward compatibility, backward-compatible feature
- Maintainer, Reviewer, Approver, PM, TechLead
- Description, Ticket link, Change summary, Test evidence
- ENABLE_BUILD, CI_COMMIT_BRANCH, CI_COMMIT_TAG, ENVIRONMENT, IMAGE_TAG
- SCAN ONLY, TEST, STAGING, PRODUCTION, Manual Approval, Manual gate
- check-variables, scan-code, scan-security, build, scan-image, upload-reports, trigger, deploy-lambda, deploy-sfn, deploy-ocr
- flake8, ESLint, Snyk, Trivy, Docker Image, ECR, Helm, AWS Lambda, Step Functions (sfn), Elastic Container Service (ECS), EKS, S3
- Critical, High, Unit Test, Integration Test
- flake8, Black formatter, PEP 8, syntax errors
- JS/TS, ESLint, best practices, style consistency
- CRITICAL, Warning, non-core
- Tech Lead, Project Manager (PM), Developer, Maintainer
- 2 approvals, 2/2, 24–48 giờ, request review
- scan-code, scan-security, PASSED, DONE, Conflicts resolved
- Backend Repo, Helm Repo, Gitlab CI, Sync change
- Docker, Docker image, Trivy, Snyk, S3
- AWS Cloud, ECR repo, EKS, Argocd
- pod, ing, svc, hpa, secret
- Release Note, Project Information, New features, New modules/services, UI/UX enhancements, API changes, Config changes, Authentication changes, Deployment Information, traceability, rollback, risk
- GitFlow, feature branch, commit convention, Merge Request, release, main, Tag version release

## 5. Chỗ chưa rõ, chưa kiểm chứng

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 1-8
- Không có hình ảnh nào bị lỗi không xem được; toàn bộ 25 ảnh đã được mở và đọc đầy đủ thông tin.
- Chú ý chính tả trong sơ đồ gốc (Slide 7): Nhãn trên sơ đồ ghi `HostFix n` và `hotfix/[hostfix_name]`, `HostFix to Production`, `HostFix to Staging`, `HostFix to Develop` (chữ "HostFix" có ký tự "s" thay vì "Hotfix").
- Quy ước tag phát hành có hai cách viết trong tài liệu: Slide 5 ghi `x.x.x (ví dụ: 1.0.0)`, Slide 7 ghi `vMAJOR.MINOR.PATCH` và ví dụ thực tế trên sơ đồ là `v1.0.0-rc`, `v1.0.0`.
- Tên công cụ CI/CD: Slide 1 ghi `GITLAB CI/CD`, sơ đồ Slide 7 đề cập workflow có tên file `Vodaplay-WorkFlow.drawio`.

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 9-16
- Toàn bộ hình ảnh trong phạm vi slide 9-16 đã được mở và đọc đầy đủ; không có hình ảnh nào bị lỗi không xem được.
- Tên stage thứ 10 ghi là `deploy-ocr` nhưng phần mô tả nội dung lại ghi `Deploy Elastic Container Service` (thường ECS viết tắt là ECS, nhưng ở đây stage đặt tên ID là `deploy-ocr`).
- Định dạng commit message được nêu theo hai dạng song song: Dạng `[account_commit] [feature_name] [message]` (Slide 12) và dạng Conventional Commits `<type>(scope): <short summary>` (Slide 10, 12, 13). Cần chú ý khi áp dụng thực tế trong dự án.
- Tên công cụ Snyk và Trivy: Stage 3 dùng Snyk quét bảo mật mã nguồn, Stage 5 quét image (tài liệu Slide 3 & 15 có nhắc Trivy trong báo cáo upload-reports).

### Slide bàn giao và đào tạo CICD cho developers-ver2.pptx slide 17-21
- Toàn bộ hình ảnh thuộc phạm vi slide 17-21 đều đã được mở và đọc đầy đủ; không có hình ảnh nào bị lỗi không xem được.
- Trong Slide 17 (`s017_image11.png`), kiến trúc thể hiện triển khai vào `EKS` thông qua `Argocd`, trong khi ở Slide 15 (`c002.md`) stage 10 lại đặt tên là `deploy-ocr` với mô tả "Deploy Elastic Container Service" (ECS) và có các stage `deploy-lambda`, `deploy-sfn`. Như vậy hệ thống hỗ trợ cả kiến trúc container chạy trên EKS (quản lý bằng ArgoCD và Helm) lẫn ECS / Lambda / Step Functions.
- Thời gian SLA review: Slide 18 ghi rõ "Tech Lead review trong vòng 24–48 giờ" và "Project Manager (PM) review song song", nhưng không quy định rõ thời gian SLA tối đa cho PM.
