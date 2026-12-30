# Weekly Worklog — Tuần 4 (Cá nhân — Hoàn thành trước 01/01/2027)

- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` — Email: `24110246@student.hcmute.edu.vn`
- **Mục tiêu Tuần 4:** Kiểm thử khả năng tái lập hạ tầng, đối chiếu lại số liệu `13/18` trường đạt `F1=1.0000`, thống kê chi phí thực tế, hoàn thiện báo cáo Tuần 4 và báo cáo cuối kỳ, quay Video Demo (<= 10 phút) và dọn dẹp tài nguyên AWS. Công việc chia đều 3 ngày `29/12`, `30/12`, `31/12` trước hạn `01/01`.

| STT | Ngày | Hạng mục công việc | Chi tiết thực hiện | Trạng thái | Thời lượng |
| :-: | :-: | :--- | :--- | :---: | :---: |
| 1 | 29/12 | Chuẩn hóa tái lập và kiểm thử cục bộ | Cập nhật runbook đủ 4 tuần trong `README.md`, thêm `wait table-not-exists` vào `infra/cleanup.sh`, sửa lại `13/18` trường đạt `F1=1.0000` trong `docs/worklog/week3.md`, viết `infra/verify_reproducibility.sh` và thêm unit test kiểm tra khớp dữ liệu (`17/17` bash syntax đạt, `13/13` pytest đạt), lưu log `docs/week4-outputs/reproducibility_output.txt`. | [x] Hoàn thành | 2.5h |
| 2 | 30/12 | Tái lập Live AWS, thống kê chi phí và viết Báo cáo Tuần 4 | Chạy `bash infra/verify_reproducibility.sh --live --clean-first` trên AWS Learner Lab (`550016903850`, `us-east-1`): xóa bucket `7195` và 2 bảng cũ rồi dựng mới từ `01` đến `06` (bucket `docdigitize-550016903850-1518`, bảng `Documents`, 2 Lambda, CloudWatch) trong `255s`, đạt 4/4 lớp Deny S3 và smoke test `INV_001.jpg` (`PROCESSED`, tổng `295s`); bấm xác nhận lại email SNS; ghi nhận chi phí thực tế `$5.90 / $50.00` tại `docs/cost-analysis.md`, lưu 4 ảnh `docs/screenshots/week4/01..04*.png` và viết `docs/Baocao_Tuan4.md`. | [x] Hoàn thành | 3.0h |
| 3 | 31/12 | Quay Video Demo, dọn tài nguyên, xuất PDF và làm Báo cáo Cuối kỳ | Chụp thêm AWS Billing/Cost Explorer (nếu Learner Lab cho xem), quay Video Demo (<= 10 phút) trên hệ thống đang chạy, chạy `bash infra/cleanup.sh` (kèm ảnh Console đã xóa sạch tài nguyên), xuất `docs/Baocao_Tuan4.pdf` và hoàn thiện Báo cáo Tổng kết Cuối kỳ trước hạn `01/01`. | [ ] Dự kiến | 3.0h |

- **Tổng thời lượng Tuần 4:** 8.5 giờ (`2.5h + 3.0h + 3.0h`, đạt mức >= 8.0 giờ/tuần).
