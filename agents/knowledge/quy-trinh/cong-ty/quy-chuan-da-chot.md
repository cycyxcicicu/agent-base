---
id: Design:quy-chuan-da-chot
kind: Design
title: Các quy chuẩn đã chốt khi tài liệu công ty mâu thuẫn nhau
owner_role: lead
keywords: quy chuẩn đã chốt vòng đời dự án cmmi wbs 6 tầng russian doll ba scrum batch jpql keyset hook đẩy tri thức task card user story crud
summary: Quyết định của người dùng ngày 28/11/2026 cho các chỗ hai tài liệu công ty mâu thuẫn (vòng đời dự án, WBS, vai trò BA), cách viết truy vấn batch, cách đẩy tri thức cho agent và cách đếm user story.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-quan-ly-du-an
  - type: related_to
    target: Design:cong-ty-detail-design-v35
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
---
# Các quy chuẩn đã chốt (28/11/2026)

> **Loại: tham khảo.** Đây là quyết định của người dùng, không phải điều tài liệu công ty tự nói. Khi tài liệu nguồn mâu thuẫn nhau thì theo bảng này. Chưa có quyết định ở nơi khác thì ghi "chưa chốt" và hỏi.

## 1. Luật chọn khi hai tài liệu công ty mâu thuẫn
Cái nào CẢ HAI tài liệu cùng có thì là chuẩn. Cái chỉ một tài liệu có thì ghi là tham khảo. Tài liệu chỉ có một bên nói thì không coi là mâu thuẫn.

| Vấn đề | Chuẩn | Nguồn | Chỉ để tham khảo |
|---|---|---|---|
| Vòng đời dự án | CMMI 6 giai đoạn: Initiation, Definition, Solution, Construction, Transition, Termination | Detail Design tr.5, Quản lý dự án tr.25 | Cách chia 4 đến 5 pha khác ở từng tài liệu |
| WBS | 6 tầng (Russian Doll): Chương trình, Dự án, Tác vụ, Tiểu tác vụ, Gói công việc, Mức độ nỗ lực; tầng mở rộng 7 là thao tác CRUD | Quản lý dự án tr.87 đến 90, Detail Design tr.21 | WBS 4 tầng của Wrike (chỉ ở Detail Design) |
| Vai trò BA trong Scrum | BA là thành viên của Development Team | Detail Design tr.10 | Quản lý dự án không nhắc BA nên không mâu thuẫn. Đối chiếu Scrum Guide 2020 (đã đọc 29/11): hướng dẫn dùng "Developers", không còn "Development Team" và không nhắc BA; quy định của công ty là cách áp dụng nội bộ |

## 2. Viết truy vấn batch trong dịch vụ Java
- Một kiểu duy nhất, dễ đọc nhất: `@Query` JPQL viết bằng text block, `@Modifying` cho cập nhật theo tập hợp. Không kéo entity lên RAM rồi sửa từng cái, không trộn stream Java với SQL.
- Chia lô theo khóa (keyset, `id > :lastId`), commit từng lô nhỏ (tối đa 1.000 bản ghi).
- Chỉ dùng SQL khi JPQL không diễn đạt được, và khi đó viết trọn vẹn ở một chỗ.
- Căn cứ: quy ước kỹ thuật hiện có (không `nativeQuery`) và cách làm phổ biến của dự án Java lớn (cập nhật theo tập hợp trong DB, chia lô theo khóa). Phần "cách làm phổ biến" chưa tra nguồn ngoài.

## 3. Cách đẩy tri thức và skill cho agent
- Gói đẩy chỉ chứa con trỏ (id, tóm tắt một dòng, đường dẫn, mục nên đọc), mục tiêu khoảng 300 token, trần 1.200.
- Không đẩy lặp trong cùng phiên. Chạy ở mọi tin nhắn nhưng im lặng khi không có gì đạt ngưỡng.
- Gắn vào task card: tính một lần danh sách nút và skill cần đọc, ghi vào khối `## Gói tri thức và skill (tự sinh)`. Cuối task, cổng kiểm đối chiếu với khối này: chưa tra hoặc chưa có bằng chứng áp dụng thì không được báo xong.

## 4. Đếm user story từ một task
- Story = (form hoặc page × thao tác Create, Read/Search, Update, Delete) + các hành vi ngoài CRUD thấy trên giao diện (lọc, phân trang, xuất Excel, import, đổi trạng thái, phân quyền, job nền).
- Căn cứ công ty: Quản lý dự án tr.87 đến 89 (tầng 6 là module, form/page, CRUD).
- Kiểm đủ bằng 5 câu: mỗi vai trò có story; mỗi màn hình hoặc chức năng thuộc ít nhất một story; mỗi quy tắc nghiệp vụ và nhánh lỗi có tiêu chí chấp nhận; mỗi story một vai trò, một kết quả quan sát được, viết được thành happy case; mỗi story không quá 1 ngày công (6,4 giờ).
- Cách viết, mẫu và lưu ý khi dùng công thức: nút `Design:cong-ty-user-story-viet-va-dem`. Khung theo sheet `UserStories` của mẫu Copilot, cộng câu "Là một…, tôi muốn…, để…" và tiêu chí chấp nhận Given/When/Then. Lưu ý đã đối chiếu nguồn ngoài: đặt tên story theo mục tiêu người dùng, không theo thao tác kỹ thuật, và không suy story máy móc từ cấu trúc tài liệu (Agile Alliance).

## 5. Thuật ngữ kiểm thử
Business flow (mọi nhánh) → Happy path (một đường thuận lợi nhất, có thể thất bại khi chạy mà vẫn là Happy path) → Happy case (happy path viết thành kịch bản chạy được). "Golden Thread" là cách gọi cũ của tầng Business flow xuyên nhiều vai trò.
