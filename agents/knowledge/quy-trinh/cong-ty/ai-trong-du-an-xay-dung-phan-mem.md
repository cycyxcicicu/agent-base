---
id: Design:cong-ty-ai-trong-du-an
kind: Design
title: Sử dụng AI trong dự án xây dựng phần mềm (tài liệu công ty)
owner_role: lead
keywords: ai trong dự án sdlc janitor model force multiplier code churn tribal knowledge prompt registry prompt library ai-assisted ai-augmented ai-governed
summary: Định vị AI như Intern hoặc Junior, bài học sập hệ thống, Janitor Model, các mô hình dùng AI (Copilot, Augmented, Governed), quản lý Prompt như tài sản trí tuệ và cấu trúc Prompt Registry.
version: 1
relations:
  - type: related_to
    target: Design:prompt-as-code-registry
  - type: related_to
    target: Source:company-process
---

# Sử dụng AI trong dự án xây dựng phần mềm (tài liệu công ty)

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/S01/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx

## 1. Quy tắc, quy trình, tiêu chuẩn

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 1: Trình độ code của AI và Câu chuyện sập hệ thống do lạm dụng AI
- Tiêu chuẩn định vị trình độ của AI trong Coding: AI hiện nay tương đương một Intern (Thực tập sinh) hoặc Junior Developer (Lập trình viên sơ cấp) có trí nhớ tốt nhưng thiếu kinh nghiệm thực tế; có khả năng viết hàm đơn lẻ, giải thuật toán cơ bản, chuyển đổi ngôn ngữ nhưng không có khả năng hiểu Context của dự án lớn hàng nghìn file và dễ bị ảo giác (Hallucination) khi gặp logic nghiệp vụ phức tạp — "AI hiện nay tương đương với một Intern (Thực tập sinh) hoặc Junior Developer (Lập trình viên sơ cấp) có trí nhớ tốt nhưng thiếu kinh nghiệm thực tế" — (Mục I.1)
- Tiêu chuẩn khả năng giải quyết lỗi thực tế của AI (SWE-bench): Các mô hình AI mạnh nhất (Claude 3.5, GPT-4o) chỉ giải quyết được 15-40% lỗi thực tế trên GitHub; cấm kỳ vọng AI tự sửa được lỗi hệ thống nếu con người không chỉ tận tay chỗ sai — "các mô hình AI mạnh nhất (Claude 3.5, GPT-4o) chỉ giải quyết được khoảng 15-40% các lỗi thực tế trên GitHub. Điều này chứng minh AI chưa thể thay thế kỹ sư trong việc sửa lỗi (debug) phức tạp. Bài học: Đừng mong đợi AI tự sửa được lỗi hệ thống nếu con người không chỉ tận tay chỗ sai" — (Mục I.1.4)
- Nguyên tắc định vị AI trong SDLC: AI là "Force Multiplier" (Công cụ nhân sức mạnh), không phải người thay thế; chỉ được sử dụng AI làm các công việc cấp thấp (Low-level) — "AI nên được dùng như một 'Force Multiplier' (Công cụ nhân sức mạnh) chứ không phải 'Người thay thế'... AI chỉ nên làm các việc 'Low-level' (Cấp thấp)" — (Mục I.2)
- 4 phạm vi ứng dụng khuyến cáo cho AI trong SDLC:
  1. Boilerplate Code: Viết các đoạn mã lặp đi lặp lại (ví dụ tạo Class, Interface) — (Mục I.2)
  2. Unit Testing: Viết kịch bản test cho một hàm cụ thể — (Mục I.2)
  3. Documentation: Dùng AI giải thích code hoặc viết tài liệu hướng dẫn — (Mục I.2)
  4. Refactoring: Đưa đoạn code cũ vào nhờ AI gợi ý cách viết ngắn gọn hơn nhưng con người bắt buộc phải kiểm tra lại — (Mục I.2)
- Nguyên tắc phòng chống "Copy-Paste Engineering" và suy giảm tư duy: Tránh việc lập trình viên lười suy nghĩ, chấp nhận ngay code trông có vẻ đúng từ AI tạo ra hệ thống mong manh (Fragile Systems); AI chỉ là người "đề xuất", con người bắt buộc phải là người "thẩm định" — "AI nên là người 'đề xuất', con người phải là người 'thẩm định'" — (Mục I.3)
- Tiêu chuẩn phân chia trách nhiệm AI vs Con người theo 4 giai đoạn SDLC:
  - Phân tích: AI gợi ý các trường hợp lỗi (Edge cases); Con người (Dev/CTO) chốt logic nghiệp vụ và luồng dữ liệu — (Mục I, Bảng tổng kết)
  - Thiết kế: AI vẽ sơ đồ thô từ mô tả; Con người phê duyệt kiến trúc và tính mở rộng — (Mục I, Bảng tổng kết)
  - Coding: AI viết code khung, các hàm tiện ích; Con người **Review 100% code**, ghép nối các module — (Mục I, Bảng tổng kết)
  - Testing: AI viết Script Automation; Con người kiểm thử xâm nhập (Security) & Logic phức tạp — (Mục I, Bảng tổng kết)
- Tiêu chuẩn tuyển dụng nhân sự: Tuyệt đối không hạ thấp tiêu chuẩn tuyển dụng Dev chỉ vì có AI; ngược lại cần những Dev giỏi hơn để quản lý và sửa sai cho AI — "Đừng hạ thấp tiêu chuẩn tuyển dụng Dev chỉ vì có AI. Ngược lại, bạn cần những Dev giỏi hơn để có thể 'quản lý' và 'sửa sai' cho AI" — (Mục I)
- Cảnh báo sai lầm chiến lược của lãnh đạo cấp cao (CXO): Cắt giảm 10-20% chi phí nhân sự bằng cách coi AI là thực thể thay thế (Replacement) thay vì công cụ hỗ trợ (Co-pilot) là sai lầm chiến lược; Generative AI hoạt động theo xác suất, không phải logic tuyệt đối; giao AI làm cả Code và Test là "tự sát" — "Việc CXO (những người điều hành cấp cao) nhìn AI như một 'chiếc đũa thần' để cắt giảm chi phí nhân sự 10-20% là một sai lầm chiến lược về mặt kỹ thuật... Giao cho AI làm cả Code và Test là 'tự sát'" — (Mục II.1, II.2)
- Cảnh báo hiện tượng "Ô nhiễm Code" (Code Pollution) và Nợ kỹ thuật: Tỷ lệ code bị xóa hoặc sửa lại (churn) tăng đột biến khi dùng AI; code AI tạo ra thiếu tính bền vững (maintainability), tạo ra "đống rác" logic và làm mất mát Context lịch sử của hệ thống (Knowledge Loss) — "tỉ lệ code bị xóa hoặc sửa lại (churn) tăng đột biến. Code do AI tạo ra thường thiếu tính bền vững (maintainability)... tạo ra những 'đống rác' logic mà không ai muốn dọn... mất đi 'Context'" — (Mục II.1)
- Luật "20/80" trong phát triển phần mềm với AI: AI có thể làm 80% công việc thô, nhưng 20% còn lại (Review, Logic hệ thống, Security) bắt buộc do con người đảm nhiệm; 20% này quyết định 100% sự sống còn của dự án — "Luật '20/80': AI có thể làm 80% công việc thô, nhưng 20% còn lại (Review, Logic hệ thống, Security) phải do con người đảm nhiệm. 20% này quyết định 100% sự sống còn của dự án" — (Mục II.2)
- Nguyên tắc cốt lõi TDD (Test-Driven Development): Không bao giờ để AI viết test sau khi code; con người bắt buộc phải viết Test Case trước, AI chỉ là thợ nề xây gạch theo khung đó — "Test-Driven Development (TDD) vẫn là vua: Đừng để AI viết Test sau khi code. Hãy để con người viết Test Case trước, AI chỉ là thợ nề xây gạch theo cái khung đó" — (Mục II.2)
- 3 trụ cột của quy trình "Human-Centric AI":
  1. AI Code Review là bắt buộc: Mọi đoạn code do AI tạo ra bắt buộc phải có chữ ký phê duyệt của một Senior Developer — (Mục II.3)
  2. Đào tạo Prompt Engineering cho kiến trúc: Dùng AI giải quyết vấn đề cấu trúc (Architecture) thay vì chỉ sinh hàm lẻ — (Mục II.3)
  3. Giữ chân nhân tài bằng cách giảm tải: Quảng bá AI là công cụ giảm tải việc tay chân (boilerplate) để Dev tập trung vào tư duy giải pháp, không dùng AI để thay thế nhân sự — (Mục II.3)
- Nguyên tắc chuyển đổi mô hình vận hành: Bắt buộc chủ động áp dụng quy trình "AI-Assisted" (Hỗ trợ) thay vì "AI-Driven" (Dẫn dắt) — "Cần chủ động đề xuất một quy trình 'AI-Assisted' (Hỗ trợ) thay vì 'AI-Driven' (Dẫn dắt) trong team của mình" — (Mục II.4)

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 2: Bài học xương máu từ các vết xe đổ toàn cầu và Mô hình "The Janitor Model"
- Bản chất của công việc lập trình: Coding không đồng nhất với gõ phím (Typing) mà là tư duy hệ thống (Thinking); ảo tưởng coi Coding = Typing dẫn đến việc kỳ vọng sai lầm rằng AI có thể thay thế 20% nhân sự — "Coding = Typing (Gõ phím). Trong khi thực tế, Coding = Thinking (Tư duy hệ thống)" — (Mục II.3)
- Cảnh báo tỷ lệ Code Churn và nghịch lý chi phí bảo trì "Day 2": AI giúp viết code nhanh hơn gấp 2 lần (2x), nhưng làm thời gian gỡ lỗi (debug) và đọc hiểu tăng lên gấp 5 lần (5x); Tổng chi phí sở hữu (TCO) tăng vọt do phát sinh lỗi ở những nơi không lường trước — "AI giúp viết code nhanh hơn 2x, nhưng làm thời gian gỡ lỗi (debug) và đọc hiểu tăng lên 5x. Tổng chi phí sở hữu phần mềm (TCO) thực tế không giảm mà lại tăng" — (Mục II.3.1)
- Rủi ro mất mát tri thức bản địa (Tribal Knowledge): Sa thải hoặc đẩy nhân sự Senior vào thế ngán ngẩm dẫn đến mất Tribal Knowledge (kiến thức nội bộ không tài liệu nào ghi chép); AI có thể viết code nhưng không thể hiểu lý do lịch sử vì sao hệ thống cũ lại chạy như vậy — "mất đi Tribal Knowledge (kiến thức nội bộ không có trong tài liệu). AI có thể viết code, nhưng nó không hiểu tại sao hệ thống cũ lại chạy như vậy" — (Mục II.3.1)
- Tiêu chuẩn phòng tránh 4 nguyên nhân thất bại:
  1. Tránh ảo tưởng về thay thế: Không coi AI là "Thợ code" thay người mà là "Công cụ hỗ trợ" — (Mục II.3.2, Bảng)
  2. Cấm cắt giảm nhân sự vội vàng: Tuyệt đối không sa thải nhân sự cứng trước khi AI chứng minh được độ ổn định — (Mục II.3.2, Bảng)
  3. Bắt buộc có quy trình kiểm soát (Review): Tuyệt đối cấm merge thẳng code do AI tạo ra vào hệ thống mà không qua kiểm duyệt kỹ — (Mục II.3.2, Bảng)
  4. Tránh tạo văn hóa ngán ngẩm: Không biến lập trình viên thành "người sửa lỗi cho máy" làm mất sáng tạo và gây chảy máu chất xám — (Mục II.3.2, Bảng)
- Nguyên tắc "100% Human Accountability": Con người bắt buộc phải chịu trách nhiệm 100%; Tuyệt đối không bao giờ cho phép AI tự động merge code; Mọi dòng code AI viết ra phải được đọc và hiểu bởi ít nhất một kỹ sư — "AI có thể tạo ra giải pháp, nhưng con người phải chịu trách nhiệm. Không bao giờ cho phép AI tự động merge code. Mọi dòng code AI viết ra phải được đọc và hiểu bởi ít nhất một kỹ sư" — (Mục II.3.3.A)
- Tiêu chuẩn tăng cường kiểm thử và kiến trúc: Khi tốc độ sinh code tăng nhanh, hệ thống kiểm thử tự động (Unit Test, Integration Test) bắt buộc phải chặt chẽ hơn gấp bội; AI viết được code chạy được nhưng rất kém trong viết code chịu tải tốt hoặc bảo mật — "hệ thống kiểm thử tự động (Unit Test, Integration Test) phải chặt chẽ hơn gấp bội. AI rất giỏi viết 'code chạy được' nhưng rất kém trong việc viết 'code chịu tải tốt' hoặc 'code bảo mật'" — (Mục II.3.3.B)
- Chiến lược chuyển đổi vai trò nhân sự Senior ("Người giữ đền"): Giữ chân The Gatekeepers và nâng tầm họ thành các AI Orchestrators tập trung thiết kế kiến trúc và kiểm soát đầu ra của các Agent thay vì gõ code thủ công — "Giữ chân 'Người giữ đền' (The Gatekeepers)... biến họ thành các AI Orchestrators – những người không trực tiếp gõ code nhiều nữa mà tập trung vào việc thiết kế kiến trúc và kiểm soát đầu ra của các Agent" — (Mục II.3.3.C)
- Nguyên tắc phân rã tác vụ thành "Small, Specialized Agents": Thay vì dùng một AI chung chung, bắt buộc dùng các Agent chuyên biệt theo từng Node nhỏ để chia nhỏ logic, dễ dàng debug và kiểm soát sai số — "Ưu tiên 'Small, Specialized Agents'... chia nhỏ logic giúp dễ dàng debug và kiểm soát sai số" — (Mục II.3.3.D)
- Bài học kiểm soát kiến trúc hệ thống (GitClear 2024): AI rất giỏi tạo snippets nhỏ nhưng cực kỳ kém trong duy trì kiến trúc hệ thống; coi Dev chỉ là người sửa lỗi cho AI sẽ khiến toàn bộ hệ thống rơi vào trạng thái mất kiểm soát sau 6-12 tháng — "AI rất giỏi tạo ra các đoạn code nhỏ (snippets) nhưng cực kỳ kém trong việc duy trì kiến trúc hệ thống. Việc coi Dev chỉ là người 'sửa lỗi' cho AI sẽ dẫn đến một hệ thống không thể kiểm soát sau 6-12 tháng" — (Mục II.4.1)
- Bài học từ làn sóng sa thải vì AI (Fortna, DigitalOcean, Bluefin): AI không thể chịu trách nhiệm khi hệ thống sập; việc cắt giảm Senior khiến Junior chỉ biết copy-paste code AI không hiểu logic, dẫn đến sập hệ thống và sản phẩm bị đắp chiếu — "Khi hệ thống gặp lỗi nghiêm trọng (System Crash), không còn ai đủ trình độ để hiểu kiến trúc tổng thể và sửa lỗi, dẫn đến việc sản phẩm 'đắp chiếu' dù có AI. Bài học được khuyến cáo: 'Knowledge Loss' (Mất mát tri thức) là rủi ro lớn nhất... AI không thể chịu trách nhiệm khi hệ thống sập, chỉ con người mới làm được điều đó" — (Mục II.4.2)
- Phân biệt bản chất giữa "Viết code nhanh" và "Xây dựng phần mềm tốt": AI chỉ hỗ trợ viết code, con người bắt buộc phải xây dựng phần mềm; nếu bỏ qua bước thiết kế kỹ thuật của Dev, cái giá phải trả là sự sụp đổ của toàn bộ sản phẩm — "Đừng nhầm lẫn giữa 'Viết code nhanh' và 'Xây dựng phần mềm tốt'. AI chỉ hỗ trợ 'viết code', còn con người phải 'xây dựng phần mềm'. Nếu bỏ qua bước thiết kế kỹ thuật của Dev, cái giá phải trả là sự sụp đổ của sản phẩm" — (Mục II.4.3)
- Nhận diện và cảnh báo mô hình "The Janitor Model": Quy trình gồm 4 bước (PO hình dung bài toán -> AI tạo code -> ép Dev nhận toàn bộ code chỉ fix bug -> build bán) là phiên bản cực đoan của AI-Led Development, biến kỹ sư phần mềm thành công nhân dọn rác cho AI và PO — "Cách làm việc ép Dev chỉ được 'fix bug' trên đống code đó để bán... là 'The Janitor Model' (Mô hình Công nhân vệ sinh). Trong mô hình này, Developer không còn là kiến trúc sư (Engineer) mà trở thành người 'dọn dẹp' đống rác mà AI và PO tạo ra" — (Mục III)

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 3: Phân tích The Janitor Model, 3 cái bẫy chết người và Mô hình AI-Led
- Đánh giá sự đánh đổi giữa ngắn hạn và dài hạn trong Janitor Model: Ngắn hạn có lợi thế Time-to-market cực nhanh (vài ngày ra MVP), chi phí thấy được thấp và hiện thực hóa ý tưởng nhanh; Dài hạn gánh chịu Technical Debt khổng lồ, mất Ownership (tính sở hữu) và chảy máu chất xám trầm trọng — (Mục III.1)
- Tiêu chuẩn phòng chống 4 loại rủi ro nghiêm trọng:
  1. Rủi ro Logic ngầm: Cảnh giác với code AI trông mượt mà nhưng chứa edge cases sâu; Dev janitor không thể cứu vãn khi chịu tải hàng nghìn người dùng — (Mục III.2, Bảng)
  2. Rủi ro Bảo mật: Cảnh giác với việc AI sử dụng thư viện cũ, bỏ qua chuẩn bảo mật khắt khe, tạo ra backdoor ngầm khi chỉ sửa lỗi bề nổi — (Mục III.2, Bảng)
  3. Hiệu ứng "Nhà dột": Tránh việc sửa chỗ này hỏng chỗ kia do mã nguồn Spaghetti không có kiến trúc chặt chẽ — (Mục III.2, Bảng)
  4. Rủi ro Kinh doanh: Tránh tình trạng hệ thống không thể thêm tính năng mới do code quá nát, dẫn đến nguy cơ buộc phải đập đi xây lại từ đầu — (Mục III.2, Bảng)
- Quy luật biểu đồ hình Sin và ngưỡng "Trần độ phức tạp" (Complexity Ceiling): Dự án phát triển qua 3 giai đoạn: GĐ 1 Hưng phấn -> GĐ 2 Trì trệ -> GĐ 3 Sụp đổ (The Collapse); khi chạm trần độ phức tạp, mỗi lần sửa 1 lỗi sẽ đẻ ra 3 lỗi mới; cấm để hệ thống chạm ngưỡng này vì sẽ tốn gấp 10 lần tiền để viết lại — "mỗi lần sửa 1 lỗi lại đẻ ra 3 lỗi mới. Nhân sự nghỉ việc hàng loạt. Công ty buộc phải dừng bán hoặc tốn gấp 10 lần tiền để thuê một đội 'xịn' về viết lại từ đầu" — (Mục III.3)
- Quy trình 3 bước chuyển đổi từ Janitor Model sang Augmented Model:
  1. BA/PO dùng AI để làm mẫu (Mockup/Prototype) — (Mục III.4)
  2. Đưa mẫu cho Dev làm tham khảo và yêu cầu Dev **tự thiết kế** lại hệ thống cho chuẩn — (Mục III.4)
  3. Cho phép Dev dùng AI viết hàm nhỏ, nhưng Dev bắt buộc phải là **chủ sở hữu kiến trúc** — (Mục III.4)
- Quy luật "Cái chết của sự phức tạp" (Death by Complexity): Khởi phát từ "Khoảng cách sở hữu trí tuệ" (Ownership Gap), đi qua 3 chu kỳ: Giai đoạn Trăng mật (1-3 tháng) -> Giai đoạn Ngấm thuốc (AI lú khi sửa logic chéo) -> Giai đoạn Sụp đổ (lỗ thủng to hơn miếng vá, crash diện rộng, dự án chết) — (Mục III.4.1)
- Nhận diện và phòng tránh 3 "Cái bẫy" chết người:
  1. Bẫy số 1: Hiệu ứng "Hộp đen" (The Black Box): Tránh tạo ra các đoạn code phức tạp thiếu nhất quán; AI và Dev đều bất lực khi đối mặt với lỗi Concurrency (Xử lý đồng thời) hoặc Memory Leak (Rò rỉ bộ nhớ) nếu không trực tiếp thiết kế từ đầu — (Mục III.4.2)
  2. Bẫy số 2: Sự ra đi của các "Kiến trúc sư": Cấm biến kỹ sư thành người dọn rác; mất kỹ sư trưởng phản biện kỹ thuật chỉ còn thợ hàn vâng lời sẽ khiến con tàu chìm khi gặp bão — (Mục III.4.2)
  3. Bẫy số 3: Chi phí "Hậu sản xuất" (Post-production Cost): Tiết kiệm 50% tiền lương lúc đầu nhưng sẽ tốn gấp **500%** tiền bảo trì; bài học Knight Capital Group phá sản chỉ trong 45 phút vì lỗi code không kiểm soát — (Mục III.4.2)
- 3 nguyên tắc "sống sót" (AI làm thợ, con người làm chủ):
  1. Chỉ dùng code AI làm bản nháp (Draft): PO đưa ý tưởng, AI sinh code thô, nhưng Dev bắt buộc phải viết lại hoặc refactor theo chuẩn — (Mục III.4.3)
  2. Thiết lập "Cổng kiểm soát": Cấm tuyệt đối PO/BA mang code AI đi triển khai thẳng; bắt buộc có Senior Dev ký xác nhận (Approve) chịu trách nhiệm — (Mục III.4.3)
  3. Tập trung vào Kiến trúc (Architecture): AI chỉ được xây tường, con người bắt buộc phải vẽ bản thiết kế móng và khung nhà — (Mục III.4.3)
- Tiêu chuẩn Code Review khắt khe theo thông lệ Google & Meta: Mỗi dòng code AI muốn vào hệ thống bắt buộc phải được ít nhất 2 kỹ sư con người "mổ xẻ"; chỉ dùng AI để tăng tốc (Assisted), cấm để AI dẫn dắt hoàn toàn (Led) — "Một dòng code AI muốn vào hệ thống phải được ít nhất 2 kỹ sư con người 'mổ xẻ'. Họ dùng AI để tăng tốc (Assisted), chứ không bao giờ để AI dẫn dắt (Led) hoàn toàn" — (Mục III.4.3)
- Cảnh báo "Di sản rác" (Legacy Mess): Cấm áp dụng mô hình "BA lấy code AI rồi bắt Dev fix" vì sẽ tạo ra di sản rác và phải trả giá đắt để đập đi xây lại — (Mục III.4.3)
- Tiêu chuẩn Mô hình 1 "AI-Led" (Chạy theo AI / Prompt-to-Product): Nhập yêu cầu tổng thể -> AI sinh code hàng loạt -> Dev ép chạy; Khuyến cáo bắt buộc: **KHÔNG DÙNG** cho các sản phẩm thương mại hoặc hệ thống lớn (Production); chỉ được dùng để nghiên cứu ý tưởng — "KHÔNG DÙNG cho các sản phẩm thương mại hoặc hệ thống lớn (Production). Chỉ dùng để nghiên cứu ý tưởng" — (Mục IV.1)

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 4: Các mô hình sử dụng AI và Quy trình chuẩn AI-Augmented Agile SDLC
- Tiêu chuẩn Mô hình 2 "AI-Assisted" (AI Trợ lý / Copilot Model): Dev tự thiết kế, tự viết code; AI đóng vai trò "Cặp mắt thứ hai" gợi ý code snippets, hàm xử lý hoặc viết Unit Test; Khuyến cáo: **NÊN DÙNG** cho mọi cấp độ Dev, nhưng bắt buộc phải đi kèm quy trình **Code Review** cực kỳ nghiêm ngặt — "NÊN DÙNG cho mọi cấp độ Dev, nhưng phải đi kèm quy trình Code Review cực kỳ nghiêm ngặt" — (Mục IV.2)
- Tiêu chuẩn Mô hình 3 "AI-Augmented / Agentic" (AI Hợp tác / Modular Agent): Chia nhỏ bài toán thành các module, con người thiết kế Flow và kiến trúc, AI đảm nhận từng tác vụ cụ thể theo Node (Phân loại, Validate, Gen kịch bản), có bước con người xác nhận giữa các Transaction; Khuyến cáo: **MÔ HÌNH VÀNG** cho các dự án phức tạp và đòi hỏi chất lượng cao — "MÔ HÌNH VÀNG cho các dự án phức tạp và đòi hỏi chất lượng cao" — (Mục IV.3)
- Tiêu chuẩn Mô hình 4 "AI-Governed" (AI Kiểm soát / Quality Gatekeeper): Sử dụng AI để rà soát lỗi bảo mật, tối ưu hiệu năng, tự động tạo Test Case đánh phá tìm lỗ hổng; Khuyến cáo: **BẮT BUỘC** triển khai trong quy trình CI/CD của các công ty làm sản phẩm lớn — "BẮT BUỘC triển khai trong quy trình CI/CD của các công ty làm sản phẩm lớn" — (Mục IV.4)
- Chiến lược kết hợp 3 mô hình AI thông minh:
  1. Dùng Mô hình 3 (AI-Augmented) để xây dựng lõi sản phẩm (Core Logic) — (Mục IV, Chiến lược thông minh)
  2. Dùng Mô hình 2 (AI-Assisted) để hỗ trợ Dev viết các hàm tiện ích nhanh hơn — (Mục IV, Chiến lược thông minh)
  3. Dùng Mô hình 4 (AI-Governed) trong CI/CD để đảm bảo không có code rác lọt vào Production — (Mục IV, Chiến lược thông minh)
- Định vị vai trò tổng thể trong AI-Augmented SDLC: AI không thay thế con người mà đóng vai trò là "Cặp mắt thứ hai" hoặc "Người thực thi cấp thấp"; con người giữ vai trò **Kiến trúc sư và Người phê duyệt** — "AI không thay thế con người mà đóng vai trò là 'Cặp mắt thứ hai' hoặc 'Người thực thi cấp thấp', trong khi con người giữ vai trò Kiến trúc sư và Người phê duyệt" — (Mục V)
- Quy chuẩn Giai đoạn 1: Khám phá & Định nghĩa (Discovery & Design): Roles gồm BA/PO, Designer, CTO; AI chỉ dùng để **Brainstorming** (làm rõ User Story, viết AC, dựng wireframe/UI nhanh); BA/PO bắt buộc phải là người cuối cùng chốt logic nghiệp vụ để triệt tiêu hiện tượng ảo giác (Hallucination) — "AI chỉ dùng để Brainstorming. BA/PO phải là người cuối cùng 'chốt' logic nghiệp vụ để tránh AI ảo tưởng (Hallucination)" — (Mục V.1)
- Quy chuẩn Giai đoạn 2: Thiết kế Kiến trúc (Architectural Guardrails): Roles gồm CTO, Senior Devs; CTO định nghĩa System Design và Coding Standards; Senior Dev xây dựng Prompt Templates chuẩn; Tuyệt đối cấm để AI tự ý quyết định cấu trúc Database hay luồng xử lý dữ liệu nhạy cảm — "Tuyệt đối không để AI tự ý quyết định cấu trúc Database hay luồng xử lý dữ liệu nhạy cảm" — (Mục V.2)
- Quy chuẩn Giai đoạn 3: Phát triển (Assisted Development): Roles gồm Backend, Frontend, Mobile Devs; áp dụng triệt để Nguyên tắc 80/20 (AI viết 80% code thô, Dev dùng 20% thời gian để Refactor và đọc hiểu 100% code); Nguyên tắc tối cao: "Trust but Verify" — mọi dòng code từ AI bắt buộc phải qua **Human Peer Review** — "Nguyên tắc 80/20: AI viết 80% code thô, Dev dùng 20% thời gian còn lại để Refactor (tối ưu) và đọc hiểu 100% dòng code đó. Best Practice: 'Trust but Verify'. Mọi đoạn code từ AI phải trải qua Human Peer Review" — (Mục V.3)
- Quy chuẩn Giai đoạn 4: Đảm bảo Chất lượng (Quality Engineering): Roles gồm QA/QC/Tester; dùng AI sinh Synthetic Data và kịch bản Automation Test, quét Security/Performance; Con người tập trung vào **Exploratory Testing** để khám phá các lỗi logic phức tạp mà máy không nhận biết được — "Con người tập trung vào Exploratory Testing (kiểm thử khám phá các lỗi logic oái oăm mà máy không thấy)" — (Mục V.4)
- Quy chuẩn Giai đoạn 5: Vận hành & Marketing (DevOps & Content): Roles gồm DevOps, Marketing, Content Creator; dùng AIOps tự động xử lý các sự cố nhẹ; đối với sự cố nặng bắt buộc phải có DevOps can thiệp thủ công — "Sử dụng AIOps để tự động hóa việc phản ứng với sự cố nhẹ, nhưng sự cố nặng phải có DevOps can thiệp" — (Mục V.5)
- Tiêu chuẩn phân công trách nhiệm theo Ma trận RACI (10 bước công việc chuẩn):
  - Bước 1.1: Brainstorm & Làm rõ Yêu cầu (User Story/AC) -> BA/PO: Accountable (A); AI Tool: Responsible (R); CTO/Arch & Senior Dev: Consulted (C); Designer, Junior Dev, QA/QC, DevOps: Informed (I) — (Mục V, Bảng RACI)
  - Bước 1.2: Thiết kế UI/UX & Wireframe -> Designer: Accountable (A); AI Tool: Responsible (R); BA/PO: Consulted (C); CTO/Arch, Senior Dev, Junior Dev, QA/QC, DevOps: Informed (I) — (Mục V, Bảng RACI)
  - Bước 2.1: Thiết kế DB, System Flow & Cổng Bảo mật -> CTO/Arch: Accountable (A); Senior Dev: Responsible (R); DevOps: Consulted (C); BA/PO, Designer, Junior Dev, QA/QC, AI Tool: Informed (I) — (Mục V, Bảng RACI)
  - Bước 2.2: Xây dựng & Đóng gói Prompt Templates chuẩn -> Senior Dev/Lead: Accountable (A); Junior Dev & AI Tool: Responsible (R); CTO/Arch: Consulted (C); BA/PO, Designer, QA/QC, DevOps: Informed (I) — (Mục V, Bảng RACI)
  - Bước 3.1: Sinh code khung (Boilerplate) & Logic thô -> AI Tool: Accountable (A); Junior Dev: Responsible (R); Senior Dev/Lead: Consulted (C); BA/PO, Designer, CTO/Arch, QA/QC, DevOps: Informed (I) — (Mục V, Bảng RACI)
  - Bước 3.2: Refactor, Ghép nối Module & Viết Unit Test -> Junior Dev: Accountable (A); AI Tool: Responsible (R); Senior Dev/Lead: Consulted (C); BA/PO, Designer, CTO/Arch, QA/QC, DevOps: Informed (I) — (Mục V, Bảng RACI)
  - Bước 3.3: Phê duyệt Code (Human Peer Review) -> Senior Dev/Lead: Accountable (A); CTO/Arch: Consulted (C); BA/PO, Designer, Junior Dev, QA/QC, DevOps, AI Tool: Informed (I) — (Mục V, Bảng RACI)
  - Bước 4.1: Sinh Data giả lập & Viết kịch bản Auto Test -> QA/QC: Accountable (A); AI Tool: Responsible (R); BA/PO, Designer, CTO/Arch, Senior Dev, Junior Dev, DevOps: Informed (I) — (Mục V, Bảng RACI)
  - Bước 4.2: Kiểm thử Khám phá (Exploratory / Logic Test) -> QA/QC: Accountable (A); BA/PO: Consulted (C); Designer, CTO/Arch, Senior Dev, Junior Dev, DevOps, AI Tool: Informed (I) — (Mục V, Bảng RACI)
  - Bước 5.1: Cấu hình CI/CD & Quét bảo mật tự động -> DevOps: Accountable (A); AI Tool: Responsible (R); CTO/Arch & QA/QC: Consulted (C); BA/PO, Designer, Senior Dev, Junior Dev: Informed (I) — (Mục V, Bảng RACI)
  - Bước 5.2: Giám sát Log hệ thống & Ứng phó sự cố -> DevOps: Accountable (A); AI Tool: Responsible (R); BA/PO, Designer, CTO/Arch, Senior Dev, Junior Dev, QA/QC: Informed (I) — (Mục V, Bảng RACI)

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 5: VI. Quy trình quản lý Prompts và đánh giá hiệu quả của AI trong SDLC
- Quy tắc định vị Prompt trong tổ chức: Prompt không phải là những dòng chat rời rạc mà là Tài sản trí tuệ (IP); bắt buộc phải quản lý Prompt giống như cách quản lý mã nguồn (Source Code) — "Hãy coi nó là Tài sản trí tuệ (IP). Ta cần quản lý Prompt giống như cách quản lý mã nguồn (Source Code)" — (Mục VI.1)
- Quy tắc quản lý kho Prompt dùng chung: Bắt buộc tạo Prompt Library/Registry chung cho team; mỗi prompt quan trọng phải được lưu trữ, version control, review và ghi rõ context cùng kết quả mong đợi — "Tạo Prompt Library (Kho Prompt) chung cho team. Mỗi prompt quan trọng phải được lưu trữ, version control, và review. Ghi rõ context và kết quả mong đợi" — (Mục VI.1)
- Tiêu chuẩn cấu trúc của Prompt Registry: Mỗi Prompt lưu trữ bắt buộc có đầy đủ 3 phần: (1) Prompt ID & Metadata (gồm ID ví dụ `PRM-BACKEND-001`, Phiên bản ví dụ `v1.0`, Người tạo, Model áp dụng ví dụ `GPT-4o`, `Claude 3.5`, Mục tiêu); (2) Prompt Template (chứa các thành phần biến đổi ví dụ `{{context}}`, `{{coding_standards}}`, `{{task_description}}`); (3) Input/Output Test (lưu trữ 1 bộ Test Case mẫu gồm input mẫu và kết quả mong muốn) — "Thiết lập một kho... với cấu trúc như sau: Prompt ID & Metadata... Prompt Template... Input/ Output Test" — (Mục VI.1.1)
- Quy tắc hồi quy chất lượng Prompt (Regression Test): Khi thay đổi prompt, bắt buộc phải chạy thử bộ Test Case mẫu lưu trong registry để đảm bảo chất lượng không bị suy giảm — "Khi bạn thay đổi prompt, hãy chạy thử bộ Test này để đảm bảo chất lượng không bị giảm" — (Mục VI.1.1)
- Quy tắc phân quyền soạn thảo "Golden Prompts": Tech Lead hoặc Senior Dev là người chịu trách nhiệm soạn thảo các "Golden Prompts" cho từng giai đoạn trong SDLC (ví dụ: Prompt viết Unit Test, Prompt tối ưu SQL) — "Tech Lead hoặc Senior Dev soạn thảo các 'Golden Prompts' cho từng giai đoạn" — (Mục VI.1.2)
- Quy tắc kiểm soát phiên bản Prompt (Version Control): Khi thay đổi prompt, bắt buộc tạo bản version mới (ví dụ: `v2.0`) và gắn tag ngày thay đổi; cấm xóa ngay prompt cũ để phòng trường hợp model AI cập nhật làm hỏng kết quả của prompt cũ — "Nếu thay đổi prompt, phải tạo bản v2.0 và đánh dấu (tag) ngày thay đổi. Prompt cũ không được xóa ngay" — (Mục VI.1.2)
- Quy trình kiểm thử và ban hành Prompt mới (Prompt Testing): Trước khi đưa vào áp dụng bắt buộc cho Dev, phải thực hiện đúng quy trình 4 bước: *Đưa input vào → AI trả ra kết quả → Senior Review → Nếu đạt thì đẩy vào kho Prompt chuẩn* — "Trước khi ép Dev dùng một prompt mới, phải có bước kiểm tra: Đưa input vào → AI trả ra kết quả → Senior Review → Nếu đạt thì đẩy vào kho Prompt chuẩn" — (Mục VI.1.2)
- Quy tắc cấm đo lường bằng LOC: Tuyệt đối không đo lường hiệu quả AI bằng số dòng code (Line of Code - LOC) vì đây là chỉ số tệ nhất, khuyến khích tạo ra code rác — "Đừng cố gắng đo 'số dòng code' (Line of Code - LOC). LOC là chỉ số tệ nhất để đo hiệu quả AI vì nó khuyến khích Dev lạm dụng AI tạo ra code rác" — (Mục VI.2)
- Tiêu chuẩn bản chất đóng góp của AI: Đóng góp của AI được định nghĩa bằng *công sức tiết kiệm được cho con người* (không phải khối lượng code), đo bằng Thang đo độ phức tạp tích hợp (Integration Complexity Score) — "Sự đóng góp của AI không nằm ở khối lượng, mà nằm ở công sức tiết kiệm được cho con người. Tôi đề xuất sử dụng 'Thang đo độ phức tạp tích hợp' (Integration Complexity Score)" — (Mục VI.2.1)
- Tiêu chuẩn phân cấp độ phức tạp tích hợp (3 Levels):
  - **Level 1** (AI đóng góp ~80-90%): Sinh mã thô, Boilerplate, Data giả lập; Vai trò con người là Review & Cắm vào hệ thống — (Mục VI.2.1, Bảng)
  - **Level 2** (AI đóng góp ~50%): Logic hàm nhỏ, Unit Test, Refactor nhẹ; Vai trò con người là Sửa logic nghiệp vụ, Debug, Optimize — (Mục VI.2.1, Bảng)
  - **Level 3** (AI đóng góp ~10-20%): Gợi ý thuật toán, Tra cứu documentation; Vai trò con người là Thiết kế kiến trúc, Giải quyết logic chéo (Complex logic) — (Mục VI.2.1, Bảng)
- Tiêu chuẩn tính chỉ số AI-Human Synergy Score: Điểm Synergy dựa trên thời gian Review/Sửa thay vì thời gian viết, tính theo công thức: `Điểm Synergy = (Tổng thời gian ước tính viết tay) / (Thời gian viết AI + Thời gian sửa AI)`. Tiêu chuẩn đánh giá: Synergy > 1 là AI giúp tăng hiệu suất (tốt); Synergy < 1 là AI đang gây hại (tốn thời gian sửa hơn viết mới) — "Điểm Synergy = (Tổng thời gian ước tính viết tay) / (Thời gian viết AI + Thời gian sửa AI)" — (Mục VI.2.2)
- Quy tắc checklist đánh giá chất lượng task code có AI tham gia: Phải kiểm tra 3 chỉ số: (1) Code Coverage (tỷ lệ % code AI sinh ra phải sửa sau khi Senior Review; tỷ lệ càng cao prompt càng tệ); (2) Complexity Gap (AI có xử lý được logic phụ thuộc module khác không, nếu không chỉ cho dừng ở Level 1); (3) Security/Performance (số lỗi bảo mật hoặc điểm nghẽn hiệu năng do AI tạo ra) — "Checklist đánh giá task code: Code Coverage... Complexity Gap... Security/Performance" — (Mục VI.2.2)
- Tiêu chuẩn ghi chú mã nguồn (Coding Annotation): Ở giai đoạn Coding, bắt buộc Dev phải ghi chú thông tin ở đầu file theo định dạng: `AI_Generated: [Prompt_ID_v1.0] | Contribution_Level: Lvl 2` — "Bắt buộc Dev phải ghi chú đầu file: AI_Generated: [Prompt_ID_v1.0] | Contribution_Level: Lvl 2" — (Mục VI.3.1)
- Tiêu chuẩn phê duyệt code AI (Peer Review): Senior Reviewer khi duyệt code bắt buộc phải kiểm tra chất lượng code do AI sinh và đánh dấu vào checklist: `[ ] Checked AI-Code Quality: Passed` — "Senior Reviewer khi duyệt code (Peer Review) phải tích vào ô: [ ] Checked AI-Code Quality: Passed" — (Mục VI.3.1)
- Quy trình hồi quy Prompt từ giai đoạn Testing: Khi kiểm thử, bắt buộc lưu lại `Prompt_ID` đã dùng để sinh kịch bản test; nếu AI test bỏ sót lỗi mà con người tìm ra, bắt buộc phải quay lại cập nhật Prompt để AI học được lỗi đó — "Lưu lại Prompt_ID dùng để sinh kịch bản test. Nếu AI test không tìm ra lỗi mà người test tìm ra, phải quay lại update Prompt để AI học được lỗi đó" — (Mục VI.3.2)
- Quy tắc cấm lưu trữ Prompt cá nhân/phân tán: Cấm Dev/BA lưu prompt vào file chat hay file text cá nhân; bắt buộc dùng công cụ chuyên dụng quản lý Prompt Registry có phân quyền và quản lý phiên bản — "đội ngũ Dev/BA không thể lưu prompt vào file chat hay file text cá nhân. Bạn cần sử dụng các công cụ chuyên dụng để quản lý Prompt Registry" — (Mục VI.4)
- Tiêu chuẩn công cụ quản lý Prompt: Các công cụ được chuẩn hóa gồm: LangFuse (hàng đầu, open-source/cloud, có API cho code gọi trực tiếp), Pezzo (giao diện trực quan cho BA/PO chỉnh sửa), PromptLayer (chuyên quản lý và logging); hoặc giải pháp Git nội bộ (`company-prompt-registry` dùng file `.json`/`.yaml` phối hợp Git Flow: Pull Request, Code Review) — "LangFuse... Pezzo... PromptLayer... GitHub / GitLab" — (Mục VI.4)

## 2. Biểu mẫu, cột, trường, ID

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 1: Trình độ code của AI và Câu chuyện sập hệ thống do lạm dụng AI
- Bảng ma trận phân chia trách nhiệm an toàn cho AI trong quy trình (Mục I):
  - Cột: `Giai đoạn`, `AI nên làm`, `Con người (Dev/CTO) phải làm`
  - Các dòng dữ liệu chuẩn:
    - `Phân tích` | `Gợi ý các trường hợp lỗi (Edge cases)` | `Chốt logic nghiệp vụ và luồng dữ liệu`
    - `Thiết kế` | `Vẽ sơ đồ thô từ mô tả` | `Phê duyệt kiến trúc và tính mở rộng`
    - `Coding` | `Viết code khung, các hàm tiện ích` | `Review 100% code, ghép nối các module`
    - `Testing` | `Viết Script Automation` | `Kiểm thử xâm nhập (Security) & Logic phức tạp`
- Các chỉ số định lượng và tỷ lệ then chốt:
  - Tỷ lệ giải quyết GitHub Issue thực tế của AI (Claude 3.5, GPT-4o theo SWE-bench): 15-40%.
  - Tỷ lệ cắt giảm nhân sự kỳ vọng sai lầm của CXO: 10-20%.
  - Tỷ lệ phân chia khối lượng theo Luật 20/80: 80% công việc thô (AI) vs 20% kiểm soát sống còn (Review, Logic hệ thống, Security - Con người).
  - Khối lượng dữ liệu nghiên cứu chất lượng mã nguồn của GitClear: hơn 150 triệu dòng code.
  - Tỷ lệ nhân sự nghỉ việc báo động được trích dẫn: 50% nghỉ việc.
- Yêu cầu định danh và kiểm soát tài liệu mã nguồn:
  - "chữ ký phê duyệt của một Senior Developer" cho bất kỳ đoạn mã nào do AI sinh ra trước khi đưa vào codebase.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 2: Bài học xương máu từ các vết xe đổ toàn cầu và Mô hình "The Janitor Model"
- Bảng tổng hợp Bài học xương máu từ các trường hợp thất bại (Mục II.3.2):
  - Cột: `Nguyên nhân thất bại`, `Chi tiết`, `Hậu quả`
  - Các dòng dữ liệu chuẩn:
    - `Ảo tưởng về thay thế` | `Coi AI là "Thợ code" thay vì "Công cụ hỗ trợ".` | `Sản phẩm không work, lỗi logic nghiêm trọng mà AI không tự sửa được.`
    - `Cắt giảm nhân sự vội vàng` | `Đuổi việc nhân sự cứng trước khi AI chứng minh được độ ổn định.` | `Mất khả năng kiểm soát hệ thống khi có sự cố.`
    - `Thiếu quy trình kiểm soát (Review)` | `Code do AI tạo ra được merge thẳng vào hệ thống mà không qua kiểm duyệt kỹ.` | `Hệ thống trở thành một "nồi lẩu" code không thể bảo trì.`
    - `Văn hóa ngán ngẩm` | `Biến lập trình viên thành "người sửa lỗi cho máy", làm mất đi sự sáng tạo.` | `Chảy máu chất xám (như trường hợp 50% nghỉ việc bạn nêu).`
- Các chỉ số định lượng:
  - Tỷ lệ kỳ vọng thay thế nhân sự của CXO: 20%.
  - Hệ số tương quan tốc độ: Viết code tăng tốc 2x, nhưng gỡ lỗi (debug) và đọc hiểu tăng lên 5x.
  - Khối lượng dữ liệu phân tích của GitClear: 150 triệu dòng code (trong bản chi tiết là 153 triệu dòng code).
  - Khung thời gian sụp đổ kiến trúc nếu lạm dụng AI không kiểm soát: 6-12 tháng.
  - Tỷ lệ nhân sự nghỉ việc điển hình: 50%.
- Các vai trò định danh mới trong tổ chức kỹ thuật:
  - `The Gatekeepers` (Người giữ đền)
  - `AI Orchestrators` (Người điều phối AI)
  - `Janitor` (Người quét dọn / Công nhân vệ sinh)

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 3: Phân tích The Janitor Model, 3 cái bẫy chết người và Mô hình AI-Led
- Bảng mô tả chi tiết các loại rủi ro của Janitor Model (Mục III.2):
  - Cột: `Loại rủi ro`, `Chi tiết`
  - Dữ liệu chuẩn:
    - `Rủi ro Logic ngầm` | `AI có thể viết code trông rất mượt nhưng chứa các lỗi logic sâu (edge cases) mà chỉ khi có hàng nghìn khách hàng dùng mới lòi ra. Lúc đó, Dev "janitor" sẽ không đủ khả năng cứu vãn.`
    - `Rủi ro Bảo mật` | `AI thường dùng các thư viện cũ hoặc viết code không tuân thủ các tiêu chuẩn bảo mật khắt khe. Việc chỉ "fix bug" bề nổi sẽ bỏ qua các lỗ hổng (backdoor) ngầm.`
    - `Hiệu ứng "Nhà dột"` | `Sửa chỗ này sẽ hỏng chỗ kia. Vì AI không xây dựng kiến trúc (Architecture) chặt chẽ, các module bị phụ thuộc lẫn nhau một cách hỗn loạn (Spaghetti code).`
    - `Rủi ro Kinh doanh` | `Khi khách hàng yêu cầu một tính năng mới phức tạp, bạn sẽ phát hiện ra là không thể thêm được nữa vì code cũ quá nát. Bạn buộc phải đập đi xây lại từ đầu.`
- Các chỉ số định lượng và ngưỡng cảnh báo:
  - Khung thời gian giai đoạn Trăng mật: 1-3 tháng đầu.
  - Tỷ lệ sinh lỗi tại Complexity Ceiling: 1 lỗi sửa đẻ ra 3 lỗi mới.
  - Hệ số chi phí viết lại khi sụp đổ: tốn gấp 10 lần tiền.
  - Tỷ lệ chi phí bảo trì phát sinh (Bẫy số 3): tiết kiệm 50% tiền lương ban đầu, tốn gấp 500% tiền bảo trì sau này.
  - Thời gian sụp đổ của Knight Capital Group: 45 phút.
  - Tiêu chuẩn nhân sự kiểm duyệt (Google/Meta): tối thiểu 2 kỹ sư con người review mỗi dòng code.
  - Hệ số tốc độ trong mô hình AI-Led: tốc độ viết code tăng 2x nhưng tốc độ bảo trì giảm 5x.
- Mẫu câu xác nhận tại "Cổng kiểm soát" của Senior Dev:
  - `"Tôi hiểu và tôi chịu trách nhiệm về đoạn code này"` (ký xác nhận Approve).

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 4: Các mô hình sử dụng AI và Quy trình chuẩn AI-Augmented Agile SDLC
- Bảng Đánh Giá Tổng Hợp 4 mô hình ứng dụng AI trong phát triển phần mềm (Mục IV):
  - Cột: `Tiêu chí`, `AI-Led (1)`, `AI-Assisted (2)`, `AI-Augmented (3)`, `AI-Governed (4)`
  - Dữ liệu chuẩn:
    - `Tính kiểm soát` | `Rất thấp` | `Cao` | `Rất cao` | `Cao`
    - `Tốc độ ban đầu` | `Cực nhanh` | `Nhanh` | `Trung bình` | `Trung bình`
    - `Chi phí bảo trì` | `Rất đắt (Nợ nhiều)` | `Vừa phải` | `Thấp` | `Thấp`
    - `Chất lượng sản phẩm` | `Kém/Không ổn định` | `Tốt (phụ thuộc Dev)` | `Rất tốt` | `Rất tốt`
- Ma trận RACI chuẩn cho quy trình AI-Augmented Agile SDLC (Mục V):
  - Cột: `Giai đoạn & Bước công việc cụ thể`, `BA/PO`, `Designer`, `CTO / Arch`, `Senior Dev / Lead`, `Junior Dev`, `QA/QC`, `DevOps`, `AI Tool`
  - Quy ước ký hiệu phân quyền trách nhiệm:
    - `R`: Responsible - Thực hiện
    - `A`: Accountable - Chịu trách nhiệm
    - `C`: Consulted - Tham vấn
    - `I`: Informed - Nhận tin
  - Phân đoạn giai đoạn và mã bước công việc:
    - `GĐ 1: Khám phá & Định nghĩa`: Bước `1.1`, Bước `1.2`
    - `GĐ 2: Thiết kế Kiến trúc`: Bước `2.1`, Bước `2.2`
    - `GĐ 3: Phát triển (Coding)`: Bước `3.1`, Bước `3.2`, Bước `3.3`
    - `GĐ 4: Đảm bảo Chất lượng`: Bước `4.1`, Bước `4.2`
    - `GĐ 5: Vận hành & Launching`: Bước `5.1`, Bước `5.2`
- Định danh công cụ hỗ trợ theo role và tác vụ:
  - Thiết kế UI/UX: `Midjourney`, `Figma AI`
  - Coding & Refactor: `GitHub Copilot`, `Cursor`, `Tabnine`
  - Vận hành hạ tầng: `AIOps`

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 5: VI. Quy trình quản lý Prompts và đánh giá hiệu quả của AI trong SDLC
- Bảng Thang đo độ phức tạp tích hợp (Integration Complexity Score):
  - Cột: `Mức độ`, `AI đóng góp (Trọng số)`, `Nội dung công việc`, `Vai trò con người`
  - Các dòng dữ liệu chuẩn:
    - `Level 1` | `~80-90%` | `Sinh mã thô, Boilerplate, Data giả lập` | `Review & Cắm vào hệ thống`
    - `Level 2` | `~50%` | `Logic hàm nhỏ, Unit Test, Refactor nhẹ` | `Sửa logic nghiệp vụ, Debug, Optimize`
    - `Level 3` | `~10-20%` | `Gợi ý thuật toán, Tra cứu documentation` | `Thiết kế kiến trúc, Giải quyết logic chéo (Complex logic)`
- Cấu trúc dữ liệu của một Prompt trong Prompt Registry:
  - Trường định danh & siêu dữ liệu (Metadata):
    - `Prompt ID`: Mã định danh prompt (Ví dụ: `PRM-BACKEND-001`)
    - `Phiên bản`: Version của prompt (Ví dụ: `v1.0`, `v2.0`)
    - `Người tạo`: Tác giả tạo prompt (Tech Lead / Senior Dev / CTO / SA)
    - `Model áp dụng`: Mô hình AI tương thích (Ví dụ: `GPT-4o`, `Claude 3.5`)
    - `Mục tiêu`: Mục đích sử dụng của prompt (Ví dụ: viết Unit Test, tối ưu SQL)
  - Trường mẫu Prompt (Prompt Template): Chứa các biến động:
    - `{{context}}`
    - `{{coding_standards}}`
    - `{{task_description}}`
  - Trường kiểm thử (Input/ Output Test):
    - `Input mẫu`: Dữ liệu đầu vào chuẩn
    - `Kết quả mong muốn`: Output chuẩn để regression test
- Định dạng header chú thích đầu file code do AI sinh:
  - Cú pháp: `AI_Generated: [Prompt_ID_v1.0] | Contribution_Level: Lvl 2`
  - Trong đó:
    - `Prompt_ID`: Mã prompt kèm phiên bản (Ví dụ: `Prompt_ID_v1.0`, `PRM-BACKEND-001_v1.0`)
    - `Contribution_Level`: Cấp độ đóng góp (Ví dụ: `Lvl 1`, `Lvl 2`, `Lvl 3`)
- Trường kiểm tra trong Checklist Peer Review của Senior Reviewer:
  - `[ ] Checked AI-Code Quality: Passed`
- Trường kiểm tra trong Checklist đánh giá task code:
  - `[ ] Code Coverage`: Tỷ lệ % code do AI sinh ra cần phải sửa sau khi Senior Review
  - `[ ] Complexity Gap`: Đánh giá khả năng xử lý logic phụ thuộc module khác (Đạt / Không đạt)
  - `[ ] Security/Performance`: Số lượng lỗi bảo mật hoặc điểm nghẽn hiệu năng do AI tạo ra
- Công thức tính chỉ số AI-Human Synergy Score:
  - Công thức: `Điểm Synergy = (Tổng thời gian ước tính viết tay) / (Thời gian viết AI + Thời gian sửa AI)`
  - Ngưỡng đánh giá:
    - `Synergy > 1`: Tăng hiệu suất (tốt)
    - `Synergy < 1`: Gây hại (kém hiệu quả, tốn thời gian sửa)
- Cấu trúc kho lưu trữ Prompt Registry trên Git nội bộ:
  - Tên repository đề xuất: `company-prompt-registry`
  - Định dạng file cấu hình: `.json` hoặc `.yaml`
  - Quy trình phê duyệt: Pull Request, Code Review theo Git Flow

## 3. Liên kết với phần, sheet, mục khác

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 1: Trình độ code của AI và Câu chuyện sập hệ thống do lạm dụng AI
- Liên kết với S01 Phần 2 (c002): Tiếp nối chi tiết các bài học thất bại toàn cầu (bổ sung số liệu GitClear 2024, chi phí Day 2, case study Fortna/DigitalOcean) và phân tích sâu về "The Janitor Model".
- Liên kết với S01 Phần 4 (c004): Bảng tổng kết 4 giai đoạn tại Mục I được cụ thể hóa thành Ma trận RACI chi tiết 5 giai đoạn 10 bước công việc trong quy trình chuẩn AI-Augmented Agile SDLC.
- Liên kết với S01 Phần 5 (c005): Quy định "AI Code Review là bắt buộc và phải có chữ ký phê duyệt của Senior Developer" được cụ thể hóa thành checklist `[ ] Checked AI-Code Quality: Passed` và chú thích đầu file `AI_Generated: [Prompt_ID_v1.0]`.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 2: Bài học xương máu từ các vết xe đổ toàn cầu và Mô hình "The Janitor Model"
- Liên kết với S01 Phần 1 (c001): Kế thừa định vị AI ở trình độ Intern/Junior, bổ sung số liệu phân tích chuyên sâu về chi phí Day 2 và nguy cơ mất Tribal Knowledge.
- Liên kết với S01 Phần 3 (c003): Là bước mở đầu cho toàn bộ phần mổ xẻ chi tiết mặt tốt/mặt xấu, 4 loại rủi ro, hiện tượng Complexity Ceiling và 3 cái bẫy chết người của "The Janitor Model".
- Liên kết với S01 Phần 4 (c004): Định hướng "Ưu tiên Small, Specialized Agents (chia nhỏ theo Node)" tại Mục II.3.3.D chính là nguyên lý cốt lõi của Mô hình 3 (AI-Augmented / Modular Agent) và quy trình chuẩn AI-Augmented Agile SDLC.
- Liên kết với S01 Phần 5 (c005): Nguyên tắc "100% Human Accountability" và cấm tự động merge code liên kết trực tiếp với checklist kiểm duyệt chất lượng code AI của Senior Reviewer.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 3: Phân tích The Janitor Model, 3 cái bẫy chết người và Mô hình AI-Led
- Liên kết với S01 Phần 2 (c002): Tiếp nối việc định danh "The Janitor Model" để đi sâu phân tích toàn diện 4 loại rủi ro, nguyên nhân thất bại và các bẫy kỹ thuật.
- Liên kết với S01 Phần 4 (c004):
  - Khuyến cáo chuyển sang "Augmented Model" tại Mục III.4 là tiền đề cho việc phân tích Mô hình 3 (AI-Augmented / Modular Agent) và 5 giai đoạn AI-Augmented Agile SDLC.
  - Mục IV.1 (Mô hình 1: AI-Led) là mô hình đầu tiên trong Bảng đánh giá tổng hợp 4 mô hình sử dụng AI ở Phần 4.
- Liên kết với S01 Phần 5 (c005): Nguyên tắc "Chỉ dùng code AI làm bản nháp" và yêu cầu Senior Dev ký duyệt tại Cổng kiểm soát liên kết trực tiếp với trường kiểm tra `[ ] Checked AI-Code Quality: Passed` và quy trình quản trị Prompt Registry.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 4: Các mô hình sử dụng AI và Quy trình chuẩn AI-Augmented Agile SDLC
- Liên kết với S01 Phần 3 (c003): Mô hình 1 (AI-Led) đã được phân tích ở c003; c004 tiếp nối mô hình 2, 3, 4 và tổng hợp so sánh cả 4 mô hình trong một bảng đánh giá duy nhất.
- Liên kết với S01 Phần 1 (c001): Bảng phân chia vai trò 4 giai đoạn sơ bộ ở c001 được nâng cấp và chuẩn hóa toàn diện thành Ma trận RACI 5 giai đoạn 10 bước công việc với sự tham gia của 8 vai trò (7 role con người + 1 role AI Tool).
- Liên kết với S01 Phần 5 (c005):
  - Lời ngỏ ở cuối c004 ("Bạn có muốn tôi giúp soạn một 'Checklist phê duyệt Code AI' dành riêng cho Senior Dev của bên bạn không?") là bước dẫn nhập trực tiếp vào Phần VI ở c005 (Quy trình quản trị Prompt Registry và Checklist phê duyệt Code AI).
  - Bước 2.2 ("Xây dựng & Đóng gói Prompt Templates chuẩn") và Bước 3.3 ("Phê duyệt Code - Human Peer Review") trong ma trận RACI được quy định chi tiết kỹ thuật thực thi trong c005 bằng công cụ LangFuse/Pezzo và checklist `[ ] Checked AI-Code Quality: Passed`.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 5: VI. Quy trình quản lý Prompts và đánh giá hiệu quả của AI trong SDLC
- Liên kết với S01 Phần V (Ma trận RACI và Checklist tích hợp AI vào SDLC):
  - Bổ sung trường ghi chú `AI_Generated: [Prompt_ID_v1.0] | Contribution_Level: Lvl 2` và checkbox `[ ] Checked AI-Code Quality: Passed` vào bước 3.1, 3.2, 3.3 (Giai đoạn Coding & Peer Review trong ma trận RACI).
  - Tích hợp việc lưu `Prompt_ID` kịch bản kiểm thử vào bước 4.1, 4.2 (Giai đoạn Testing / QA trong ma trận RACI).
  - Cụ thể hóa bước 2.2 trong RACI ("Xây dựng & Đóng gói Prompt Templates chuẩn" do CTO/Arch và Senior Dev đảm nhiệm) bằng mô hình Prompt Registry và các công cụ LangFuse/Pezzo/Git Repo.
- Liên kết với S01 Phần I-IV: Khuyến cáo AI ở trình độ Intern/Junior, chỉ phù hợp làm Boilerplate, Unit Test, Refactor nhẹ (tương ứng Level 1 và Level 2 trong Thang đo độ phức tạp tích hợp); cấm giao AI tự quyết định logic chéo hoặc kiến trúc (Level 3 chỉ 10-20% đóng góp gợi ý).
- Liên kết với S08 (Slide đào tạo CI/CD và Git Flow): Sử dụng quy trình Git Flow (Pull Request, Peer Review, Branching) để quản lý repository `company-prompt-registry`.

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- Trình độ và mô hình AI: Level, Intern (Thực tập sinh), Junior Developer (Lập trình viên sơ cấp), Generative AI, Claude 3.5, GPT-4o, Hallucination (ảo giác), Context.
- Tổ chức và bảng xếp hạng: Google DeepMind, Princeton, AWS, SWE-bench, IEEE Software, ACM, Uptrust, Forbes, The Atlantic, GitClear, Upwork, Harvard Business Review, The Pragmatic Engineer, InfoQ, J.P. Morgan, Samsung, Fortna.
- Khái niệm kỹ thuật và quy trình: SDLC, Production, Force Multiplier, Low-level, Boilerplate Code, Unit Testing, Documentation, Refactoring, Copy-Paste Engineering, Fragile Systems, Edge cases, Script Automation, Security.
- Hiện tượng và khủng hoảng: AI Backlash, CXO, Code Pollution (Ô nhiễm Code), churn, Technical Debt (Nợ kỹ thuật), snippet, maintainability, Knowledge Loss (Mất mát tri thức), burnout.
- Phương pháp luận và quy tắc: Luật "20/80", Test-Driven Development (TDD), Human-Centric AI, AI Code Review, Prompt Engineering, Architecture, AI-Assisted (Hỗ trợ), AI-Driven (Dẫn dắt), Co-pilot, Replacement.
- Khái niệm tư duy và vận hành: Coding = Typing (Gõ phím), Coding = Thinking (Tư duy hệ thống), Code Churn, Tribal Knowledge, Chi phí "Day 2" (Bảo trì), Total Cost of Ownership (TCO), System Crash.
- Nguyên tắc kỹ thuật: Human-Centric AI Engineering, 100% Human Accountability, Unit Test, Integration Test, The Gatekeepers (Người giữ đền), AI Orchestrators, Small, Specialized Agents, Node.
- Mô hình tổ chức: The Janitor Model (Mô hình Công nhân vệ sinh), AI-Led Development, AI-first.
- Doanh nghiệp và nguồn tham chiếu: GitClear, GitHub Copilot, Harvard Business Review, The New Stack, Uptrust/Forbes, Fortna, DigitalOcean, Bluefin, The Register.
- Quy trình 4 bước thực tế hiện nay: PO/BA hình dung bài toán -> AI tạo code theo ý tưởng -> Dev nhận code chỉ fix bug -> build product bán cho khách hàng.
- Các mô hình và khái niệm cốt lõi: Janitor Model, Augmented Model, AI-Led, Prompt-to-Product, Ownership Gap, Complexity Ceiling (Trần độ phức tạp), Death by Complexity (Cái chết của sự phức tạp), The Collapse, The Black Box (Hộp đen), Legacy Mess (Di sản rác).
- Kỹ thuật lập trình và kiến trúc: MVP, Technical Debt, Ownership, Spaghetti code, Architecture, Draft, Refactor, Concurrency (Xử lý đồng thời), Memory Leak (Rò rỉ bộ nhớ), backdoor, Code Review.
- Tổ chức và sự kiện tham chiếu: GitClear (2024), Harvard Business Review, Amazon (Dự án Just Walk Out), Knight Capital Group, Google, Meta, ThoughtWorks Technology Radar, Gartner, GitHub Next.
- 3 chu kỳ phát triển: Giai đoạn "Trăng mật" -> Giai đoạn "Ngấm thuốc" -> Giai đoạn "Sụp đổ".
- 3 Cái bẫy: The Black Box, Sự ra đi của các Kiến trúc sư, Chi phí Hậu sản xuất (Post-production Cost).
- Các mô hình AI: AI-Assisted (AI Trợ lý / Copilot Model), AI-Augmented / Agentic (AI Hợp tác / Modular Agent), AI-Governed (AI Kiểm soát / Quality Gatekeeper), Orchestrator & Nodes.
- Quy trình chuẩn và vai trò: AI-Augmented SDLC, AI-Augmented Agile SDLC, RACI, Discovery & Design, Architectural Guardrails, Assisted Development, Quality Engineering, DevOps & Content.
- Kỹ thuật và nguyên tắc: Boilerplate code, Code Review, Human Peer Review, False Positive, Core Logic, Production, User Story, Acceptance Criteria (AC), Prototype, Brainstorming, Hallucination, System Design, Coding Standards, Prompt Templates, Nguyên tắc 80/20, Refactor, "Trust but Verify", Synthetic Data, Automation Test scripts, Security/Performance scanning, Exploratory Testing, AIOps.
- Công cụ và nền tảng: GitHub Copilot, Cursor, Tabnine, Midjourney, Figma AI, CI/CD.
- Nguồn tham khảo chuẩn: Gartner (Top Strategic Technology Trends), ThoughtWorks Technology Radar, Google Cloud Architecture Framework, Microsoft SDLC with AI Guide, Forbes.
- Prompt Registry, Prompt as Code, Tài sản trí tuệ (IP), Source Code, Prompt Library, Kho Prompt, version control, review, context
- Prompt ID, Metadata, PRM-BACKEND-001, v1.0, v2.0, GPT-4o, Claude 3.5
- Prompt Template, {{context}}, {{coding_standards}}, {{task_description}}
- Input/ Output Test, Test Case, Golden Prompts, Prompt Testing, Senior Review
- AI-Human Synergy Score, Line of Code (LOC), Thang đo độ phức tạp tích hợp (Integration Complexity Score)
- Level 1, Level 2, Level 3, Boilerplate, Data giả lập, Refactor, Complex logic
- Code Coverage, Complexity Gap, Security/Performance
- RACI, Checklist, Coding, AI_Generated, Contribution_Level, Lvl 2, Peer Review, Checked AI-Code Quality: Passed, Testing
- Prompt Management Tools, LangFuse, Prompt Management, Pezzo, Open-source Developer Platform, PromptLayer, Logging, GitHub, GitLab, company-prompt-registry, Git Flow, Pull Request, .json, .yaml

## 5. Chỗ chưa rõ, chưa kiểm chứng

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 1: Trình độ code của AI và Câu chuyện sập hệ thống do lạm dụng AI
- Hình ảnh: Không có hình ảnh nào đi kèm trong phần này (tài liệu nguồn ghi rõ "(không có ảnh)").
- Dữ kiện nội bộ công ty được nhắc đến: Chi tiết "như trường hợp 50% nghỉ việc bạn nêu" và "Để không rơi vào vết xe đổ của Fortna, hướng đi đúng đắn cho công ty bạn nên là..." cho thấy tài liệu được viết dưới dạng thư tư vấn/trao đổi trực tiếp với một doanh nghiệp hoặc cá nhân cụ thể; chưa kiểm chứng bối cảnh gốc và danh tính của công ty tiếp nhận tư vấn ngoài các dẫn chứng công khai.
- SWE-bench benchmark: Tỷ lệ giải quyết lỗi 15-40% phản ánh số liệu tại thời điểm viết tài liệu (năm 2023-2024); các phiên bản mô hình AI mới hơn có thể có tỷ lệ thay đổi trên bảng xếp hạng SWE-bench hiện tại.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 2: Bài học xương máu từ các vết xe đổ toàn cầu và Mô hình "The Janitor Model"
- Hình ảnh: Không có hình ảnh nào đi kèm trong phần này (tài liệu nguồn ghi rõ "(không có ảnh)").
- Các trường hợp công ty công nghệ sa thải nhân sự: Các ví dụ Fortna, DigitalOcean, Bluefin được tài liệu nêu như minh chứng điển hình cho làn sóng cắt giảm nhân sự vì kỳ vọng AI; chưa kiểm chứng hồ sơ chi tiết các đợt cắt giảm nội bộ này ngoài bài báo của The Register và phản ánh trong tài liệu.
- Ý kiến trao đổi mang tính hội thoại nội bộ: Câu "như các Node bạn đang thiết kế" và "bài phân tích sâu về mô hình vận hành mà bạn đang làm" phản ánh đây là phiên trao đổi kỹ thuật thực tế với nhóm dự án đang xây dựng hệ thống Orchestrator & Nodes.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 3: Phân tích The Janitor Model, 3 cái bẫy chết người và Mô hình AI-Led
- Hình ảnh: Không có hình ảnh nào đi kèm trong phần này (tài liệu nguồn ghi rõ "(không có ảnh)").
- Biểu đồ hình Sin mô tả tương lai dự án: Tài liệu mô tả bằng danh sách 3 giai đoạn (Hưng phấn, Trì trệ, Sụp đổ), không có hình ảnh đồ thị kèm theo.
- Vụ phá sản của Knight Capital Group: Được dẫn chứng làm ví dụ cho Bẫy số 3 (chi phí hậu sản xuất và rủi ro lỗi code làm sụp đổ công ty trong 45 phút); thực tế năm 2012 Knight Capital gặp lỗi triển khai mã nguồn giao dịch thuật toán tự động dẫn đến lỗ 440 triệu USD trong 45 phút (dẫn chứng đúng về bản chất rủi ro triển khai code lỗi).
- Thông tin về Amazon Just Walk Out: Dẫn chứng từ bài báo của The Guardian về việc sử dụng nhân sự kiểm duyệt thủ công thay vì AI thuần túy; phản ánh đúng thông tin truyền thông quốc tế đầu năm 2024.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 4: Các mô hình sử dụng AI và Quy trình chuẩn AI-Augmented Agile SDLC
- Hình ảnh: Không có hình ảnh nào đi kèm trong phần này (tài liệu nguồn ghi rõ "(không có ảnh)").
- Các ký hiệu ghi chú `+1`, `+2` trong bảng RACI: Ở các bước `3.1 (+2)`, `3.2 (+1)`, `3.3 (+1)`, `5.1 (+1)`, `5.2 (+1)` trong bảng RACI nguyên văn có xuất hiện các ký hiệu `+1`, `+2`; tài liệu gốc không có chú thích giải nghĩa cho các số `+1`, `+2` này (chưa kiểm chứng, có thể là số lượng role tham gia thêm hoặc đánh dấu điểm chú ý).
- Phân bổ ký hiệu RACI ở bước 3.1: Tại bước 3.1 ("Sinh code khung & Logic thô"), cột `Junior Dev` là `R` (Responsible) trong khi cột `AI Tool` lại được ghi là `A` (Accountable). Thông thường `Accountable` thuộc về con người (kỹ sư), nhưng tài liệu nguyên văn phân bổ AI Tool là `A` cho bước sinh mã thô này; quy tắc 100% Human Accountability ở các phần trước nhấn mạnh con người luôn chịu trách nhiệm cuối cùng.

### Sử-dụng-AI-trong-dự-án-Xây-dựng-phần-mềm.docx phần 5: VI. Quy trình quản lý Prompts và đánh giá hiệu quả của AI trong SDLC
- Hình ảnh: Không có hình ảnh nào đi kèm trong phần này (tài liệu nguồn ghi "(không có ảnh)").
- Thuật ngữ "Code Coverage" (mục 2.2): Trong tài liệu, tác giả định nghĩa là: "Bao nhiêu % code do AI sinh ra cần phải sửa sau khi Senior Review? (Tỷ lệ này càng cao, Prompt càng tệ)". Đây là cách tác giả tự đặt tên cho chỉ số đo tỷ lệ code phải sửa lại sau review (chưa kiểm chứng tính chuẩn hóa, khác với khái niệm Code Coverage thông thường đo tỷ lệ bao phủ của Unit Test).
- Giọng văn tài liệu mang tính khuyến nghị cá nhân ("Tôi đề xuất...", "trong checklist của bạn..."): Chưa kiểm chứng xem nội dung này đã được ban hành thành quy chế/tiêu chuẩn bắt buộc (mandatory standard) của tổ chức hay vẫn ở dạng tài liệu hướng dẫn/đề xuất thực thi (recommendation/guideline).
- Công thức AI-Human Synergy Score: Đơn vị tính của các biến thời gian (giờ hay ngày-công (man-day)) không được chỉ định rõ, nhưng do là tỷ số nên triệt tiêu đơn vị, miễn là cùng đơn vị đo lường.
