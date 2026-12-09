# BÁO CÁO TIẾN ĐỘ TUẦN — HỌC PHẦN CLOUD COMPUTING

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` (Cá nhân / Solo)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract

---

## 1. Công việc đã hoàn thành

| STT | Hạng mục công việc | Nội dung thực hiện | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | Smoke test & dựng hạ tầng nền | Chạy `00_smoke_test.sh`, `01_kms.sh`, `02_s3.sh`, `03_dynamodb.sh`, `04_sns.sh`: tạo 2 KMS CMK (`docdigitize-s3`, `docdigitize-ddb`) bật xoay khóa tự động, S3 bucket Policy 4 lớp, DynamoDB `Documents` (GSI, PITR, TTL) và xác nhận SNS email. | 2.0h | Hoàn thành |
| 2 | Triển khai Lambda, CloudWatch & kiểm thử bảo mật | Chạy `05_lambda.sh`, `06_cloudwatch.sh` và `test_security.sh` xác minh chặn upload không mã hóa / `AES256`, chỉ cho phép `aws:kms` + CMK (`BucketKey=True`). | 2.0h | Hoàn thành |
| 3 | Chạy batch 66 tài liệu, xuất CSV & đánh giá độ chính xác | Upload 66 mẫu tiếng Anh (22 invoice, 22 receipt, 22 form) bằng `upload_samples.sh`, gọi `docdigitize-export-csv` và chạy `eval/evaluate.py` tính Per-Field Precision/Recall/F1 và Error Catch Rate. | 2.0h | Hoàn thành |
| 4 | Diễn tập khôi phục thảm họa DynamoDB PITR | Chạy `dr_drill.sh`: chụp SHA-256 baseline, giả lập xóa 66 bản ghi, khôi phục PITR sang `Documents-restored`, đối chiếu khớp 100% SHA-256, cutover 2 Lambda và đo RPO/RTO. | 1.5h | Hoàn thành |
| 5 | Kiểm thử tự động & dọn dẹp tài nguyên | Chạy `pytest -v` (12/12 PASS), cập nhật tài liệu `dr-drill-report.md`, `worklog/` và dọn dẹp tài nguyên AWS bằng `cleanup.sh`. | 1.0h | Hoàn thành |

**Tổng thời lượng thực hiện:** 8.5 giờ.

---

## 2. Kết quả thực nghiệm trên AWS (`550016903850` / `us-east-1`)

### 2.1. Tóm tắt kết quả các hạng mục

| Hạng mục | Kết quả thực đo |
| :--- | :--- |
| **Smoke Test (`00_smoke_test.sh`)** | PASS — STS, KMS, S3, DynamoDB, Textract (`67 blocks` trên `INV_001.jpg`). |
| **Bảo mật S3 KMS 4 lớp (`test_security.sh`)** | PASS 3/3 — Không header: `AccessDenied`; `AES256`: `AccessDenied`; `aws:kms` + CMK: Thành công (`BucketKey=True`). |
| **Xử lý 66 tài liệu** | 66/66 thành công (`39 PROCESSED`, `27 NEEDS_REVIEW` = `40.91%`, `0 FAILED`). |
| **Xuất báo cáo S3 (`docdigitize-export-csv`)** | Xuất đủ 4 file (`documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json`) tại `exports/2026-12-09T14-48-14Z/`. |
| **Độ chính xác OCR (`eval/evaluate.py`)** | Macro Precision: `0.9669`; Macro Recall: `0.9646`; **Macro F1: `0.9658`**. |
| **Hiệu quả Quality Gate** | **Error Catch Rate: `76.92%`** (`error_and_flagged=10`, `error_not_flagged=3`, `clean_and_flagged=17`, `clean_not_flagged=36`). |
| **Diễn tập DR PITR (`dr_drill.sh`)** | Khớp **100% SHA-256** (`66:6d94234675d9a825f31adf1f3b4ae0c988859257dde7b3cff00b931b54698de6`). Restore API: `265s`. **Actual RPO: `296.64s`**. **Actual RTO: `291s`**. |
| **Kiểm thử & Dọn dẹp** | `pytest -v`: **12/12 PASS**. Đã chạy `infra/cleanup.sh` (`=== Cleanup complete! ===`). |

### 2.2. Bảng độ chính xác chi tiết theo từng trường (66 tài liệu)

| Loại chứng từ | Trường (Field) | TP | FP | FN | Precision | Recall | F1 |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| form | Applicant ID | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| form | Department | 14 | 8 | 8 | 0.6364 | 0.6364 | 0.6364 |
| form | Estimated Budget | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| form | Full Name | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| form | Request Date | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| form | Urgent Request | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| invoice | INVOICE_RECEIPT_DATE | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| invoice | INVOICE_RECEIPT_ID | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| invoice | SUBTOTAL | 21 | 1 | 1 | 0.9545 | 0.9545 | 0.9545 |
| invoice | TAX | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| invoice | TOTAL | 21 | 1 | 1 | 0.9545 | 0.9545 | 0.9545 |
| invoice | VENDOR_NAME | 19 | 2 | 3 | 0.9048 | 0.8636 | 0.8837 |
| receipt | INVOICE_RECEIPT_DATE | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| receipt | INVOICE_RECEIPT_ID | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| receipt | SUBTOTAL | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| receipt | TAX | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| receipt | TOTAL | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| receipt | VENDOR_NAME | 21 | 1 | 1 | 0.9545 | 0.9545 | 0.9545 |
| **MACRO_AVG** | **ALL_FIELDS** | — | — | — | **0.9669** | **0.9646** | **0.9658** |

---

## 3. Minh chứng thực thi trên AWS

![Smoke test STS và Textract](screenshots/01-identity-and-tags.png)
*Hình 1: Kết quả smoke test xác nhận Account 550016903850, Region us-east-1, KMS, S3, DynamoDB và Textract.*

![Danh sách 2 khóa KMS CMK](screenshots/02a-kms-keys-list.png)
*Hình 2: Hai khóa KMS CMK tách biệt (docdigitize-s3, docdigitize-ddb) trạng thái Enabled.*

![KMS Key Rotation](screenshots/02b-kms-rotation.jpg)
*Hình 3: Bật tự động xoay khóa KMS (Automatic key rotation = Enabled, chu kỳ 365 ngày).*

![KMS Tags](screenshots/02c-kms-tags.jpg)
*Hình 4: Tags bắt buộc (Owner=24110246, Project=DocDigitize-Textract) trên khóa KMS.*

![Kiểm chứng bảo mật S3 KMS 4 lớp](screenshots/03-s3-security-test.jpg)
*Hình 5: Kiểm chứng S3 Bucket Policy 4 lớp — chặn upload thiếu header và AES256, cho phép aws:kms + CMK (BucketKey=True).*

![Cấu hình bảng DynamoDB](screenshots/04a-dynamodb-settings-kms.jpg)
*Hình 6: Bảng DynamoDB Documents-restored — On-demand, PITR On, TTL On, mã hóa KMS CMK.*

![DynamoDB GSI](screenshots/04c-dynamodb-gsi-indexes.jpg)
*Hình 7: Global Secondary Index status-processed_at-index trạng thái Active.*

![DynamoDB Live Item Count](screenshots/04d-dynamodb-live-count-66.jpg)
*Hình 8: Xác nhận bảng Documents-restored có đủ 66 bản ghi (Scan status: Complete).*

![Bản ghi PROCESSED](screenshots/05a-pipeline-processed.jpg)
*Hình 9: Bản ghi PROCESSED (INV_013.jpg — avg_confidence=99.82%, min_confidence=98.72%).*

![Bản ghi NEEDS_REVIEW](screenshots/05b-pipeline-needs-review.jpg)
*Hình 10: Bản ghi NEEDS_REVIEW (FRM_012.png — avg_confidence=67.43%, min_confidence=30.59%).*

![Email cảnh báo SNS](screenshots/06-sns-email-alert.jpg)
*Hình 11: Email cảnh báo thật từ Amazon SNS gửi về 24110246@student.hcmute.edu.vn cho FRM_022.png.*

![CloudWatch Dashboard](screenshots/07a-cloudwatch-dashboard.jpg)
*Hình 12: CloudWatch Dashboard DocDigitize-Textract-Dashboard (Metric Math Manual Review Rate % vượt ngưỡng 35%).*

![CloudWatch Alarms](screenshots/07b-cloudwatch-alarms.jpg)
*Hình 13: Hai CloudWatch Alarms (HighManualReviewRate và FailedDocuments).*

![S3 CSV Exports](screenshots/08-csv-exports.jpg)
*Hình 14: 4 file báo cáo (documents.csv, fields.csv, line_items.csv, quality_summary.json) trong S3 exports/.*

![Đánh giá 66 tài liệu](screenshots/09-eval-66-docs.jpg)
*Hình 15: Kết quả eval/evaluate.py trên 66 tài liệu (Macro F1 = 0.9658, Error Catch Rate = 76.92%).*

![Log DR Drill PITR](screenshots/10a-dr-drill-log.jpg)
*Hình 16: Log diễn tập DR PITR — 100% SHA-256 Match, Actual RPO = 296.64s, Actual RTO = 291s.*

![Ngân sách Learner Lab](screenshots/11a-learner-lab-budget.png)
*Hình 17: Trạng thái ngân sách AWS Academy Learner Lab.*

![Dọn dẹp tài nguyên](screenshots/11b-cleanup.png)
*Hình 18: Kết quả chạy infra/cleanup.sh dọn sạch tài nguyên AWS.*

---

## 4. Kế hoạch tiếp theo

- Chuẩn bị video demo (<= 10 phút) và nội dung trình bày bảo vệ.
- Sau khi hoàn tất chấm bài, chạy `bash infra/cleanup.sh --delete-kms` để đặt lịch hủy 2 khóa KMS CMK.
