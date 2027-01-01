---
# **Loại: tham khảo.** (chú thích YAML, để kiểm nhãn đọc được)
id: Design:chon-huong-phan-tich
kind: Design
title: Chọn hướng phân tích yêu cầu (Epic, User Story, AC, BR, Use Case)
owner_role: ba
keywords: chọn hướng phân tích, thứ tự phân tích, epic, user story, use case, acceptance criteria, business rule, mức tài liệu, as-is, to-be
summary: Một đường phân tích duy nhất có ba mức theo dấu hiệu của việc, quan hệ giữa Epic, User Story, AC, BR, Use Case và phần thêm theo từng loại việc.
version: 1
relations:
  - type: related_to
    target: Design:00-quy-trinh-mot-uc
  - type: related_to
    target: Design:cong-ty-user-story-viet-va-dem
---
# Chọn hướng phân tích yêu cầu

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc `agents/protocols/` thì theo các nơi đó.

> **Loại: hướng dẫn. Trạng thái: ĐỀ XUẤT, chờ người dùng duyệt.** Khi các file khác nói khác file này về quan hệ giữa các khái niệm, hỏi người dùng trước khi áp.

## 1. Quan hệ giữa các khái niệm

```text
Epic (mảng việc lớn, nhiều sprint)
 └─ User Story (một mục tiêu của một vai, xong trong một sprint)
      └─ AC (thế nào là đạt)  ── dẫn mã ──►  BR (danh mục riêng, dùng chung)

Use Case (mô tả tương tác: luồng chính, thay thế, lỗi)  ◄── nhiều-nhiều ──►  User Story
```

- Use Case không phải con của Story. Một Use Case ở mức mục tiêu người dùng thường bao nhiều Story.
- BR khai một chỗ. Story và Use Case chỉ ghi mã.
- Story quá lớn thì là Epic, tách nhỏ.
- Mã hồ sơ `UC-xx` đang có ở các dự án được hiểu là **hồ sơ của một Epic**. Không đổi tên hồ sơ cũ.

## 2. Chọn mức

Đọc trước hai điều: nếu hệ thống đã có code thì đọc code để ghi **hiện trạng (As-Is)** trước. Code cho biết hệ thống đang làm gì, không cho biết người dùng cần gì.

Hỏi lần lượt, trúng câu nào thì dừng:

1. Chỉ sửa lỗi hoặc đổi nhỏ trong **một** chức năng, không đụng logic dùng chung, API, DB, phân quyền? → **Mức nhỏ**.
2. Có ít nhất một dấu hiệu: nhiều vai chuyền việc cho nhau; đối tượng có từ 3 trạng thái; gọi hệ thống ngoài; đụng tiền? → **Mức phức tạp**.
3. Còn lại → **Mức thường**.

Đang làm mức thường mà gặp dấu hiệu ở câu 2 thì chuyển lên mức phức tạp.

## 3. Các bước của từng mức

| Bước | Ra gì | Nhỏ | Thường | Phức tạp | Skill / Công cụ |
|---|---|:--:|:--:|:--:|---|
| 1. Bài toán | Ai vướng gì, mục tiêu, làm và không làm gì | một dòng | có | có | `ask-why-ba` (`.md`) |
| 2. Nghiệp vụ | Luồng hiện tại và mong muốn, chia làn | | khi đổi luồng | có | `bpmn-assistant` (`.bpmn` + `.drawio` + `.png`) |
| 3. Khoanh mảng việc | Epic | | có | có | `ask-why-ba` / `to-spec` (`.md`) |
| 4. Luồng chi tiết | Use Case (chính, thay thế, lỗi) | | | có | `use-case-writer` (`.md`) |
| 5. Chia việc | User Story (mức phức tạp: cắt từ các luồng của Use Case) | | có | có | `user-story-ac-writer` (`.md`) |
| 6. Đúng sai | AC, BR | lỗi và kết quả đúng | có | có | `user-story-ac-writer` (`.md`) |
| 7. Dữ liệu, trạng thái | ERD, sơ đồ trạng thái | | khi đổi dữ liệu | có | `ve-so-do` (`scripts/ve-so-do.py`) |
| 8. Hệ thống | API, sequence, activity, wireframe, kiến trúc AWS/Azure | | API nếu đổi | có | `ve-so-do` (`scripts/ve-so-do.py`) |
| 9. Kiểm chứng | Test case truy về AC, đóng gói Excel | test tái hiện | có | có, kèm RTM | `dien-ho-so` (`scripts/dien-ho-so.py`) |

Màn hình có thể phác từ bước 4 để hỏi người dùng.

**Ví dụ (từ dự án gdt):** tách menu chia đơn theo quyền (`C.I.162.4`) là mức thường. Tích hợp đơn vị vận chuyển J&T (`UC-03`) là mức phức tạp.

## 4. Phần thêm theo loại việc

| Loại việc | Thêm | Đừng làm |
|---|---|---|
| Đổi quyền, menu | Ma trận vai × quyền, ảnh hưởng tương thích | Use Case |
| Tích hợp ngoài, webhook | Bảng lỗi và cách xử lý, chống xử lý trùng, cấu hình, cách bật dần | |
| Job nền, đồng bộ | Khi nào chạy, ánh xạ dữ liệu, chạy lại, giám sát | Story giả "Là hệ thống, tôi muốn..." |
| Màn hình nhiều trạng thái | Đặc tả màn và thành phần | AC tả từng pixel |
| Ghi lại code đang chạy | Luồng, API, dữ liệu, lỗ hổng (tài liệu as-built) | Sinh ngược Story, AC cho đủ mẫu |

`agents/knowledge/diagrams/mau-phan-tich/00-quy-trinh-mot-uc.md` (Use case → Sequence → Activity → Class → ERD) là thứ tự **vẽ sơ đồ bằng cách lần theo code**, không phải thứ tự phân tích một yêu cầu mới.

## 5. Lỗi hay gặp

- Story mang tên API, class, hoặc việc kỹ thuật ("mã hóa token"): đó là yêu cầu phi chức năng hoặc BR.
- AC ghi mã HTTP, tên hàm; BR ghi lỗi hiện trạng của code (chuyển sang mục As-Is).
- Một chức năng có hai bộ mã Story khác nhau.
- Luồng thay thế không đạt cùng mục tiêu (ví dụ "xóa" nằm trong luồng "tạo").

## 6. Mẫu Excel của công ty

Sheet Use-Case là **khuôn trình bày**, không phải thứ tự làm. Luôn xuất bản **Markdown (`.md`) + ảnh sơ đồ** (`.png`/`.bpmn`/`.drawio`) để người dùng đọc và duyệt trước; sau khi duyệt mới chuyển sang JSON và chạy `scripts/dien-ho-so.py` xuất file Excel `.xlsx` 14 sheet. Mục không làm ở mức đã chọn thì ghi "không áp dụng" kèm lý do.

## 7. Căn cứ và chỗ còn lệch

Căn cứ công ty:
- User Need → Epic → User Story → Task và AC: `quy-trinh/cong-ty/mau-srs-fdd-v3-template-sheet/component-detail-design.md:55`.
- Bắt đầu từ Business Process: `quy-trinh/cong-ty/detail-design-ba-sa-video.md:38`.
- Story là nhu cầu, Use Case là cách tương tác: `quy-trinh/cong-ty/detail-design-v3-5-sheet/phan-03.md:20`.

Căn cứ ngoài (đọc ngày 30/12/2026): [Fowler, Use Cases and Stories](https://martinfowler.com/bliki/UseCasesAndStories.html); [Agile Alliance, Epic](https://agilealliance.org/glossary/epic/); [Use-Case 2.0, bản sao bên thứ ba](https://claug19.github.io/IT-Books/Books/Software%20Engineering/Use-Case%202.0.pdf).

**Chưa có nguồn, là đề xuất:** ngưỡng chọn mức ở mục 2, bảng bước ở mục 3, bảng ở mục 4.

**Lệch cần người dùng chốt:** mẫu SRS v3 và video BA/SA cho **chọn một** trong Use Case hoặc User Story; file này cho dùng cả hai ở mức phức tạp (slide và mẫu Excel Copilot cũng để cả hai). Các file còn viết khác: `ba-business-analysis-mastery.md` mục 3 (Story chứa Use Case), `srs-chuc-nang-template.md` mục 4, `srs-fdd-tung-sheet-2.md`, `scripts/srs-check.py`.
