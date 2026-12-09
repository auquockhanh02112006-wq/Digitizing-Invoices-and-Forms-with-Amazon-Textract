# Weekly Worklog — Tuần 3 (Cá nhân / Solo)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Mục tiêu Tuần 3:** Chạy batch 66 tài liệu, dựng CloudWatch Dashboard & Alarms, đánh giá Per-Field Precision/Recall/F1, kiểm thử Right-to-Delete và thực hiện diễn tập DR Drill (DynamoDB PITR).

| STT | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng | Minh chứng |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | Upload batch 66 tài liệu & CloudWatch Monitoring | Chạy `bash infra/upload_samples.sh` (66/66 thành công: 39 `PROCESSED`, 27 `NEEDS_REVIEW`, 0 `FAILED`) và `bash infra/06_cloudwatch.sh`; kiểm tra biểu đồ Metric Math (`Manual Review Rate %` vượt ngưỡng 35%) và 2 Alarms. | [x] Hoàn thành | 2.0h | `docs/screenshots/07-cloudwatch-dashboard-alarms.png` |
| 2 | Xuất CSV & đánh giá độ chính xác 66 tài liệu | Gọi `docdigitize-export-csv` (xuất 4 file lên `exports/2026-12-09T14-48-14Z/`); chạy `eval/evaluate.py` đạt **Macro Precision `0.9669`, Recall `0.9646`, F1 `0.9658`**, **Error Catch Rate `76.92%`**. | [x] Hoàn thành | 2.5h | `eval/results/per_field_metrics.csv`, `08/09-*.png` |
| 3 | Kiểm thử xóa dữ liệu & tài liệu hóa Right-to-Delete | Hoàn thiện SOP Right-to-Delete + Crypto-Shredding tại `docs/retention-deletion.md`, xác minh xóa hàng loạt trên DynamoDB (66 -> 0) và dọn dẹp sạch S3/DynamoDB qua `infra/cleanup.sh`. | [x] Hoàn thành | 1.5h | `docs/retention-deletion.md`, `11-billing-and-cleanup.png` |
| 4 | Diễn tập DR Drill với DynamoDB PITR | Chạy `bash infra/dr_drill.sh`, kiểm chứng khớp **100% SHA-256** (`66:6d942346...`) trên `Documents-restored`, ghi nhận **Actual RPO = `296.64s`**, **Actual RTO = `291s`** vào `docs/dr-drill-report.md`. | [x] Hoàn thành | 2.5h | `docs/dr-drill-log.txt`, `docs/dr-drill-report.md`, `10-*.png` |

- **Tổng thời lượng mục tiêu Tuần 3:** **8.5 giờ** *(>= 8.0 giờ/tuần)*
