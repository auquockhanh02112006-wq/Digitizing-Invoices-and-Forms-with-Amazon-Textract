# Checklist Minh chứng AWS (Screenshots)

> **Quy tắc bắt buộc:** Mọi ảnh chụp màn hình AWS Console / Terminal đều hiển thị rõ **AWS Account ID (`550016903850`)**, **Region (`us-east-1` / `United States (N. Virginia)`)** và **Thời gian thực thi (UTC / GMT+7)**.

## Tuần 1 — Hạ tầng nền (5 ảnh AWS chuẩn tại `docs/screenshots/week1/`, khớp 1-1 với `docs/Baocao_Tuan1.pdf`)

- [x] `week1/01-smoke-test-sts-textract.png` — Kết quả `bash infra/00_smoke_test.sh` (`Account 550016903850`, `Region us-east-1`, `UTC Time 2026-12-09T15:35:40Z`, Textract `67 blocks detected` trên `INV_001.jpg`).
- [x] `week1/02-kms-s3-rotation.png` — AWS KMS Console khóa CMK #1 (`alias/docdigitize-s3`, `Account ID: 5500-1690-3850`, `us-east-1`, `Dec 09, 2026 21:40 GMT+7`, `Automatic key rotation = Enabled`, chu kỳ `365` ngày).
- [x] `week1/03-kms-s3-tags.png` — AWS KMS Console tab Tags (`Owner=24110246`, `Project=DocDigitize-Textract`, `Account ID: 5500-1690-3850`, `us-east-1`, `Dec 09, 2026 21:40 GMT+7`).
- [x] `week1/04-kms-ddb-key-policy.png` — AWS KMS Console khóa CMK #2 (`alias/docdigitize-ddb`, `Account ID: 5500-1690-3850`, `us-east-1`, `Dec 09, 2026 21:40 GMT+7`) và `Key policy` tách biệt cho DynamoDB.
- [x] `week1/05-s3-ddb-sns-foundation.png` — Kiểm chứng tổng hợp hạ tầng nền `bash infra/verify_week1_infra.sh` (`Account 550016903850`, `us-east-1`, `2026-12-16T02:42:50Z`): 2 CMK, S3 `docdigitize-550016903850-7195` (Block Public Access + SSE-KMS + BucketKey + 4-Layer Policy + Lifecycle), DynamoDB bảng gốc `Documents` (CMK + GSI + PITR + TTL) và SNS `textract-manual-review` (`Confirmed`).
