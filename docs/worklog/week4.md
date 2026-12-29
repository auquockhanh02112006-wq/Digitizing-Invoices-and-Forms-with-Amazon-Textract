# Weekly Worklog — Tuần 4 (Cá nhân / Solo — Hoàn tất trước 01/01/2027)

- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246` — **Email:** `24110246@student.hcmute.edu.vn`
- **Mục tiêu Tuần 4:** Kiểm thử khả năng tái lập hạ tầng (Reproducibility) & đối chiếu nhất quán số liệu (`13/18` trường `F1=1.0000`), tổng hợp chi phí thực tế, hoàn thiện báo cáo cuối kỳ, quay Video Demo <= 10 phút, luyện vấn đáp và dọn dẹp sạch tài nguyên — chia đều 3 ngày làm việc **`29/12`, `30/12`, `31/12`** (hoàn tất trước `01/01`).

| STT | Ngày | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng |
| :-: | :-: | :--- | :--- | :---: | :---: |
| 1 | 29/12 | Chuẩn hóa Reproducibility & Kiểm thử nhất quán cục bộ | Cập nhật runbook đầy đủ Tuần 1–4 trong `README.md`, bổ sung `wait table-not-exists` trong `infra/cleanup.sh`, đính chính `13/18` trường `F1=1.0000` khớp `eval/results/per_field_metrics.csv`, xây dựng `infra/verify_reproducibility.sh` + unit test kiểm chứng nhất quán (`17/17` bash syntax PASS, `13/13` pytest PASS) và lưu log `docs/week4-outputs/reproducibility_output.txt`. | [x] Hoàn thành | 2.5h |
| 2 | 30/12 | Tái lập Live AWS, Phân tích Chi phí thực tế & Báo cáo Cuối kỳ | Chạy `bash infra/verify_reproducibility.sh --live --clean-first` trên AWS Learner Lab (lưu log + ảnh Console tái lập), thu thập chi phí thực tế Learner Lab & ước tính `us-east-1`, tổng hợp đầy đủ Tuần 1–4 (`13/18` trường `F1=1.0000`, DR PITR, Right-to-Delete, chi phí, khai báo AI) vào Báo cáo cuối kỳ (MD + PDF < 5 MB). | [ ] Dự kiến | 3.0h |
| 3 | 31/12 | Quay Video Demo, Cleanup (Crypto-Shredding) & Chốt nộp trước 01/01 | Quay Video Demo (<= 10 phút) theo kịch bản trên hệ thống AWS đang chạy, chạy `bash infra/cleanup.sh` (và `--delete-kms` nếu không cần giữ đến buổi bảo vệ) kèm ảnh Console sạch tài nguyên, chốt worklog & nộp trước `01/01`. | [ ] Dự kiến | 3.0h |

- **Tổng thời lượng dự kiến Tuần 4:** **8.5 giờ** *(chia đều 3 ngày: `2.5h + 3.0h + 3.0h`, >= 8.0 giờ/tuần)*
