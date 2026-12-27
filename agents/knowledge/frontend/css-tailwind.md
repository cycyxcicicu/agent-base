# CSS và Tailwind: quy tắc khi viết code

Đối chiếu nguồn ngày 27/12/2026. **Xem phiên bản Tailwind trong `package.json` trước khi viết**: bản 3 và bản 4 khác nhau.

## Bố cục
- Flex item không co nhỏ hơn nội dung (min-content), trừ khi nó là vùng cuộn. ([min-width](https://developer.mozilla.org/en-US/docs/Web/CSS/min-width)) Chữ dài làm vỡ layout thì thử `min-w-0` cho item (cách sửa này **chưa đối chiếu**).
- Trong Grid, `1fr` là `minmax(auto, 1fr)`. ([CSS Grid](https://drafts.csswg.org/css-grid/)) Nội dung làm phình cột thì thử `minmax(0, 1fr)` (**chưa đối chiếu**).
- Chiều cao theo màn hình di động: `100vh` bằng `100lvh`; muốn vừa khung khi thanh trình duyệt đổi thì dùng `dvh`. ([length](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/length))

## Độ ưu tiên và chuyển động
- `:where()` có độ ưu tiên 0, dùng cho style mặc định dễ ghi đè. `:is()` lấy độ ưu tiên của đối số mạnh nhất. ([:where](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:where), [:is](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:is))
- Chuyển động ưu tiên `transform` (tránh tính lại layout và vẽ lại). ([hiệu năng animation](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/CSS_JavaScript_animation_performance))

## Tailwind, mọi bản
- Không ghép tên class bằng chuỗi (`bg-${color}-600`): Tailwind đọc mã nguồn như văn bản thường nên không sinh class đó. Dùng bảng ánh xạ ghi đủ tên class. ([detecting classes](https://tailwindcss.com/docs/detecting-classes-in-source-files))

## Khác nhau giữa bản 3 và bản 4 ([upgrade guide](https://tailwindcss.com/docs/upgrade-guide))
| Việc | Bản 3 | Bản 4 |
|---|---|---|
| Nạp Tailwind | `@tailwind base/components/utilities` | `@import "tailwindcss"` |
| Theme | `tailwind.config.js` | `@theme` trong CSS |
| Important | `!bg-red-500` | `bg-red-500!` |
| Đổ bóng nhỏ nhất | `shadow-sm` | `shadow-xs` |
| Màu viền mặc định | xám | `currentColor` |
