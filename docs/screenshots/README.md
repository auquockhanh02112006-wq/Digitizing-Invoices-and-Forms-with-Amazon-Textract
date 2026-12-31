# Danh mục ảnh minh chứng AWS

Các ảnh chụp màn hình AWS Console và Terminal trong thư mục này được sắp xếp theo từng tuần, hiển thị **Account ID (`550016903850`)**, **Region (`us-east-1`)** và **thời gian thực thi**.

## Tuần 1 — Hạ tầng nền (`docs/screenshots/week1/`)

- `week1/01-smoke-test-sts-textract.png` — Kết quả `infra/00_smoke_test.sh` (`Account 550016903850`, `us-east-1`, `2026-12-09T15:35:40Z`, Textract `67 blocks` trên `INV_001.jpg`).
- `week1/02-kms-s3-rotation.png` — AWS KMS Console khóa `alias/docdigitize-s3` (`Account 5500-1690-3850`, `us-east-1`, `Dec 09, 2026 21:40 GMT+7`, `Automatic key rotation = Enabled`, chu kỳ `365` ngày).
- `week1/03-kms-s3-tags.png` — AWS KMS Console tab Tags (`Owner=24110246`, `Project=DocDigitize-Textract`).
- `week1/04-kms-ddb-key-policy.png` — AWS KMS Console khóa `alias/docdigitize-ddb` và cấu hình `Key policy` tách biệt cho DynamoDB.
- `week1/05-s3-ddb-sns-foundation.png` — Kết quả `infra/verify_week1_infra.sh` (`2026-12-16T02:42:50Z`) xác nhận 2 CMK, S3 Policy 4 lớp + Bucket Key + Lifecycle, bảng DynamoDB `Documents` (GSI, PITR, TTL) và SNS `textract-manual-review` (`Confirmed`).

## Tuần 2 — 2 Lambda, S3 Trigger, Bucket Policy 4 lớp, 3 luồng & SNS (`docs/screenshots/week2/`)

- `week2/01a-lambda-functions-list.png` — AWS Lambda Console hiển thị 2 hàm `docdigitize-process-document` và `docdigitize-export-csv` (`Python 3.12`, `12/16/2026 9:51:51 AM GMT+7`).
- `week2/01b-lambda-s3-trigger.png` — Cấu hình S3 Trigger `DocDigitizeIncomingTrigger` (`s3:ObjectCreated:*`, `Prefix: incoming/`, `Statement ID: s3invoke`).
- `week2/02-s3-4layer-security-test.png` — Kết quả `infra/test_security.sh` (`2026-12-16T02:40:14Z`) kiểm thử cả 4 lớp `Deny` đều trả về `AccessDenied` và ca hợp lệ `aws:kms` (`BucketKey=True`).
- `week2/03-week2-3flows-and-export.png` — Kết quả `infra/test_week2_flows.sh` (`2026-12-16T02:43:42Z`): 2 Lambda, S3 trigger, Log Retention 14 ngày, bảng 6 mẫu thuộc 3 luồng và xuất CSV/JSON.
- `week2/04-dynamodb-documents-3flows.png` — AWS DynamoDB Console bảng `Documents` (`December 16, 2026 09:59:42`) chứa đủ 6 bản ghi thuộc 3 luồng `invoice`, `receipt`, `form`.
- `week2/05-s3-exports-console.png` — AWS S3 Console thư mục `exports/2026-12-16T02-44-30Z/` chứa 4 tệp `documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json`.
- `week2/06a-sns-email-invoice.png` — Email cảnh báo SNS nhận được cho luồng `invoice` (`INV_021.jpg`).
- `week2/06b-sns-email-receipt.png` — Email cảnh báo SNS nhận được cho luồng `receipt` (`RCP_021.jpg`).
- `week2/06c-sns-email-form.png` — Email cảnh báo SNS nhận được cho luồng `form` (`FRM_022.png`).

## Tuần 3 — Batch 66 mẫu, CloudWatch Metric Math + 2 Alarms, Eval F1, Right-to-Delete & DR Drill PITR (`docs/screenshots/week3/`)

- `week3/01-cloudwatch-dashboard-metric-math.png` — CloudWatch Console Dashboard `DocDigitize-Textract-Dashboard` (khung `1h`, Account `5500-1690-3850`, `us-east-1`, `2026-12-24`) hiển thị biểu đồ Metric Math `Manual Review Rate (%)` vượt ngưỡng `35%`, lưu lượng 66 chứng từ, `AvgConfidence` theo loại và Lambda Health.
- `week3/02-cloudwatch-alarms.png` — CloudWatch Alarms (`2026-12-24 14:48:10 UTC`) hiển thị `DocDigitize-Textract-FailedDocuments` (`OK`) và `DocDigitize-Textract-HighManualReviewRate` (`In alarm`).
- `week3/03-sns-alarm-email.png` — Email cảnh báo SNS từ CloudWatch Alarm `ALARM: "DocDigitize-Textract-HighManualReviewRate"` nhận lúc `21:48` tại `24110246@student.hcmute.edu.vn` (`45.3125 > 35.0`, `100 * (m_review / FILL(m_total, 1))`).
- `week3/04-dynamodb-66-docs.png` — DynamoDB Console bảng `Documents` (`December 24, 2026, 21:56:22`, trang 1 hiển thị `50` mục đầu tiên kèm nút `Retrieve next page` trên tổng `66` bản ghi).
- `week3/05-s3-batch66-exports.png` — S3 Console thư mục `exports/2026-12-24T14-48-24Z/` (`December 24, 2026, 21:48:25 UTC+07:00`) chứa đủ 4 tệp export batch 66 chứng từ (`documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json`).
- `week3/06-dynamodb-dr-restored.png` — DynamoDB Console danh sách bảng (`December 24, 2026, 22:14 UTC+07:00`) hiển thị 2 bảng `Documents` và `Documents-restored` đều ở trạng thái `Active` (có GSI `1`).
- `week3/07-lambda-cutover-restored-table.png` — Lambda Console hàm `docdigitize-process-document` (`Last updated 12/24/2026, 10:15:17 PM GMT+7`) với biến môi trường `TABLE_NAME = Documents-restored` sau DR cutover.
- `week3/08-s3-exports-after-rtd-and-dr.png` — S3 Console thư mục `exports/` hiển thị 2 thư mục sạch sau Right-to-Delete (`2026-12-24T14-59-22Z/`) và sau DR Cutover (`2026-12-24T15-10-57Z/`), không còn bản export cũ chứa bản ghi đã xóa.

## Tuần 4 — Tái lập hạ tầng (Reproducibility), Chi phí thực tế & Dọn dẹp (`docs/screenshots/week4/`)

- `week4/01-reproducibility-live-terminal.png` — Kết quả chạy `infra/verify_reproducibility.sh --live --clean-first` (`Account 550016903850`, `us-east-1`, `2026-12-30`): PASS `4/4` lớp Deny S3 trên bucket mới `docdigitize-550016903850-1518`, E2E smoke test `INV_001.jpg` (`PROCESSED`), export `SSE=aws:kms` (`BucketKey=True`), CloudWatch sẵn sàng (`total 295s`).
- `week4/02-s3-rebuilt-bucket.png` — S3 Console (`Account 5500-1690-3850`, `us-east-1`) xác nhận bucket mới `docdigitize-550016903850-1518` tạo lúc `December 30, 2026, 21:39:35 (UTC+07:00)`.
- `week4/03-dynamodb-rebuilt-item.png` — DynamoDB Console bảng `Documents` (`Account 5500-1690-3850`, `us-east-1`) hiển thị bản ghi `doc_id: 467708ec7fce2d03` (`incoming/invoice/INV_001.jpg`, `PROCESSED`, `avg_confidence=99.98`, `min_confidence=99.83`, `processed_at: 2026-12-30T14:41:51Z`).
- `week4/04-learner-lab-cost.png` — AWS Academy Learner Lab ngày `30/12/2026` xác nhận chi phí thực tế là `Used $5.9 of $50` (cập nhật `$6.1 of $50` ngày `31/12/2026`) kèm tab `Subscription confirmed`.
- `week4/05-billing-home-cost-breakdown.png` — AWS Billing and Cost Management Home (`Account 5500-1690-3850`, `31/12/2026`) hiển thị `Month-to-date cost: $6.06` và biểu đồ chi phí theo dịch vụ (`Amazon Textract`, `AWS KMS`, `Amazon CloudWatch`, `S3`, `DynamoDB`).
- `week4/06-cost-explorer-dec2026.png` — AWS Cost Explorer giai đoạn `2026-12-01` đến `2026-12-31` liệt kê đủ các dịch vụ phát sinh và chi phí ròng `$0.00` sau AWS Academy Credit.
- `week4/07-cleanup-s3-empty.png` — S3 Console (`Account 5500-1690-3850`, `us-east-1`, `31/12/2026`) xác nhận `General purpose buckets (0)` sau khi chạy `cleanup.sh --delete-kms`.
- `week4/08-cleanup-dynamodb-empty.png` — DynamoDB Console (`Account 5500-1690-3850`, `us-east-1`, `December 31, 2026, 23:34 UTC+7:00`) xác nhận `Tables (0)`.
- `week4/09-cleanup-kms-pending-deletion.png` — KMS Console (`Account 5500-1690-3850`, `us-east-1`, `31/12/2026`) xác nhận 2 khóa `docdigitize-s3` và `docdigitize-ddb` chuyển sang trạng thái `Pending deletion` (7 ngày — Crypto-Shredding).
