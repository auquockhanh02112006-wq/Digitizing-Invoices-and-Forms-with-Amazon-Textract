# BÁO CÁO TUẦN 1 — HỌC PHẦN CLOUD COMPUTING

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` (Cá nhân)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** [https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract)
- **Commit đối chiếu Tuần 1:** [`121efb7`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/121efb7d51896e627aabfa7f9627e37fa5d2c29e) (khởi tạo hạ tầng & dữ liệu mẫu), [`cb8938a`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec) (chuẩn hóa bộ 5 ảnh minh chứng tại [`docs/screenshots/week1/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/docs/screenshots/week1))

---

## 1. Mục tiêu Tuần 1

- Phân tích yêu cầu đề tài và kiểm tra các giới hạn của môi trường AWS Academy Learner Lab.
- Thiết kế kiến trúc tổng thể, lược đồ bảng DynamoDB, phân vùng S3 và khởi tạo cấu trúc repository.
- Chạy smoke test và dựng các thành phần hạ tầng nền trên `us-east-1`: KMS, S3, DynamoDB và SNS.

---

## 2. Công việc đã thực hiện

| STT | Hạng mục công việc | Nội dung thực hiện và tệp đối chiếu | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | Phân tích ràng buộc & thiết kế kiến trúc | Kiểm tra giới hạn tài khoản Learner Lab (`Account ID: 550016903850`, `us-east-1`, chỉ dùng `LabRole`, không tạo được IAM User/Role mới). Chọn phương án dùng API đồng bộ của Textract (`AnalyzeExpense` cho hóa đơn/biên lai; `AnalyzeDocument` với `FORMS, TABLES` cho biểu mẫu) vì API bất đồng bộ cần chỉnh Trust Policy mà `LabRole` không hỗ trợ. Do Textract chưa hỗ trợ tiếng Việt có dấu, dùng bộ dữ liệu tiếng Anh giả lập (không chứa PII thật). Thiết kế bảng DynamoDB `Documents` với `doc_id = sha256(bucket/key)[:16]` và GSI `status-processed_at-index`. Sơ đồ: [`docs/architecture.png`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/docs/architecture.png). | 2.0h | Hoàn thành |
| 2 | Thiết lập môi trường & smoke test AWS | Cấu hình biến môi trường và tags (`Project=DocDigitize-Textract`, `Owner=24110246`) trong [`infra/00_env.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/00_env.sh). Chạy [`infra/00_smoke_test.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/00_smoke_test.sh) xác nhận `LabRole` truy cập được KMS, S3, DynamoDB và gọi Textract thành công (`67 blocks detected` trên mẫu [`samples/invoice/INV_001.jpg`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/samples/invoice/INV_001.jpg)). | 1.5h | Hoàn thành |
| 3 | Dựng hạ tầng nền KMS, S3, DynamoDB, SNS | Chạy [`infra/01_kms.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/01_kms.sh) tạo 2 khóa KMS CMK tách biệt (`alias/docdigitize-s3`, `alias/docdigitize-ddb`), bật xoay khóa tự động 365 ngày và áp [`infra/key-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/key-policy.json) cho `root` + `LabRole` (có `kms:CreateGrant`). Chạy [`infra/02_s3.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/02_s3.sh) tạo bucket `docdigitize-550016903850-7195` (Block Public Access, Default SSE-KMS, S3 Bucket Key, Lifecycle `incoming/` 30 ngày / `exports/` 14 ngày, [`infra/bucket-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/bucket-policy.json) 4 lớp). Chạy [`infra/03_dynamodb.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/03_dynamodb.sh) tạo bảng `Documents` (On-demand, CMK, GSI, PITR, TTL `expires_at`). Chạy [`infra/04_sns.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/04_sns.sh) tạo topic `textract-manual-review` và xác nhận email `24110246@student.hcmute.edu.vn`. | 3.5h | Hoàn thành |
| 4 | Khởi tạo khung repo & dữ liệu mẫu | Tạo cấu trúc thư mục `infra/`, `lambda/`, `eval/`, `docs/` và viết [`eval/generate_samples.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/eval/generate_samples.py) sinh bộ mẫu tiếng Anh giả lập (`invoice`, `receipt`, `form`) kèm tệp Ground Truth JSON chuẩn bị cho kiểm thử pipeline ở Tuần 2. | 1.5h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 1:** 8.5 giờ.

---

## 3. Khó khăn gặp phải và cách xử lý

- **Lỗi đường dẫn trên Windows Git Bash:** Khi chạy AWS CLI với đường dẫn bắt đầu bằng `/` (ví dụ `/aws/lambda/...`), MSYS2 tự đổi sang đường dẫn ổ `C:/`. Khắc phục bằng cách thêm `export MSYS_NO_PATHCONV=1` trong [`infra/00_env.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/00_env.sh).
- **Điều kiện S3 Bucket Policy bị lọt request thiếu header mã hóa:** Khi rà soát policy nhận thấy nếu chỉ dùng `StringNotEquals` thì request không gửi header `x-amz-server-side-encryption` vẫn có thể đi qua. Đã bổ sung điều kiện `Null: true` trong [`infra/bucket-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/bucket-policy.json) để chặn hoàn toàn các upload thiếu header mã hóa.
- **Quyền KMS cho DynamoDB trên `LabRole`:** Khi tạo bảng DynamoDB mã hóa bằng CMK cần quyền tạo grant cho dịch vụ AWS. Đã bổ sung `kms:CreateGrant`, `kms:ListGrants`, `kms:RevokeGrant` kèm điều kiện `kms:GrantIsForAWSResource: true` trong [`infra/key-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/infra/key-policy.json).

---

## 4. Minh chứng thực thi Tuần 1

Toàn bộ ảnh chụp màn hình Tuần 1 được lưu tại thư mục [`docs/screenshots/week1/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/docs/screenshots/week1) (5 ảnh AWS kèm 1 sơ đồ kiến trúc tại `docs/architecture.png`), thể hiện đầy đủ **Account ID `550016903850`**, **Region `us-east-1`** và **thời gian thực thi**.

![Sơ đồ kiến trúc hệ thống](architecture.png)
*Hình 1: Sơ đồ kiến trúc tổng thể hệ thống số hóa chứng từ trên AWS (Region us-east-1, Role LabRole).*

![Smoke test AWS Academy Learner Lab](screenshots/week1/01-smoke-test-sts-textract.png)
*Hình 2: Kết quả chạy infra/00_smoke_test.sh xác nhận Account 550016903850, Region us-east-1, thời gian 2026-12-09T15:35:40Z và Textract phát hiện 67 blocks trên INV_001.jpg.*

![Khóa KMS CMK cho S3 và tự động xoay khóa](screenshots/week1/02-kms-s3-rotation.png)
*Hình 3: Khóa KMS CMK alias/docdigitize-s3 (Account 5500-1690-3850, Region us-east-1, tạo ngày Dec 09, 2026 21:40 GMT+7) bật Automatic key rotation = Enabled với chu kỳ 365 ngày.*

![Tags gắn trên khóa KMS](screenshots/week1/03-kms-s3-tags.png)
*Hình 4: Tags bắt buộc (Owner=24110246, Project=DocDigitize-Textract) gắn trên khóa KMS CMK (Account 5500-1690-3850, Region us-east-1, Dec 09, 2026 21:40 GMT+7).*

![Khóa KMS CMK cho DynamoDB và Key Policy](screenshots/week1/04-kms-ddb-key-policy.png)
*Hình 5: Khóa KMS CMK thứ hai tách biệt cho DynamoDB (alias/docdigitize-ddb — Account 5500-1690-3850, Region us-east-1, Dec 09, 2026 21:40 GMT+7) và cấu hình Key Policy.*

![Kiểm tra hạ tầng nền S3, DynamoDB và SNS](screenshots/week1/05-s3-ddb-sns-foundation.png)
*Hình 6: Kết quả kiểm tra hạ tầng nền qua infra/verify_week1_infra.sh (Account 550016903850, Region us-east-1, 2026-12-16T02:42:50Z): 2 khóa KMS CMK, S3 Policy 4 lớp + Bucket Key + Lifecycle, bảng DynamoDB Documents (GSI, PITR, TTL) và SNS subscription đã xác nhận.*

---

## 5. Khai báo sử dụng AI

| Công cụ / Model | Prompt đã dùng | Phần AI hỗ trợ / tạo ra | Phần sinh viên tự thực hiện và hoàn thiện |
| :--- | :--- | :--- | :--- |
| Antigravity (`Gemini`) | 1. Tra cứu giới hạn `LabRole` trên Learner Lab khi dùng Textract (Sync vs Async) và KMS CMK cho S3/DynamoDB.<br>2. Cho khung cú pháp JSON mẫu cho KMS Key Policy, S3 Bucket Policy ép SSE-KMS và lệnh CLI khởi tạo tài nguyên.<br>3. Giải thích lỗi Git Bash trên Windows tự chuyển đường dẫn bắt đầu bằng `/`. | Tổng hợp ràng buộc Sync/Async API của Textract với `LabRole`; gợi ý khung JSON cơ bản cho Key Policy, Bucket Policy, lệnh CLI tham khảo và giải thích biến `MSYS_NO_PATHCONV=1`. | Chốt kiến trúc Sync API, phân vùng S3 (`incoming/` tách `exports/`) và schema DynamoDB (`doc_id` SHA-256, GSI, PITR, TTL); tách 2 CMK riêng, tự bổ sung `kms:CreateGrant` (`GrantIsForAWSResource=true`) và điều kiện `Null: true` trong Bucket Policy; hoàn thiện script `00_env.sh`..`04_sns.sh`, chạy smoke test `67 blocks` và trực tiếp dựng, kiểm chứng hạ tầng trên `us-east-1`. |

---

## 6. Kế hoạch Tuần 2

| STT | Hạng mục dự kiến (Tuần 2) | Nội dung thực hiện | Thời lượng dự kiến |
| :-: | :--- | :--- | :-: |
| 1 | Triển khai 2 Lambda & S3 Trigger | Đóng gói và deploy 2 hàm Lambda (`docdigitize-process-document`, `docdigitize-export-csv`), cấu hình S3 trigger chỉ nhận prefix `incoming/` và đặt thời hạn CloudWatch Logs 14 ngày. | 2.0h |
| 2 | Kiểm chứng S3 Bucket Policy 4 lớp | Kiểm thử cả 4 lớp `Deny` (`DenyNonTLSRequests`, `DenyMissingEncryptionHeader`, `DenyNonKMSEncryptionAlgorithm`, `DenyWrongKMSKeyId`) trả về `AccessDenied` và 1 trường hợp hợp lệ `aws:kms` + `docdigitize-s3`. | 2.0h |
| 3 | Kiểm thử 3 luồng `invoice`, `receipt`, `form` | Upload mẫu hóa đơn, biên lai, biểu mẫu (có bảng và ô tích checkbox), đối chiếu bản ghi trên bảng DynamoDB `Documents` và xuất các tệp CSV/JSON từ S3. | 2.5h |
| 4 | Kiểm thử Quality Gate & cảnh báo SNS | Kiểm tra logic gắn cờ `NEEDS_REVIEW` cho từng loại chứng từ và xác nhận email cảnh báo thực tế nhận được từ Amazon SNS. | 2.0h |

**Tổng thời lượng dự kiến Tuần 2:** 8.5 giờ.
