# Weekly Worklog — Tuần 1 (Cá nhân / Solo)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Vai trò:** Full-Stack Cloud Engineer (Solo)
- **Mục tiêu Tuần 1:** Phân tích yêu cầu đề tài, kiểm tra ràng buộc AWS Academy Learner Lab (`Account 550016903850`, `us-east-1`, `LabRole`), thiết kế kiến trúc/schema, khởi tạo repository, chạy smoke test Textract và dựng hạ tầng nền KMS, S3, DynamoDB, SNS.

| STT | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng | Minh chứng |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | Phân tích ràng buộc & thiết kế kiến trúc | Chốt phương án dùng Sync API (`AnalyzeExpense` cho hóa đơn/biên lai, `AnalyzeDocument` `FORMS+TABLES` cho biểu mẫu) do `LabRole` không chỉnh được Trust Policy cho Async API; dùng bộ dữ liệu tiếng Anh giả lập (`0% PII`); chốt schema bảng DynamoDB `Documents` (`doc_id = sha256(bucket/key)[:16]`, GSI `status-processed_at-index`). | Hoàn thành | 2.0h | `docs/architecture.png`, `README.md` |
| 2 | Thiết lập môi trường & smoke test AWS | Cấu hình biến môi trường, `MSYS_NO_PATHCONV=1` và tags bắt buộc (`Project=DocDigitize-Textract`, `Owner=24110246`) trong `infra/00_env.sh`. Chạy `infra/00_smoke_test.sh` xác nhận KMS, S3, DynamoDB và Textract (`67 blocks` trên `samples/invoice/INV_001.jpg`). | Hoàn thành | 1.5h | `docs/screenshots/week1/01-smoke-test-sts-textract.png` |
| 3 | Dựng hạ tầng nền KMS, S3, DynamoDB, SNS | Chạy `01_kms.sh`..`04_sns.sh` tạo 2 KMS CMK tách biệt (`docdigitize-s3`, `docdigitize-ddb`, rotation 365 ngày, `kms:CreateGrant`), S3 bucket `docdigitize-550016903850-7195` (Bucket Policy 4 lớp, SSE-KMS, Bucket Key, Lifecycle), bảng DynamoDB `Documents` (CMK, GSI, PITR, TTL) và SNS `textract-manual-review`. | Hoàn thành | 3.5h | `docs/screenshots/week1/02..05-*.png`, `infra/01_kms.sh`..`04_sns.sh` |
| 4 | Khởi tạo cấu trúc repo & dữ liệu mẫu | Khởi tạo khung `infra/`, `lambda/`, `eval/`, `tests/`, `docs/` và sinh bộ mẫu tiếng Anh giả lập kèm Ground Truth JSON phục vụ kiểm thử Tuần 2. | Hoàn thành | 1.5h | `samples/`, `eval/ground_truth/`, `tests/` |

- **Tổng thời lượng thực hiện Tuần 1:** **8.5 giờ** *(đạt chuẩn >= 8.0 giờ/tuần)*
- **Khó khăn gặp phải & cách xử lý:**
  - Lỗi đường dẫn trên Windows Git Bash (`/aws/lambda/...` bị MSYS2 tự đổi sang `C:/`) -> xử lý bằng `export MSYS_NO_PATHCONV=1` trong `infra/00_env.sh`.
  - S3 Bucket Policy chỉ dùng `StringNotEquals` bị lọt request bỏ trống header mã hóa -> bổ sung `Null: true` trong `infra/bucket-policy.json`.
  - DynamoDB mã hóa CMK trên `LabRole` cần quyền grant -> bổ sung `kms:CreateGrant`, `kms:ListGrants`, `kms:RevokeGrant` kèm điều kiện `kms:GrantIsForAWSResource: true` trong `infra/key-policy.json`.
