# Checklist phân tích yêu cầu và mô tả màn hình, thao tác

> **Loại: tham khảo.** Khi khác `AGENTS.md` hoặc `agents/protocols/` thì theo các nơi đó.

Chạy **trước khi vẽ sơ đồ và điền Excel**. Mỗi mục trả lời có hoặc không; "không" thì sửa, hoặc ghi vào câu hỏi mở. Không đoán để cho qua. Tra ngày 30/12/2026.

Nguồn: ISO/IEC/IEEE 29148:2018 và ISO/IEC 25010:2023 là bản trả phí, **chưa đọc bản chính**, nội dung dưới đây lấy từ nguồn thứ cấp (`https://quality.arc42.org/standards/iso-25010`, `https://arxiv.org/pdf/2611.36969`). Ma trận CRUD, ma trận phân quyền, mẫu đặc tả màn hình là thông lệ.

## 1. Từng yêu cầu (29148)

- [ ] Cần thiết: bỏ đi thì có ai thiếu gì không?
- [ ] Một ý: không nối hai việc bằng "và", "hoặc".
- [ ] Rõ nghĩa: hai người đọc hiểu như nhau.
- [ ] Đủ: ai, làm gì, điều kiện, giới hạn, khi lỗi.
- [ ] Đo được: viết được test đạt hay không đạt.
- [ ] Làm được, đúng với nhu cầu, đúng khuôn của tài liệu.
- [ ] Không có từ mơ hồ: "thân thiện", "nhanh", "phù hợp", "nếu có thể", "v.v.", "tối ưu", "tất cả", "luôn", "nó", "cái này".

Cả tập yêu cầu:
- [ ] Đủ, không mâu thuẫn, làm được cùng nhau, đọc hiểu được, kiểm được với người dùng.

## 2. Phi chức năng (25010)

Đi hết chín nhóm; nhóm không áp dụng thì ghi "không, vì...". Mỗi yêu cầu phải có số đo và điều kiện đo.

| Nhóm | Câu hỏi |
|---|---|
| Đúng chức năng | Kết quả đúng tới mức nào (làm tròn, múi giờ)? |
| Hiệu năng | Bao nhiêu dòng, bao nhiêu người cùng lúc, trả lời trong bao lâu? |
| Tương thích | Phải chạy cùng hoặc trao đổi với hệ nào? |
| Khả năng tương tác (dùng được) | Người mới làm được không, có chặn thao tác sai không? |
| Tin cậy | Hỏng giữa chừng thì dữ liệu ra sao, khôi phục thế nào? |
| Bảo mật | Ai được xem, ai được sửa, có ghi vết không? |
| Bảo trì | Đổi quy tắc thì sửa ở mấy chỗ, test được không? |
| Linh hoạt | Dữ liệu tăng mười lần thì sao? |
| An toàn | Sai thì gây thiệt hại gì (tiền, hàng), có chặn không? |

## 3. Ma trận CRUD (chức năng × dữ liệu)

| Chức năng | Đơn hàng | Kho |
|---|---|---|
| Tạo đơn | C | U |
| Hủy đơn | U | U |

`C` tạo, `R` đọc, `U` sửa, `D` xóa. Tên chức năng và bảng lấy từ nguồn thật.
- [ ] Bảng không có `C`: dữ liệu ở đâu ra?
- [ ] Bảng không có `R`: ghi để làm gì?
- [ ] Bảng không có `D` hoặc đóng lại: giữ mãi có đúng ý không?
- [ ] Chức năng không chạm bảng nào: thiếu cột hay thiếu phân tích?

## 4. Ma trận phân quyền (vai × hành động)

| Hành động | CSKH | Kho | Quản trị |
|---|---|---|---|
| Xem đơn | đơn mình | tất cả | tất cả |
| Hủy đơn | chưa đóng gói | không | có |

- [ ] Mọi ô đều điền, kể cả "không". Phạm vi dữ liệu ghi rõ.
- [ ] Mỗi "không" có ca test bị từ chối ở máy chủ, không chỉ ẩn nút.

## 5. Màn hình và thao tác (bắt buộc với chức năng có giao diện)

Mỗi màn một file `<mã>.spec.json`, `type: wireframe`, rồi chạy `python3 scripts/ve-so-do.py <file>`. Ra hình có đánh số và file `.md` gồm ba bảng: thành phần, thao tác, trạng thái. Số trên hình khớp số trong bảng. Mẫu: `ve-so-do.py --mau wireframe`.

| Trường | Ghi gì |
|---|---|
| `screen` | mã màn, tên, đường dẫn, vai được vào |
| `rule` (ô nhập) | kiểu, bắt buộc, giới hạn, mặc định, điều kiện ẩn hoặc khóa |
| `source` | dữ liệu lấy từ API, bảng nào |
| `action` (nút, link) | bấm thì hệ thống làm gì, đi màn nào, có hỏi xác nhận không |
| `api`, `error` | gọi gì; lỗi thì người dùng thấy gì, ở đâu |
| `states` | `loading`, `empty`, `error`, `no_permission` |

Lấy nhãn và trường từ giao diện hoặc thiết kế thật. Công cụ vẽ khung xám theo lưới, không thay thiết kế đồ họa.

- [ ] Mỗi thao tác gọi API có một thông điệp tương ứng trong sơ đồ tuần tự.
- [ ] Quyền từng nút khớp ma trận ở mục 4.
- [ ] Lỗi hiện sát ô, có chữ (không chỉ màu), nói cách sửa, giữ dữ liệu đã nhập (NN/g, `https://www.nngroup.com/articles/errors-forms-design-guidelines/`).
- [ ] Trợ năng: ô nhập có nhãn, báo lỗi bằng chữ, thấy được tiêu điểm bàn phím (WCAG 2.2: 3.3.1, 3.3.2, 2.4.7; chưa đối chiếu bản gốc).
- [ ] Nút ghi dữ liệu chặn bấm hai lần; thao tác xóa, hủy có xác nhận.
