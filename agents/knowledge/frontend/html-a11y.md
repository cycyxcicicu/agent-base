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

## Ngưỡng
- Tương phản chữ tối thiểu 4.5:1, chữ lớn 3:1 (WCAG AA).
- Vùng bấm tối thiểu 24×24 px theo WCAG 2.2 AA (**chưa đối chiếu**, w3.org từ chối tải). Chuẩn của dự án ở `../frontend-patterns.md` mục 6.2 là 44×44.

## Cách kiểm
- Đi hết màn hình chỉ bằng Tab, Enter, Space, Esc.
- Test bằng `getByRole` / `getByLabelText`; không lấy được nghĩa là thiếu ngữ nghĩa hoặc nhãn.
