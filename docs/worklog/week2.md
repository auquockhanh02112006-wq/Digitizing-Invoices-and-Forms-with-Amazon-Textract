# Weekly Worklog — Tuần 2 (Cá nhân / Solo)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Mục tiêu Tuần 2:** Triển khai 2 hàm Lambda lên AWS Learner Lab, kiểm thử 3 lớp bảo mật S3 KMS, kiểm thử từng loại chứng từ (`invoice`, `receipt`, `form`) và xác minh cảnh báo email SNS thực tế.

| STT | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng | Minh chứng |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | Triển khai Lambda & S3 Trigger | Chạy `bash infra/05_lambda.sh`, kiểm tra biến môi trường, quyền `s3invoke`, trigger prefix `incoming/` và CloudWatch Log Group retention 14 ngày. | [x] Hoàn thành | 2.0h | AWS Lambda Console (`docdigitize-process-document`, `docdigitize-export-csv`) |
| 2 | Kiểm chứng S3 Bucket Policy 4 lớp | Chạy `bash infra/test_security.sh` kiểm tra 3 kịch bản (không header -> `AccessDenied`, `AES256` -> `AccessDenied`, `aws:kms` + CMK -> Thành công + `head-object` `BucketKey=True`). | [x] Hoàn thành | 2.0h | `docs/screenshots/03-s3-security-test.png` |
| 3 | Test luồng `AnalyzeExpense` & `AnalyzeDocument` | Upload mẫu hóa đơn, biên lai, biểu mẫu (có checkbox `SELECTED`/`NOT_SELECTED` & bảng); đối chiếu kết quả trong DynamoDB (`INV_013.jpg` `PROCESSED` vs `FRM_012.png` `NEEDS_REVIEW`). | [x] Hoàn thành | 2.5h | `docs/screenshots/05-pipeline-processed-vs-review.png` |
| 4 | Kiểm thử Quality Gate & cảnh báo SNS | Kiểm tra trạng thái `NEEDS_REVIEW`, lý do gắn cờ (`Fields below 82.0%: Urgent Request`) và chụp email cảnh báo thực từ Amazon SNS gửi về `24110246@student.hcmute.edu.vn`. | [x] Hoàn thành | 2.0h | `docs/screenshots/06-sns-email-alert.png` |

- **Tổng thời lượng mục tiêu Tuần 2:** **8.5 giờ** *(>= 8.0 giờ/tuần)*
