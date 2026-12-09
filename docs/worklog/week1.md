# Weekly Worklog — Tuần 1 (Cá nhân / Solo)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Vai trò:** Full-Stack Cloud Engineer (Solo — phụ trách toàn bộ Infra, Security, AI/ML Pipeline, Eval & DR)
- **Mục tiêu Tuần 1:** Nghiên cứu kiến trúc, khởi tạo Repository, hoàn thiện bộ script hạ tầng KMS/S3/DynamoDB/SNS/Lambda/CloudWatch, sinh 66 tài liệu mẫu + Ground Truth và kiểm thử đơn vị cục bộ trước khi triển khai lên AWS Learner Lab.

| STT | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng | Minh chứng |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | Phân tích kiến trúc & ràng buộc Learner Lab | Xác định ràng buộc `us-east-1`, `LabRole`, giới hạn Textract (không hỗ trợ tiếng Việt có dấu -> dùng dữ liệu tiếng Anh giả lập; dùng Sync API `AnalyzeExpense` & `AnalyzeDocument`), xuất sơ đồ kiến trúc `docs/architecture.png`. | Hoàn thành | 1.5h | `docs/architecture.png`, `README.md` |
| 2 | Thiết kế & viết bộ script IaC + Security Policy | Viết `infra/00_env.sh`..`06_cloudwatch.sh`, `00_smoke_test.sh`, `test_security.sh`, `upload_samples.sh`, `dr_drill.sh`, `cleanup.sh`, `key-policy.json` (có `kms:CreateGrant`) và `bucket-policy.json` 4 lớp. | Hoàn thành | 2.5h | Thư mục `infra/` |
| 3 | Lập trình 2 hàm Lambda & bộ đánh giá | Viết `lambda/process_document/app.py` (Quality Gate 3 tầng, Checkbox `SELECTION_ELEMENT`, bảng `TABLES`, idempotent `doc_id`, SNS, CloudWatch Metrics), `lambda/export_csv/app.py` (SSE-KMS) và `eval/evaluate.py`. | Hoàn thành | 2.5h | `lambda/`, `eval/evaluate.py` |
| 4 | Xây dựng Dataset Generator & sinh 66 mẫu | Viết `eval/generate_samples.py` sinh 66 chứng từ tiếng Anh đa layout (22 invoices, 22 receipts, 22 forms; 12 mẫu mờ/nghiêng) kèm 66 file Ground Truth JSON (0% PII thật) và chạy bộ unit test `pytest`. | Hoàn thành | 1.5h | `samples/`, `eval/ground_truth/`, `tests/` |
| 5 | Smoke-test & dựng hạ tầng nền trên AWS Learner Lab | Chạy `00_smoke_test.sh`, `01_kms.sh`, `02_s3.sh`, `03_dynamodb.sh`, `04_sns.sh` (Account `550016903850`, `us-east-1`), xác nhận email SNS và chụp minh chứng. | Hoàn thành | 1.5h | `docs/screenshots/01..04-*.png` |

- **Tổng thời lượng dự kiến Tuần 1:** **>= 9.5 giờ** *(đạt chuẩn >= 8.0 giờ/tuần)*
- **Vấn đề gặp phải & Giải pháp:**
  - Trên Windows Git Bash, đường dẫn `/aws/lambda/...` dễ bị MSYS tự động chuyển thành đường dẫn ổ `C:/` -> đã xử lý triệt để bằng `export MSYS_NO_PATHCONV=1` trong `infra/00_env.sh`.
  - Bảng sản phẩm hóa đơn nếu dùng padding khoảng trắng với font proportional bị lệch cột -> đã nâng cấp vẽ cột theo tọa độ X cố định trong `eval/generate_samples.py`.
