---
id: Design:kinh-nghiem-sua-luat-agent
kind: Design
title: Kinh nghiệm sửa luật, hook và tri thức của bộ khung agent
owner_role: lead
keywords: sửa luật agent đổi rule hook gợi ý AGENTS.md roles bản sinh chép lại luật cũ build catalog diff manifest đo gợi ý lạc
summary: Bốn kinh nghiệm khi đổi luật, script sinh hoặc tri thức của bộ khung agent: chặn bằng hook hay test, sửa mọi bản chép, đọc diff sau khi sinh, đo cả trường hợp phải im.
version: 1
relations:
  - type: related_to
    target: Design:to-chuc-doi-agent
---
> **Loại: tham khảo.** Dùng khi sửa luật, hook, script sinh file hoặc từ khóa tri thức. Rút từ phiên làm việc tháng 12/2026.

## 1. Luật chỉ viết bằng chữ thì agent hay quên
Việc quan trọng phải có hook hoặc test chặn. Luật không chặn được thì coi là khuyến nghị.

## 2. Đổi một luật thì sửa mọi nơi chép nó
Một giới hạn thường nằm ở AGENTS.md, roles, rules, template giao việc, profile, tri thức và cả từ khóa trong script phân cỡ. Tìm bằng nhiều cách viết, kể cả dạng công thức như `$\le 2$ file`. Tìm chữ thường sẽ sót dạng này.

## 3. Sinh hoặc build file xong thì đọc diff
"0 lỗi" không có nghĩa nội dung đúng. Build catalog từng ghi đè tiêu đề và liên kết của node mà kiểm vẫn xanh.

## 4. Đo trước khi kết luận
Đo trước và sau khi đổi gợi ý, gồm cả câu đáng lẽ phải im (`tools/evals/do-goi-y.py`). Bộ câu tự viết cho điểm lạc quan.
