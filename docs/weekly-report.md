# BÁO CÁO TUẦN 1 — HỌC PHẦN CLOUD COMPUTING

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` (Cá nhân / Solo)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract

---

## 1. Mục tiêu Tuần 1

- Phân tích yêu cầu đề tài và kiểm tra các giới hạn của môi trường AWS Academy Learner Lab.
- Thiết kế kiến trúc tổng thể, cấu trúc bảng DynamoDB, phân vùng S3 và khởi tạo cấu trúc repository.
- Chạy smoke test và dựng các thành phần hạ tầng nền trên `us-east-1`: KMS, S3, DynamoDB và SNS.

---

## 2. Công việc đã thực hiện

| STT | Hạng mục công việc | Nội dung thực hiện | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | Phân tích ràng buộc & thiết kế kiến trúc | Kiểm tra giới hạn tài khoản Learner Lab (`Account ID: 550016903850`, `us-east-1`, chỉ dùng `LabRole`, không tạo được IAM User/Role mới). Chốt phương án dùng API đồng bộ của Textract (`AnalyzeExpense` cho hóa đơn/biên lai; `AnalyzeDocument` với `FORMS, TABLES` cho biểu mẫu) vì API bất đồng bộ đòi chỉnh Trust Policy mà `LabRole` không hỗ trợ. Do Textract chưa hỗ trợ tiếng Việt có dấu, thống nhất dùng bộ dữ liệu tiếng Anh giả lập (không chứa PII thật). Chốt schema bảng DynamoDB `Documents` với `doc_id = sha256(bucket/key)[:16]` và GSI `status-processed_at-index`. | 2.0h | Hoàn thành |
| 2 | Thiết lập môi trường & smoke test AWS | Cấu hình biến môi trường, tags bắt buộc (`Project=DocDigitize-Textract`, `Owner=24110246`) trong `infra/00_env.sh` và `infra/.env.local`. Chạy `infra/00_smoke_test.sh` xác nhận `LabRole` truy cập được KMS, S3, DynamoDB và gọi thử Textract thành công (`67 blocks detected` trên mẫu `INV_001.jpg`). | 1.5h | Hoàn thành |
| 3 | Dựng hạ tầng nền KMS, S3, DynamoDB, SNS | Chạy `01_kms.sh` tạo 2 khóa KMS CMK tách biệt (`alias/docdigitize-s3`, `alias/docdigitize-ddb`), bật xoay khóa tự động 365 ngày và áp Key Policy cho `root` + `LabRole` (có `kms:CreateGrant` cho DynamoDB). Chạy `02_s3.sh` tạo bucket `docdigitize-550016903850-7195` (Block Public Access, Default SSE-KMS, S3 Bucket Key, Lifecycle `incoming/` 30 ngày / `exports/` 14 ngày, Bucket Policy 4 lớp). Chạy `03_dynamodb.sh` tạo bảng `Documents` (On-demand, CMK, GSI, PITR, TTL `expires_at`). Chạy `04_sns.sh` tạo topic `textract-manual-review` và xác nhận email `24110246@student.hcmute.edu.vn`. | 3.5h | Hoàn thành |
| 4 | Khởi tạo khung repo & dữ liệu mẫu | Tạo cấu trúc thư mục `infra/`, `lambda/`, `eval/`, `docs/` và sinh bộ mẫu tiếng Anh giả lập (invoice, receipt, form) kèm file Ground Truth JSON để chuẩn bị kiểm thử pipeline ở Tuần 2. | 1.5h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 1:** 8.5 giờ.

---

## 3. Khó khăn gặp phải & cách xử lý

- **Lỗi đường dẫn trên Windows Git Bash:** Khi chạy AWS CLI với đường dẫn bắt đầu bằng `/` (ví dụ `/aws/lambda/...`), MSYS2 tự đổi sang đường dẫn ổ `C:/`. Đã khắc phục bằng cách thêm `export MSYS_NO_PATHCONV=1` trong `infra/00_env.sh`.
- **Điều kiện S3 Bucket Policy bị lọt request thiếu header mã hóa:** Khi rà soát policy nhận thấy nếu chỉ dùng `StringNotEquals` thì request không gửi header `x-amz-server-side-encryption` vẫn có thể đi qua. Đã bổ sung thêm điều kiện `Null: true` trong `infra/bucket-policy.json` để chặn triệt để.
- **Quyền KMS cho DynamoDB trên `LabRole`:** Khi tạo bảng DynamoDB mã hóa bằng CMK cần quyền tạo grant cho dịch vụ AWS. Đã bổ sung `kms:CreateGrant`, `kms:ListGrants`, `kms:RevokeGrant` kèm điều kiện `kms:GrantIsForAWSResource: true` trong `infra/key-policy.json`.

---

## 4. Minh chứng thực thi Tuần 1

![Sơ đồ kiến trúc hệ thống](architecture.png)
*Hình 1: Sơ đồ kiến trúc tổng thể hệ thống số hóa chứng từ trên AWS (Region us-east-1, Role LabRole).*

![Smoke test AWS Academy Learner Lab](screenshots/01-identity-and-tags.png)
*Hình 2: Kết quả chạy infra/00_smoke_test.sh xác nhận Account 550016903850, Region us-east-1, Tags và Textract (67 blocks).*

![Danh sách 2 khóa KMS CMK](screenshots/02a-kms-keys-list.png)
*Hình 3: Hai khóa KMS CMK tách biệt (docdigitize-s3 và docdigitize-ddb) trạng thái Enabled trên AWS KMS Console.*

![Bật tự động xoay khóa KMS](screenshots/02b-kms-rotation.png)
*Hình 4: Cấu hình tự động xoay khóa hằng năm (Automatic key rotation = Enabled, chu kỳ 365 ngày).*

![Tags trên khóa KMS](screenshots/02c-kms-tags.png)
*Hình 5: Tags bắt buộc (Owner=24110246, Project=DocDigitize-Textract) gắn trên tài nguyên AWS.*

---

## 5. Kế hoạch Tuần 2

| STT | Hạng mục dự kiến (Tuần 2) | Nội dung thực hiện | Thời lượng dự kiến |
| :-: | :--- | :--- | :-: |
| 1 | Triển khai Lambda & S3 Trigger | Đóng gói và deploy 2 hàm Lambda (`docdigitize-process-document`, `docdigitize-export-csv`), cấu hình S3 trigger chỉ nhận prefix `incoming/` và đặt thời hạn CloudWatch Logs 14 ngày. | 2.0h |
| 2 | Kiểm chứng S3 Bucket Policy 4 lớp | Chạy kịch bản kiểm thử 3 trường hợp upload lên S3 (thiếu header mã hóa -> `AccessDenied`, `AES256` -> `AccessDenied`, `aws:kms` + CMK -> thành công và kiểm tra `head-object`). | 2.0h |
| 3 | Kiểm thử luồng `AnalyzeExpense` & `AnalyzeDocument` | Upload thử các mẫu hóa đơn, biên lai, biểu mẫu (có bảng và ô tích checkbox), đối chiếu dữ liệu lưu trong DynamoDB `Documents`. | 2.5h |
| 4 | Kiểm thử Quality Gate & cảnh báo SNS | Kiểm tra logic gắn cờ `NEEDS_REVIEW` trên các bản scan mờ/thiếu trường và xác nhận email cảnh báo thực tế từ SNS. | 2.0h |

**Tổng thời lượng dự kiến Tuần 2:** 8.5 giờ.
