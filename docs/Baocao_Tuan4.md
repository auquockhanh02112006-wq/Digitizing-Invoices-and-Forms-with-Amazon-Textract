# BÁO CÁO TUẦN 4 — HỌC PHẦN ĐIỆN TOÁN ĐÁM MÂY

**Sinh viên thực hiện: Âu Quốc Khánh — MSSV: `24110246` (Cá nhân)**

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** [https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract)
- **Lịch sử commit theo ngày làm việc trong Tuần 4 (`29/12` đến `31/12`, hoàn thành trước hạn `01/01`):**
  - [`763d318`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/763d318) (`29/12/2026`) — Thêm script kiểm thử tái lập `infra/verify_reproducibility.sh`, thêm `wait table-not-exists` trong `infra/cleanup.sh`, sửa lại số `13/18` trường đạt `F1=1.0000` trong `docs/worklog/week3.md`, bổ sung unit test kiểm tra khớp dữ liệu `eval/results/` (`pytest` 13/13 đạt) và cập nhật runbook đủ 4 tuần trong `README.md`.
  - Commit Ngày 2 (`30/12/2026`) — Chạy kiểm thử xóa và dựng lại toàn bộ hạ tầng trên AWS (`verify_reproducibility.sh --live --clean-first`, tổng `295s`), lưu log tại `docs/week4-outputs/reproducibility_output.txt`, thống kê chi phí thực tế Learner Lab (`$5.90 / $50.00`) tại `docs/cost-analysis.md`, lưu 4 ảnh chụp tại `docs/screenshots/week4/01..04*.png` và viết `docs/Baocao_Tuan4.md`.
  - Dự kiến Commit Ngày 3 (`31/12/2026`) — Quay Video Demo (<= 10 phút), chạy dọn dẹp tài nguyên (`infra/cleanup.sh`), lưu ảnh xác nhận Console sạch, chốt `docs/worklog/week4.md` và xuất file PDF `docs/Baocao_Tuan4.pdf` (< 5 MB) trước hạn `01/01`.

---

## 1. Mục tiêu Tuần 4 & Điều chỉnh theo Góp ý Tuần 3

- **Đối chiếu lại bảng per-field theo lưu ý 1 của Thầy:** Kiểm tra lại toàn bộ 18 dòng trong `eval/results/per_field_metrics.csv`, xác nhận chính xác có `13/18` trường đạt `F1 = 1.0000` (5 trường thấp hơn `1.0000` gồm: `form/Department 0.6364`, `invoice/VENDOR_NAME 0.8837`, `invoice/SUBTOTAL 0.9545`, `invoice/TOTAL 0.9545`, `receipt/VENDOR_NAME 0.9545`). Em đã sửa lại con số `14/18` bị nhầm trong `docs/worklog/week3.md` và thêm unit test `test_week3_eval_results_consistency` trong `tests/test_evaluate.py` để tự kiểm tra khớp giữa CSV và JSON mỗi lần chạy `pytest`.
- **Rải đều commit theo ngày làm việc theo lưu ý 2 của Thầy:** Chia công việc Tuần 4 thành 3 ngày làm việc (`29/12`, `30/12`, `31/12`), làm xong phần nào kiểm tra và đẩy commit ngay trong ngày đó, không dồn vào sát hạn `01/01`.
- **Kiểm thử tái lập hạ tầng (Reproducibility):** Xóa sạch tài nguyên cũ (giữ 2 khóa KMS), chạy lại bộ script `infra/01_kms.sh` đến `infra/06_cloudwatch.sh` để dựng bucket mới, bảng mới và 2 hàm Lambda mới, sau đó chạy lại kiểm thử S3 4 lớp và smoke test E2E.
- **Thống kê chi phí thực tế trên Learner Lab:** Ghi nhận số tiền đã tiêu từ Tuần 1 đến Tuần 4, đối chiếu đơn giá dịch vụ tại `us-east-1` và ước tính chi phí khi chạy 1,000 chứng từ/tháng.
- **Quay Video Demo và Dọn dẹp tài nguyên:** Quay video chạy thực tế trên AWS (<= 10 phút) rồi chạy `infra/cleanup.sh` để giải phóng tài nguyên trước khi nộp.

---

## 2. Bảng Công việc Thực hiện theo Ngày (Tuần 4)

| STT | Ngày | Hạng mục công việc | Nội dung thực hiện & tệp đối chiếu | Thời lượng | Trạng thái |
| :-: | :-: | :--- | :--- | :-: | :-: |
| 1 | `29/12` | Chuẩn hóa Reproducibility và kiểm thử cục bộ | Cập nhật runbook đủ 4 tuần trong `README.md`; thêm `wait table-not-exists` vào `infra/cleanup.sh`; sửa `13/18` trường đạt `F1=1.0000` trong `docs/worklog/week3.md`; viết `infra/verify_reproducibility.sh` và thêm unit test `test_week3_eval_results_consistency` (`17/17` script đạt `bash -n`, `13/13` `pytest` đạt). Commit `763d318`. | 2.5h | Hoàn thành |
| 2 | `30/12` | Tái lập Live AWS và thống kê chi phí thực tế | Chạy `bash infra/verify_reproducibility.sh --live --clean-first` trên Account `550016903850` (`us-east-1`): xóa bucket `7195` cùng 2 bảng cũ rồi dựng mới từ `01` đến `06` (bucket `docdigitize-550016903850-1518`, bảng `Documents`, 2 Lambda, CloudWatch) trong `255s`, đạt 4/4 lớp Deny S3 và smoke test `INV_001.jpg` (`doc_id: 467708ec7fce2d03`, `PROCESSED`, tổng `295s`). Ghi nhận chi phí thực tế `$5.90 / $50.00` trong `docs/cost-analysis.md` và lưu 4 ảnh `docs/screenshots/week4/01..04*.png`. | 3.0h | Hoàn thành |
| 3 | `31/12` | Quay Video Demo, dọn tài nguyên và chốt báo cáo | Quay Video Demo (<= 10 phút) trên hạ tầng vừa dựng; chạy `bash infra/cleanup.sh` (và `--delete-kms` nếu không cần giữ lại cho buổi hỏi đáp), lưu ảnh Console sau khi xóa sạch, cập nhật worklog và xuất `docs/Baocao_Tuan4.pdf` (< 5 MB) trước hạn `01/01`. | 3.0h | Kế hoạch ngày 31/12 |

**Tổng thời lượng Tuần 4:** 8.5 giờ (`2.5h + 3.0h + 3.0h`).

---

## 3. Kết quả Kiểm thử Tái lập Hạ tầng trên AWS

Chạy `bash infra/verify_reproducibility.sh --live --clean-first` lúc `2026-12-30T14:36:38Z` (log đầy đủ lưu ở `docs/week4-outputs/reproducibility_output.txt`, xem Hình 1 đến Hình 3):

| Bước kiểm thử | Nội dung thực thi | Kết quả ghi nhận trên AWS (`us-east-1`) |
| :--- | :--- | :--- |
| Offline 1/3 — Bash Syntax | Chạy `bash -n` cho toàn bộ `infra/*.sh` | Đạt — `17/17` script không lỗi cú pháp |
| Offline 2/3 — Unit Tests | Chạy `pytest -v` | Đạt — `13/13` test đạt (`10.54s`) |
| Offline 3/3 — Đối chiếu `eval/results/` | Kiểm tra khớp giữa `per_field_metrics.csv`, `evaluation_summary.json`, `error_cases.json` | Đạt — `13/18` trường đạt `F1=1.0000`; Macro `P=0.9669 / R=0.9646 / F1=0.9658`; Catch Rate `84.62%` (`11/13`) |
| Live 0/4 — Dọn hạ tầng cũ | Chạy `infra/cleanup.sh` (giữ 2 CMK), đợi xóa xong `Documents` và `Documents-restored` | Đạt — Xóa bucket cũ `docdigitize-550016903850-7195` (`74` objects), 2 Lambda, 2 bảng DynamoDB, CloudWatch và SNS; sinh tên bucket mới `docdigitize-550016903850-1518` |
| Live 1/4 — Dựng lại `01` đến `06` | Chạy lần lượt `01_kms.sh` đến `06_cloudwatch.sh` | Đạt — Dùng lại 2 CMK (`KeyRotationEnabled=True`), tạo bucket mới `1518` (SSE-KMS, BucketKey, Policy 4 lớp, Lifecycle), tạo bảng `Documents` (CMK, GSI, PITR, TTL), tạo SNS (đã bấm Confirm), deploy 2 Lambda kèm S3 trigger và Log Retention 14 ngày, dựng CloudWatch Dashboard và 2 Alarms (tổng thời gian dọn và dựng lại: `255s`) |
| Live 2/4 — S3 Policy 4 lớp | Chạy `infra/test_security.sh` trên bucket `1518` | Đạt — Cả `4/4` lớp Deny trả `AccessDenied`; ca hợp lệ `aws:kms` có `BucketKey=True` |
| Live 3/4 — Smoke Test E2E | Upload `INV_001.jpg` (SSE-KMS), chờ Lambda ghi DynamoDB rồi gọi `export-csv` | Đạt — `doc_id: 467708ec7fce2d03`, `status=PROCESSED`, `avg_confidence=99.98%`, `min_confidence=99.83%`, xuất `exports/2026-12-30T14-42-00Z/` (`SSE=aws:kms`, `BucketKey=True`) |
| Live 4/4 — CloudWatch | Kiểm tra Dashboard và 2 Alarms vừa tạo | Đạt — `DocDigitize-Textract-Dashboard` và 2 Alarms đã lên; tổng thời gian cả kịch bản là `295s` (4 phút 55 giây) |

---

## 4. Tổng hợp Số liệu Đánh giá & Chi phí Thực tế

### 4.1. Đối chiếu số liệu đánh giá (khớp `eval/results/per_field_metrics.csv`)

| Chỉ số | Kết quả thực đo (66 chứng từ / 18 trường) | Ghi chú |
| :--- | :---: | :--- |
| Macro Avg Precision / Recall / F1 | `0.9669` / `0.9646` / `0.9658` | Khớp `per_field_metrics.csv` và `evaluation_summary.json` |
| Số trường đạt `F1 = 1.0000` | `13 / 18` trường | 5 trường dưới `1.0000`: `form/Department` (`0.6364`), `invoice/VENDOR_NAME` (`0.8837`), `invoice/SUBTOTAL` (`0.9545`), `invoice/TOTAL` (`0.9545`), `receipt/VENDOR_NAME` (`0.9545`) |
| Quality Gate Error Catch Rate | `84.62%` (`11 / 13` ca lỗi bị bắt cờ) | 2 ca lọt cổng do ảnh xoay nghiêng nặng nhưng confidence vẫn `>= 98.95%`: `INV_019.jpg`, `RCP_020.jpg` |
| Phân bổ trạng thái Batch 66 | `35 PROCESSED` / `31 NEEDS_REVIEW` (`46.97%`) / `0 FAILED` | Alarm `HighManualReviewRate` kích hoạt ở `45.3125% > 35%` và gửi email SNS |
| Diễn tập DR PITR (Tuần 3) | Khớp 100% SHA-256 (`66/66`), `RPO = 289.64s`, `RTO = 264s` | Thực tế không mất bản ghi nào; đã cutover cả 2 hàm Lambda sang `Documents-restored` |

### 4.2. Chi phí thực tế AWS Academy Learner Lab (`docs/cost-analysis.md`)

- **Số tiền đã dùng (`09/12/2026` đến `30/12/2026`):** `$5.90 / $50.00` (`11.8%` hạn mức Lab, xem Hình 4), tính cả quá trình làm bài 4 tuần, chạy batch 66 chứng từ, thử Right-to-Delete, diễn tập DR PITR và xóa dựng lại toàn bộ hạ tầng.
- **Các khoản chiếm tỷ trọng chính (`us-east-1`):** Amazon Textract khoảng `$2.06` (`AnalyzeExpense` `$0.010/trang` cho hóa đơn/biên lai, `AnalyzeDocument FORMS+TABLES` `$0.065/trang` cho biểu mẫu), 2 khóa KMS khoảng `$1.35–$2.00` (đã bật S3 Bucket Key để giảm request KMS), CloudWatch khoảng `$1.00–$1.80`; phần S3, DynamoDB On-Demand + PITR, Lambda và SNS đều dưới `$0.05`.
- **Ước tính khi chạy 1,000 chứng từ/tháng:** Khoảng `$27.70/tháng` (~`$0.028/chứng từ`, chưa trừ Free Tier), xem chi tiết bảng tính trong `docs/cost-analysis.md`.

---

## 5. Vấn đề Gặp phải & Cách Xử lý (Tuần 4)

- **Lỗi `ResourceInUseException` nếu xóa bảng DynamoDB rồi tạo lại ngay:** Lệnh `aws dynamodb delete-table` trả về ngay trong khi bảng vẫn đang ở trạng thái `DELETING`, nên nếu chạy tiếp `03_dynamodb.sh` sẽ báo lỗi trùng bảng. Em đã thêm `aws dynamodb wait table-not-exists` cho cả `Documents` và `Documents-restored` trong `infra/cleanup.sh`, sau đó chạy lại toàn bộ kịch bản tái lập thành công trong `295s`.
- **Phải xác nhận lại email SNS sau khi xóa và tạo lại topic:** Khi chạy `--clean-first`, SNS topic cũ bị xóa và `04_sns.sh` tạo topic mới nên email đăng ký quay về trạng thái chờ xác nhận (`PendingConfirmation`). Em đã thêm dòng nhắc ở cuối `verify_reproducibility.sh` và mở Gmail bấm `Confirm subscription` lại ngay để chuẩn bị cho buổi quay Demo ngày `31/12`.
- **Tránh nhầm lẫn số liệu báo cáo (`14/18` và `13/18`):** Em thêm bài kiểm thử `test_week3_eval_results_consistency` vào `tests/test_evaluate.py` để tự động đối chiếu số trường `F1 = 1.0000` (`13/18`), Macro Avg và Error Catch Rate mỗi lần chạy `pytest`.

---

## 6. Minh chứng Thực thi Tuần 4

Các ảnh chụp Tuần 4 được lưu trong `docs/screenshots/week4/`, hiển thị rõ Account ID `5500-1690-3850`, Region `us-east-1` và thời điểm thực hiện ngày `30/12/2026`.

![Kết quả chạy Live AWS Reproducibility](screenshots/week4/01-reproducibility-live-terminal.png)
*Hình 1: Kết quả chạy infra/verify_reproducibility.sh --live --clean-first (Account 550016903850, us-east-1, 30/12/2026) cho thấy đạt 4/4 lớp Deny S3 trên bucket mới, smoke test INV_001.jpg ra PROCESSED, xuất CSV mã hóa SSE-KMS (BucketKey=True), CloudWatch sẵn sàng và tổng thời gian chạy là 295s.*

![S3 Bucket mới tái lập trên AWS Console](screenshots/week4/02-s3-rebuilt-bucket.png)
*Hình 2: Giao diện Amazon S3 Console (Account 5500-1690-3850, us-east-1) hiển thị bucket mới docdigitize-550016903850-1518 vừa tạo lúc December 30, 2026, 21:39:35 (UTC+07:00).*

![Bản ghi DynamoDB sau tái lập trên AWS Console](screenshots/week4/03-dynamodb-rebuilt-item.png)
*Hình 3: Giao diện Amazon DynamoDB Console bảng Documents (Account 5500-1690-3850, us-east-1) hiển thị bản ghi smoke test doc_id 467708ec7fce2d03 (incoming/invoice/INV_001.jpg, status=PROCESSED, avg_confidence=99.98, min_confidence=99.83, expires_at TTL 90 ngày, processed_at 2026-12-30T14:41:51Z).*

![Chi phí thực tế AWS Academy Learner Lab](screenshots/week4/04-learner-lab-cost.png)
*Hình 4: Giao diện AWS Academy Learner Lab ngày 30/12/2026 ghi nhận mức chi phí thực tế suốt 4 tuần là Used $5.9 of $50 (11.8%) cùng tab xác nhận SNS Subscription confirmed.*

---

## 7. Khai báo Sử dụng AI

| Công cụ / Model | Prompt đã dùng | Phần AI tạo (khung / gợi ý) | Phần sinh viên tự kiểm tra, chỉnh sửa và áp dụng |
| :--- | :--- | :--- | :--- |
| Antigravity (`Gemini`) | 1. Tham khảo cách viết script kiểm thử tái lập hỗ trợ cả chế độ cục bộ (`bash -n`, `pytest`) và chế độ xóa dựng lại trên AWS (`--live --clean-first`).<br>2. Gợi ý viết unit test tự động đối chiếu chéo `per_field_metrics.csv`, `evaluation_summary.json` và `error_cases.json`.<br>3. Tra cứu đơn giá dịch vụ AWS tại `us-east-1` và rà soát các chỗ chưa khớp giữa tài liệu với mã nguồn. | - Khung script Bash `infra/verify_reproducibility.sh` và đề xuất thêm lệnh chờ xóa bảng DynamoDB trong `infra/cleanup.sh`.<br>- Khung hàm `test_week3_eval_results_consistency` trong `tests/test_evaluate.py`.<br>- Bảng mẫu đơn giá tham khảo `us-east-1` và khung trình bày cho `docs/cost-analysis.md`, `docs/Baocao_Tuan4.md`. | - Xử lý lỗi `ResourceInUseException` khi xóa bảng bất đồng bộ bằng `wait table-not-exists` cho cả `Documents` và `Documents-restored`; bổ sung kiểm tra `total_documents >= 1`, `head-object` (`SSE=aws:kms`, `BucketKey=True`), dọn file JSON tạm và chạy kiểm chứng thực tế trên `us-east-1` (`17/17` syntax, xóa dựng lại toàn bộ `01..06` + S3 4 lớp + E2E trong `295s`).<br>- Đối chiếu lại từng dòng `eval/results/per_field_metrics.csv` xác nhận chính xác `13/18` trường đạt `F1=1.0000`, sửa lại `docs/worklog/week3.md` và chạy `pytest -v` đạt `13/13`.<br>- Tự đối chiếu mức chi phí thực tế `$5.90 / $50.00` trên Learner Lab với số trang Textract, số ngày chạy 2 khóa KMS và CloudWatch; kiểm tra phép tính ước lượng `1,000` chứng từ/tháng (`~$27.70/tháng`); chỉnh sửa văn phong và đối khớp mốc thời gian (`255s`, `295s`) cùng số lượng object (`74`) với log thực tế trong repo. |
