# Checklist Minh chứng AWS (Screenshots)

> **Quy tắc bắt buộc:** Mọi ảnh chụp màn hình / terminal minh chứng phải hiển thị rõ **AWS Account ID**, **Region (`us-east-1`)** và **Thời gian thực thi (UTC / giờ hệ thống)**.

## Danh mục ảnh cần chụp khi chạy trên AWS Academy Learner Lab

- [x] `01-identity-and-tags.png` — Kết quả `bash infra/00_smoke_test.sh` (Account `550016903850`, Region `us-east-1`, Textract smoke test OK).
- [x] `02a-kms-keys-list.png`, `02b-kms-rotation.png`, `02c-kms-tags.png` — AWS KMS Console hiển thị 2 khóa CMK tách biệt (`docdigitize-s3`, `docdigitize-ddb`), Auto-Rotation `Enabled` và Tags `Project`, `Owner`.
- [x] `03-s3-security-test.png` — Terminal chạy `bash infra/test_security.sh` (không header -> `AccessDenied`, `AES256` -> `AccessDenied`, `aws:kms` + CMK -> Thành công + `BucketKey: True`).
- [x] `04a-dynamodb-settings-kms.png`, `04b-dynamodb-ttl-encryption.png`, `04c-dynamodb-gsi-indexes.png`, `04d-dynamodb-live-count-66.png` — DynamoDB Console bảng `Documents-restored` (KMS CMK, GSI `status-processed_at-index`, PITR `On`, TTL `expires_at`, live count `66`).
- [x] `05a-pipeline-processed.png`, `05b-pipeline-needs-review.png` — Bản ghi DynamoDB so sánh `PROCESSED` (`INV_013.jpg`) vs `NEEDS_REVIEW` (`FRM_012.png`).
- [x] `06-sns-email-alert.png` — Hộp thư thật nhận email cảnh báo `[DocDigitize] Manual Review Required: FRM_022.png` từ Amazon SNS.
- [x] `07a-cloudwatch-dashboard.png`, `07b-cloudwatch-alarms.png` — CloudWatch Dashboard `DocDigitize-Textract-Dashboard` và 2 CloudWatch Alarms.
- [x] `08-csv-exports.png` — Thư mục `s3://docdigitize-550016903850-7195/exports/2026-12-09T14-48-14Z/` chứa đủ 4 file CSV/JSON.
- [x] `09-eval-66-docs.png` — Terminal chạy `eval/evaluate.py` và bảng `eval/results/per_field_metrics.csv` (Macro F1 `0.9658`, Catch Rate `76.92%`).
- [x] `10a-dr-drill-log.png`, `10b-dr-drill-console.png` — Log `docs/dr-drill-log.txt` (100% SHA-256 Match, Actual RPO `296.64s`, RTO `291s`) + bảng `Documents-restored` trên Console.
- [x] `11a-learner-lab-budget.png`, `11b-cleanup.png` — Ngân sách Learner Lab và kết quả chạy `infra/cleanup.sh`.
