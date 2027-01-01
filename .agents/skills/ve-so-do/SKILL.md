---
name: ve-so-do
description: Vẽ sơ đồ phân tích và thiết kế (kiến trúc có icon AWS/Azure, mạng, cây chức năng, use case, hoạt động, tuần tự, lớp, ERD, trạng thái, thành phần, triển khai, gói) bằng scripts/ve-so-do.py từ file JSON. Dùng khi người dùng bảo vẽ sơ đồ, vẽ luồng, vẽ ERD, thêm hình vào tài liệu.
---

# Vẽ sơ đồ

Chỉ viết `<tên>.spec.json`. Không viết XML, không tính tọa độ.

Chuẩn mẫu công ty: **đen trắng, không tiêu đề trên hình, icon đúng hãng**. Công cụ làm sẵn hai điều đầu; màu chỉ bật khi người dùng yêu cầu (`"plain": false`).

```bash
python3 scripts/ve-so-do.py --mau <type>                 # khuôn JSON
python3 scripts/ve-so-do.py <tên>.spec.json --check-only
python3 scripts/ve-so-do.py <tên>.spec.json              # ra .drawio và .png
```

Đọc thêm đúng một mục: `agents/knowledge/diagrams/quy-trinh-ve-so-do-bang-json.md` mục 4 của loại cần vẽ.

## Chọn loại theo câu hỏi

| Cần trả lời | `type` |
|---|---|
| Ai dùng hệ thống để làm gì | `usecase` |
| Các bước và nhánh lỗi, theo lớp chạy mã | `activity` |
| Các bước theo vai người dùng | `swimlane` |
| Thuật toán một lớp | `flow` |
| Ai gọi ai, theo thứ tự nào | `sequence` |
| Lớp và quan hệ | `class` |
| Bảng và khóa | `erd` |
| Trạng thái của một đối tượng | `statemachine` |
| Khối phần mềm và giao diện giữa chúng | `component` |
| Chạy trên máy nào | `deployment` |
| Gói mã phụ thuộc nhau | `package` |
| Màn hình và thao tác người dùng (kèm bảng mô tả) | `wireframe` |
| Quy trình nghiệp vụ nhiều bên (pool, lane, message) | `bpmn` |
| Luồng dữ liệu | `dfd` |
| Mạng, hạ tầng đám mây, tích hợp dịch vụ, bản đồ module, cây chức năng, cây yêu cầu, hình có số bước | `architecture` |

## Phân tích trước khi vẽ (bắt buộc)

Mở đúng mục của loại sơ đồ trong `agents/knowledge/diagrams/chuan-ky-hieu-moi-loai.md` (34 loại). Nói rõ: sơ đồ trả lời câu hỏi gì, đầu vào phân tích nào đã có, cái nào thiếu. Thiếu thì hỏi. Loại công cụ chưa vẽ được vẫn phân tích theo mục đó.

## Đặt tên và đường nối

Trước khi viết `label`, đọc mục 4.14 của `agents/knowledge/diagrams/quy-trinh-ve-so-do-bang-json.md`: việc làm ghi động từ + đối tượng, vật và người ghi danh từ, trạng thái ghi tình trạng. `ve-so-do.py` cảnh báo một phần (quyết định thiếu `?`, sai loại từ đầu câu); **sửa hết cảnh báo** rồi tự soát đường nối.

## Icon

Tên `hãng:dịch_vụ` trong `scripts/ve-so-do-icons.json`. Trước khi chọn, xác nhận hệ thống chạy trên hãng nào (hỏi nếu chưa rõ); hệ thống AWS thì dùng `aws:*`. Thêm icon mới: sửa JSON, vẽ thử, **mở ảnh**.

Sequence theo mẫu: `participants[].kind` (`actor`, `boundary`, `control`, `entity`), `frames` cho `LOOP`/`ALT`.

## Sau khi vẽ

1. **Mở ảnh PNG xem.** `KIỂM: đạt` chỉ kiểm chồng hình, không kiểm đúng ký hiệu hay icon vỡ.
2. Không xem được ảnh thì nói rõ là chưa xem.

## Công cụ chưa làm được

- Gắn số lên ảnh chụp màn thật, luồng màn hình có ảnh chụp.
- Ghi chú từng transaction và vạch chia nhánh `alt` trong sơ đồ tuần tự.
- BPMN mới có: sự kiện đầu cuối, task, gateway XOR và song song, sequence và message flow.
- Cách đánh dấu của mẫu công ty: khung đỏ khoan sâu, màu theo khối (`agents/knowledge/srs/chuan-mau-sheet-va-so-do.md` mục 4).

Gặp các việc này thì nói với người dùng, không tự viết XML.

## Sửa công cụ

Thêm test tái hiện trước, sửa `scripts/ve-so-do.py`, chạy lại test và vẽ lại mẫu của loại đó, cập nhật lại mục chưa làm được ở trên.
