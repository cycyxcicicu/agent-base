---
trigger: always_on
description: "Không tự đoán độ dày context; xuất note chuyển chat khi được yêu cầu."
---

# Context và chuyển phiên

Không tự ước lượng độ dày context và không tự chèn cảnh báo: số lượt hay cảm giác "đã đọc nhiều" không phản ánh đúng. Cảnh báo do công cụ đo (`scripts/context-watch.py`) phát ra.

## Khi người dùng nhắn `"note"` hoặc `"xuất note chuyển chat"`

Xuất ngay 1 khối **Handoff gọn (≤ 15 dòng)** trong khung markdown để người dùng dán sang đoạn chat mới:
- **Mục tiêu:** 1 dòng tóm tắt bài toán đang làm.
- **Đã xong:** các đầu việc/file đã hoàn thành.
- **Quyết định đã chốt:** các ràng buộc, phương án đã chọn.
- **File / đường dẫn quan trọng:** tối đa 5 đường dẫn cốt lõi.
- **Bước tiếp theo:** việc cần làm ngay ở đoạn chat mới.
