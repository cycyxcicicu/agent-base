# Sơ đồ (nhất là activity diagram): làm sao đúng và ít tốn token

## Nghiên cứu nói gì
- [đo] [LADEX, arXiv 2509.03463](https://arxiv.org/html/2509.03463) (Empirical Software Engineering): sinh activity diagram từ mô tả chữ.
  - Vòng "sinh, phê, sửa" tốt hơn sinh một lần.
  - Kiểm cấu trúc **bằng thuật toán** cho sơ đồ nhất quán; để LLM tự kiểm thì vẫn hay sai cấu trúc.
  - Kiểm thuật toán + LLM soát nghĩa: tới 86% đúng, 92% đủ, dưới 5 lượt gọi.
  - **Chỉ kiểm thuật toán**: 86% đúng, 90% đủ, hơn 1 lượt gọi một chút → phương án rẻ nhất nên dùng.
- [đo] [Chen và cộng sự, arXiv 2508.00255](https://arxiv.org/abs/2508.00255): sơ đồ do LLM sinh hay mắc ba lỗi: sai cú pháp, sai ràng buộc cấu trúc, bịa phần tử. Gộp nhiều bản sinh rồi chọn theo ràng buộc làm tăng chất lượng (tốn token hơn).

Mới đọc tóm tắt và phần đầu của hai bài.

## Thêm từ `agy` (chi tiết: `agy-2-so-do.md`)
- [đo] [R2ABench](https://arxiv.org/abs/2604.06683) (68 dự án, PlantUML): sơ đồ đúng cú pháp vẫn hay **bịa cạnh**; tìm thành phần tốt hơn tìm quan hệ. Vậy phải đối chiếu từng mũi tên với code, chạy được chưa đủ. (Đã mở lại, khớp.)
- [tài liệu] [D2](https://github.com/d2lang/d2) nay dùng TALA làm bộ bố cục mặc định. (Đã mở lại, khớp.)
- Theo `agy`, UML cho phép nhiều điểm bắt đầu; "đúng 1 đầu, 1 cuối" là quy ước riêng của nhóm, không phải chuẩn. (Chưa mở lại đặc tả.)
- Lỗi đáng chặn nếu thêm fork/join: đặt **join sau nhánh quyết định** làm luồng kẹt vĩnh viễn.
- Có MCP draw.io chính thức ([jgraph/drawio-mcp](https://github.com/jgraph/drawio-mcp)). Chưa thử, chưa so với `ve-so-do.py`.
- Các con số token theo định dạng (Mermaid 30–50, draw.io XML 800–1.500) chỉ lấy từ tóm tắt tìm kiếm, **đừng dùng để quyết định**.

## Repo đang có gì
| Công cụ | Làm gì |
|---|---|
| `scripts/ve-so-do.py` (105 KB) | JSON → `.drawio`, `.png`; có `--check-only` |
| `scripts/diagram-describe.py --check` | Kiểm cấu trúc activity: mũi tên đủ đầu cuối, quyết định ≥ 2 nhánh có nhãn, không nút mồ côi |
| `scripts/kiem-bo-so-do.py` | Kiểm cả bộ và đối chiếu chéo giữa các sơ đồ |
| 16 file tri thức sơ đồ + `srs/chuan-ve-so-do.md` | Khoảng 170 KB chữ; riêng `quy-trinh-ve-so-do-bang-json.md` 42 KB |

Hướng của repo (JSON trước, máy kiểm) khớp với nghiên cứu.

## Chỗ lệch thấy được
| # | Vấn đề | Bằng chứng |
|---|---|---|
| 1 | Skill vẽ sơ đồ chỉ bảo chạy `--check-only` và nhìn ảnh; **không nhắc** `diagram-describe --check` hay `kiem-bo-so-do.py` | `profiles/gdt/skills/ve-so-do-gdt/SKILL.md` |
| 2 | Luật đá nhau: skill đòi đúng 1 điểm đầu, 1 điểm cuối; công cụ kiểm cho phép nhiều | `SKILL.md:31` so với `diagram-describe.py:14-15` |
| 3 | Công cụ không có fork/join (luồng song song) | Tìm `fork`, `join` trong `scripts/` không thấy; chỉ có hình thoi quyết định |
| 4 | Muốn vẽ một sơ đồ phải đọc rất nhiều chữ | 42 KB quy trình chính |

## Đề xuất
1. Một lệnh duy nhất: sinh xong tự chạy đủ ba phép kiểm, chỉ in lỗi.
2. Mỗi loại sơ đồ một thẻ ngắn (mẫu JSON + 5–7 luật); luật nào máy kiểm được thì bỏ khỏi chữ.
3. Chốt một luật về điểm đầu, điểm cuối.
4. Thêm fork/join nếu nghiệp vụ có luồng song song (cần bạn xác nhận).
5. Đo: vẽ lại 3 sơ đồ cũ, so số lượt sửa và token trước sau.
