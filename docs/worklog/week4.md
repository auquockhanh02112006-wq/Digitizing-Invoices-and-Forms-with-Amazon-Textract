# Weekly Worklog — Tuần 4 (Cá nhân / Solo)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Mục tiêu Tuần 4:** Kiểm thử khả năng tái lập hạ tầng (Reproducibility), tổng hợp chi phí thực tế, hoàn thiện báo cáo cuối kỳ, quay Video Demo <= 10 phút, luyện vấn đáp và dọn dẹp sạch tài nguyên.

| STT | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng | Minh chứng |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | Reproducibility & End-to-End Verification | Triển khai sạch toàn bộ hạ tầng từ script `infra/01` -> `06` tự động (< 5 phút), xác minh lại `00_smoke_test.sh`, `test_security.sh`, `evaluate.py` và bộ unit test `pytest`. | [x] Hoàn thành | 2.0h | `docs/screenshots/01..10-*.png`, `pytest` |
| 2 | Hoàn thiện Báo cáo cuối kỳ & Minh chứng | Tổng hợp toàn bộ số liệu Precision/Recall/F1 (`0.9658`), Quality Gate Catch Rate (`76.92%`), RPO/RTO (`296.64s` / `291s`), ảnh Learner Lab Budget và trọn bộ 11 ảnh minh chứng. | [x] Hoàn thành | 3.0h | `docs/screenshots/`, `docs/dr-drill-report.md`, `README.md` |
| 3 | Quay Video Demo (<= 10 phút) & Ôn Vấn đáp | Chuẩn bị kịch bản demo và ôn vấn đáp về Textract, KMS Policy, S3 Policy 4 lớp, Quality Gate và PITR DR. | [ ] Chuẩn bị bảo vệ | 2.5h | Video Demo (cập nhật trước ngày bảo vệ) |
| 4 | Dọn dẹp tài nguyên & Crypto-Shredding | Đã chạy `bash infra/cleanup.sh` xóa sạch S3, DynamoDB (`Documents`, `Documents-restored`), Lambda, SNS, CloudWatch và giữ lại 2 CMK đến sau buổi chấm (`--delete-kms` khi kết thúc môn). | [x] Hoàn thành | 1.0h | `docs/screenshots/11-billing-and-cleanup.png` |

- **Tổng thời lượng mục tiêu Tuần 4:** **8.5 giờ** *(>= 8.0 giờ/tuần)*
