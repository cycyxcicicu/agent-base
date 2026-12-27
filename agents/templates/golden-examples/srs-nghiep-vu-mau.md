# Mẫu Giọng Văn SRS / Đặc Tả Nghiệp Vụ (Golden Example)

> **Cách dùng:** Học **giọng văn trực diện, bảng điều kiện rõ ràng, không câu đệm AI**; giữ đúng cấu trúc mục của dự án đang dùng.

## UC-012: Duyệt lệnh chuyển tiền nội bộ

### 1. Tóm tắt & Điều kiện tiên quyết
- **Tác nhân:** Kiểm soát viên (`CHECKER`).
- **Điều kiện tiên quyết:** Lệnh chuyển tiền ở trạng thái `CHO_DUYET`, người duyệt khác người lập (`maker_id != checker_id`), số dư khả dụng tài khoản nguồn $\ge$ `so_tien + phi`.

### 2. Luồng xử lý chính
1. Kiểm soát viên chọn lệnh từ danh sách chờ duyệt và bấm **Phê duyệt**.
2. Hệ thống khóa bản ghi lệnh theo cơ chế lạc quan (`version`) để tránh duyệt trùng.
3. Hệ thống kiểm tra lại số dư khả dụng, hạn mức ngày còn lại và trạng thái tài khoản đích (`HOAT_DONG`).
4. Hệ thống ghi bút toán Nợ/Có trong cùng một giao dịch DB, chuyển trạng thái lệnh sang `DA_DUYET`, ghi vết `nguoi_duyet`, `thoi_gian_duyet`.

### 3. Quy tắc nghiệp vụ & Ca biên
| Mã quy tắc | Điều kiện | Kết quả bắt buộc |
|---|---|---|
| `BR-01` | `maker_id == checker_id` | Chặn thao tác, trả mã lỗi `ERR_SELF_APPROVAL` ("Người lập không được tự duyệt lệnh"). |
| `BR-02` | Hai kiểm soát viên bấm duyệt cùng lúc | Giao dịch thứ nhất thành công; giao dịch thứ hai thất bại do lệch `version`, trả `ERR_STATE_CONFLICT`. |
| `BR-03` | Tài khoản nguồn bị phong tỏa ngay trước khi bấm duyệt | Không ghi bút toán, giữ nguyên trạng thái `CHO_DUYET`, thông báo lý do từ lõi hạch toán. |
