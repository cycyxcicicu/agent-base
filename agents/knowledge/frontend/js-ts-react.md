# JavaScript, TypeScript, React 19, TanStack Query 5: quy tắc khi viết code

Đối chiếu nguồn ngày 27/12/2026. Kiến trúc component và store xem `../frontend-patterns.md`.

## JavaScript và TypeScript
- `fetch()` không reject khi HTTP 404/500: phải kiểm `response.ok`. ([Using Fetch](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch))
- Huỷ request bằng `AbortController`; request bị huỷ reject với `AbortError`, đừng báo lỗi cho người dùng. ([AbortController](https://developer.mozilla.org/en-US/docs/Web/API/AbortController))
- `Promise.all` hỏng khi một promise reject; cần kết quả của tất cả thì dùng `allSettled`. ([all](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/all), [allSettled](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/allSettled))
- `sort()` sửa mảng gốc. Với props và state dùng `toSorted()`. ([sort](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/sort))
- Giá trị `0` hoặc `""` hợp lệ thì dùng `??`, không dùng `||`. ([??](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/Nullish_coalescing))
- Dữ liệu chưa rõ kiểu dùng `unknown` rồi thu hẹp, không dùng `any` (tắt kiểm kiểu). ([everyday types](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html), [functions](https://www.typescriptlang.org/docs/handbook/2/functions.html))

## React 19
- Tính được trong lúc render thì không dùng Effect. ([no Effect](https://react.dev/learn/you-might-not-need-an-effect))
- Effect tải dữ liệu phải có cleanup để bỏ kết quả cũ. Đã có TanStack Query thì dùng nó. ([useEffect](https://react.dev/reference/react/useEffect))
- `key` là ID ổn định; chỉ số mảng gây lỗi state khi thêm, xoá, đổi thứ tự. ([lists](https://react.dev/learn/rendering-lists))
- `ref` truyền như prop thường; component mới không cần `forwardRef`. Có `useActionState`, `useOptimistic`, `use()`. ([React 19](https://react.dev/blog/2024/12/05/react-19))

## TanStack Query 5 ([migrate v5](https://tanstack.com/query/latest/docs/framework/react/guides/migrating-to-v5))
- Chỉ còn dạng object: `useQuery({ queryKey, queryFn })`.
- `cacheTime` đổi thành `gcTime`; trạng thái `loading` thành `pending` (`isPending`). `isLoading` vẫn còn nhưng nghĩa là `isPending && isFetching`.
- `useQuery` không còn `onSuccess`/`onError`/`onSettled`; `useMutation` vẫn có.
- Biến mà `queryFn` dùng phải nằm trong `queryKey`. ([query keys](https://tanstack.com/query/latest/docs/framework/react/guides/query-keys))

## Bảo mật
- Không đưa nội dung chưa tin cậy vào `dangerouslySetInnerHTML`; buộc phải dùng HTML thì làm sạch bằng DOMPurify. ([XSS](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html))
- Không lưu token hay session trong `localStorage`/`sessionStorage`; dùng cookie `HttpOnly; Secure; SameSite`. ([Session](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html))
