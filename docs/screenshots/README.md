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
