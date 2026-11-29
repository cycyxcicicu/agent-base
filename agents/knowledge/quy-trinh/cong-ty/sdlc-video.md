---
id: Design:cong-ty-video-sdlc
kind: Design
title: Vòng đời phát triển phần mềm (SDLC), quy trình QA, Agile và ứng dụng AI (video đào tạo)
owner_role: lead
keywords: sdlc agile scrum v-model dod dor tdd atdd rtm gantt ci-cd ai-in-sdlc raci prompt-registry code-review
summary: Quy trình SDLC, quản lý mục tiêu dự án, Scrum 2 tuần, V-Model, TDD/ATDD, RTM, quy trình kiểm soát AI (RACI, 4 checklist, 3 mức AI, Golden Prompt) và mẫu Excel lập kế hoạch/đặc tả từ video đào tạo nội bộ.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-release-train-sdlc
  - type: related_to
    target: Design:cong-ty-ai-in-sdlc
---

# Vòng đời phát triển phần mềm (SDLC), quy trình QA, Agile và ứng dụng AI (video đào tạo)

> **Loại: tham khảo.** Rút từ phụ đề tự động của video đào tạo nội bộ.

## 1. Chủ đề và đối tượng
- **Chủ đề:** Vòng đời phát triển phần mềm (SDLC), quy trình QA, vận hành Agile/Scrum kết hợp V-Model, kiểm soát AI trong phát triển phần mềm và mẫu Excel lập kế hoạch/đặc tả thực tế `[0:02]–[0:45]`, `[1:03:27]`, `[1:20:38]`.
- **Đối tượng:** PM/PO, BA, SA/TA, Tech Lead/Team Lead, Epic Leader, Dev, QA/QC, Designer và DevOps/Ops `[6:04]`, `[12:15]`, `[1:04:44]`.

## 2. Các phần của video
1. `[0:02]` Mở đầu: chủ đề SDLC và QA.
2. `[0:54]` Quản lý mục tiêu: 10 yếu tố, 4 tham số, Gantt.
3. `[6:04]` Quy trình tổng quát: vai trò, thiết kế đến release, Confluence.
4. `[17:21]` Scrum, TDD và lịch Sprint 2 tuần.
5. `[20:27]` Chu trình Epic 11 bước, hiệu ứng chữ U, DoR/DoD, POC/AI, Detail Design, Code Review.
6. `[42:22]` V-Model, chi phí lỗi và 7 yếu tố chất lượng.
7. `[48:17]` Activity: kỳ vọng, sửa lỗi chéo, quy tắc 60 ngày, ITTO, đào tạo, CI/CD.
8. `[1:03:27]` AI trong SDLC: RACI, 4 checklist, 3 mức AI, Prompt, ROI.
9. `[1:20:38]` File Excel thực tế: Ground Rules, Gantt, Burndown, mẫu đặc tả.

## 3. Quy tắc, quy trình và bước làm (theo thứ tự trình bày)

### 3.1. Quản lý mục tiêu dự án `[0:54]–[5:55]`
- Quản lý 10 yếu tố: 4 tham số **Scope, Cost, Time, Quality** và 6 yếu tố **Integration** (tích hợp quy trình), **Resource**, **Communication**, **Risk**, **Procurement**, **Stakeholder** `[0:54]–[1:33]`.
- Trong Sprint: nhân sự cố định nên **Cost** không đổi; **Time** cố định 2 tuần; **Quality** phải tốt nhất → **Scope** là tham số duy nhất có thể hiệu chỉnh; PM bắt buộc nắm Scope `[1:33]–[2:16]`.
- Tiến độ kết hợp Agile release với **milestone kiểu Waterfall**, tổng hợp lên **biểu đồ Gantt** để theo dõi trình tự và quan hệ phụ thuộc `[4:29]–[5:55]`.

### 3.2. Quy trình phát triển tổng quát `[6:04]–[17:13]`
- **Luồng thiết kế:** Yêu cầu (khách hàng, nội bộ, bên liên quan mở rộng) → Sketch Note → Wireframe → Mockup → Prototype → Product Backlog (xếp ưu tiên) → Sprint Backlog (có thể nhiều team chạy song song) `[6:19]–[8:39]`.
- **Chuyển giao:** PM/PO định nghĩa Product Backlog → TA chuẩn bị kiến trúc, User Journey, Wireframe → đạt **DoR** mới đưa vào Sprint Backlog cho Dev; Dev breakdown đến mức an toàn rồi team breakdown tiếp → **To Do** `[8:39]–[9:43]`.
- **Duyệt & kiểm thử:** PM, Tech, QA, UX, Technical Writer duyệt breakdown/scope → phát triển theo TDD/ATDD → QA kiểm tra (**Verification**, demo) → Release cho người dùng thử (**Validation**) sau 2 tuần hoặc 2–3 Sprint → lấy phản hồi bổ sung Product Backlog `[9:43]–[12:07]`.
- **Work in pair:** `Solution pair` (1 thiết kế, 1 review hoặc cùng làm) và `Code review`; lập `Solution task list` giúp người mới tiếp cận dự án `[15:01]–[16:06]`.

### 3.3. Scrum 2 tuần và chu trình Epic Team 11 bước `[17:21]–[42:22]`
- **TDD (Red–Green–Refactor):** Viết test case trước khi code (fail) → code pass hết test → kiểm tra lại và mở rộng sang ATDD `[17:53]–[18:36]`.
- **Họp Sprint 2 tuần (Thứ Hai tuần 1 – Thứ Sáu tuần 2):** Sprint Planning (2–4h), Daily Scrum (15 phút/ngày), Backlog Refinement/Grooming (1–2h), Mid-sprint checking, Sprint Review/Demo, Retrospective `[18:41]–[20:27]`.
- **11 bước Epic Team:** (1) Phân tích yêu cầu → (2) Detail Design (Business Diagram, UI, Module/Function, ERD, Activity, Class Diagram; Coding Guideline) → (3) Solution Review/Pair → (4) Breakdown task → (5) Dev viết test TDD (ít nhất Happy Case), QA bổ sung business case → (6) Cập nhật **RTM** → (7) Approval Meeting duyệt thiết kế/scope → (8) Coding & cập nhật RTM → (9) Commit, Merge Request, Internal Code Review (tối thiểu 2 Dev duyệt) → (10) Review với Repo Maintainer/TL/SA kiểm tra tác động chéo, ghi **Issue & Lesson Learn** → (11) Build & Test: lập **Build Request** giao Ops, kèm **Checklist (tailoring)** `[21:35]–[26:32]`.
- **Hiệu ứng chữ U:** Áp dụng quy trình mới làm hiệu năng giảm trước khi tăng cao hơn mức cũ `[26:32]–[27:04]`.
- **DoR & DoD:** BA đi trước Dev ít nhất 1 Sprint `[27:04]`. DoR: User Story rõ, có AC, Design duyệt, ước lượng được, xong dependency `[27:28]–[28:09]`. DoD: code xong, pass test (không bug High/Critical), cập nhật hướng dẫn, deploy Staging/UAT, PO xác nhận `[28:18]–[28:50]`.
- **Xử lý POC/code AI từ BA:** Dev nhận POC của BA → giữ logic đúng, loại nợ kỹ thuật AI → thiết kế lại kiến trúc (tách module, DB, Sequence/Class Diagram, bất đồng bộ, transaction, bảo mật) → clean code, prompt từng bước nhỏ → auto test (coverage > 80%) `[31:32]–[34:29]`.
- **Detail Design & Code Review:** Detail Design không chứa code, chỉ chứa giải pháp logic đủ chi tiết để Dev khác tự code `[35:57]–[36:12]`. Code Review: Leader chọn ngẫu nhiên đoạn code, tác giả phải giải thích logic và tính tối ưu `[39:15]–[40:18]`.

### 3.4. V-Model, Activity, Quy tắc 60 ngày và Đào tạo `[42:22]–[1:03:27]`
- **V-Model:** Low-level Design ↔ Unit Test (Dev); System Design ↔ Integration Test (Dev/Feature Team); System Requirements ↔ System Test (SA/Tech Lead hỗ trợ); Yêu cầu người dùng ↔ UAT (PM/PO/BA) `[42:22]–[43:56]`, `[46:17]–[46:51]`.
- **Kỳ vọng & sửa lỗi chéo:** Làm 8h/ngày, 40h/tuần; giao task theo kỹ năng/nguyện vọng; cập nhật Estimation, Remaining work hàng ngày và Log work `[48:17]–[50:16]`. Áp dụng sửa lỗi chéo (bug task người A do người B sửa) `[50:16]–[50:43]`.
- **PDCA & Quy tắc 60 ngày:** "Fail fast, learn faster"; cần tối thiểu **60 ngày** để hình thành thói quen mới `[50:43]–[51:21]`.
- **Họp & CoP:** Kế hoạch chi tiết luôn phủ 2 tuần–1 tháng tới `[52:10]–[52:35]`; Solution Pair không cần cùng ngôn ngữ nhưng Code Review nên cùng ngôn ngữ `[53:34]–[54:09]`; CoP đào tạo (ISTQB, test, TDD/ATDD, nghiệp vụ, bảo mật, coding standard); họp 1-1 định kỳ `[54:09]–[54:49]`, `[59:48]–[1:01:57]`.

### 3.5. Quy trình sử dụng AI trong SDLC `[1:03:27]–[1:20:00]`
- **RACI theo pha:** Khám phá/UI dùng tối đa AI, **BA/PO/Designer chịu trách nhiệm cuối (A)** `[1:04:44]–[1:05:49]`; Kiến trúc do **CTO/SA chịu trách nhiệm**, **cấm giao AI thiết kế kiến trúc** (chỉ tư vấn) `[1:05:49]–[1:06:23]`; Coding/Refactor dù AI sinh 100% thì **Dev chịu trách nhiệm 100%** `[1:06:30]–[1:07:15]`; Senior review code, QA chịu trách nhiệm chính (kể cả exploratory testing), Ops vận hành CI/CD và log (Senior review code CI/CD) `[1:08:51]–[1:10:20]`.
- **4 Checklist AI:** (1) UI/Nghiệp vụ (BA/PO chốt 100% AC, Designer liệt kê prompt); (2) Kỹ thuật (CTO/SA lập hàng rào kiến trúc, DB, prompt template, trade-off); (3) Mã nguồn (hiểu 100% code mới nộp, coverage ≥ 80%, ghi % AI, kiểm tra bất đồng bộ/security, TL duyệt); (4) QA & Ops (test thủ công/khám phá/bảo mật/tải, runbook, rollback plan, giám sát) `[1:10:26]–[1:17:07]`.
- **3 mức đóng góp AI:** Level 1 (80–90% sinh mã thô), Level 2 (50% hàm nhỏ/test/refactor nhẹ), Level 3 (10–20% gợi ý thuật toán, Senior hay dùng) `[1:15:39]–[1:16:35]`.
- **Quản trị Prompt & ROI:** Lưu toàn bộ prompt (ID, Version, tác giả, Model, task, template, context, test); dùng **Golden Prompt** (sửa tạo version mới, không xóa bản cũ) `[1:17:07]–[1:18:33]`. AI hiệu quả khi `Thời gian tay > Thời gian AI + Thời gian sửa code AI` `[1:18:50]–[1:19:36]`.

## 4. Thuật ngữ và định nghĩa
- **Epic:** User Story kéo dài hơn 1 Sprint hoặc nhóm các User Story liên quan `[8:25]–[8:39]`.
- **DoR / DoD:** Tiêu chí sẵn sàng để nhận task vào To Do `[8:14]` / tiêu chí phủ hết mới tính hoàn thành `[2:58]`.
- **Verification vs Validation:** Đúng tài liệu thiết kế vs đúng yêu cầu người dùng `[11:24]–[11:35]`.
- **ITTO:** Input – Tool/Technique – Output cho từng khâu `[57:51]–[58:02]`.
- **RACI:** Responsible (làm), Accountable (chịu trách nhiệm cuối), Consulted (tư vấn), Informed (nhận tin) `[1:04:52]–[1:05:08]`.
- **Golden Prompt:** Prompt chuẩn đã kiểm thử; khi sửa phải đánh tag version mới, giữ bản cũ `[1:18:00]–[1:18:33]`.

## 5. Ví dụ và con số cụ thể
- **Tốc độ AI:** BA tăng ~500% (~5 lần) `[31:50]`, `[1:08:34]`; Dev thực tế chỉ tăng **1,3–1,5 lần** (không phải 8 lần) `[1:08:34]–[1:08:42]`.
- **CMMI & Chi phí lỗi:** Dự án tốt có 50% lỗi phát hiện trên giấy hơn trên code `[43:56]`; xây mới 5 đồng nhưng sửa muộn tốn 7 đồng `[45:51]–[46:08]`.
- **08/80 & Coverage:** Sprint 80h thì task không quá 8h `[36:52]`; test coverage tối thiểu 80% `[34:17]`, `[1:14:33]`.
- **Mockup màn hình chat:** Chỉ định đủ service Backend cho từng hành vi Frontend (load lịch sử, kéo lên/xuống, search, đánh giá, kéo thả file, gửi tin) `[29:01]–[30:33]`.
- **Timesheet Excel:** Còn 8h từ Sprint trước, làm 6h tự trừ còn 2h; làm thêm 4h chưa xong phải cập nhật lại ước lượng `[1:24:10]–[1:24:37]`.

## 6. Công cụ nhắc tới và cách dùng
- **Microsoft Project / Excel Gantt:** Lập kế hoạch theo quan hệ Finish-to-Start (trong FS, FF, SS, SF), tính ngày tự động, tô 6 màu, vẽ Burndown, theo dõi Timesheet `[4:53]–[5:39]`, `[1:21:08]–[1:25:38]`.
- **Confluence:** Lưu Requirement, Analysis & Solution, kiến trúc, diagram (tách link chi tiết) `[16:13]–[16:50]`, `[58:02]`.
- **Jira:** Quản lý ticket, kế hoạch, bug tracker `[58:02]–[58:32]`.
- **Git / Bitbucket:** Quản lý repo có Repo Maintainer, tạo Merge Request để review `[24:11]–[25:13]`.
- **Claude / AI Coding Tools:** Sinh POC, function nhỏ, test case, SQL, diagram theo prompt từng bước `[32:19]–[33:54]`, `[1:12:28]`.

## 7. Lưu ý và lỗi thường gặp
- **Ảo giác AI ("Ngáo AI"):** Junior dễ hoang tưởng vì tài liệu/code AI đẹp hơn năng lực thật; với Senior, tài liệu AI đẹp format nhưng nội dung kỹ thuật thường tệ `[1:03:27]–[1:04:37]`.
- **Vibe coding ("Prompt đỉnh sơn hà"):** Code AI không thiết kế chạy tốt 1–2 tháng đầu nhưng tháng 2–3 sập hệ thống `[1:07:15]–[1:07:41]`.
- **Tư duy lối mòn:** Code xong mới viết test khiến test chỉ chạy theo code đã viết `[34:56]–[35:43]`.
- **Nhầm Prototype là phần mềm:** Làm Figma/UI prototype xong tưởng đã xong phần mềm, bỏ qua thiết kế kiến trúc `[7:29]–[7:45]`.

## 8. Chỗ video nói khác slide
Đối chiếu `Design:cong-ty-release-train-sdlc`:
1. **Quy tắc 08/80:** Slide 5 ghi task từ **8h đến tối đa 80h**; Video `[36:52]` nói trong Sprint 80h thì task **không quá 8h**.
2. **Phần AI & Excel:** Video bổ sung quy trình AI (RACI, 4 checklist, 3 mức AI, Golden Prompt, ROI) `[1:03:27]–[1:20:00]` và demo Excel Gantt/Burndown/SRS `[1:20:38]–[1:29:04]` không có trong slide Release Train (gần tinh thần `Design:cong-ty-ai-in-sdlc` nhưng không nhắc `GATE 0`/`GATE 1` hay `.aiignore`).
3. **Phần lược bỏ:** Slide 25–29 (Technical Debt, IaC, Observability, Swarming/RCA) và khung giờ cố định Slide 22 không trình bày; CI/CD chỉ nhắc qua `[1:03:04]`.
4. **Bổ sung khi giảng:** Dev phủ **Happy Case** ở bước đầu, tối thiểu **2 Dev duyệt MR** `[24:24]`, **sửa lỗi chéo** `[50:20]`, Code Review nên cùng ngôn ngữ `[53:44]`.

## 9. Chỗ nghe không rõ hoặc đoán
- `[0:02]` `"line circle"` → đoán: **life cycle**; `[0:45]` `"TVT cho dự án nghiên hàng"` → đoán: dự án **ngân hàng** (chưa rõ `TVT`).
- `[2:27]` `"doa nó red"` → đoán: **DoR**; `[10:07]` `"3D"` → đoán: **DoD**; `[18:27]` `"PDD"` → đoán: **ATDD**.
- `[3:36]` `"Happy K"` → đoán: **Happy Case**; `[8:55]` `"user zone"` → đoán: **User Journey**.
- `[9:52]` `"làm week"`, `"se writing"` → đoán: **UX** và **Technical Writer**.
- `[11:24]` `"violation"`, `"valification"` → đoán: **Validation** và **Verification**.
- `[1:00:37]` `"qb"` → đoán: **ISTQB**; `[1:14:06]` `"820"` → nghe không rõ.
