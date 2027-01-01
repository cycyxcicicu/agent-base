# Chỉ mục tri thức dùng chung

Agent không đọc cả thư mục này. Tra bảng, mở đúng file khớp việc đang làm (tối đa vài file), hoặc dùng lệnh trích xuất tự động:
`python scripts/knowledge.py context --root . --manifest agents/knowledge/knowledge-manifest.json --role <vai>`


## Gặp việc này thì tra từ khóa này

Không nạp sẵn. Gặp việc thuộc dòng nào thì chạy `python scripts/knowledge.py query -q "<từ khóa>" --role <vai>`; kết quả kèm tóm tắt, mục, và các nút liên quan nối bằng cạnh.

| Việc đang làm | Từ khóa gợi ý |
|---|---|
| Viết hoặc tối ưu SQL, JPA, chỉ mục | `sql chậm`, `jpa n+1`, `chỉ mục` |
| Đổi schema, migration | `migration không dừng hệ thống` |
| Vẽ hoặc mô tả sơ đồ | `sơ đồ hoạt động`, `mô tả sơ đồ`, `drawio` |
| Viết đặc tả SRS và sơ đồ từ đầu đến cuối | `viết srs quy trình`, `srs đặc tả`, `mẫu tài liệu` |
| Vẽ sơ đồ xong phải xem lại và sửa; sửa sơ đồ người dùng đã chỉnh tay; thiết kế chưa code; bàn giao lên Drive | `vẽ xong xem lại sửa`, `sửa tại chỗ drawio`, `thiết kế chưa code`, `bàn giao drive` |
| Đổi yêu cầu đã duyệt | `thay đổi yêu cầu ccb` |
| Xử lý nhiều bug | `bug hàng loạt` |
| Viết test, TDD | `tdd spring boot`, `testcontainers` |
| Review code | `review code checklist` |
| Commit, nhánh, MR | `git commit nhánh` |
| Phát hành, bài học | `release note`, `bài học` |
| Kiến trúc, mẫu thiết kế | `clean architecture`, `ddd`, `saga outbox` |
| Bảo mật | `bảo mật audit`, `security` |
| Dùng AI, prompt | `prompt registry`, `ai sinh code` |
| Chia việc lớn | `wayfinder`, `chia task` |
| Vẽ sơ đồ: chọn loại, lệnh, lỗi đã biết của công cụ | skill `ve-so-do`; `scripts/ve-so-do.py` |
| Điền hồ sơ một chức năng vào mẫu Excel (use case, story, WBS, test, RTM) | skill `dien-ho-so`; `scripts/dien-ho-so.py` |
| Biểu mẫu từng sheet: ô nhập, ô công thức, cách điền file Excel | `biểu mẫu điền sheet`; file `srs/bieu-mau-tung-sheet.md` |
| Điền mẫu sheet SRS_FDD, nhìn ảnh mẫu để vẽ, đánh dấu màu | `mẫu sheet ảnh màu`; file `srs/chuan-mau-sheet-va-so-do.md` |
| Chọn hướng phân tích một yêu cầu (làm tới mức nào, theo thứ tự nào) | `chọn hướng phân tích`; file `quy-trinh/chon-huong-phan-tich.md` |
| Phân tích Use Case, User Story, luồng thanh toán | `use case user story`, `thanh toan qr momo` |
| Tra cứu ảnh mẫu sơ đồ chuẩn UML 2.5 & Case Study sân bay | `sổ bộ ảnh`, `diagram image`, `airport`, `use case include` |
| Kiến trúc sạch, nén diff, nén repo map AST | `kiến trúc sạch`, `nén diff`, `repo map` |
| Bảo mật thanh toán, PCI-DSS, Rate limit Token Bucket, OAuth2 Bloom Filter | `pci dss`, `token bucket`, `bloom filter`, `secops` |
| Giám sát SRE, OpenTelemetry W3C TraceContext, PromQL P99, K8s Probes | `opentelemetry`, `sre`, `promql`, `k8s probe` |
| Frontend hiện đại Next.js App Router, TanStack Query optimistic, Zustand | `nextjs`, `tanstack query`, `zustand` |
| Chống sập dây chuyền Circuit Breaker Resilience4j, Bulkhead, Retry Jitter | `circuit breaker`, `resilience4j`, `fault tolerance` |
| AI RAG Pipeline, Hybrid Search Dense/Sparse, RRF Rerank, Guardrails | `rag`, `hybrid search`, `ai guardrails` |
| Giao dịch phân tán Transactional Outbox Pattern, Debezium CDC | `transactional outbox`, `debezium`, `cdc` |

Tra mà ra rỗng: thử từ đồng nghĩa (tiếng Anh hoặc Việt). Thêm cặp đồng nghĩa vào `agents/knowledge/synonyms.json` (sửa tay được). Tra không cần gõ dấu.

**Hook gợi ý tự động (tùy chọn, chỉ Claude Code):** `scripts/knowledge-hook.py` chèn 1–3 dòng gợi ý khi lời người dùng khớp rõ một chủ đề, im lặng nếu không. Mặc định tắt vì điểm khớp từ khóa không tách sạch lời thường khỏi lời có chủ đề; cổng đặt chặt (0/15 lời thường lọt, bắt khoảng 43% lời có chủ đề). Cách bật: xem đầu file `scripts/knowledge-hook.py`. Nhật ký tra cứu nằm ở `.local/knowledge-usage.jsonl` (cục bộ) để biết từ khóa nào cần bổ sung.

## 1. Tinh hoa từ 2 Notebook Tri thức (AI-Augmented SDLC & High-Velocity Agent)

Tổng hợp từ:
- **Notebook 1:** *Agile SDLC & Scrum Release Management* (CMMI Level 3, 13 Bước TDD, BACCM, RTM).
- **Notebook 2:** *Xây dựng niềm tin với kỹ sư AI* (Lauren Tan - SpaceX / Cursor: Verification Skills, Feature Map, Eval Playbook).

| Khi nào | Đọc |
|---|---|
| **Thực thi lập trình:** Chu trình 13 bước TDD/ATDD, dừng ở Bước 11 (Chờ xác nhận), quy ước thẻ `@rtm-ref` và 11 tiêu chí Definition of Done (DoD) | `quy-trinh/quy-trinh-13-buoc-tdd.md` |
| **Kiểm định chất lượng & Review:** Bộ 70 mục kiểm CMMI Level 3 phủ 8 nhóm chỉ số (CM, PPQA, TS, DAR, RSKM, VER/VAL, KG, REQM) và mẫu báo cáo nghiệm thu | `quy-trinh/cmmi-l3-70-muc-kiem.md` |
| **Phân tích nghiệp vụ & Sẵn sàng:** Mô hình 6 khái niệm lõi BACCM, quy trình Quản lý Yêu cầu (RD), Quản lý Thay đổi (CR) qua CCB và 7 tiêu chí Definition of Ready (DoR) | `quy-trinh/baccm-yeu-cau-va-cr.md` |
| **Tự xác minh & Giao diện:** Kỹ năng tự chứng minh qua Chrome DevTools Protocol (`CDP`), CPU/Heap traces, lập Feature Map UI và chia PR nguyên tử | `ky-thuat/verification-skills-cdp.md` |
| **Đánh giá Agent & Rào chắn:** Eval Playbook (chấm điểm bằng Judge Agent độc lập, tối ưu leo dốc `/loop` 10/10), Benny tự tái hiện bug và 5 tầng ràng buộc cứng | `ky-thuat/eval-playbook-va-hard-constraints.md` |
| **Quản trị Prompt & Tối ưu chi phí:** Prompt as Code, quy trình nghiệm thu Golden Prompts 3 bước, bảng chi phí sửa lỗi Shift-Left ($1\times \rightarrow 30\times$) và GitFlow Release Train | `ky-thuat/prompt-as-code-registry.md` |
| **Kiến trúc Clean & DDD:** Clean Architecture 4 tầng, Domain-Driven Design (Aggregate Root, Entity, Value Object, CQRS) và GoF Patterns |  |
| **Cơ sở dữ liệu & JPA:** Tối ưu hóa PostgreSQL (B-Tree, Covering Index), xử lý N+1, Dirty Checking và khóa Pessimistic/Optimistic |  |
| **Hạ tầng Kubernetes:** Cụm K8s Control Plane/Worker, chuẩn Manifests Production (RollingUpdate, Resource Limits, Probes) |  |

## 2. Từ dự án gdt-workspace (bổ sung phần khung còn thiếu)

Nguồn: dự án gdt-workspace, đã dùng thật. Còn nhắc Mantis, TestLink, thư mục `doc/` là quy ước của gdt; dự án khác thay bằng công cụ của mình.

| Khi nào | Đọc |
|---|---|
| Biết quy trình công ty yêu cầu gì (vòng SDLC, DoR/DoD, CR, kiểm thử, dùng AI, Git/CI-CD) và khung còn thiếu gì | `quy-trinh/quy-trinh-cong-ty.md` |
| Sáu gói tri thức bó sẵn theo từng loại việc (Bug, DB, API, SRS, Delegation, Spec & Tách Story) | `quy-trinh/task-archetypes.md` |
| Chi tiết Gói 1 (Sửa lỗi Bug) và Gói 2 (Cơ sở dữ liệu & Migration) | `quy-trinh/task-archetypes-chi-tiet-1.md` |
| Chi tiết Gói 3 (Xây dựng API) và Gói 4 (Đặc tả SRS & Thiết kế kỹ thuật) | `quy-trinh/task-archetypes-chi-tiet-2.md` |
| Chi tiết Gói 5 (Điều phối Subagent) và Gói 6 (Viết đặc tả & Tách story) | `quy-trinh/task-archetypes-chi-tiet-3.md` |
| Nhận một danh sách bug: lọc, gom nhóm, xếp ưu tiên, tái hiện từng nhóm trước khi sửa (bổ sung cho `protocols/bug-repro.md`, vốn xử lý từng bug) | `quy-trinh/xu-ly-bug-hang-loat.md` |
| Review code: checklist dữ liệu/SQL, giao dịch và đồng thời, lỗi và log | `ky-thuat/chuan-code-va-review.md` |
| 52 bộ luật review mã nguồn chi tiết theo ngôn ngữ (Java, Python, TS, Go, Rust, C/C++...) chuẩn Alibaba OCR | `review-rules/README.md` |
| Viết SQL, xử lý lỗi cơ sở dữ liệu, giao dịch, migration | `ky-thuat/chuan-sql-va-loi.md` |
| Vẽ sơ đồ: quy tắc theo loại (sequence, ERD, state, activity), checklist nộp sơ đồ (bổ sung cho `docs/design/diagram-guide.md`, vốn lo thẩm mỹ) | `srs/chuan-ve-so-do.md` |
| Toàn diện 22+ loại sơ đồ UML 2.5, 8 sơ đồ cốt lõi Gate 2 & Sổ bộ 706 ảnh mẫu thực tế | `srs/uml-diagrams-mastery.md` |
| Mô hình hóa thực chiến 4 tầng theo Case Study sân bay (SourceMaking UML Airport), Query vs Mutation Events, Tích hợp hệ thống | `srs/sourcemaking-uml-case-study.md` |
| Phân tích nghiệp vụ thực chiến, Use Case vs User Story, Luồng thanh toán QR/POS/CITAD | `quy-trinh/ba-business-analysis-mastery.md` |
| Đánh giá một user story theo 4 tiêu chí (loại tương tác, quy tắc, thực thể, thao tác dữ liệu), độ đủ, và tách task cha thành bao nhiêu story | `quy-trinh/danh-gia-user-story.md` |
| Cầu nối User Story -> Tiêu chí chấp nhận (A/C) -> Test Case và ma trận truy vết RTM hai chiều | `quy-trinh/story-ac-test-cau-noi.md` |
| Kỹ thuật kiểm thử ISTQB chuẩn, ma trận chọn kỹ thuật, ước lượng số ca test và cổng biện minh | `quy-trinh/istqb-test-engineering-playbook.md` |
| Bản đồ định tuyến kỹ thuật test theo lát cắt bài toán và triggers tự động từ mã nguồn | `quy-trinh/istqb-playbook-routing-matrix.md` |
| Định lượng số ca test hướng bài toán (Dynamic Sizing) và 3 tiêu chuẩn nghiệm thu bộ test | `quy-trinh/istqb-playbook-test-sizing.md` |
| Ma trận truy vết RTM và 3 điều luật cứng phê duyệt kịch bản kiểm thử tại Gate 2 | `quy-trinh/istqb-playbook-gate2-justification.md` |
| Chi tiết kỹ thuật hộp đen ISTQB (Hub điều phối và tổng quan kỹ thuật) | `quy-trinh/testing/istqb-blackbox-techniques.md` |
| Chi tiết Phân vùng tương đương (EP), Giá trị biên (BVA) và Kiểm thử miền (Domain Testing) | `quy-trinh/testing/istqb-blackbox-ep-bva.md` |
| Chi tiết Bảng quyết định (DTT), Biểu đồ Nhân - Quả và Cây phân loại (CTM) | `quy-trinh/testing/istqb-blackbox-decision-table.md` |
| Chi tiết Chuyển trạng thái FSM (STT), Thuật toán Chow's W và Ma trận trực giao Pairwise | `quy-trinh/testing/istqb-blackbox-state-and-pairwise.md` |
| Kỹ thuật hộp trắng và kiểm thử đột biến (Hub điều phối và tổng quan kỹ thuật) | `quy-trinh/testing/istqb-whitebox-and-mutation.md` |
| Chi tiết Độ phức tạp chu trình McCabe, Bao phủ nhánh và Chuẩn an toàn sinh mạng MC/DC | `quy-trinh/testing/istqb-whitebox-control-flow.md` |
| Chi tiết Kiểm thử đột biến (PIT Mutation Testing) và Property-Based Testing (PBT) | `quy-trinh/testing/istqb-whitebox-mutation-testing.md` |
| Ước lượng số lượng test case, ma trận rủi ro kiểm thử và hiệu năng (Hub điều phối) | `quy-trinh/testing/test-estimation-and-risk.md` |
| Chi tiết Phân tích điểm kiểm thử TPA và Mô hình xác suất 3 điểm PERT | `quy-trinh/testing/test-estimation-tpa-pert.md` |
| Chi tiết Ma trận rủi ro PRISMA và Mô hình hiệu năng Little's Law, USL | `quy-trinh/testing/test-risk-prisma-performance.md` |
| Test Heuristics, Bẫy lỗi và Oracles nhận diện bug (Hub điều phối) | `quy-trinh/testing/test-heuristics-and-oracles.md` |
| Chi tiết Mô hình SFDIPOT, Đòn tấn công biến số và Bộ 11 Oracles FEW HICCUPPS | `quy-trinh/testing/test-heuristics-few-hiccups.md` |
| Chi tiết Danh mục bẫy lỗi kinh nghiệm, OWASP API Security Top 10 và UI/UX WCAG 2.1 AA | `quy-trinh/testing/test-heuristics-owasp-security.md` |
| Quản trị dữ liệu kiểm thử (TDM), 3 tầng dữ liệu, che PII và dọn dẹp sau test | `quy-trinh/testing/test-data-management.md` |
| Quy trình bàn giao sang môi trường UAT/Staging và tiêu chí ký duyệt nghiệm thu người dùng | `quy-trinh/uat-handoff-va-sign-off.md` |
| Phân loại lỗi đợt UAT (Bug vs Clarification vs CR) và quy trình hotfix hỏa tốc | `quy-trinh/uat-defect-triage-va-hotfix.md` |
| Cổng phát hành 20% Launch-Ready, diễn tập Kill-switch runtime và Rollback CSDL | `quy-trinh/launch-gate-va-rollback-drill.md` |
| Sổ quản trị nợ kỹ thuật DEBT.md, chuẩn ponytail và chu trình refactor an toàn | `quy-trinh/tech-debt-va-safe-refactoring.md` |
| Kinh nghiệm khi sửa luật, hook, script sinh và từ khóa tri thức của bộ khung agent | `quy-trinh/doi-agent/kinh-nghiem-sua-luat-agent.md` |
| Kiến trúc sạch, Tối ưu CSDL & 4 Giải thuật tinh hoa (RepoMap, Diff compression, JPA Concurrency, ArchUnit) | `architecture/clean-architecture-and-db-patterns.md` |
| 16 Bản thiết kế kiến trúc tinh hoa Big Tech (Figma 100x Postgres, Shopify Resilient Payments, Zero-Copy Kafka) | `architecture/system-design-elite-patterns.md` |
| Kiểm thử hợp đồng vi dịch vụ Consumer-Driven Contract Testing (Pact / Spring Cloud Contract) | `architecture/microservices-contract-testing.md` |
| Quy chuẩn lập và quản trị Bản ghi Quyết định Kiến trúc (Architecture Decision Record - ADR) | `architecture/architecture-decision-records-standard.md` |
| Kiến trúc ứng dụng di động Offline-First, lưu trữ cục bộ và giải quyết xung đột đồng bộ | `mobile/mobile-offline-first-and-sync.md` |
| Kỹ thuật tối ưu render 60 FPS, chống jank, chống rò rỉ bộ nhớ và vòng đời ứng dụng di động | `mobile/mobile-performance-and-lifecycle.md` |
| Chuẩn viết SRS_FDD lõi: cấu trúc 3 file mỗi chức năng, checklist, NFR, danh mục biểu mẫu | `srs/srs-fdd-writing-standard.md` |
| Văn phong tài liệu đặc tả, bóc tách yêu cầu R-xxx và quy tắc nghiệp vụ BR-xxx | `srs/srs-van-phong-ky-thuat.md` |
| Hướng dẫn chi tiết từng sheet Excel SRS_FDD (Phần 1: Nhật ký, Component Design) | `srs/srs-fdd-tung-sheet-1.md` |
| Hướng dẫn chi tiết sheet Functions_Services_Detail_Design (Phần 2) | `srs/srs-fdd-tung-sheet-2.md` |
| Hướng dẫn chi tiết WBS, checklist, danh sách lỗi Mantis và sheet mở rộng (Phần 3) | `srs/srs-fdd-tung-sheet-3.md` |
| Quy trình 5 bước viết tài liệu MD và ánh xạ cấu trúc thư mục doc/features/<UC>/ | `srs/srs-quy-trinh-md-va-xuat-excel-1.md` |
| Quy trình đồng bộ và xuất Excel 14 sheets Copilot | `srs/srs-quy-trinh-md-va-xuat-excel-2.md` |
| Bộ kiểm tra 12 lỗi và checklist nghiệm thu hồ sơ SRS_FDD | `srs/srs-quy-trinh-md-va-xuat-excel-3.md` |
| Chuẩn vẽ sơ đồ và vị trí neo ảnh trong Markdown (Phần 1: Sơ đồ 1-7) | `srs/srs-so-do-va-vi-tri-neo-1.md` |
| Vị trí neo ảnh sơ đồ 8-13 và ô công thức Excel (Phần 2) | `srs/srs-so-do-va-vi-tri-neo-2.md` |
| Tiêu chuẩn sẵn sàng DoR, tiêu chuẩn hoàn thành DoD và đóng gói hồ sơ Use Case | `srs/srs-dor-dod-va-dong-goi.md` |
| Kỹ năng áp dụng khi viết tài liệu SRS và thiết kế hệ thống | `srs/srs-skill-ap-dung.md` |
| Khung hồ sơ hoàn chỉnh bắt buộc cho từng Use Case / Feature | `srs/ho-so-hoan-chinh-khung-bat-buoc.md` |
| Chuẩn thiết kế Happy Path, Happy Case & Test Plan Excel (SRS / FDD / UAT) từ mẫu thực chiến | `srs/chuan-form-happy-path-va-test-plan-excel.md` |
| Chuyển đổi Markdown sang định dạng Office (Word, Excel) giữ nguyên độ nét | `srs/md-to-office-fidelity.md` |
| Chuẩn viết tài liệu kỹ thuật: Google Style, Microsoft Guide và The Good Docs Project (Diátaxis) | `srs/technical-writing-and-doc-standards.md` |
| Cập nhật tài liệu phân tích (SRS/UC) lên Google Docs bằng CLI gdocs (runbook thực chiến) | `srs/gdocs-publishing-runbook.md` |
| Mẫu để viết (đặc tả, thiết kế kỹ thuật, Excel SRS_FDD, test report, TestLink) | thư mục `agents/templates/`, xem `agents/templates/README.md` |

## Sơ đồ (`diagrams/`)

Bắt đầu từ ba file đầu: chuẩn dự án đi trước, công cụ bổ sung chỉ khi dự án chọn.

| Khi nào | Đọc |
|---|---|
| Viết phần chữ mô tả hoạt động đi kèm sơ đồ (bước, nhánh, dữ liệu) để agent hiểu hết sơ đồ; đọc nhanh `.drawio` bằng `scripts/diagram-describe.py` | `diagrams/mo-ta-hoat-dong-so-do.md` |
| Chọn công cụ nguồn cho từng loại sơ đồ, viết và sửa `.drawio`, xuất ảnh, bài học vẽ bơi làn | `diagrams/quy-uoc-draw-io-va-archify.md` |
| Bài học thiết kế trước khi code, vẽ sơ đồ, viết tài liệu bằng lời thường, sơ đồ lớp UML (có ảnh mẫu), lưu đồ thuật toán và bàn giao tài liệu | `diagrams/bai-hoc-thiet-ke-chua-code-va-ban-giao-tai-lieu.md` |
| **Quy trình vẽ MỌI sơ đồ bằng JSON (8 bước bắt buộc, chuẩn lớp, lưu đồ, tuần tự, ERD, JSON mẫu, ảnh mẫu)** | `diagrams/quy-trinh-ve-so-do-bang-json.md` |
| **Chuẩn ký hiệu, đường nối, đặt tên, đầu vào phân tích cho 34 loại sơ đồ (UML, BPMN, DFD, ERD, WBS, story map, screen flow, C4, mạng, đám mây)** | `diagrams/chuan-ky-hieu-moi-loai.md` |
| **Checklist phân tích yêu cầu (ISO 29148, 25010, ma trận CRUD, phân quyền) và mô tả màn hình, thao tác** | `srs/checklist-phan-tich-va-man-hinh.md` |
| **Phân tích từng hình thiết kế trong mẫu SRS_FDD (đọc hình, học gì, lệch chuẩn gì, vẽ bằng gì)** | `srs/phan-tich-tung-hinh-mau.md` |
| **Đường nối nào, viết chữ thế nào: quy tắc và sửa theo từng hình mẫu** | `srs/sua-duong-va-chu-tung-hinh.md` |
| **Công thức, định dạng trong mẫu SRS_FDD và các lỗi tổng, độ phức tạp** | `srs/cong-thuc-excel-mau.md` |
| **Use case, user story trong mẫu: lỗi và bản viết lại** | `srs/phan-tich-usecase-userstory-mau.md` |
| Ma trận mọi loại sơ đồ: câu hỏi nó trả lời, công cụ, JSON, mẫu, mức ưu tiên | `diagrams/ma-tran-loai-so-do.md` |
| Ma trận chọn công cụ vẽ sơ đồ; thứ tự áp dụng chuẩn dự án đi trước | `diagrams/diagrams-cheatsheet-and-decision-matrix.md` |
| Icon và bố cục hạ tầng AWS | `diagrams/aws-architecture-icons-guide.md` |
| Quy trình nghiệp vụ theo BPMN 2.0 (Camunda) | `diagrams/bpmn-20-camunda-guide.md` |
| Mô hình C4 bằng C4-PlantUML | `diagrams/c4-plantuml-guide.md` |
| Thiết kế schema bằng DBML; kiến trúc bằng D2 | `diagrams/dbml-and-d2-guide.md` |
| Sinh bản nháp `.drawio` có icon bằng CSV auto-layout | `diagrams/drawio-csv-autolayout.md` |
| Tra tên shape và icon khi viết `style` của draw.io | `diagrams/drawio-icons-index.md` |
| Cú pháp Mermaid cho sơ đồ nhỏ trong md | `diagrams/mermaid-syntax-guide.md` |
| Sinh sơ đồ bằng Python (cần cài gói, hỏi trước) | `diagrams/python-diagrams-and-drawpyo.md` |
| Mô hình C4 bằng Structurizr DSL | `diagrams/structurizr-dsl-guide.md` |
| Tra cứu cú pháp UML 2.5.1 | `diagrams/uml-25-guide.md` |

## Chuyên đề kỹ thuật và an ninh

| Khi nào | Đọc |
|---|---|
| Clean Architecture, DDD, mẫu thiết kế GoF | `ky-thuat/clean-architecture-and-ddd.md` |
| Kubernetes: kiến trúc, manifest production (chưa xác nhận dự án dùng) | `ky-thuat/kubernetes-architecture-and-manifests.md` |
| Kiểm thử E2E & Load Testing: Playwright và Grafana K6 | `ky-thuat/playwright-and-k6-testing.md` |
| Chuẩn Commit, API & Backstage: Conventional Commits, OpenAPI 3.0, Backstage | `ky-thuat/openapi-commits-and-backstage.md` |
| Tối ưu PostgreSQL, chỉ mục, JPA/Hibernate thực hành | `ky-thuat/sql-postgresql-and-jpa-hibernate.md` |
| PostgreSQL Partitioning, tối ưu hóa hiệu năng & Keyset Pagination | `ky-thuat/postgresql-partitioning-and-performance.md` |
| Redis Architecture Patterns & Enterprise Application Patterns (Martin Fowler) | `ky-thuat/redis-patterns-and-enterprise-architecture.md` |
| Clean Code, Refactoring & Google Engineering Practices | `ky-thuat/clean-code-and-refactoring-guide.md` |
| Chi tiết 23 GoF Design Patterns & Nguyên lý SOLID / GRASP | `ky-thuat/gof-design-patterns-and-solid.md` |
| Tối ưu Big-O, cấu trúc dữ liệu & Quản trị bộ nhớ JVM (Java 21) | `ky-thuat/big-o-and-jvm-performance-tuning.md` |
| Enterprise Integration Patterns (EIP) & Microservices Patterns (Saga, Outbox) | `ky-thuat/enterprise-integration-and-microservices-patterns.md` |
| SonarQube Quality Gates, HashiCorp Vault & Terraform (IaC) | `ky-thuat/sonarqube-vault-and-terraform.md` |
| Hệ thống phân tán, mô hình lưu trữ & Quorum Consensus (DDIA) | `ky-thuat/distributed-systems-and-ddia.md` |
| Apache Kafka, Apache Spark & Apache Iceberg Data Lakehouse | `ky-thuat/kafka-spark-and-iceberg-lakehouse.md` |
| Model Context Protocol (MCP) & BDD Testing với Cucumber | `ky-thuat/mcp-and-bdd-testing.md` |
| JUnit 5, Mockito, Testcontainers & Frontend Jest TDD | `ky-thuat/junit5-mockito-testcontainers-and-jest.md` |
| SecOps, bảo mật thanh toán PCI-DSS, Token Bucket rate limit, thu hồi token OAuth2 Bloom Filter | `ky-thuat/secops-fintech-security.md` |
| Observability, SRE, OpenTelemetry W3C TraceContext, PromQL P99, K8s Probes & Graceful Shutdown | `ky-thuat/observability-sre-production.md` |
| Frontend hiện đại Next.js App Router RSC, Streaming Suspense, TanStack Query optimistic, Zustand | `ky-thuat/modern-frontend-architecture.md` |
| PCI-DSS v4.0, Tokenization & Kiến trúc PAN Vaulting | `ky-thuat/fintech-pci-dss-tokenization.md` |
| Thuật toán Rate Limiting phân tán Redis Lua Scripts | `ky-thuat/redis-rate-limiting-algorithms.md` |
| Thu hồi token OAuth2/OIDC JWT Blacklisting Redis Bloom Filter | `ky-thuat/oauth2-token-revocation-bloom-filter.md` |
| OpenTelemetry (OTel), chuẩn W3C TraceContext & Distributed Tracing | `ky-thuat/opentelemetry-distributed-tracing.md` |
| Google SRE: định lượng SLI, thiết lập SLO & quản trị Error Budget | `ky-thuat/sre-sli-slo-error-budget.md` |
| Kubernetes Probes & Graceful Shutdown không downtime | `ky-thuat/k8s-probes-graceful-shutdown.md` |
| Next.js App Router, React Server Components (RSC) & Streaming SSR | `ky-thuat/nextjs-app-router-rsc-streaming.md` |
| Quản lý trạng thái: TanStack Query v5 Optimistic Updates & Zustand Slices | `ky-thuat/state-management-tanstack-zustand.md` |
| Khả năng chống chịu lỗi: Circuit Breaker (Resilience4j), Bulkhead & Retry Jitter | `ky-thuat/resilience4j-fault-tolerance.md` |
| Kỹ thuật AI/LLM: Hybrid Search RAG, RRF Reranking & Guardrails an toàn | `ky-thuat/ai-rag-hybrid-search-guardrails.md` |
| Giao dịch phân tán: Transactional Outbox Pattern & Debezium CDC | `ky-thuat/transactional-outbox-and-cdc.md` |
| Kiến trúc tích hợp bất đồng bộ, Worker Auto-Scaler & Chống Deadlock Concurrency | `ky-thuat/async-event-driven-worker-and-concurrency.md` |
| Chọn công nghệ, xem công nghệ đã duyệt | `tech-radar.md` |
| Đổi schema không gián đoạn (expand-contract) | `zero-downtime-migrations.md` |
| Frontend: RSC, store, compound component | `frontend-patterns.md` |
| Viết HTML, form, a11y | `frontend/html-a11y.md` |
| Viết CSS, Tailwind 3/4 | `frontend/css-tailwind.md` |
| Viết JS/TS, React 19, TanStack Query 5 | `frontend/js-ts-react.md` |
| Hạ tầng đám mây | `cloud-recipes.md` |
| Kiểm toán bảo mật, lệnh nguy hiểm | `cso-security-framework.md` |
| Kiểm thử ứng dụng AI/LLM | `llm-redteam-taxonomy.md` |
| Viết tài liệu kỹ thuật cho con người (Diátaxis, Grounding, `humanizer`, `Cite-or-Abstain`) | `quy-trinh/human-technical-writing.md` |
| Vòng đời tri thức & tự học 2 tầng chống rác (Inbox → Project Memory → Core/PRP → Superseded) | `quy-trinh/knowledge-lifecycle-and-self-learning.md` |
| Luật review theo ngôn ngữ hoặc loại file | `review-rules/` (`default.md` nếu không có file khớp) |

## Tham chiếu

| Khi nào | Đọc |
|---|---|
| Thuật ngữ của khung (task, card, vai trò...) | `glossary.md` |
| Dùng `scripts/verify.py` và `proof-check.py` | `verification-cli-runbook.md` |
| Kỹ năng đã duyệt, vai trò nào dùng | `skills.md` |
| Bài nghiên cứu nền (Graphify, Lauren Tan, Harness²: tự cải tiến harness) | `research/` |

## Khi hai nguồn mâu thuẫn

Áp dụng `agents/protocols/source-precedence.md`. Vì các file từ gdt bổ sung cho protocol chứ không thay thế, nếu một file ở đây trái `protocols/` thì theo protocol.

## Đã đối chiếu và không đưa vào

Khung đã có nội dung tương đương, nên không chép từ gdt-workspace (bản gốc vẫn ở `.ai-rules/` của gdt):

| Chủ đề | Khung đã có |
|---|---|
| Git, nhánh, commit, MR | `protocols/git-rules.md` |
| Kiểm thử, happy path, ISTQB | `protocols/test-cases.md`, `roles/qa.md` |
| Phản biện đề bài, 3 phương án | `protocols/challenger.md` |
| Quy trình, cổng, chia task | `protocols/task-loop.md`, `protocols/full-workflow.md`, `AGENTS.md` mục 2 và 16 |
| Quy ước code Java | `stacks/java.md` |

Cũng không đưa vì riêng công cụ hoặc dự án của gdt: quy trình TestLink/Mantis, mẫu Excel Copilot, hướng dẫn lệnh draw.io (chạy bằng script ở gốc workspace gdt), domain accounting/J&T, quy định gọi giữa service, SRS và bug của từng chức năng. Chưa xét: `doc/quy-trinh/` (149 file), công cụ vẽ sơ đồ trong `scripts/` ở gốc gdt.
