---
id: Design:quy-trinh-lay-tai-lieu-ngoai
kind: Design
title: Quy trình và công cụ lấy tài liệu ngoài (Web, Drive, YouTube)
owner_role: lead
keywords: lay tai lieu, fetch-web-text, save-drive-result, youtube-transcript, google drive, cloudflare, phu de youtube, clipboard
summary: Hướng dẫn chọn công cụ lấy tài liệu từ web công khai, Google Drive và video YouTube riêng tư/không công khai, kèm các giới hạn thực tế đã gặp.
version: 1
---
# Quy trình và công cụ lấy tài liệu ngoài (Web, Drive, YouTube)

> **Loại: tham khảo.**

Tài liệu này tổng hợp cách dùng ba công cụ CLI trong `scripts/` để lấy tài liệu ngoài về dạng đọc được hoặc lưu cục bộ, cùng các giới hạn kỹ thuật cần biết trước khi chạy.

---

## 1. Bảng chọn nhanh công cụ

| Nguồn tài liệu | Công cụ dùng | Điều kiện áp dụng |
| :--- | :--- | :--- |
| File Word, Excel, PowerPoint, PDF trên máy | `python3 scripts/convert-docs.py --file <file> --out-dir <thư mục>` | Chuyển sang `.md` rồi mới đọc cho đỡ tốn token; ảnh Word/Excel/PowerPoint/PDF tách ra thư mục `<tên>_images/`, mở xem từng ảnh liên quan |
| Trang web công khai | `tools/media/fetch-web-text.py` | Không cần đăng nhập, HTML tĩnh hoặc có nội dung trong DOM ban đầu |
| Google Drive (Docs, Sheets, file nhị phân) | Công cụ Drive + `tools/media/save-drive-result.py` | Tài khoản đã có quyền đọc file trên Drive |
| Video YouTube riêng tư / không công khai | Trình duyệt đã đăng nhập + `tools/media/youtube-transcript.py` | Tài khoản trình duyệt có quyền xem video và video có bản chép lời |

---

## 2. Trang web công khai (`tools/media/fetch-web-text.py`)

### Cách dùng
```bash
python3 tools/media/fetch-web-text.py <url> <file-dich.txt> [--giu-menu]
```
- Mặc định bỏ `script`, `style`, `noscript`, `nav`, `header`, `footer`, `svg`, `form`, `iframe`. Thêm `--giu-menu` khi cần giữ phần điều hướng (`nav`, `header`).
- Dùng `curl` thay cho thư viện HTTP chuẩn của Python vì bản Python từ python.org trên macOS thường thiếu kho chứng chỉ SSL.
- Tự thử lại tối đa 2 lần khi `curl` gặp lỗi mạng.

### Giới hạn đã gặp
- **Trang báo chặn (Cloudflare / WAF):** Nếu nội dung chứa `"Attention Required"`, `"Cloudflare"` hoặc `"Sorry, you have been blocked"`, công cụ thoát mã khác `0`, in rõ lý do và không ghi file. Không tìm cách vượt chặn; chuyển sang mở trang bằng trình duyệt hoặc xin nguồn khác.
- **Nội dung quá ngắn (< 200 ký tự):** Công cụ từ chối ghi và báo lỗi (thường gặp ở trang SPA render toàn bộ bằng JavaScript hoặc trang chuyển hướng đăng nhập).

---

## 3. Google Drive (`tools/media/save-drive-result.py`)

Khi gọi công cụ đọc/tải Drive trả về kết quả quá lớn, hệ thống lưu tạm thành file JSON. Dùng `save-drive-result.py` để chuyển thành file thật:

```bash
# Kết quả read_file_content: JSON {fileContent, title, viewUrl} -> Markdown
python3 tools/media/save-drive-result.py doc <file-json-ket-qua> <duong-dan-dich.md>

# Kết quả download_file_content: JSON chứa chuỗi base64 -> file gốc (xlsx, pdf...)
python3 tools/media/save-drive-result.py tai <file-json-ket-qua> <duong-dan-dich.xlsx>
```

### Giới hạn đã gặp
- **Phải có quyền đọc:** Tài khoản tích hợp Drive phải được chia sẻ quyền xem file.
- **Bảng tính (Google Sheets):** Chế độ đọc nội dung chỉ xuất được **tab đầu tiên** của bảng tính.
- **Giới hạn dung lượng xuất:** Bảng tính hoặc tài liệu lớn quá **10 MB** không xuất được qua API đọc/tải trực tiếp; cần tách nhỏ hoặc tải thủ công từ trình duyệt.
- **Kiểm tra định dạng:** Chế độ `doc` yêu cầu JSON object có trường chuỗi `fileContent`; chế độ `tai` kiểm tra nghiêm ngặt chuỗi base64 và báo lỗi rõ nếu sai định dạng.

---

## 4. Video YouTube riêng tư / không công khai (`tools/media/youtube-transcript.py`)

### Vì sao cần quy trình riêng
- Video riêng tư hoặc không công khai khiến NotebookLM và Gemini web không đọc được.
- API `timedtext` thường trả thân rỗng do yêu cầu PO token.
- Kết quả trả về của công cụ trình duyệt bị cắt ở khoảng **1.000 ký tự**, nên không thể trả thẳng toàn bộ phụ đề qua kết quả lệnh JS; đồng thời `navigator.clipboard.writeText` hay bị treo. Vì vậy phải dùng **bộ nhớ tạm (clipboard)** qua `<textarea>` làm cầu nối.

### Quy trình 4 bước
1. In đoạn JavaScript chuẩn bị sẵn:
   ```bash
   python3 tools/media/youtube-transcript.py snippet
   ```
2. Chạy đoạn JS trên tab trình duyệt đang mở video (đã đăng nhập). Đoạn JS tự mở mô tả (`#description-inline-expander #expand`), bấm mở Bản chép lời (`ytd-video-description-transcript-section-renderer`), gom các `transcript-segment-view-model`, bỏ phần thời lượng lặp lại (như `4 giây`, `1 tiếng, 17 phút, 59 giây`) thành dạng `[0:04] Nội dung`, đưa vào `<textarea>` và chọn sẵn.
3. Gõ `Cmd+C` (macOS) hoặc `Ctrl+C` (Linux/Windows) trên trang để chép nội dung từ `<textarea>` vào bộ nhớ tạm.
4. Lưu từ bộ nhớ tạm ra file Markdown:
   ```bash
   python3 tools/media/youtube-transcript.py luu <duong-dan-dich.md> --link <URL> --tieu-de "<Tiêu đề>"
   ```
   - Hỗ trợ `pbpaste` (macOS), `wl-paste` / `xclip` / `xsel` (Linux), `powershell Get-Clipboard` (Windows).
   - Từ chối ghi nếu nội dung rỗng hoặc dưới **500 ký tự**.
   - Đầu file tự động ghi tiêu đề, link, ngày lấy và lưu ý *"phụ đề tự động, có thể sai chính tả"*.

### Giới hạn đã gặp
- **Không có quyền xem:** Video riêng tư chưa chia sẻ cho tài khoản trình duyệt sẽ báo **"Video không có sẵn"**.
- **Độ chính xác phụ đề:** Phụ đề tự động thường sai tên riêng hoặc thuật ngữ chuyên ngành; cần rà lại trước khi dùng làm căn cứ thiết kế.
