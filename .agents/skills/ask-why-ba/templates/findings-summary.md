# Tổng hợp Discovery — `{{project_name}}`

> **Trạng thái:** Bản nháp v{{version}} · {{date}}
> **BA:** {{ba_name}}

---

## 1. Bài toán nghiệp vụ (Business Problem)

{{business_problem}}

## 2. Mục tiêu kinh doanh (Business Goal)

{{business_goal}}

> *Chỉ tiêu đo lường:* `{{kpi_name}}` từ `{{baseline}}` → `{{target}}` trước `{{deadline}}`

---

## 3. Các bên liên quan (Stakeholders)

| Vai trò | Đơn vị / Tổ chức | Mối quan tâm |
|---|---|---|
{{#each stakeholders}}
| {{role}} | {{org}} | {{interest}} |
{{/each}}

## 4. Điểm nghẽn hiện tại (Pain Points)

{{#each pain_points}}
- {{this}}
{{/each}}

## 5. Nguyên nhân gốc rễ (Root Causes)

> ⚠️ Đây là nguyên nhân gốc rễ (5-Whys), không phải triệu chứng bề mặt.

{{#each root_causes}}
- {{this}}
{{/each}}

---

## 6. Yêu cầu chức năng (Functional Requirements)

{{#each functional_requirements}}
- **FR-{{@index}}** — {{this}}
{{/each}}

## 7. Yêu cầu phi chức năng (Non-functional Requirements)

{{#each non_functional_requirements}}
- **NFR-{{@index}}** — {{this}}
{{/each}}

## 8. Quy tắc nghiệp vụ (Business Rules)

{{#each business_rules}}
- **BR-{{@index}}** — {{this}}
{{/each}}

---

## 9. Ràng buộc (Constraints)

{{#each constraints}}
- {{this}}
{{/each}}

## 10. Rủi ro (Risks)

| # | Rủi ro | Khả năng | Tác động | Cách giảm thiểu |
|---|---|---|---|---|
{{#each risks}}
| {{@index}} | {{description}} | {{likelihood}} | {{impact}} | {{mitigation}} |
{{/each}}

---

## 11. Giả định (Assumptions)

> ⚠️ Mọi giả định dưới đây cần được xác nhận trước khi viết BRD/PRD/SRS/Use Case.

{{#each assumptions}}
- {{this}}
{{/each}}

## 12. Phụ thuộc (Dependencies)

{{#each dependencies}}
- {{this}}
{{/each}}

## 13. Câu hỏi mở (Open Questions)

> 🟡 Các câu hỏi chưa chốt cần giải đáp trước khi chuyển sang bước thiết kế.

{{#each open_questions}}
- **Q-{{@index}}** — {{question}} *(phụ trách: {{owner}}, hạn: {{deadline}})*
{{/each}}

---

## Bước tiếp theo

- [ ] Xác nhận lại các giả định với stakeholder
- [ ] Chốt các câu hỏi mở (gán người phụ trách + hạn trả lời)
- [ ] Bàn giao sang `use-case-writer` / `user-story-ac-writer` / `bpmn-assistant` / `dien-ho-so` / `to-spec`
- [ ] Rà soát các trường hợp biên cùng đội kỹ thuật

---
*Template theo Ask-Why Elicitation Skill của **Phúc NT** · BA Zone (bazone.org)*
