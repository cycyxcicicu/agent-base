# HTML ngữ nghĩa và truy cập: quy tắc khi viết code

Đối chiếu nguồn ngày 27/12/2026. Kiến trúc và thẩm mỹ giao diện xem `../frontend-patterns.md`.

## Phần tử tương tác
- Hành động dùng `<button>`, điều hướng dùng `<a href>`. Không gắn `onClick` lên `div`/`span`: `role="button"` không tự có sự kiện bàn phím. ([button role](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles/button_role))
- `<button>` trong `<form>` mặc định là `type="submit"`. Nút không gửi form phải ghi `type="button"`. ([button](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/button))
- Có phần tử HTML gốc đúng nghĩa thì dùng nó, chỉ thêm ARIA khi không có. ([ARIA](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA))
- Hộp thoại chặn thao tác: `<dialog>` mở bằng `showModal()`; phần còn lại của trang thành `inert` và Esc đóng được. ([dialog](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog))

## Form và ảnh
- Mọi ô nhập có `<label>` gắn bằng `for`/`htmlFor`. `placeholder` không thay được nhãn. ([label](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/label), [input](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/input))
- Đặt `autocomplete` đúng (`email`, `current-password`, `new-password`) để trình duyệt và trình quản lý mật khẩu điền đúng. ([autocomplete](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/autocomplete))
- `<img>` luôn có `alt`; ảnh trang trí dùng `alt=""`. ([img](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/img))

## Chọn thẻ (đừng mặc định dùng `div`)
Nguồn: `https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/<tên thẻ>`; riêng tiêu đề là `.../Elements/Heading_Elements`.

| Thẻ | Dùng khi | Lỗi hay gặp |
|---|---|---|
| `header` / `footer` | Phần mở đầu / chân của trang hoặc của một khối | Nghĩ rằng mỗi trang chỉ được một |
| `nav` | Khối điều hướng chính | Bọc mọi nhóm link |
| `main` | Nội dung chính | Hai `main` cùng hiển thị |
| `section` | Nhóm theo chủ đề, nên có tiêu đề | Dùng thay `div` chỉ để style |
| `article` | Nội dung đứng riêng vẫn đủ nghĩa (bài, bình luận, thẻ sản phẩm) | |
| `aside` | Nội dung liên quan gián tiếp | |
| `h1`–`h6` | Phân cấp nội dung | Nhảy cấp; chọn cấp theo cỡ chữ |
| `ul` / `ol` / `li` | Danh sách; `ol` khi đổi thứ tự là đổi nghĩa | Xếp `div` thay danh sách |
| `table`, `caption`, `th` | Dữ liệu dạng bảng; `caption` đặt tên, `th` kèm `scope` | Dùng bảng để dàn trang (**chưa đối chiếu**) |
| `select` / `option` | Chọn từ danh sách | |
| `textarea` | Nhập nhiều dòng; trong HTML, giá trị đầu nằm giữa hai thẻ (React dùng `value`/`defaultValue`) | |
| `fieldset` / `legend` | Nhóm ô liên quan (radio, checkbox) | Dùng `div` và chữ thường làm tiêu đề nhóm |
| `details` / `summary` | Đóng/mở nội dung | Tự dựng accordion khi thẻ có sẵn là đủ |
| `strong` / `em` | Quan trọng / nhấn giọng | Dùng `b`, `i` để nhấn (hai thẻ này không mang ý quan trọng) |
| `time` | Ngày giờ, kèm `datetime` | |
| `figure` / `figcaption` | Hình, mã, sơ đồ có chú thích | |
| `progress` / `meter` | Tiến độ công việc / một giá trị trong khoảng đã biết | Dùng lẫn hai thẻ |
| `a target="_blank"` | Mở tab mới; trình duyệt mới đã ngầm áp `rel="noopener"` | |
| `iframe` | Nhúng trang khác; nên có `title` mô tả | Thiếu `title` |

**Không dùng (đã bỏ):** `center`, `font`, `big`, `tt`, `strike`, `marquee`, `frame`, `frameset`. ([danh mục thẻ](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements))

## Ngưỡng
- Tương phản chữ tối thiểu 4.5:1, chữ lớn 3:1 (WCAG AA).
- Vùng bấm tối thiểu 24×24 px theo WCAG 2.2 AA (**chưa đối chiếu**, w3.org từ chối tải). Chuẩn của dự án ở `../frontend-patterns.md` mục 6.2 là 44×44.

## Cách kiểm
- Đi hết màn hình chỉ bằng Tab, Enter, Space, Esc.
- Test bằng `getByRole` / `getByLabelText`; không lấy được nghĩa là thiếu ngữ nghĩa hoặc nhãn.
