# Bảng tổng task

> SINH TỰ ĐỘNG bởi `scripts/task-board.py` từ `tasks/<thư mục epic>/T-*.md` và `tasks/EPICS.md`. Không sửa tay, sửa card rồi chạy lại script.

Ký hiệu: ✅ done · 👀 review · 🔄 doing · ⬜ todo · ⛔ blocked · 🚫 cancelled (không tính vào tiến độ) · 📄 tài liệu đã có · ⭕ tài liệu chưa có

## Làm được ngay

- (không có: mọi task còn lại đang chờ task khác hoặc đang làm)

## GĐ1  ██████████ 3/3 xong

### E01 Thu thập dữ liệu & Crawler Trạm D:\test-repo  (3/3)  · `tasks/e01/`

- ✅ **T-02** Thiết Lập Trạm `D:\test-repo` & Xây Dựng Engine Crawler Jina Đa Năng (Kèm Tải Ảnh) · _dev_
  - 📄 `tools/research_tools/`
  - 📄 `tools/research_tools/crawl_jina_assets.py`
- ✅ **T-03** Khai Thác Toàn Diện `uml-diagrams.org` (Tài Liệu + 100% Ảnh Mẫu + Template Drawio/JSON) · _analyst_
  - 📄 `assets/uml/`
- ✅ **T-04** Khai Thác & Phân Loại Toàn Diện Blog `m2mba.com/blog` (Kèm Ảnh Minh Họa) · _ba_
  - 📄 `assets/m2mba/`

## GĐ2  ██████████ 2/2 xong

### E02 Giải phẫu 30+ Repo & Thiết kế Kiến trúc KG 2.0  (2/2)  · `tasks/e02/`

- ✅ **T-05** Tải Về & Giải Phẫu Đối Chuẩn 30+ Siêu Repo Kinh Điển Thế Giới · _researcher_
  - 📄 `docs/research/archive/30-repos-analysis.md`
- ✅ **T-06** Nghiên Cứu & Thiết Kế Kiến Trúc Knowledge Graph 2.0 Tối Ưu Cho AI · _architect_
  - 📄 `docs/spec/knowledge-graph-v2-architecture.md`

## GĐ3  ██████████ 3/3 xong

### E03 Tái cấu trúc Tri thức RBAC & Tối ưu hóa Context  (3/3)  · `tasks/e03/`

- ✅ **T-07** Tái Cấu Trúc Kho Tri Thức Theo Phân Vùng Role-Based & Nạp Dữ Liệu Mới · _dev_
  - 📄 `agents/knowledge/`
  - 📄 `scripts/knowledge.py`
- ✅ **T-08** Phẫu Thuật Tối Ưu Hóa Context — Triệt Tiêu Gánh Nặng 200k – 500k Tokens · _architect_
  - 📄 `.agents/skills/`
  - 📄 `.agents/rules/`
- ✅ **T-09** Đóng Gói, Kiểm Định Tự Động Toàn Diện & Nghiệm Thu Hệ Thống · _lead_
  - 📄 `docs/reports/FINAL-VERIFICATION-REPORT.md`

## GĐ4  ░░░░░░░░░░ 0/7 xong

### E04 Cứng hóa phân quyền vai & liên lạc giữa các vai  (0/7)  · `tasks/e04/`

- 👀 **T-10** Khóa file chính sách khỏi vai dev tự sửa · _dev_
- 👀 **T-11** Giám sát việc giao và hỏi giữa các agent · _dev_ · chờ T-10
- 👀 **T-12** Sửa quyền lệch so với quy tắc chung · _dev_ · chờ T-11
- 👀 **T-13** Cổng đối chiếu nhất quán chính sách quyền · _dev_ · chờ T-12
- 👀 **T-14** Khóa file chính sách trên Antigravity · _dev_ · chờ T-13
- 👀 **T-15** Ép model rẻ theo tầng cho subagent, cấm Fable · _dev_ · chờ T-14
- 👀 **T-16** Khai báo agy như một agent có thể giao việc · _dev_ · chờ T-15
