# Weekly Worklog — Tuần 3 (Cá nhân / Solo)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Mục tiêu Tuần 3:** Chạy batch 66 tài liệu, dựng CloudWatch Dashboard & Alarms, đánh giá Per-Field Precision/Recall/F1, kiểm thử Right-to-Delete và thực hiện diễn tập DR Drill (DynamoDB PITR).

| STT | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng | Minh chứng |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | Upload batch 66 tài liệu & CloudWatch Monitoring | Chạy `bash infra/upload_samples.sh` và `bash infra/06_cloudwatch.sh`; kiểm tra biểu đồ Metric Math (`Manual Review Rate %`), `AvgConfidence` và 2 Alarms. | [ ] Chưa thực hiện | 2.0h | `docs/screenshots/07-cloudwatch-dashboard-alarms.png` |
| 2 | Xuất CSV & đánh giá độ chính xác 66 tài liệu | Gọi `docdigitize-export-csv`, tải 3 CSV + `quality_summary.json`; chạy `python eval/evaluate.py` xuất `per_field_metrics.csv` và phân tích lỗi OCR. | [ ] Chưa thực hiện | 2.5h | `eval/results/per_field_metrics.csv`, `08/09-*.png` |
| 3 | Kiểm thử quy trình Right-to-Delete | Thực hành xóa thử 1 chứng từ theo SOP trong `docs/retention-deletion.md` và xác nhận bản xuất CSV mới không còn bản ghi đó. | [ ] Chưa thực hiện | 1.5h | Log CLI |
| 4 | Diễn tập DR Drill với DynamoDB PITR | Chạy `bash infra/dr_drill.sh`, kiểm chứng khớp 100% SHA-256 trên `Documents-restored`, cập nhật số đo RPO & RTO vào `docs/dr-drill-report.md`. | [ ] Chưa thực hiện | 2.5h | `docs/dr-drill-log.txt`, `docs/dr-drill-report.md`, `10-*.png` |

- **Tổng thời lượng mục tiêu Tuần 3:** **8.5 giờ** *(>= 8.0 giờ/tuần)*
