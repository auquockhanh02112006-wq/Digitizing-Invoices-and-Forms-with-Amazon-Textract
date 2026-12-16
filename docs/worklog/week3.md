# Weekly Worklog — Tuần 3 (Cá nhân / Solo — Kế hoạch dự kiến)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Mục tiêu Tuần 3:** Chạy batch 66 tài liệu, dựng CloudWatch Dashboard & Alarms, đánh giá Per-Field Precision/Recall/F1, kiểm thử Right-to-Delete và thực hiện diễn tập DR Drill (DynamoDB PITR).

| STT | Hạng mục công việc dự kiến | Chi tiết dự kiến | Trạng thái | Thời lượng dự kiến |
| :-: | :--- | :--- | :---: | :---: |
| 1 | Upload batch 66 tài liệu & CloudWatch Monitoring | Chạy `bash infra/upload_samples.sh` và `bash infra/06_cloudwatch.sh`; theo dõi biểu đồ Metric Math (`Manual Review Rate %`) và 2 CloudWatch Alarms. | [ ] Dự kiến | 2.0h |
| 2 | Xuất CSV & đánh giá độ chính xác 66 tài liệu | Gọi `docdigitize-export-csv` trên toàn bộ 66 bản ghi; chạy `eval/evaluate.py` tính Per-Field Precision, Recall, F1 và Error Catch Rate. | [ ] Dự kiến | 2.5h |
| 3 | Kiểm thử xóa dữ liệu & tài liệu hóa Right-to-Delete | Kiểm chứng quy trình Right-to-Delete + Crypto-Shredding theo `docs/retention-deletion.md`. | [ ] Dự kiến | 1.5h |
| 4 | Diễn tập DR Drill với DynamoDB PITR | Chạy `bash infra/dr_drill.sh`, khôi phục PITR sang `Documents-restored`, đối chiếu mã băm SHA-256 và đo thực tế RPO/RTO. | [ ] Dự kiến | 2.5h |

- **Tổng thời lượng dự kiến Tuần 3:** **8.5 giờ** *(>= 8.0 giờ/tuần)*
