# BÁO CÁO TUẦN 1 — HỌC PHẦN CLOUD COMPUTING (BẢN ĐỒNG BỘ MINH CHỨNG)

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` (Cá nhân / Solo)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** [auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract)
- **Ghi chú đồng bộ (theo góp ý GVHD mục III.1):** Đã loại bỏ các ảnh/file thuộc Tuần 3–4 khỏi thư mục minh chứng và đồng bộ chính xác **6 hình** (1 sơ đồ kiến trúc + **5 ảnh AWS chuẩn** trong `docs/screenshots/week1/`, tất cả đều hiển thị đủ **Account ID `550016903850`**, **Region `us-east-1`** và **Thời gian**).

---

## 1. Mục tiêu Tuần 1

- Phân tích yêu cầu đề tài và kiểm tra các giới hạn của môi trường AWS Academy Learner Lab.
- Thiết kế kiến trúc tổng thể, cấu trúc bảng DynamoDB, phân vùng S3 và khởi tạo cấu trúc repository.
- Chạy smoke test và dựng các thành phần hạ tầng nền trên `us-east-1`: KMS, S3, DynamoDB và SNS.

---

## 2. Công việc đã thực hiện

| STT | Hạng mục công việc | Nội dung thực hiện & File đối chiếu | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | Phân tích ràng buộc & thiết kế kiến trúc | Kiểm tra giới hạn tài khoản Learner Lab (`Account ID: 550016903850`, `us-east-1`, chỉ dùng `LabRole`). Chốt phương án dùng Sync API của Textract (`AnalyzeExpense` cho hóa đơn/biên lai; `AnalyzeDocument` với `FORMS, TABLES` cho biểu mẫu) vì Async API đòi chỉnh Trust Policy mà `LabRole` không hỗ trợ. Dùng bộ dữ liệu tiếng Anh giả lập (không chứa PII thật). Chốt schema bảng DynamoDB `Documents` (`doc_id = sha256(bucket/key)[:16]`, GSI `status-processed_at-index`). File: [`docs/architecture.png`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/docs/architecture.png). | 2.0h | Hoàn thành |
| 2 | Thiết lập môi trường & smoke test AWS | Cấu hình biến môi trường, `MSYS_NO_PATHCONV=1` và tags bắt buộc (`Project=DocDigitize-Textract`, `Owner=24110246`) tại [`infra/00_env.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/00_env.sh). Chạy [`infra/00_smoke_test.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/00_smoke_test.sh) xác nhận truy cập KMS, S3, DynamoDB và Textract (`67 blocks detected` trên [`samples/invoice/INV_001.jpg`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/samples/invoice/INV_001.jpg)). | 1.5h | Hoàn thành |
| 3 | Dựng hạ tầng nền KMS, S3, DynamoDB, SNS | Chạy [`infra/01_kms.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/01_kms.sh) tạo 2 KMS CMK tách biệt (`alias/docdigitize-s3`, `alias/docdigitize-ddb`), bật xoay khóa 365 ngày và áp [`infra/key-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/key-policy.json) (có `kms:CreateGrant`). Chạy [`infra/02_s3.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/02_s3.sh) tạo bucket `docdigitize-550016903850-7195` (Block Public Access, SSE-KMS, Bucket Key, Lifecycle 30d/14d, [`infra/bucket-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/bucket-policy.json) 4 lớp). Chạy [`infra/03_dynamodb.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/03_dynamodb.sh) tạo bảng `Documents` (On-demand, CMK, GSI, PITR, TTL `expires_at`). Chạy [`infra/04_sns.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/04_sns.sh) tạo topic `textract-manual-review` và xác nhận email `24110246@student.hcmute.edu.vn`. | 3.5h | Hoàn thành |
| 4 | Khởi tạo khung repo & dữ liệu mẫu | Tạo cấu trúc thư mục `infra/`, `lambda/`, `eval/`, `docs/` và sinh bộ mẫu tiếng Anh giả lập (`invoice`, `receipt`, `form`) kèm Ground Truth JSON tại [`eval/generate_samples.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/eval/generate_samples.py) chuẩn bị kiểm thử pipeline ở Tuần 2. | 1.5h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 1:** 8.5 giờ.

---

## 3. Khó khăn gặp phải & cách xử lý

- **Lỗi đường dẫn trên Windows Git Bash:** Khi chạy AWS CLI với đường dẫn bắt đầu bằng `/` (ví dụ `/aws/lambda/...`), MSYS2 tự đổi sang đường dẫn ổ `C:/`. Đã khắc phục bằng cách thêm `export MSYS_NO_PATHCONV=1` trong [`infra/00_env.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/00_env.sh).
- **Điều kiện S3 Bucket Policy bị lọt request thiếu header mã hóa:** Khi rà soát policy nhận thấy nếu chỉ dùng `StringNotEquals` thì request không gửi header `x-amz-server-side-encryption` vẫn có thể đi qua. Đã bổ sung thêm điều kiện `Null: true` trong [`infra/bucket-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/bucket-policy.json) để chặn triệt để.
- **Quyền KMS cho DynamoDB trên `LabRole`:** Khi tạo bảng DynamoDB mã hóa bằng CMK cần quyền tạo grant cho dịch vụ AWS. Đã bổ sung `kms:CreateGrant`, `kms:ListGrants`, `kms:RevokeGrant` kèm điều kiện `kms:GrantIsForAWSResource: true` trong [`infra/key-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/main/infra/key-policy.json).

---

## 4. Minh chứng thực thi Tuần 1 (6 hình — đồng bộ 1-1 với `docs/screenshots/week1/`)

![Sơ đồ kiến trúc hệ thống](architecture.png)
*Hình 1: Sơ đồ kiến trúc tổng thể hệ thống số hóa chứng từ trên AWS (Region us-east-1, Role LabRole).*

![Smoke test AWS Academy Learner Lab](screenshots/week1/01-smoke-test-sts-textract.png)
*Hình 2: Kết quả chạy infra/00_smoke_test.sh xác nhận Account 550016903850, Region us-east-1, UTC Time 2026-12-09T15:35:40Z, Tags và Textract (67 blocks trên INV_001.jpg).*

![KMS CMK S3 và tự động xoay khóa](screenshots/week1/02-kms-s3-rotation.png)
*Hình 3: Khóa KMS CMK #1 (alias/docdigitize-s3 — Account 5500-1690-3850, Region us-east-1, Dec 09, 2026 21:40 GMT+7) bật Automatic key rotation = Enabled (chu kỳ 365 ngày).*

![Tags trên khóa KMS](screenshots/week1/03-kms-s3-tags.png)
*Hình 4: Tags bắt buộc (Owner=24110246, Project=DocDigitize-Textract) gắn trên khóa KMS CMK (Account 5500-1690-3850, Region us-east-1, Dec 09, 2026 21:40 GMT+7).*

![KMS CMK DynamoDB và Key Policy](screenshots/week1/04-kms-ddb-key-policy.png)
*Hình 5: Khóa KMS CMK #2 tách biệt cho DynamoDB (alias/docdigitize-ddb — Account 5500-1690-3850, Region us-east-1, Dec 09, 2026 21:40 GMT+7) cùng cấu hình Key Policy.*

![Kiểm chứng tổng hợp hạ tầng nền S3, DynamoDB Documents và SNS](screenshots/week1/05-s3-ddb-sns-foundation.png)
*Hình 6: Kết quả chạy infra/verify_week1_infra.sh (Account 550016903850, Region us-east-1, UTC Time 2026-12-16T02:42:50Z) xác nhận đủ 2 CMK, S3 Policy 4 lớp + BucketKey + Lifecycle, bảng DynamoDB Documents (GSI, PITR, TTL) và SNS subscription Confirmed.*

---

## 5. Kế hoạch Tuần 2

| STT | Hạng mục dự kiến (Tuần 2) | Nội dung thực hiện | Thời lượng dự kiến |
| :-: | :--- | :--- | :-: |
| 1 | Triển khai 2 Lambda & S3 Trigger | Đóng gói và deploy 2 hàm Lambda (`docdigitize-process-document`, `docdigitize-export-csv`), cấu hình S3 trigger chỉ nhận prefix `incoming/` và đặt thời hạn CloudWatch Logs 14 ngày. | 2.0h |
| 2 | Kiểm chứng S3 Bucket Policy đủ 4 lớp | Kiểm thử cả 4 lớp `Deny` (`DenyNonTLSRequests`, `DenyMissingEncryptionHeader`, `DenyNonKMSEncryptionAlgorithm`, `DenyWrongKMSKeyId`) đều trả `AccessDenied` và 1 ca chuẩn `aws:kms` + `docdigitize-s3` (`BucketKey=True`). | 2.0h |
| 3 | Kiểm thử 3 luồng `invoice` / `receipt` / `form` | Chạy end-to-end cả 3 loại chứng từ (`AnalyzeExpense` & `AnalyzeDocument` `FORMS+TABLES`), đối chiếu bản ghi trên bảng DynamoDB `Documents` và tải 4 file export CSV/JSON thật từ S3. | 2.5h |
| 4 | Kiểm thử Quality Gate & Email SNS cho từng luồng | Tinh chỉnh Quality Gate bắt lỗi `LineItem` thấp và sai lệch số học `SUBTOTAL + TAX != TOTAL`, xác nhận cờ `NEEDS_REVIEW` và email cảnh báo SNS thực tế cho đủ cả 3 luồng. | 2.0h |

**Tổng thời lượng dự kiến Tuần 2:** 8.5 giờ.
