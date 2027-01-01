---
# **Loại: tham khảo.** (chú thích YAML, để kiểm nhãn đọc được)
id: Design:chuan-mau-sheet-va-so-do
kind: Design
title: Chuẩn đọc mẫu SRS_FDD theo sheet, ảnh mẫu, cách vẽ sơ đồ và đánh dấu phần liên quan
owner_role: ba
keywords: mẫu sheet SRS FDD ảnh mẫu vẽ sơ đồ đánh dấu màu phần liên quan khoan sâu WBS_Planning Function_RTM use-case
summary: Mỗi sheet điền gì và vẽ gì, ảnh mẫu nào để nhìn theo, cách mẫu công ty nối và tô màu phần liên quan, phần nào là đề xuất thêm.
version: 1
relations:
  - type: related_to
    target: Design:chon-huong-phan-tich
  - type: related_to
    target: Design:chuan-ve-so-do
---
# Chuẩn đọc mẫu SRS_FDD: sheet, ảnh, màu

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc `agents/protocols/` thì theo các nơi đó.

> Trạng thái: **ĐỀ XUẤT, chờ người dùng duyệt**. Mục 4 là quan sát từ ảnh mẫu, mục 5 là đề xuất thêm.

Nguồn: hai file Excel trong `agents/templates/srs-fdd/`. Chi tiết từng cột xem `huong-dan-tung-sheet.md`, danh mục ảnh xem `so-do-trong-mau.md`. Ảnh đã tách ở `agents/templates/srs-fdd/anh-mau/` (`v3/`, `copilot/`), tên file `<sheet>_<ô neo>_<số>.png`. Đường dẫn ảnh dưới đây tính từ thư mục đó.

## 1. Chuyển sang Markdown thì ảnh ở đâu

- `scripts/convert-docs.py` tách ảnh ra thư mục `<tên>_images/`, gắn link **ở cuối** file `.md` theo sheet và ô.
- Không bật OCR thì chữ trong ảnh không được đọc. Màu ô, hình vẽ không sang `.md`.
- Các bản tách theo sheet trong `quy-trinh/cong-ty/mau-srs-fdd-v3-template-sheet/` không có link ảnh.

## 2. Sheet nào điền gì, vẽ gì

| Thứ tự | Sheet | Điền | Hình cần có |
|---|---|---|---|
| 1 | `DauMucTaiLieuCanLam` | Chọn mục làm hoặc bỏ, bỏ thì ghi lý do | Không |
| 2 | `Actors_Peronas` | Vai, mục tiêu | Thẻ persona (tùy chọn) |
| 3 | `Component_Detail_Design` | Nghiệp vụ, yêu cầu, kiến trúc, công nghệ | Business flow, luồng màn hình, wireframe, cây chức năng hoặc use-case, component, deployment |
| 4 | `Functions_Services_Detail_Desig` hoặc `Use-Case0X` | Use case hoặc story, AC, giao diện, API, NFR, tác động | Sequence, activity, ERD, mockup đánh số API |
| 5 | `WBS_Planning` | Task, giờ công, việc làm trước, người làm | Sơ đồ phương án có gắn mã task |
| 6 | `Function_RTM` | Mỗi chức năng một dòng, nối tới tài liệu, code, test | Không |
| 7 | `TDD-TestScenario`, `TDD_TestCases` | Kịch bản rồi test case | Luồng kiểm thử, site map |

## 3. Vẽ từng loại: nhìn ảnh nào, phải có gì

| Loại | Trả lời câu hỏi | Phải có (thấy trong ảnh) | Ảnh |
|---|---|---|---|
| Business flow | Bộ phận nào làm gì | Lane theo bộ phận, Start, End | `v3/Component_De_G12_12.png` |
| Luồng màn hình | Màn nào sang màn nào | Số bước, nhãn điều kiện, popup lỗi màu đỏ | `v3/Component_De_B73_7.png` |
| Cây chức năng | Có những chức năng nào | Nhóm tới chức năng lá, lá được tô xanh | `v3/Component_De_B164_5.png` |
| Use-case | Ai dùng để đạt gì | Actor ngoài khung, mỗi actor một màu đường, quan hệ `Use` nét đứt | `v3/Component_De_H195_6.png` |
| Module hoặc package | Khối nào phụ thuộc khối nào | Mã khối (`A.`, `B.`, `B.1`), màu theo khối | `v3/Component_De_D138_14.png` |
| Component | Khối theo tầng | Khung tầng, dấu tích trên một số khối | `copilot/Component_De_B85_3.png` |
| Kiến trúc theo đội | Đội nào làm phần nào | Khung nét đứt mỗi đội, số bước riêng trong khung | `copilot/Component_De_A156_5.png` |
| Activity | Người và hệ thống làm gì | Lane theo vai, hình quyết định, nhãn trên mũi tên | `v3/Functions_Se_H129_6.png`, `copilot/Use-Case01-P_C70_2.png` |
| Sequence | Ai gọi ai, theo thứ tự nào | Số `1.1`, `2.1` theo từng transaction có ghi chú bên trái, `LOOP`, khung điều kiện lỗi, nét đứt là trả về | `copilot/Use-Case01-P_C11_1.png`, `v3/Functions_Se_C136_5.png` |
| ERD | Lưu gì, liên hệ ra sao | Bội số `1`, `n`; PK, FK; khung bao nhóm bảng đang bàn | `v3/Functions_Se_E171_10.png`, `v3/Functions_Se_H168_3.png` |
| Mockup gắn API | Chỗ nào trên màn gọi API nào | Vòng số ①–⑦ nối từ vùng màn hình tới API, mỗi API có mô tả | `copilot/Use-Case01-P_C341_5.png`, `copilot/Use-Case01-P_C447_6.png` |
| Wireframe và luật | Mỗi vùng tuân luật nào | Mỗi vùng có dòng Business Rules ở cột bên | `v3/Functions_Se_C28_1.png` |
| User Story Map | Need, Epic, Story, Task, AC | Cây từ trên xuống | `v3/Component_De_I164_8.png` |

Ảnh là ví dụ từ dự án khác: học cách vẽ, không lấy nội dung. Phân tích từng hình: `srs/phan-tich-tung-hinh-mau.md`.

## 4. Mẫu công ty đánh dấu phần liên quan thế nào

Trong các ảnh đã xem không thấy ô chú giải màu. Năm cách dưới đây rút ra từ ảnh.

### 4.1. Khoan sâu: khung đỏ và mũi tên đỏ

Khoanh đỏ **một phần tử** ở hình to, kéo mũi tên đỏ sang hình chi tiết của đúng phần tử đó.

- `v3/DauMucTaiLie_B39_1.png`: quy trình nghiệp vụ → triển khai → các package → danh mục → use case → bảng đặc tả → màn đăng nhập và sequence.
- `v3/DauMucTaiLie_D67_5.png`: máy chủ → Layer 01 → Layer 02 → Layer 03 → component → class.

Đây là cách trả lời câu "hình này thuộc phần nào của hình trước".

### 4.2. Màu theo chủ sở hữu

Viền khối và các đường đi **ra từ khối đó** cùng một màu.

- `v3/Component_De_D138_14.png`: khối `D` đỏ, `G` xanh đậm, `B` xanh dương, `K` xanh nhạt.
- `v3/Component_De_H195_6.png`: đường của `Admin` đỏ, của `CXO` xanh đậm.

### 4.3. Khung bao nhóm

Khung nét đứt gom những thứ thuộc cùng một phần: nhóm bảng trong ERD (`v3/Functions_Se_H168_3.png`), đội (`copilot/Component_De_A156_5.png`), nhóm bước (`v3/Component_De_B222_1.png`).

### 4.4. Số gắn trên hình để nối với bảng

| Số trên hình | Nối tới | Ảnh |
|---|---|---|
| Vòng cam `4.3`, `4.4`, `4.5.1` | Mã việc (dạng phân cấp, dùng trong sheet `WBS_Planning`) | `v3/WBS_Planning_C19_3.png` |
| `1.1`, `2.1` | Bước trong transaction | `copilot/Use-Case01-P_C11_1.png` |
| ①–⑦ | API | `copilot/Use-Case01-P_C341_5.png` |
| Vòng đỏ số hoặc chữ | Bước cấu hình, máy chủ | `v3/DauMucTaiLie_B39_1.png` |

### 4.5. Màu chỉ trạng thái

Popup lỗi đỏ, điểm quyết định vàng (`v3/Component_De_B73_7.png`). Chức năng lá tô xanh (`v3/Component_De_B164_5.png`, nghĩa "được chọn làm" là suy ra).

Màu ô trong sheet chủ yếu để phân biệt tiêu đề và ô nhập. Trong `WBS_Planning`, xám là dòng cha, cam nhạt là ô công thức ngày, không gõ đè.

## 5. Đề xuất áp cho một chức năng

1. Hình tổng: khoanh đỏ phần thuộc chức năng đang làm, dẫn sang hình chi tiết (4.1).
2. Mỗi chức năng hoặc module giữ **một màu** xuyên mọi hình: khối trong component, khung bao bảng trong ERD (4.2, 4.3).
3. Gắn mã việc lên hình ở đúng chỗ phải làm (4.4).
4. Mẫu có nhãn `NEW` cho phần làm mới (`copilot/Component_De_B12_1.png`), chưa thấy nhãn cho phần sửa. Đề xuất `[MỚI]`, `[SỬA]`.
5. Mỗi hình có ô chú giải, màu luôn đi kèm mã hoặc nhãn chữ.

Sheet Excel, ERD, sequence, activity: theo `srs/chuan-ve-so-do.md`. Công cụ vẽ: `<tên>.spec.json` rồi `scripts/ve-so-do.py`; công cụ **chưa vẽ được** màu theo khối và khung đỏ khoan sâu; vòng số dùng `badge` của `type: architecture`.

## 6. Chỗ còn lệch hoặc chưa làm

- `chuan-ve-so-do.md` mục 2.8 nói `activity` không tô đỏ, mục "Activity và flowchart" nói nhánh lỗi bắt buộc đường đỏ. Mẫu công ty có cả hai kiểu.
- Đã xem cả 54 ảnh ở cỡ thu nhỏ, mới đọc ở cỡ rõ chữ khoảng 25 ảnh (một số chỉ một phần). Một ảnh `.bin` trong file Copilot chưa mở được.
- Chưa có ví dụ nào đi trọn từ use case, story, AC tới WBS cho một chức năng.
