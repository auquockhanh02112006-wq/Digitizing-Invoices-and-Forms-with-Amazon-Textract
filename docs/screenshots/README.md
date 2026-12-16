# Checklist Minh chứng AWS (Screenshots)

> **Quy tắc bắt buộc:** Mọi ảnh chụp màn hình AWS Console / Terminal đều hiển thị rõ **AWS Account ID (`550016903850`)**, **Region (`us-east-1` / `United States (N. Virginia)`)** và **Thời gian thực thi (UTC / GMT+7)**.

## Tuần 1 — Hạ tầng nền (5 ảnh AWS chuẩn tại `docs/screenshots/week1/`, khớp 1-1 với `docs/Baocao_Tuan1.pdf`)

- [x] `week1/01-smoke-test-sts-textract.png` — Kết quả `bash infra/00_smoke_test.sh` (`Account 550016903850`, `Region us-east-1`, `UTC Time 2026-12-09T15:35:40Z`, Textract `67 blocks detected` trên `INV_001.jpg`).
- [x] `week1/02-kms-s3-rotation.png` — AWS KMS Console khóa CMK #1 (`alias/docdigitize-s3`, `Account ID: 5500-1690-3850`, `us-east-1`, `Dec 09, 2026 21:40 GMT+7`, `Automatic key rotation = Enabled`, chu kỳ `365` ngày).
- [x] `week1/03-kms-s3-tags.png` — AWS KMS Console tab Tags (`Owner=24110246`, `Project=DocDigitize-Textract`, `Account ID: 5500-1690-3850`, `us-east-1`, `Dec 09, 2026 21:40 GMT+7`).
- [x] `week1/04-kms-ddb-key-policy.png` — AWS KMS Console khóa CMK #2 (`alias/docdigitize-ddb`, `Account ID: 5500-1690-3850`, `us-east-1`, `Dec 09, 2026 21:40 GMT+7`) và `Key policy` tách biệt cho DynamoDB.
- [x] `week1/05-s3-ddb-sns-foundation.png` — Kiểm chứng tổng hợp hạ tầng nền `bash infra/verify_week1_infra.sh` (`Account 550016903850`, `us-east-1`, `2026-12-16T02:42:50Z`): 2 CMK, S3 `docdigitize-550016903850-7195` (Block Public Access + SSE-KMS + BucketKey + 4-Layer Policy + Lifecycle), DynamoDB bảng gốc `Documents` (CMK + GSI + PITR + TTL) và SNS `textract-manual-review` (`Confirmed`).

## Tuần 2 — 2 Lambda + S3 Trigger, Bucket Policy 4 lớp, 3 luồng & SNS (9 ảnh AWS chuẩn tại `docs/screenshots/week2/`, khớp 1-1 với `docs/Baocao_Tuan2.pdf`)

- [x] `week2/01a-lambda-functions-list.png` — AWS Lambda Console hiển thị 2 hàm `docdigitize-process-document` và `docdigitize-export-csv` (`Python 3.12`, `Account 5500-1690-3850`, `us-east-1`, `Last updated 12/16/2026, 9:51:51 AM GMT+7`).
- [x] `week2/01b-lambda-s3-trigger.png` — Cấu hình S3 Trigger `DocDigitizeIncomingTrigger` (`s3:ObjectCreated:*`, `Prefix: incoming/`, `Statement ID: s3invoke`, `Source account: 550016903850`) gắn vào `docdigitize-process-document`.
- [x] `week2/02-s3-4layer-security-test.png` — Terminal chạy `bash infra/test_security.sh` (`Account 550016903850`, `us-east-1`, `2026-12-16T02:40:14Z`) kiểm chứng đủ **4 lớp `Deny`** (`DenyNonTLSRequests`, `DenyMissingEncryptionHeader`, `DenyNonKMSEncryptionAlgorithm`, `DenyWrongKMSKeyId`) đều trả `AccessDenied` từ resource-based policy và ca chuẩn `aws:kms` + `docdigitize-s3` (`BucketKey=True`).
- [x] `week2/03-week2-3flows-and-export.png` — Terminal chạy `bash infra/test_week2_flows.sh` (`Account 550016903850`, `us-east-1`, `2026-12-16T02:43:42Z`): kiểm tra 2 Lambda, S3 trigger `incoming/`, CloudWatch Logs retention `14` ngày, kết quả 6 chứng từ cho đủ 3 luồng `invoice`/`receipt`/`form`, gọi `docdigitize-export-csv` và xác nhận `HeadObject` (`SSE=aws:kms`, `BucketKey=True`).
- [x] `week2/04-dynamodb-documents-3flows.png` — AWS DynamoDB Console bảng gốc `Documents` (`Scan started on December 16, 2026, 09:59:42`, `Account 5500-1690-3850`, `us-east-1`) hiển thị đủ 6 bản ghi của cả 3 luồng kèm `avg_confidence`, `min_confidence`, `low_conf_fields`, `expires_at (TTL)`.
- [x] `week2/05-s3-exports-console.png` — AWS S3 Console thư mục `s3://docdigitize-550016903850-7195/exports/2026-12-16T02-44-30Z/` (`December 16, 2026, 09:44:31 UTC+07:00`) chứa đủ 4 file export `documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json`.
- [x] `week2/06a-sns-email-invoice.png` — Email cảnh báo SNS thật luồng **`invoice`** (`[DocDigitize] Manual Review Required: INV_021.jpg`, `09:44`, `arn:aws:sns:us-east-1:550016903850:textract-manual-review`) ghi rõ `LineItem` thấp và `Arithmetic mismatch: SUBTOTAL (1637.00) + TAX (163.71) != TOTAL (1800.00)`.
- [x] `week2/06b-sns-email-receipt.png` — Email cảnh báo SNS thật luồng **`receipt`** (`[DocDigitize] Manual Review Required: RCP_021.jpg`, `09:44`, `arn:aws:sns:us-east-1:550016903850:textract-manual-review`) ghi rõ `Fields below 82.0%: LineItem[2].PRICE, LineItem[2].EXPENSE_ROW`.
- [x] `week2/06c-sns-email-form.png` — Email cảnh báo SNS thật luồng **`form`** (`[DocDigitize] Manual Review Required: FRM_022.png`, `09:44`, `arn:aws:sns:us-east-1:550016903850:textract-manual-review`) ghi rõ `Fields below 82.0%: Urgent Request`.
