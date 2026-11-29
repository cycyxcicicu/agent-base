---
id: Design:cong-ty-so-sanh-cong-cu-kiem-thu
kind: Design
title: So sánh công cụ quản lý kiểm thử và bảng chấm điểm
owner_role: qa
keywords: so sánh công cụ quản lý kiểm thử jira xray testrail tfs azure devops redmine test management tool chấm điểm
summary: Bảng so sánh định lượng 8 tiêu chí giữa Jira với Xray, TFS với Azure DevOps, TestRail và Redmine kèm plugin; khuyến nghị theo quy mô đội và năng lực vận hành; ghi chú quyền AWS SAM.
version: 1
relations:
  - type: related_to
    target: Design:cong-ty-kiem-thu-tdd-atdd
---

# So sánh công cụ quản lý kiểm thử và bảng chấm điểm

> **Loại: tham khảo.** Rút từ tài liệu công ty bằng cách đọc từng trang/slide/sheet, chỉ ghi điều tài liệu nói; chỗ chưa chắc ở mục 5. Ngày rút: 2026-11-28.
> Bản trích đầy đủ nguyên văn nằm ở thư mục phân tích của dự án (`ket-qua/S09/`); file này chỉ giữ phần tra cứu nhanh.
> Nguồn: Test_Management_Tools_Full_Comparison.xlsx

## 1. Quy tắc, quy trình, tiêu chuẩn

### sheet 1_Compared_Options phần 1/1
- Quy tắc chọn Jira + Xray cho đội ngũ nhỏ (≤10 người): Phù hợp nhất khi số lượng người dùng ≤10 vì Jira Cloud được miễn phí và license Xray chỉ US$10/tháng; chi phí sẽ tăng rất mạnh theo từng tier khi vượt quá 10 người dùng — "Suitable for small teams (≤10) since Jira is free and Xray only costs US$10/month, keeping the total cost low. However, as the number of users increases, the price rises significantly." — (sheet 1_Compared_Options, ô A30)
- Quy tắc chọn Redmine + Plugins theo năng lực vận hành nội bộ: Là phương án tiết kiệm nhất khi tổ chức có sẵn đội ngũ IT tự host và quản trị server; cần cân nhắc chi phí mua plugin thương mại và công sức tích hợp/bảo trì — "Cheapest option if you have an IT team to manage the server, though commercial plugins can be expensive. Flexible for customization." — (sheet 1_Compared_Options, ô A30)
- Quy tắc chọn TestRail cho đội ngũ QA chuyên biệt: Rất mạnh về nghiệp vụ quản lý test case, test run và báo cáo chuyên sâu kiểm thử, thích hợp cho QA team chuyên nghiệp nhưng chi phí bản quyền khá cao — "Specialized in test management, strong in test cases & reporting, but the price is quite high. Best suited for professional QA teams." — (sheet 1_Compared_Options, ô A30)
- Quy tắc chọn Azure DevOps theo hệ sinh thái: Tối ưu cho các công ty đã nằm trong hệ sinh thái Microsoft nhờ tích hợp sẵn Boards, Repos, Pipelines và 5 user Basic miễn phí; tuy nhiên nếu cần tính năng Test Plans thì chi phí bản quyền rất cao (US$52/user/tháng) — "Advantage of 5 free users + CI/CD, but if Test Plans are needed, the fee is high (US$52/user/month). Suitable for companies already within the Microsoft ecosystem." — (sheet 1_Compared_Options, ô A30)
- Tiêu chuẩn bộ tiêu chí so sánh công cụ quản lý kiểm thử (7 tiêu chí cốt lõi): (1) Feature completeness, (2) CI/CD, Git, Automation integration, (3) Flexibility / Customization, (4) Interface & UX / ease of use, (5) Scalability & performance, (6) Support & community, (7) Reporting & dashboards — (sheet 1_Compared_Options, ô A10:A17)
- Tiêu chuẩn phân tích cơ cấu chi phí TCO: Phải đánh giá tách biệt 2 cấu phần Free (giới hạn số người dùng, tính năng, tài nguyên build, thời gian dùng thử) và Paid (giá license theo user/tháng/năm, chi phí plugin mở rộng, chi phí máy chủ và vận hành on-premises) — (sheet 1_Compared_Options, ô A19:C25)

### sheet Sheet1 phần 1/1
- Tiêu chuẩn ma trận đánh giá định lượng 8 tiêu chí cốt lõi: Sử dụng thang điểm số từ 1.0 đến 10.0 để đánh giá 4 giải pháp trên 8 tiêu chí: (1) Feature completeness, (2) CI/CD, Git integration, (3) Flexibility / Customization, (4) Interface & UX, (5) Cost & TCO, (6) Scalability & performance, (7) Support & community, (8) Reporting & dashboards — (sheet Sheet1, ô B3:B10)
- Xếp hạng năng lực tổng hợp (Average score):
  1. `Jira + Xray`: Đứng đầu với điểm trung bình 8.4 (ô C11).
  2. `TFS / Azure DevOps`: Xếp thứ hai với điểm trung bình 7.875 (công thức `=SUM(F3:F10)/8`, ô F11).
  3. `TestRail`: Xếp thứ ba với điểm trung bình 7.8 (ô E11).
  4. `Redmine + plugins`: Xếp cuối với điểm trung bình 5.875 (công thức `=SUM(D3:D10)/8`, ô D11) — (sheet Sheet1, ô B11:F11)
- Tiêu chuẩn đánh giá chi phí tối ưu (Cost & TCO): Redmine + plugins đạt điểm số cao nhất (9.0/10), vượt trội hoàn toàn so với Jira + Xray (6.0), TestRail (6.0) và TFS / Azure DevOps (5.0) — (sheet Sheet1, ô B7:F7)
- Tiêu chuẩn đánh giá trải nghiệm người dùng (Interface & UX): TestRail dẫn đầu với 9.0 điểm, Jira + Xray đạt 8.0 điểm, trong khi TFS / Azure DevOps chỉ đạt 5.0 điểm và Redmine + plugins thấp nhất với 4.0 điểm — (sheet Sheet1, ô B6:F6)
- Tiêu chuẩn tích hợp CI/CD và Git: Cả Jira + Xray và TFS / Azure DevOps đều đạt điểm xuất sắc 9.0, TestRail đạt 7.0, Redmine + plugins chỉ đạt 5.0 — (sheet Sheet1, ô B4:F4)
- Tiêu chuẩn báo cáo & dashboard (Reporting & dashboards): TestRail và TFS / Azure DevOps dẫn đầu với điểm tối đa 9.0, Jira + Xray theo sát với 8.0, Redmine + plugins thấp nhất với 5.0 — (sheet Sheet1, ô B10:F10)

### sheet Sheet2 phần 1/1
- Quy tắc bắt buộc quyền CloudFormation cho lệnh `sam deploy`: AWS SAM CLI sử dụng CloudFormation ở tầng dưới để quản lý Stacks và Changesets; do đó `AWSCloudFormationFullAccess` là quyền bắt buộc phải có để quá trình deploy vận hành — "Cấp quyền đầy đủ (CRUD) để quản lý các Stacksvà Changesets. BẮT BUỘC để sam deploy hoạt động, vì SAM CLI sử dụng CloudFormation để triển khai tài nguyên của bạn." — (sheet Sheet2, ô D3)
- Quy tắc quản lý rủi ro đối với `IAMFullAccess`: Quyền này cấp CRUD toàn bộ tài nguyên IAM, giải quyết các lỗi triển khai như `iam:CreateRole`, `iam:PassRole`, `iam:TagRole` khi tạo IAM Role cho Lambda Function và Step Function, nhưng bị đánh giá là "RẤT QUAN TRỌNG VÀ RỦI RO", cần kiểm soát chặt chẽ — "Cấp quyền đầy đủ (CRUD) để quản lý tất cả các tài nguyên IAM. RẤT QUAN TRỌNG VÀ RỦI RO trong ngữ cảnh triển khai SAM, vì nó cho phép người dùng tạo và quản lý các IAM Rolecần thiết cho Lambda Function và Step Function (khắc phục các lỗi iam:CreateRole, iam:PassRole, iam:TagRole đã gặp)." — (sheet Sheet2, ô D2)
- Tiêu chuẩn quyền tài nguyên S3 trong quy trình SAM: `AmazonS3FullAccess` là quyền cần thiết cho user deploy nhằm thực hiện 2 mục đích: (1) Tải gói mã nguồn code lên S3 bucket trung gian trước khi tạo Lambda, và (2) Quản lý bucket chỉ định qua tham số `--s3-bucket` — "CẦN THIẾT vì SAM cần quyền: 1) Tải mã nguồn (code) của bạn lên một S3 Bucket trung gian trước khi triển khai Lambda. 2) Quản lý Bucket mà bạn chỉ định (--s3-bucket)." — (sheet Sheet2, ô D5)
- Quy tắc phân biệt quyền của Người triển khai (Deployer User) và Quyền thực thi của dịch vụ (Lambda Execution Role): `AWSLambdaExecute` không cấp cho tài khoản người dùng triển khai, mà đính kèm vào Execution Role của Lambda để cấp quyền ghi log vào CloudWatch và đọc/ghi DynamoDB, S3 khi hàm thực thi — "Policy này không cần cho người dùng triển khai, nhưng cần cho Role thực thi của Lambda." — (sheet Sheet2, ô D6)
- Tiêu chuẩn tinh gọn quyền hạn (Principle of Least Privilege): Loại bỏ các policy không phục vụ mục tiêu triển khai serverless cơ bản:
  - `AmazonS3ObjectLambdaExecutionRolePolicy`: Chỉ dùng cho S3 Object Lambda, không liên quan đến triển khai cơ bản — (sheet Sheet2, ô D7)
  - `AmazonS3TablesFullAccess`: Dành cho AWS Glue / Lake Formation, không liên quan triển khai hiện tại — (sheet Sheet2, ô D8)
  - `AWSCodeDeployRoleForCloudFormation`: Chỉ cần thiết khi cấu hình triển khai an toàn / Blue-Green Deployment qua CodeDeploy — (sheet Sheet2, ô D9)
  - `AWSDeepRacerCloudFormationAccessPolicy`: Hoàn toàn không liên quan, không được cấp — (sheet Sheet2, ô D10)

### sheet 2_Criteria_Comparison phần 1/1
- Tiêu chuẩn đánh giá tính hoàn chỉnh tính năng (Feature completeness):
  - `Jira + Xray`: Rất tốt; hỗ trợ truy vết 2 chiều giữa requirement–test–defect, test suites, test plans, tích hợp tự động hóa và báo cáo mạnh mẽ — "Very good: Xray supports requirement–test–defect traceability, test suites, test plans, automation integration, and strong reporting." — (sheet 2_Criteria_Comparison, ô B2)
  - `TFS / Azure DevOps`: Toàn diện nhất về vòng đời phần mềm khi gom requirements, user stories, bugs, test, CI/CD trên cùng một hệ sinh thái — "Comprehensive: requirements / user stories / bugs / test / CI/CD all within the same ecosystem; strong integration with Git, Pipelines, and Repos." — (sheet 2_Criteria_Comparison, ô E2)
  - `TestRail`: Chuyên sâu tuyệt đối cho chuyên môn kiểm thử (QA/testing) về quản lý test case, test run, báo cáo và truy vết — "Very strong for test case/run/reporting management and traceability; designed specifically for QA/testing." — (sheet 2_Criteria_Comparison, ô D2)
  - `Redmine + plugins`: Có thể đạt mức gần hoàn chỉnh nhờ khả năng tùy biến cao, nhưng tính đồng nhất phụ thuộc vào độ ổn định của các plugin riêng lẻ — "Highly customizable; if plugins are stable, it can be almost complete, but plugins may not be as consistent as specialized tools." — (sheet 2_Criteria_Comparison, ô C2)
- Tiêu chuẩn tích hợp CI/CD, Git và Automation:
  - `Azure DevOps`: Rất mạnh và thiết lập liền mạch nhất do toàn bộ Git repos, test plans và pipelines nằm chung bộ sản phẩm — "Very strong; CI/CD, Git repos, test plans + pipelines are all in the suite; setup is more seamless." — (sheet 2_Criteria_Comparison, ô E3)
  - `Jira + Xray`: Xuất sắc khi kết hợp Jira, Xray, plugin automation và Git — "Excellent when using Jira + Xray + automation plugins + Git." — (sheet 2_Criteria_Comparison, ô B3)
  - `TestRail`: Tích hợp tốt với defect tracker và automation framework, nhưng luồng CI/CD và workflow không toàn diện bằng Azure DevOps — "Good integration with defect trackers and automation frameworks; but CI/CD + workflow may not be as comprehensive as Azure DevOps." — (sheet 2_Criteria_Comparison, ô D3)
  - `Redmine + plugins`: Phụ thuộc nhiều vào plugin và độ phức tạp cấu hình, đòi hỏi nỗ lực tích hợp lớn — "Depends on plugins and complexity of setup, may require significant effort to integrate." — (sheet 2_Criteria_Comparison, ô C3)
- Tiêu chuẩn đánh giá độ linh hoạt và khả năng tùy biến (Flexibility / Customization):
  - `Redmine + plugins`: Rất cao (Very high) do mã nguồn mở, cho phép can thiệp code và viết thêm plugin, nhưng đòi hỏi kỹ năng lập trình hoặc cấu hình phức tạp — "Very high: open source, plugins can be modified or added; however, may require coding or complex configuration." — (sheet 2_Criteria_Comparison, ô C4)
  - `Jira + Xray`: Mức cao (High), cho phép tùy biến linh hoạt workflow, custom fields, permissions và dashboards mà không cần can thiệp mã nguồn — "High: Jira + Xray allows workflow customization, custom fields, permissions, dashboards." — (sheet 2_Criteria_Comparison, ô B4)
  - `Azure DevOps`: Mức trung bình - cao (Medium–high), do Microsoft đã chuẩn hóa nhiều thành phần; tùy biến được nhưng bị hạn chế nếu cần thay đổi sâu hệ thống — "Medium–high: Microsoft has standardized much; customization possible but limited if deep changes to the system are required." — (sheet 2_Criteria_Comparison, ô E4)
  - `TestRail`: Kém linh hoạt hơn Jira trong tùy biến workflow, giao diện người dùng và hệ thống phân quyền chi tiết — "Less flexible than Jira in workflow customization, UI, or detailed permissions." — (sheet 2_Criteria_Comparison, ô D4)
- Tiêu chuẩn trải nghiệm người dùng và tính dễ sử dụng (Interface & UX / ease of use):
  - `TestRail`: Giao diện thân thiện hàng đầu, thiết kế trực quan và định hướng riêng cho tester — "User-friendly interface for testers; intuitive and test-focused." — (sheet 2_Criteria_Comparison, ô D5)
  - `Jira + Xray`: Tốt; giao diện Jira quen thuộc được công nhận rộng rãi, Xray tương đối dễ sử dụng — "Good: Jira’s UX is well recognized, Xray is also relatively easy to use." — (sheet 2_Criteria_Comparison, ô B5)
  - `Azure DevOps`: Giao diện cảm giác cồng kềnh khi mới thiết lập, nhưng sẽ dễ dùng hơn khi đã quen hệ sinh thái — "Microsoft/Azure interface can feel bulky at first setup; once familiar with the ecosystem, it is easier to use." — (sheet 2_Criteria_Comparison, ô E5)
  - `Redmine + plugins`: Kém trau chuốt hơn so với các công cụ trả phí hiện đại; giao diện giữa các plugin có thể không đồng nhất — "Usually less polished compared to modern paid tools; plugin UIs may be inconsistent." — (sheet 2_Criteria_Comparison, ô C5)
- Tiêu chuẩn đánh giá tổng chi phí sở hữu (Cost & TCO):
  - `Redmine + plugins`: Chi phí ban đầu thấp hơn nếu dùng plugin miễn phí/rẻ, nhưng chi phí bảo trì/phát triển plugin + hạ tầng server + hỗ trợ kỹ thuật sẽ tăng cao nếu yêu cầu độ ổn định dài hạn — "Lower if using free/low-cost plugins; but development/maintenance of plugins + server + support costs can rise if long-term stability is needed." — (sheet 2_Criteria_Comparison, ô C6)
  - `Jira + Xray`: Trung bình - cao; tính tiền theo từng user cho cả license Jira và Xray, phát sinh thêm chi phí plugin mở rộng và đào tạo — "Medium–high: requires Jira license (per user), Xray license, possibly additional plugin/add-on costs, training expenses." — (sheet 2_Criteria_Comparison, ô B6)
  - `Azure DevOps`: Có thể rất cao nếu sử dụng module Test Plans hoặc triển khai bản Server on-premises cần chi phí máy chủ và bảo trì; giải pháp Cloud linh hoạt hơn — "Can be high, especially if Test Plans are used, with many users, or on-premises Server edition requiring server + maintenance. Cloud service can be more flexible." — (sheet 2_Criteria_Comparison, ô E6)
  - `TestRail`: Khá cao khi số lượng người dùng lớn; đòi hỏi chi phí cho quản lý phiên bản, kiểm toán (auditing), SSO và triển khai on-premises — "Fairly high when many users are involved; requires version control, auditing, SSO, on-premises deployment." — (sheet 2_Criteria_Comparison, ô D6)
- Tiêu chuẩn khả năng mở rộng quy mô và hiệu năng (Scalability & performance):
  - `Azure DevOps`: Rất tốt cho môi trường doanh nghiệp quy mô lớn (enterprises); bản Cloud tối ưu hóa tốt; bản on-premises phụ thuộc năng lực phần cứng và mạng — "Very good for enterprises; designed by Microsoft to scale; cloud service optimized; on-premises may face limits if hardware/networking are insufficient." — (sheet 2_Criteria_Comparison, ô E7)
  - `TestRail`: Thiết kế chuyên biệt cho kiểm thử quy mô lớn; phiên bản Enterprise hỗ trợ scale rất tốt — "Designed for large-scale testing; Enterprise edition supports scaling well." — (sheet 2_Criteria_Comparison, ô D7)
  - `Jira + Xray`: Rất tốt nếu cấu hình chuẩn xác và cấp đủ tài nguyên máy chủ mạnh; đã được kiểm chứng ở nhiều tổ chức lớn — "Very good if configured correctly & with strong server resources; proven in many large organizations." — (sheet 2_Criteria_Comparison, ô B7)
  - `Redmine + plugins`: Bị giới hạn bởi kiến trúc plugin; khi số lượng dự án/test case cực lớn dễ gặp vấn đề hiệu năng, cần tối ưu hóa máy chủ và plugin — "Limited by plugins: with very large numbers of test cases/projects, performance may be an issue; requires plugin/server optimization." — (sheet 2_Criteria_Comparison, ô C7)
- Tiêu chuẩn dịch vụ hỗ trợ và cộng đồng (Support & community):
  - `Azure DevOps`: Dịch vụ hỗ trợ rất mạnh từ Microsoft, tài liệu hướng dẫn phong phú, cộng đồng lớn, cam kết SLA cao cho khách hàng doanh nghiệp — "Microsoft support is very strong; large community; extensive documentation and guides; often high SLA for enterprise customers." — (sheet 2_Criteria_Comparison, ô E8)
  - `Jira + Xray`: Hỗ trợ chính hãng mạnh mẽ từ Atlassian + Xray, cộng đồng người dùng toàn cầu khổng lồ — "Strong: Atlassian + Xray offer support; large community." — (sheet 2_Criteria_Comparison, ô B8)
  - `TestRail`: Hỗ trợ vững chắc từ hãng phát triển (vendor), bản cập nhật phát hành thường xuyên — "Vendor support is solid and updated frequently." — (sheet 2_Criteria_Comparison, ô D8)
  - `Redmine + plugins`: Phụ thuộc chủ yếu vào tác giả các plugin bên thứ ba; một số plugin có thể ít hoặc chậm cập nhật — "Community depends heavily on plugin authors; some plugins may be less frequently updated." — (sheet 2_Criteria_Comparison, ô C8)
- Tiêu chuẩn báo cáo và dashboard quản lý kiểm thử (Reporting & dashboards):
  - `TestRail`: Xuất sắc (Excellent); tập trung chuyên sâu cho báo cáo QA: trạng thái test case/test run, độ bao phủ yêu cầu (requirement coverage), liên kết lỗi (defect linkage), tiến độ thực hiện; giao diện dashboard sạch và hỗ trợ xuất Excel/PDF — "Excellent: focused on QA reporting—test case/run status, requirement coverage, defect linkage, progress reports; clean dashboards and exports (Excel/PDF)." — (sheet 2_Criteria_Comparison, ô D9)
  - `Azure DevOps`: Rất mạnh; dashboard tích hợp kết quả kiểm thử, chỉ số CI/CD pipeline, độ bao phủ mã nguồn (code coverage), xu hướng lỗi; widget tùy biến; tích hợp sâu với Power BI để phân tích nâng cao — "Very strong: integrated dashboards with test results, pipeline metrics, code coverage, defect trends; customizable widgets; can integrate with Power BI for advanced analytics." — (sheet 2_Criteria_Comparison, ô E9)
  - `Jira + Xray`: Mạnh; có sẵn dashboard, gadgets, requirement coverage, traceability, execution status, defect trends; xuất ra PDF/Excel/Word qua add-on (Xporter); tùy biến báo cáo qua bộ lọc JQL — "Strong: built-in dashboards, gadgets, requirement coverage, traceability, execution status, defect trends; export to PDF/Excel/Word with add-ons (e.g., Xporter)." — (sheet 2_Criteria_Comparison, ô B9)
  - `Redmine + plugins`: Cơ bản; phụ thuộc tính năng của plugin; hỗ trợ xuất Excel/CSV/PDF; năng lực trực quan hóa hạn chế; đòi hỏi lập trình script hoặc cấu hình phức tạp khi cần báo cáo xu hướng nâng cao — "Basic: depends on plugin capabilities; may export to Excel/CSV/PDF; limited visualization; more scripting/config required for advanced or trend reports." — (sheet 2_Criteria_Comparison, ô C9)

### sheet 3_Scoring phần 1/1
- Cấu trúc tiêu chuẩn đánh giá công cụ quản lý kiểm thử — Đánh giá định lượng trên 8 tiêu chí thành phần và 1 dòng tổng kết điểm trung bình: Feature completeness, CI/CD, Git integration, Flexibility / Customization, Interface & UX, Cost & TCO, Scalability & performance, Support & community, Reporting & dashboards, Average score — (sheet 3_Scoring, ô A1:A10)
- Thang điểm chuẩn hóa — Thang điểm định lượng từ 5.0 đến 10.0, thể hiện dưới dạng số thực làm tròn 1 chữ số thập phân — (sheet 3_Scoring, ô B2:E10)
- TFS / Azure DevOps đạt điểm trung bình cao nhất (8.5/10) — Average score: 8.5; đạt điểm tuyệt đối ở CI/CD, Git integration (10.0), đạt 9.0 ở Feature completeness, Scalability & performance, Support & community, Reporting & dashboards; hai tiêu chí thấp hơn là Interface & UX (7.0) và Cost & TCO (7.0) — (sheet 3_Scoring, ô E2:E10)
- Jira + Xray đạt điểm trung bình cao thứ hai (8.4/10) — Average score: 8.4; có thế mạnh vượt trội đồng đều ở Feature completeness (9.0), CI/CD, Git integration (9.0), Flexibility / Customization (9.0), Scalability & performance (9.0), Support & community (9.0); điểm thấp nhất ở Cost & TCO (6.0) — (sheet 3_Scoring, ô B2:B10)
- TestRail đạt điểm trung bình thứ ba (7.8/10) — Average score: 7.8; có ưu thế mạnh nhất ở Interface & UX (9.0) và Reporting & dashboards (9.0); điểm hạn chế ở Cost & TCO (6.0), CI/CD, Git integration (7.0), Flexibility / Customization (7.0) — (sheet 3_Scoring, ô D2:D10)
- Redmine + plugins xếp cuối cùng với điểm trung bình thấp nhất (6.8/10) — Average score: 6.8; điểm cao nhất là Cost & TCO (9.0) và Flexibility / Customization (9.0); các tiêu chí còn lại ở mức thấp gồm Reporting & dashboards (5.0), CI/CD, Git integration (6.0), Interface & UX (6.0), Scalability & performance (6.0), Support & community (6.0) — (sheet 3_Scoring, ô C2:C10)
- Giải pháp đạt điểm tuyệt đối 10.0 — Tiêu chí CI/CD, Git integration ghi nhận mức điểm 10.0 dành cho TFS / Azure DevOps nhờ tính năng tích hợp sẵn trong cùng hệ sinh thái — (sheet 3_Scoring, ô E3)
- Giải pháp tối ưu nhất về chi phí sở hữu (Cost & TCO) — Redmine + plugins đạt điểm cao nhất 9.0 nhờ mô hình mã nguồn mở, vượt trội so với TFS / Azure DevOps (7.0), Jira + Xray (6.0) và TestRail (6.0) — (sheet 3_Scoring, ô B6:E6)
- Điểm đánh giá thấp nhất trong toàn bộ ma trận — Tiêu chí Reporting & dashboards của Redmine + plugins đạt 5.0 — (sheet 3_Scoring, ô C9)
- Quy tắc tính điểm Average score — Điểm số tổng kết là trung bình cộng số học đơn thuần của 8 tiêu chí thành phần (không tính trọng số riêng): Jira + Xray = (9+9+9+8+6+9+9+8)/8 = 8.375 (làm tròn 8.4); Redmine + plugins = (7+6+9+6+9+6+6+5)/8 = 6.75 (làm tròn 6.8); TestRail = (8+7+7+9+6+8+8+9)/8 = 7.75 (làm tròn 7.8); TFS / Azure DevOps = (9+10+8+7+7+9+9+9)/8 = 8.5 — (sheet 3_Scoring, ô A10:E10)

### hình của sheet 1_Compared_Options (1-1)
- Quy tắc lượng hóa kết quả so sánh định tính thành ma trận điểm số: Toàn bộ các phân tích định tính tại sheet `1_Compared_Options` được tổng hợp và biểu diễn trực quan cô đọng bằng một bảng điểm số từ 1 đến 10 gắn kèm ngay trong sheet dưới dạng ảnh chụp ma trận điểm số — "Criteria... Average score" — (sheet 1_Compared_Options, hình nhúng 1-1 `1_Compared_Options_01.png`).
- Tiêu chuẩn bộ 8 tiêu chí đánh giá công cụ quản lý kiểm thử:
  1. `Feature completeness` (tính đầy đủ tính năng)
  2. `CI/CD, Git integration` (tích hợp CI/CD và Git)
  3. `Flexibility / Customization` (độ linh hoạt và tùy biến)
  4. `Interface & UX` (giao diện và trải nghiệm người dùng)
  5. `Cost & TCO` (chi phí và tổng chi phí sở hữu)
  6. `Scalability & performance` (khả năng mở rộng và hiệu năng)
  7. `Support & community` (hỗ trợ và cộng đồng)
  8. `Reporting & dashboards` (báo cáo và bảng tin tổng quan) — (sheet 1_Compared_Options, hình nhúng 1-1 `1_Compared_Options_01.png`).
- Tiêu chuẩn xếp hạng tổng thể dựa trên điểm trung bình (Average score):
  1. `Jira + Xray`: Đạt 8.4 điểm — đứng đầu về năng lực tổng thể nhờ điểm số đồng đều và cao ở hầu hết các tiêu chí kỹ thuật (7/8 tiêu chí đạt điểm 8–9), điểm yếu duy nhất là Cost & TCO (6 điểm) — (sheet 1_Compared_Options, hình nhúng 1-1 `1_Compared_Options_01.png`).
  2. `TFS / Azure DevOps`: Đạt 7.875 điểm — xếp thứ hai, rất mạnh về tính năng, CI/CD, scalability, support và reporting (đều đạt 9 điểm tối đa), nhưng điểm trừ lớn ở Interface & UX (5 điểm) và Cost & TCO (5 điểm) — (sheet 1_Compared_Options, hình nhúng 1-1 `1_Compared_Options_01.png`).
  3. `TestRail`: Đạt 7.8 điểm — xếp thứ ba, nổi trội hàng đầu về Interface & UX (9 điểm) và Reporting & dashboards (9 điểm), nhưng yếu hơn về CI/CD/Git (7 điểm), Flexibility (7 điểm) và Cost & TCO (6 điểm) — (sheet 1_Compared_Options, hình nhúng 1-1 `1_Compared_Options_01.png`).
  4. `Redmine + plugins`: Đạt 5.875 điểm — xếp cuối cùng, có ưu thế vượt trội nhất về mặt Cost & TCO (9 điểm, cao nhất bảng), nhưng yếu thế rõ rệt ở Interface & UX (4 điểm), Feature completeness (5 điểm), CI/CD (5 điểm) và Reporting (5 điểm) — (sheet 1_Compared_Options, hình nhúng 1-1 `1_Compared_Options_01.png`).
- Quy tắc làm tròn số điểm trung bình: Điểm trung bình của Jira + Xray (8.375) được hiển thị làm tròn thành 8.4; TestRail (7.75) được hiển thị làm tròn thành 7.8; trong khi Redmine + plugins (5.875) và TFS / Azure DevOps (7.875) giữ nguyên 3 chữ số thập phân — (sheet 1_Compared_Options, hình nhúng 1-1 `1_Compared_Options_01.png`).

## 2. Biểu mẫu, cột, trường, ID

### sheet 1_Compared_Options phần 1/1
Sheet gồm 3 bảng biểu và 1 khối nhận xét, đều là dữ liệu nhập text tĩnh (không có công thức tính toán, không có dropdown/data validation, không có mã ID định danh):
1. Bảng "Compared Options" (A1:B6):
   - Cột A `Option` (ô A2): Ô nhập text chứa tên 4 phương án công cụ (`Jira + Xray`, `Redmine + plugin`, `TestRail`, `TFS / Azure DevOps (Test Plans)`).
   - Cột B `Main Components` (ô B2): Ô nhập text mô tả chi tiết các module/plugin cấu thành giải pháp.
2. Bảng "Compared advantage/disadvantage" (A9:E17):
   - Cột A `Criteria` (ô A10): Ô nhập text tên 7 tiêu chí so sánh.
   - Cột B `Jira + Xray` (ô B10): Ô nhập text phân tích điểm mạnh/yếu của Jira + Xray.
   - Cột C `Redmine + plugins` (ô C10): Ô nhập text phân tích điểm mạnh/yếu của Redmine + plugins.
   - Cột D `TestRail` (ô D10): Ô nhập text phân tích điểm mạnh/yếu của TestRail.
   - Cột E `TFS / Azure DevOps` (ô E10): Ô nhập text phân tích điểm mạnh/yếu của TFS / Azure DevOps.
3. Bảng "Compared COST" (A19:C25):
   - Cột A `Tool` (ô A21): Ô nhập text tên công cụ.
   - Cột B `Free` (ô B21): Ô nhập text chính sách bản miễn phí/dùng thử.
   - Cột C `Paid` (ô C21): Ô nhập text biểu giá bản quyền trả phí và chi phí hạ tầng.
4. Khối "Quick remarks" (A29:A30):
   - Ô A30: Ô nhập text dài chứa tóm tắt kết luận khuyến nghị cho từng công cụ.

### sheet Sheet1 phần 1/1
Bảng tính ma trận điểm số (Sheet1, vùng B2:F11):
- Cột B `Criteria` (ô B2:B11): Ô nhập text chứa tên 8 tiêu chí và nhãn tổng hợp `Average score`.
- Cột C `Jira + Xray`:
  - Ô C3:C10: Ô nhập số (float 1 chữ số thập phân, ví dụ: 9.0, 8.0, 6.0).
  - Ô C11: Ô nhập số tĩnh (`8.4`), không cài công thức tự động.
- Cột D `Redmine + plugins`:
  - Ô D3:D10: Ô nhập số (ví dụ: 5.0, 7.0, 4.0, 9.0, 6.0).
  - Ô D11: Ô chứa công thức `=SUM(D3:D10)/8`.
- Cột E `TestRail`:
  - Ô E3:E10: Ô nhập số (ví dụ: 8.0, 7.0, 9.0, 6.0).
  - Ô E11: Ô nhập số tĩnh (`7.8`), không cài công thức tự động.
- Cột F `TFS / Azure DevOps`:
  - Ô F3:F10: Ô nhập số (ví dụ: 9.0, 8.0, 5.0).
  - Ô F11: Ô chứa công thức `=SUM(F3:F10)/8`.
- Bảng không có dropdown/data validation, không có mã ID định danh, không có hyperlink.

### sheet Sheet2 phần 1/1
Bảng danh mục phân quyền (Sheet2, vùng A1:D10):
- Cột A `STT` (ô A1): Ô nhập số thứ tự từ `1.0` đến `9.0` (kiểu float).
- Cột B `Policy Name` (ô B1): Ô nhập text chứa tên chính sách quản lý của AWS (AWS Managed Policy Name). Giá trị thực tế: `IAMFullAccess`, `AWSCloudFormationFullAccess`, `AWSLambda_FullAccess`, `AmazonS3FullAccess`, `AWSLambdaExecute`, `AmazonS3ObjectLambdaExecutionRolePolicy`, `AmazonS3TablesFullAccess`, `AWSCodeDeployRoleForCloudFormation`, `AWSDeepRacerCloudFormationAccessPolicy`.
- Cột C `Loại Policy` (ô C1): Ô nhập text phân loại nhóm dịch vụ AWS. Giá trị thực tế: `IAM`, `CloudFormation`, `Lambda`, `S3`, `CodeDeploy`, `DeepRacer`.
- Cột D `Vai trò trong triển khai Lambda/Step Function (SAM/CloudFormation)` (ô D1): Ô nhập text diễn giải chi tiết vai trò, mức độ cần thiết, phạm vi áp dụng (User vs Execution Role) và cảnh báo rủi ro.
- Toàn bộ là ô nhập tay dữ liệu text/số, không có công thức, không có dropdown/data validation.

### sheet 2_Criteria_Comparison phần 1/1
Bảng so sánh tiêu chí (2_Criteria_Comparison, vùng A1:E9):
- Cột A `Criteria` (ô A1:A9): Ô nhập text chứa tên 8 tiêu chí cốt lõi (`Feature completeness`, `CI/CD, Git, Automation integration`, `Flexibility / Customization`, `Interface & UX / ease of use`, `Cost & TCO (total cost of ownership)`, `Scalability & performance`, `Support & community`, `Reporting & dashboards`).
- Cột B `Jira + Xray` (ô B1:B9): Ô nhập text nhận định năng lực của Jira + Xray theo từng tiêu chí.
- Cột C `Redmine + plugins` (ô C1:C9): Ô nhập text nhận định năng lực của Redmine + plugins theo từng tiêu chí.
- Cột D `TestRail` (ô D1:D9): Ô nhập text nhận định năng lực của TestRail theo từng tiêu chí.
- Cột E `TFS / Azure DevOps` (ô E1:E9): Ô nhập text nhận định năng lực của TFS / Azure DevOps theo từng tiêu chí.
- Sheet là bảng nhập liệu phân tích định tính thuần túy, không có công thức tính toán, không có dropdown/data validation, không có mã ID định danh.

### sheet 3_Scoring phần 1/1
- Bảng biểu: Sheet `3_Scoring`, trạng thái `hidden`, phạm vi bảng A1:E10.
  - Cột A (`Criteria`): Cột ô nhập văn bản, chứa nhãn tên tiêu chí đánh giá tại A2:A9 và nhãn tính điểm trung bình tại A10 (`Average score`).
  - Cột B (`Jira + Xray`): Cột điểm của tùy chọn Jira + Xray. Hàng B2:B9 là điểm thành phần (ô nhập số thực). Hàng B10 là điểm trung bình (`8.4`, giá trị trung bình cộng của B2:B9).
  - Cột C (`Redmine + plugins`): Cột điểm của tùy chọn Redmine + plugins. Hàng C2:C9 là điểm thành phần (ô nhập số thực). Hàng C10 là điểm trung bình (`6.8`, giá trị trung bình cộng của C2:C9).
  - Cột D (`TestRail`): Cột điểm của tùy chọn TestRail. Hàng D2:D9 là điểm thành phần (ô nhập số thực). Hàng D10 là điểm trung bình (`7.8`, giá trị trung bình cộng của D2:D9).
  - Cột E (`TFS / Azure DevOps`): Cột điểm của tùy chọn TFS / Azure DevOps. Hàng E2:E9 là điểm thành phần (ô nhập số thực). Hàng E10 là điểm trung bình (`8.5`, giá trị trung bình cộng của E2:E9).
- Dropdown / Data validation: Không có.
- Công thức: Hàng 10 (`Average score`) thể hiện giá trị trung bình cộng số học của các ô điểm từ hàng 2 đến hàng 9 của mỗi cột (công thức dạng `=AVERAGE(B2:B9)` hoặc tính sẵn và làm tròn đến 1 chữ số thập phân).
- Định dạng dữ liệu: Số thực có 1 chữ số sau dấu thập phân (ví dụ: `9.0`, `10.0`, `8.4`).

### hình của sheet 1_Compared_Options (1-1)
Bảng ma trận đánh giá trong hình ảnh:
- Cột 1 `Criteria`: Trường text chứa tên tiêu chí đánh giá và nhãn tổng kết `Average score`.
- Cột 2 `Jira + Xray`: Cột số điểm của Jira + Xray (các tiêu chí từ 6 đến 9, điểm trung bình 8.4).
- Cột 3 `Redmine + plugins`: Cột số điểm của Redmine + plugins (các tiêu chí từ 4 đến 9, điểm trung bình 5.875).
- Cột 4 `TestRail`: Cột số điểm của TestRail (các tiêu chí từ 6 đến 9, điểm trung bình 7.8; ô Support & community = 8 có viền active cell).
- Cột 5 `TFS / Azure DevOps`: Cột số điểm của TFS / Azure DevOps (các tiêu chí từ 5 đến 9, điểm trung bình 7.875).
- Mã định danh (ID): Không có mã ID trong bảng.

## 3. Liên kết với phần, sheet, mục khác

### sheet 1_Compared_Options phần 1/1
- Liên kết với sheet `Sheet1` (S09-c002): 7 tiêu chí so sánh ưu/nhược điểm tại bảng A10:E17 kết hợp với bảng Compared COST (A19:C25) được chuẩn hóa thành 8 tiêu chí chấm điểm số định lượng (từ B3:B10) trên thang điểm 10 tại Sheet1.
- Liên kết với sheet `2_Criteria_Comparison` (S09-c004): Bảng ưu/nhược điểm (A10:E17) có nội dung tương đồng với sheet ẩn 2_Criteria_Comparison, tuy nhiên sheet 2_Criteria_Comparison tích hợp trực tiếp tiêu chí `Cost & TCO (total cost of ownership)` vào cùng bảng tiêu chí thay vì tách bảng riêng.

### sheet Sheet1 phần 1/1
- Liên kết với sheet `1_Compared_Options` (S09-c001): 8 tiêu chí tại cột B (B3:B10) chính là sự lượng hóa bằng điểm số từ bảng phân tích định tính ưu/nhược điểm (A10:E17) và bảng phân tích chi phí (A19:C25).
- Liên kết với sheet `2_Criteria_Comparison` (S09-c004): 8 tiêu chí so sánh (A2:A9 của sheet 2_Criteria_Comparison) hoàn toàn tương ứng 1-1 với 8 tiêu chí được chấm điểm tại sheet này.

### sheet Sheet2 phần 1/1
- Liên kết nội bộ workbook: Sheet này nằm trong cùng workbook `Test_Management_Tools_Full_Comparison.xlsx`, nhưng nội dung hoàn toàn KHÔNG có mối liên hệ nghiệp vụ nào với các sheet so sánh công cụ kiểm thử (`1_Compared_Options`, `Sheet1`, `2_Criteria_Comparison`).
- Liên kết ngữ cảnh bên ngoài: Nội dung sheet phản ánh quy trình phân quyền hạ tầng đám mây AWS khi triển khai kiến trúc Serverless (AWS Lambda, AWS Step Functions) thông qua AWS SAM CLI và CloudFormation.

### sheet 2_Criteria_Comparison phần 1/1
- Liên kết với sheet `1_Compared_Options` (S09-c001):
  - Sheet `2_Criteria_Comparison` có cấu trúc và nội dung gần như tương đương với bảng "Compared advantage/disadvantage" (A9:E17 của sheet 1), nhưng có thêm dòng so sánh định tính `Cost & TCO (total cost of ownership)` (tại hàng 6) mà sheet 1 đã tách thành bảng riêng `Compared COST`.
  - Một số mô tả chi tiết hơn hoặc có độ lệch nhỏ về mức đánh giá so với sheet 1:
    - Redmine dòng Flexibility: sheet 1 đánh giá là `Medium`, trong khi sheet 2 đánh giá là `Very high`.
    - TFS / Azure DevOps dòng Flexibility: sheet 1 đánh giá là `Medium`, trong khi sheet 2 đánh giá là `Medium–high`.
    - TestRail dòng CI/CD: sheet 1 ghi "may not be so smoothly", sheet 2 ghi rõ ràng hơn "may not be as comprehensive as Azure DevOps".
- Liên kết với sheet `Sheet1` (S09-c002):
  - 8 tiêu chí từ A2 đến A9 tại sheet này chính là nguồn để thiết lập 8 tiêu chí cho bảng chấm điểm số định lượng từ B3 đến B10 tại Sheet1.

### sheet 3_Scoring phần 1/1
- Thuộc file: `/Users/ducnvh/Documents/gdt-workspace/doc/governance/standards/09-so-sanh-test-management-tools/goc/Test_Management_Tools_Full_Comparison.xlsx`.
- Liên kết với sheet `2_Criteria_Comparison` (nguồn `c004.md`): Cùng so sánh 4 giải pháp theo đúng 8 tiêu chí; sheet `2_Criteria_Comparison` chứa phân tích định tính (ưu/nhược điểm dạng text), còn sheet `3_Scoring` là kết quả lượng hóa thành điểm số định lượng tương ứng.
- Liên kết với sheet `1_Compared_Options` (nguồn `c001.md`): Bảng `Compared advantage/disadvantage` (A10:E18 của sheet 1) cung cấp mô tả chi tiết là căn cứ nền tảng cho việc chấm điểm trong sheet `3_Scoring`.
- Liên kết với sheet `Sheet1` (nguồn `c002.md`): Sheet `Sheet1` (ở trạng thái `visible`) chứa một ma trận chấm điểm tương tự tại vùng B2:F11, nhưng có sự khác biệt về số điểm ở một số tiêu chí (ví dụ: `Feature completeness` của Redmine + plugins tại Sheet1 là 5.0, trong khi tại `3_Scoring` là 7.0).

### hình của sheet 1_Compared_Options (1-1)
- Liên kết với sheet `1_Compared_Options` (văn bản S09-c001): Hình ảnh này là hình nhúng duy nhất (hình 1-1) trong sheet `1_Compared_Options`, giải quyết điểm chưa rõ tại mục 7 của S09-c001 (metadata ghi nhận `ảnh 1` nhưng phần chữ markdown không trích xuất được). Hình ảnh này đóng vai trò tóm lược bằng điểm số cho 4 phần văn bản phân tích (Compared Options, Compared advantage/disadvantage, Compared COST, Quick remarks).
- Liên kết với sheet `Sheet1` (S09-c002): Nội dung bảng trong hình ảnh này trùng khớp hoàn toàn về tiêu chí và số liệu với bảng tính tại sheet `Sheet1` (vùng B2:F11). Hình ảnh này chính là ảnh chụp màn hình trực tiếp từ bảng tính của sheet `Sheet1` (trong đó ô E9 - Support & community của TestRail đang được người dùng bấm chọn khi chụp ảnh màn hình).
- Liên kết với sheet `2_Criteria_Comparison` (S09-c004): 8 tiêu chí trong hình tương ứng với 8 tiêu chí được phân tích chi tiết tính năng tại sheet `2_Criteria_Comparison`.

## 4. Thuật ngữ và từ khóa đúng như tài liệu viết

- Compared Options, Main Components, Compared advantage/disadvantage, Criteria, Compared COST, Tool, Free, Paid, Quick remarks.
- Jira + Xray, Redmine + plugin, Redmine + plugins, TestRail, TFS / Azure DevOps (Test Plans), Azure DevOps (TFS), Azure DevOps Server.
- Xray test management plugin, RTM Plugin (test case), Redmine Requirement Plugin (requirement), Redmine CI Plugin, Webhook Plugin, Boards (issue/requirement/bug), Repos (Git), Pipelines (CI/CD), Test Plans.
- Feature completeness, CI/CD, Git, Automation integration, Flexibility / Customization, Interface & UX / ease of use, Scalability & performance, Support & community, Reporting & dashboards.
- requirement–test–defect traceability, test suites, test plans, defect trackers, JQL, gadgets, Xporter, Power BI.
- Jira Cloud Free, Jira Standard, Jira Premium, Redmine Core, Plugins comercial, Professional, Enterprise, On-premises, Basic users, Stakeholder users, Microsoft-hosted agent, self-hosted agent.
- Criteria, Feature completeness, CI/CD, Git integration, Flexibility / Customization, Interface & UX, Cost & TCO, Scalability & performance, Support & community, Reporting & dashboards, Average score.
- Tên công cụ: Jira + Xray, Redmine + plugins, TestRail, TFS / Azure DevOps.
- Hàm Excel: `=SUM(D3:D10)/8`, `=SUM(F3:F10)/8`.
- Policy Name, Loại Policy, Lambda/Step Function, SAM/CloudFormation, CRUD, Stacksvà Changesets, sam deploy, SAM CLI, template.yaml, S3 Buckets, Objects, --s3-bucket, Lambda Execution Role, CloudWatch, DynamoDB, S3 Object Lambda, Tables, AWS Glue, Lake Formation, AWS CodeDeploy, Blue/Green Deployment, AWS DeepRacer.
- Các mã quyền/hành động IAM: `iam:CreateRole`, `iam:PassRole`, `iam:TagRole`.
- Tên chính sách: `IAMFullAccess`, `AWSCloudFormationFullAccess`, `AWSLambda_FullAccess`, `AmazonS3FullAccess`, `AWSLambdaExecute`, `AmazonS3ObjectLambdaExecutionRolePolicy`, `AmazonS3TablesFullAccess`, `AWSCodeDeployRoleForCloudFormation`, `AWSDeepRacerCloudFormationAccessPolicy`.
- Criteria, Feature completeness, CI/CD, Git, Automation integration, Flexibility / Customization, Interface & UX / ease of use, Cost & TCO (total cost of ownership), Scalability & performance, Support & community, Reporting & dashboards.
- Jira + Xray, Redmine + plugins, TestRail, TFS / Azure DevOps.
- requirement–test–defect traceability, test suites, test plans, automation integration, user stories, Pipelines, Repos, custom fields, permissions, gadgets, Xporter, JQL, Power BI, SLA, SSO.
- `Criteria`
- `Jira + Xray`
- `Redmine + plugins`
- `TestRail`
- `TFS / Azure DevOps`
- `Feature completeness`
- `CI/CD, Git integration`
- `Flexibility / Customization`
- `Interface & UX`
- `Cost & TCO`
- `Scalability & performance`
- `Support & community`
- `Reporting & dashboards`
- `Average score`
- `3_Scoring`
- Tên cột và tiêu chí: Criteria, Feature completeness, CI/CD, Git integration, Flexibility / Customization, Interface & UX, Cost & TCO, Scalability & performance, Support & community, Reporting & dashboards, Average score.
- Tên công cụ / tùy chọn so sánh: Jira + Xray, Redmine + plugins, TestRail, TFS / Azure DevOps.

## 5. Chỗ chưa rõ, chưa kiểm chứng

### sheet 1_Compared_Options phần 1/1
- File gốc có metadata ghi nhận `ảnh 1` và `ô gộp 2`, nhưng file Markdown trích xuất không chứa dữ liệu hình ảnh cụ thể (`(không có ảnh)`), không thể xem được hình ảnh nhúng gốc (chưa kiểm chứng hình ảnh trong file Excel gốc).
- Một số lỗi chính tả và định dạng trong dữ liệu nhập gốc được giữ nguyên văn: `comercial` (thay vì commercial), `un-limited` (thay vì unlimited), `1.800 minutes` (dấu chấm phân tách hàng nghìn), `hoặc`, `From  >10 user, increase price following tier.`.

### sheet Sheet1 phần 1/1
- Không nhất quán trong cơ chế tính toán điểm trung bình: Cột D và F sử dụng công thức Excel động (`=SUM(...)/8`), trong khi cột C và E là giá trị nhập cứng tĩnh (hardcoded: 8.4 và 7.8), có thể dẫn đến sai lệch nếu các ô điểm thành phần bị thay đổi.
- Chưa có thang đo chuẩn hóa (scoring rubric) giải thích cụ thể tiêu chí chấm điểm tại sao một công cụ nhận 9.0, 8.0 hay 5.0 ngoài các mô tả định tính ở sheet 1 và sheet 2 (chưa kiểm chứng căn cứ cho điểm độc lập).
- Sheet không chứa hình ảnh.

### sheet Sheet2 phần 1/1
- Bất thường về ngữ cảnh tài liệu: Toàn bộ sheet `Sheet2` chứa tài liệu về quyền AWS IAM cho SAM/CloudFormation, lạc đề hoàn toàn so với tiêu đề và chủ đề chính của workbook (`Test_Management_Tools_Full_Comparison.xlsx`). Rất có thể do người soạn thảo lưu tạm ghi chú kỹ thuật hạ tầng vào file này (chưa kiểm chứng lý do xuất hiện sheet này trong file so sánh test tools).
- Các lỗi dính từ trong bản gốc được giữ nguyên: `IAM Rolecần thiết` (ô D2), `Stacksvà Changesets` (ô D3).
- Vùng dữ liệu được Excel đánh dấu tới `A1:Z997`, nhưng chỉ có 10 dòng đầu (A1:D10) có dữ liệu thực tế (tổng 40 ô có giá trị), phần còn lại để trống.
- Không có hình ảnh nào trong sheet này.

### sheet 2_Criteria_Comparison phần 1/1
- Trạng thái sheet bị ẩn (`hidden`): Sheet này được ẩn trong workbook gốc `Test_Management_Tools_Full_Comparison.xlsx`, có khả năng là bản phác thảo chi tiết ban đầu trước khi người soạn tách thành bảng chi phí riêng ở sheet `1_Compared_Options` và ma trận điểm số ở sheet `Sheet1`.
- Sự không thống nhất về mức đánh giá giữa sheet 2 và sheet 1: Cần lưu ý sự khác biệt giữa hai sheet về mức độ linh hoạt của Redmine (`Very high` ở sheet 2 vs `Medium` ở sheet 1) và của TFS / Azure DevOps (`Medium–high` ở sheet 2 vs `Medium` ở sheet 1) (chưa kiểm chứng lý do thay đổi giữa 2 sheet).
- Sheet không chứa hình ảnh.

### sheet 3_Scoring phần 1/1
- Ảnh: Không có ảnh đi kèm.
- Chỗ chưa rõ, chưa kiểm chứng:
  - Sheet `3_Scoring` bị ẩn (`hidden`) trong file Excel gốc, trong khi `Sheet1` hiển thị (`visible`): Chưa kiểm chứng lý do ẩn và chưa xác định sheet nào là kết quả chốt cuối cùng được phê duyệt chính thức giữa `3_Scoring` và `Sheet1`.
  - Trọng số tiêu chí: Điểm `Average score` được tính bình quân giản đơn (trọng số như nhau giữa tất cả 8 tiêu chí), chưa kiểm chứng dự án có quy định bảng trọng số nghiệp vụ riêng hay không.
  - Căn cứ cho điểm: Các điểm số từ 5.0 đến 10.0 không đi kèm tài liệu mô tả rubric/thang đo chi tiết (chưa kiểm chứng).
  - Bản trích xuất c005.md hiển thị giá trị dạng text tĩnh; chưa kiểm chứng trực tiếp file binary Excel xem hàng 10 thực chất chứa công thức `=AVERAGE(...)` hay giá trị nhập tay (chưa kiểm chứng).

### hình của sheet 1_Compared_Options (1-1)
- Đã xem được đầy đủ hình ảnh `1_Compared_Options_01.png`, không có chi tiết nào bị mờ hay che khuất.
- Sự không nhất quán về định dạng hiển thị số: Trong ảnh, các số điểm thành phần hiển thị số nguyên (9, 8, 7, 6, 5, 4) không có phần thập phân `.0` (khác với trích xuất text tại S09-c002 nơi hiển thị `9.0`, `8.0`...). Dòng `Average score` hiển thị làm tròn 1 chữ số thập phân ở 2 cột (8.4 và 7.8) nhưng lại để nguyên 3 chữ số thập phân ở 2 cột khác (5.875 và 7.875) (chưa kiểm chứng format cells cụ thể được cấu hình trong Excel).
- Vị trí tọa độ chính xác của hình nhúng trên sheet `1_Compared_Options` (đặt cạnh bảng nào hoặc ở dòng/cột nào trong sheet 1_Compared_Options) không thể xác định được từ file ảnh tách rời (chưa kiểm chứng tọa độ ô nhúng hình).
