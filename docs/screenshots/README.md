# Checklist Minh chứng AWS (Screenshots)

> **Quy tắc bắt buộc:** Mọi ảnh chụp màn hình / terminal minh chứng phải hiển thị rõ **AWS Account ID**, **Region (`us-east-1`)** và **Thời gian thực thi (UTC / giờ hệ thống)**.

## Danh mục ảnh cần chụp khi chạy trên AWS Academy Learner Lab

- [ ] `01-identity-and-tags.png` — Kết quả `bash infra/00_smoke_test.sh` (hiển thị `aws sts get-caller-identity`, Region `us-east-1`, Textract smoke test OK).
- [ ] `02-kms-cmks.png` — AWS KMS Console hiển thị 2 khóa CMK tách biệt (`alias/docdigitize-s3`, `alias/docdigitize-ddb`), trạng thái `Enabled`, Key Rotation = `Enabled` và Tags `Project`, `Owner`.
- [ ] `03-s3-security-test.png` — Terminal chạy `bash infra/test_security.sh` chứng minh: không header -> `AccessDenied`, `AES256` -> `AccessDenied`, `aws:kms` + CMK -> Thành công + `head-object` (`BucketKey: true`).
- [ ] `04-dynamodb-table.png` — DynamoDB Console bảng `Documents` hiển thị KMS CMK encryption, GSI `status-processed_at-index`, PITR = `Enabled`, TTL `expires_at` = `Enabled`.
- [ ] `05-pipeline-processed-vs-review.png` — Bản ghi DynamoDB so sánh 1 tài liệu `PROCESSED` vs 1 tài liệu `NEEDS_REVIEW` (hiện rõ `avg_confidence`, `min_confidence`, `review_reasons`).
- [ ] `06-sns-email-alert.png` — Hộp thư thật nhận email cảnh báo `[DocDigitize] Manual Review Required` từ Amazon SNS.
- [ ] `07-cloudwatch-dashboard-alarms.png` — CloudWatch Dashboard `DocDigitize-Textract-Dashboard` (biểu đồ Metric Math `Manual Review Rate %`, `AvgConfidence` theo `DocType`) và 2 CloudWatch Alarms.
- [ ] `08-csv-exports.png` — Thư mục `s3://<BUCKET>/exports/<timestamp>/` chứa đủ 4 file (`documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json`) và nội dung mẫu.
- [ ] `09-eval-66-docs.png` — Terminal chạy `python eval/evaluate.py` và bảng `eval/results/per_field_metrics.csv` (66 tài liệu, Per-Field Precision/Recall/F1 + Quality Gate Catch Rate).
- [ ] `10-dr-drill-pitr.png` — Terminal chạy `bash infra/dr_drill.sh` (`INTEGRITY CHECK PASSED: 100% Item Count & SHA-256 Hash Match!`, Actual RPO & RTO) + bảng `Documents-restored` trên Console.
- [ ] `11-billing-and-cleanup.png` — Ảnh chi phí thực tế trên AWS Learner Lab Budget và terminal chạy `bash infra/cleanup.sh`.
