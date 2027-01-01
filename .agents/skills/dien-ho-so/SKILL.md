---
name: dien-ho-so
description: Điền hồ sơ phân tích một chức năng (use case, story, AC, WBS, test case, RTM) vào mẫu Excel SRS_FDD. Dùng khi người dùng bảo điền sheet, điền WBS, điền use case, xuất hồ sơ ra Excel theo mẫu.
---

# Điền hồ sơ một chức năng

Chỉ viết **file nội dung JSON**. Không đọc mẫu Excel, không đọc mã công cụ, không tự ghép ô.

```bash
python3 scripts/dien-ho-so.py mau  > <nội-dung>.json        # lấy khuôn, rồi thay bằng nội dung thật
python3 scripts/dien-ho-so.py kiem <nội-dung>.json          # sửa tới khi hết LỖI
python3 scripts/dien-ho-so.py dien <nội-dung>.json <ra>.xlsx
```

## Trước khi điền (bắt buộc)

Chạy `agents/knowledge/srs/checklist-phan-tich-va-man-hinh.md`: yêu cầu rõ và đo được, phi chức năng, ma trận CRUD, phân quyền. Chức năng có giao diện thì mô tả từng màn và thao tác bằng `ve-so-do.py` loại `wireframe`. Mục chưa trả lời được ghi vào câu hỏi mở và báo người dùng.

## Viết nội dung

- Phân tích trước theo `agents/knowledge/quy-trinh/chon-huong-phan-tich.md`.
- Không biết thì không đoán: giờ công để `null`, mã code và test trong `rtm` để `""`, hỏi người dùng.
- Use case: một mục tiêu; luồng chính tối đa 5 bước, không có "nếu"; mỗi nhánh ghi bước gốc.
- AC: tả điều người dùng thấy, không tả API hay SQL.
- Mỗi AC và mỗi nhánh có ít nhất một test; mỗi AC có ít nhất một việc.
- `truoc` chỉ nhận một mã việc.
- Một file nội dung là một chức năng; vượt giới hạn dòng thì tách file.

## Sau khi điền

Đọc hết các dòng `CẢNH BÁO` và `CHÚ Ý`, nói lại cho người dùng. Luôn nêu:
- Sheet nào còn dữ liệu ví dụ.
- `PJT_Definition!B3` là ngày bắt đầu của Gantt, đang là ngày ví dụ.
- Công cụ không vẽ và không chèn sơ đồ.

Giữ lại file JSON cạnh file Excel. Sửa hồ sơ thì sửa JSON rồi điền lại (`--ghi-de`); sửa tay trong Excel sẽ mất khi điền lại.

## Nâng cấp công cụ

| Muốn đổi | Sửa ở đâu |
|---|---|
| Mẫu dời ô, thêm dòng | `agents/templates/srs-fdd/bieu-mau-dien.json` |
| Thêm trường nội dung | Khóa **tùy chọn** trong `scripts/dien-ho-so.py`, để file cũ vẫn chạy |
| Đổi nghĩa hoặc bắt buộc thêm trường | Tăng `phien_ban`, vẫn đọc được phiên bản cũ |
| Gặp lỗi | Thêm test tái hiện vào `tests/test_dien_ho_so.py` trước, rồi sửa |

Xong phải chạy `python3 -m unittest tests.test_dien_ho_so` và đạt hết.
