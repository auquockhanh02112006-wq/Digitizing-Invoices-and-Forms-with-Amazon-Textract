# BÁO CÁO TUẦN 4 — HỌC PHẦN ĐIỆN TOÁN ĐÁM MÂY

**Sinh viên thực hiện: Âu Quốc Khánh — MSSV: `24110246` (Cá nhân)**

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** [https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract)
- **Video Demo (Google Drive, <= 10 phút):** [https://drive.google.com/drive/folders/1B9_RRdyO0CrK228_uti6uySIMvZTHI_6?usp=sharing](https://drive.google.com/drive/folders/1B9_RRdyO0CrK228_uti6uySIMvZTHI_6?usp=sharing)
- **Các commit thực hiện theo từng ngày làm việc trong Tuần 4 (`29/12` đến `31/12/2026`):**
  - [`763d318`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/763d318) (`29/12/2026`) — Bổ sung script kiểm thử tái lập `infra/verify_reproducibility.sh`, thêm `wait table-not-exists` trong `infra/cleanup.sh`, đính chính số liệu `13/18` trường đạt `F1=1.0000` tại `docs/worklog/week3.md`, bổ sung unit test kiểm tra tính nhất quán cho `eval/results/` (`pytest` 13/13 đạt) và hoàn thiện hướng dẫn triển khai đủ 4 tuần trong `README.md`.
  - [`cb77c15`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/cb77c15) (`30/12/2026`) — Thực thi kiểm thử giải phóng và tái lập toàn bộ hạ tầng trên AWS (`verify_reproducibility.sh --live --clean-first`, tổng `295s`), lưu nhật ký thực đo tại `docs/week4-outputs/reproducibility_output.txt`, tổng hợp chi phí thực tế tại `docs/cost-analysis.md`, lưu 4 ảnh minh chứng (`docs/screenshots/week4/01..04*.png`) và hoàn thiện bản thảo `docs/Baocao_Tuan4.md`.
  - Commit ngày `31/12/2026` — Bổ sung ảnh minh chứng AWS Billing Home (`$6.06`) và Cost Explorer, hoàn tất quay Video Demo (<= 10 phút), thực thi dọn dẹp tài nguyên kèm Crypto-Shredding (`bash infra/cleanup.sh --delete-kms`, nhật ký `docs/week4-outputs/cleanup_output.txt`), lưu 5 ảnh minh chứng bổ sung (`05..09*.png`), cập nhật `docs/worklog/week4.md` và xuất bản báo cáo `docs/Baocao_Tuan4.pdf` (< 5 MB).

---

## 1. Mục tiêu Tuần 4

- **Đối chiếu và chuẩn hóa số liệu đánh giá theo từng trường:** Rà soát toàn bộ 18 trường trong `eval/results/per_field_metrics.csv`, xác nhận chính xác có `13/18` trường đạt `F1 = 1.0000` (5 trường dưới `1.0000` gồm: `form/Department 0.6364`, `invoice/VENDOR_NAME 0.8837`, `invoice/SUBTOTAL 0.9545`, `invoice/TOTAL 0.9545`, `receipt/VENDOR_NAME 0.9545`); đính chính số liệu `14/18` bị ghi nhầm tại `docs/worklog/week3.md` và bổ sung bài kiểm thử tự động `test_week3_eval_results_consistency` trong `tests/test_evaluate.py` nhằm bảo đảm tính nhất quán giữa các tệp kết quả CSV và JSON.
- **Duy trì nhịp cập nhật mã nguồn theo ngày làm việc:** Phân bổ khối lượng công việc Tuần 4 đều qua 3 ngày (`29/12`, `30/12`, `31/12/2026`), hoàn thành kiểm thử và commit theo từng hạng mục độc lập trước thời hạn nộp `01/01/2027`.
- **Kiểm thử khả năng tái lập hạ tầng (Reproducibility):** Giải phóng toàn bộ tài nguyên cũ (giữ 2 khóa KMS), chạy lại trọn bộ script `infra/01_kms.sh` đến `infra/06_cloudwatch.sh` để khởi tạo bucket S3 mới, bảng DynamoDB mới cùng 2 hàm Lambda, sau đó kiểm chứng lại S3 Bucket Policy 4 lớp và luồng xử lý end-to-end.
- **Thống kê và phân tích chi phí thực tế trên AWS:** Ghi nhận số liệu chi phí thực tế từ AWS Billing Home (`$6.06`), Cost Explorer và thanh ngân sách Learner Lab (`$6.10 / $50.00`), đối chiếu đơn giá dịch vụ tại `us-east-1` và ước tính chi phí vận hành cho quy mô `1,000` chứng từ/tháng.
- **Quay Video Demo và giải phóng tài nguyên (`--delete-kms`):** Ghi hình trình diễn trực tiếp trên hệ thống AWS (<= 10 phút), sau đó thực thi `bash infra/cleanup.sh --delete-kms` nhằm xóa sạch tài nguyên và đặt lịch hủy 2 khóa KMS sau 7 ngày kèm minh chứng AWS Console.

---

## 2. Bảng Tổng hợp Công việc Thực hiện (Tuần 4)

| STT | Ngày | Hạng mục công việc | Nội dung thực hiện và tệp đối chiếu | Thời lượng | Trạng thái |
| :-: | :-: | :--- | :--- | :-: | :-: |
| 1 | `29/12` | Chuẩn hóa tái lập hạ tầng và kiểm thử cục bộ | Cập nhật hướng dẫn triển khai đủ 4 tuần trong `README.md`; bổ sung `wait table-not-exists` trong `infra/cleanup.sh`; đính chính `13/18` trường đạt `F1=1.0000` tại `docs/worklog/week3.md`; xây dựng `infra/verify_reproducibility.sh` và bổ sung unit test `test_week3_eval_results_consistency` (`17/17` script đạt `bash -n`, `13/13` `pytest` đạt). Commit `763d318`. | 2.5h | Hoàn thành |
| 2 | `30/12` | Kiểm thử tái lập Live AWS và thống kê chi phí ban đầu | Thực thi `bash infra/verify_reproducibility.sh --live --clean-first` trên Account `550016903850` (`us-east-1`): xóa bucket `7195` cùng 2 bảng cũ rồi khởi tạo lại từ `01` đến `06` (bucket `docdigitize-550016903850-1518`, bảng `Documents`, 2 Lambda, CloudWatch) trong `255s`, đạt 4/4 lớp Deny S3 và kiểm thử end-to-end `INV_001.jpg` (`doc_id: 467708ec7fce2d03`, `PROCESSED`, tổng `295s`). Lưu `reproducibility_output.txt`, `docs/cost-analysis.md` và 4 ảnh `01..04*.png`. Commit `cb77c15`. | 3.0h | Hoàn thành |
| 3 | `31/12` | Đối chiếu Billing/Cost Explorer, Video Demo, Cleanup (`--delete-kms`) và xuất báo cáo | Ghi nhận AWS Billing Home (`$6.06`) và Cost Explorer (`05..06*.png`); quay và tải Video Demo (<= 10 phút) lên Google Drive; chạy `bash infra/cleanup.sh --delete-kms` lúc `16:33:27Z` giải phóng S3 (`0` bucket), DynamoDB (`0` bảng), 2 Lambda, CloudWatch, SNS và đặt lịch hủy 2 khóa KMS (`Pending deletion`, 7 ngày); lưu `docs/week4-outputs/cleanup_output.txt`, 3 ảnh Console sạch (`07..09*.png`), chốt worklog và xuất `docs/Baocao_Tuan4.pdf` (< 5 MB). | 3.0h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 4:** **8.5 giờ** (`2.5h + 3.0h + 3.0h`, đáp ứng yêu cầu >= 8.0 giờ/tuần).

---

## 3. Kết quả Kiểm thử Tái lập Hạ tầng trên AWS

Thực thi `bash infra/verify_reproducibility.sh --live --clean-first` lúc `2026-12-30T14:36:38Z` (nhật ký đầy đủ lưu tại `docs/week4-outputs/reproducibility_output.txt`, xem Hình 1 đến Hình 3):

| Giai đoạn kiểm thử | Nội dung thực thi | Kết quả ghi nhận trên AWS (`us-east-1`) |
| :--- | :--- | :--- |
| Offline 1/3 — Bash Syntax | Kiểm tra cú pháp `bash -n` toàn bộ `infra/*.sh` | Đạt — `17/17` script hợp lệ |
| Offline 2/3 — Unit Tests | Thực thi bộ kiểm thử `pytest -v` | Đạt — `13/13` kiểm thử đạt (`10.54s`) |
| Offline 3/3 — Đối chiếu `eval/results/` | Kiểm tra tính nhất quán giữa `per_field_metrics.csv`, `evaluation_summary.json` và `error_cases.json` | Đạt — `13/18` trường đạt `F1=1.0000`; Macro `P=0.9669 / R=0.9646 / F1=0.9658`; Error Catch Rate `84.62%` (`11/13`) |
| Live 0/4 — Giải phóng hạ tầng cũ | Chạy `infra/cleanup.sh` (giữ 2 CMK), đợi xóa hoàn tất `Documents` và `Documents-restored` | Đạt — Xóa sạch bucket `docdigitize-550016903850-7195` (`74` objects), 2 Lambda, 2 bảng DynamoDB, CloudWatch và SNS; sinh tên bucket mới `docdigitize-550016903850-1518` |
| Live 1/4 — Khởi tạo lại `01` đến `06` | Chạy tuần tự `01_kms.sh` đến `06_cloudwatch.sh` | Đạt — Tái sử dụng 2 CMK (`KeyRotationEnabled=True`), tạo bucket mới `1518` (SSE-KMS, BucketKey, Policy 4 lớp, Lifecycle), bảng `Documents` (CMK, GSI, PITR, TTL), SNS (đã xác nhận đăng ký email), triển khai 2 Lambda kèm S3 trigger và Log Retention 14 ngày, CloudWatch Dashboard và 2 Alarms (tổng thời gian giải phóng và khởi tạo lại: `255s`) |
| Live 2/4 — S3 Policy 4 lớp | Thực thi `infra/test_security.sh` trên bucket `1518` | Đạt — Cả `4/4` lớp Deny trả về `AccessDenied`; ca hợp lệ `aws:kms` xác nhận `BucketKey=True` |
| Live 3/4 — Kiểm thử E2E | Tải `INV_001.jpg` (SSE-KMS), chờ Lambda ghi DynamoDB và gọi `export-csv` | Đạt — `doc_id: 467708ec7fce2d03`, `status=PROCESSED`, `avg_confidence=99.98%`, `min_confidence=99.83%`, xuất `exports/2026-12-30T14-42-00Z/` (`SSE=aws:kms`, `BucketKey=True`) |
| Live 4/4 — CloudWatch | Xác nhận trạng thái Dashboard và 2 Alarms | Đạt — `DocDigitize-Textract-Dashboard` và 2 Alarms hoạt động ổn định; tổng thời gian thực thi toàn bộ kịch bản là `295s` (4 phút 55 giây) |

---

## 4. Tổng hợp Số liệu Đánh giá, Chi phí Thực tế và Giải phóng Tài nguyên

### 4.1. Đối chiếu số liệu đánh giá (khớp `eval/results/per_field_metrics.csv`)

| Chỉ số | Kết quả thực đo (66 chứng từ / 18 trường) | Ghi chú đối chiếu |
| :--- | :---: | :--- |
| Macro Avg Precision / Recall / F1 | `0.9669` / `0.9646` / `0.9658` | Khớp `per_field_metrics.csv` và `evaluation_summary.json` |
| Số trường đạt `F1 = 1.0000` | `13 / 18` trường | 5 trường dưới `1.0000`: `form/Department` (`0.6364`), `invoice/VENDOR_NAME` (`0.8837`), `invoice/SUBTOTAL` (`0.9545`), `invoice/TOTAL` (`0.9545`), `receipt/VENDOR_NAME` (`0.9545`) |
| Quality Gate Error Catch Rate | `84.62%` (`11 / 13` ca lỗi được gắn cờ) | 2 ca lọt cổng do ảnh xoay nghiêng nặng nhưng độ tin cậy từng từ vẫn `>= 98.95%`: `INV_019.jpg`, `RCP_020.jpg` |
| Phân bổ trạng thái Batch 66 | `35 PROCESSED` / `31 NEEDS_REVIEW` (`46.97%`) / `0 FAILED` | Alarm `HighManualReviewRate` kích hoạt ở `45.3125% > 35%` và gửi cảnh báo SNS |
| Diễn tập DR PITR (Tuần 3) | Khớp 100% SHA-256 (`66/66`), `RPO = 289.64s`, `RTO = 264s` | Thực tế mất `0` bản ghi; đã chuyển đổi cả 2 hàm Lambda sang `Documents-restored` |

### 4.2. Chi phí thực tế AWS Billing và Learner Lab (`docs/cost-analysis.md`)

- **AWS Billing and Cost Management Home (`31/12/2026`, Hình 5):** `Month-to-date cost = $6.06` (`Forecast = $6.13`), trong đó 3 thành phần chi phí chính lần lượt là Amazon Textract, AWS Key Management Service (2 CMK) và Amazon CloudWatch; các dịch vụ S3, DynamoDB, Lambda và SNS phát sinh chi phí không đáng kể (`< $0.05`).
- **AWS Cost Explorer (Hình 6):** Liệt kê đầy đủ các dịch vụ phát sinh trong tháng 12/2026 (`Textract`, `Key Management Service`, `CloudWatch`, `DynamoDB`, `S3`, `Lambda`, `SNS`), chi phí ròng `$0.00` sau khi khấu trừ AWS Academy Credit.
- **Thanh ngân sách AWS Academy Learner Lab (Hình 4):** Ghi nhận `$5.90 / $50.00` ngày `30/12` và `$6.10 / $50.00` (`12.2%`) vào ngày `31/12` sau khi thực hiện phiên demo.
- **Ước tính cho quy mô `1,000` chứng từ/tháng:** Khoảng `$27.70/tháng` (~`$0.028/chứng từ`, chưa trừ Free Tier), trình bày chi tiết tại `docs/cost-analysis.md`.

### 4.3. Video Demo và Kết quả Giải phóng Tài nguyên (`cleanup.sh --delete-kms`)

- **Video Demo (<= 10 phút):** Ghi hình trực tiếp trên hạ tầng AWS (`docdigitize-550016903850-1518`), trình bày kiến trúc hệ thống, kiểm thử bảo mật S3 4 lớp, tải trực tiếp 2 mẫu (`INV_021.jpg` và `FRM_001.png`), kết quả lưu DynamoDB, cảnh báo email SNS, xuất 4 tệp CSV mã hóa SSE-KMS, giám sát CloudWatch Dashboard/Alarms, thống kê Billing `$6.06`, kết quả unit test `13/13`, đánh giá 66 chứng từ và diễn tập DR PITR. Đường dẫn: [Google Drive Demo Folder](https://drive.google.com/drive/folders/1B9_RRdyO0CrK228_uti6uySIMvZTHI_6?usp=sharing).
- **Giải phóng tài nguyên và Crypto-Shredding (`2026-12-31T16:33:27Z`, nhật ký tại `docs/week4-outputs/cleanup_output.txt`):** Thực thi `bash infra/cleanup.sh --delete-kms` hoàn tất dọn dẹp trước hạn nộp:

| Thành phần AWS | Trạng thái sau khi thực thi `infra/cleanup.sh --delete-kms` | Minh chứng |
| :--- | :--- | :--- |
| Amazon S3 (`docdigitize-550016903850-1518`) | Đã xóa `7` object còn lại (`incoming/` và `exports/`) và xóa bucket — còn `0` bucket | Hình 7, `cleanup_output.txt` |
| Amazon DynamoDB (`Documents`) | Đã xóa bảng và chờ `table-not-exists` hoàn tất — còn `0` bảng | Hình 8, `cleanup_output.txt` |
| AWS Lambda (`process-document`, `export-csv`) | Đã xóa cả 2 hàm (`StatusCode: 204`) cùng 2 CloudWatch Log Groups | `cleanup_output.txt` |
| Amazon CloudWatch và SNS | Đã xóa Dashboard `DocDigitize-Textract-Dashboard`, 2 Alarms và SNS Topic | `cleanup_output.txt` |
| AWS KMS (`docdigitize-s3`, `docdigitize-ddb`) | Đã đặt lịch hủy sau 7 ngày (`Pending deletion` — Crypto-Shredding, dừng phí duy trì `$2/tháng`) | Hình 9, `cleanup_output.txt` |

---

## 5. Vấn đề Kỹ thuật Gặp phải và Giải pháp Xử lý (Tuần 4)

- **Lỗi `ResourceInUseException` khi xóa và khởi tạo lại ngay bảng DynamoDB:** Lệnh `aws dynamodb delete-table` chạy bất đồng bộ nên bảng vẫn ở trạng thái `DELETING` khi gọi tiếp `03_dynamodb.sh`. Đã bổ sung `aws dynamodb wait table-not-exists` cho cả `Documents` và `Documents-restored` trong `infra/cleanup.sh`, giúp kịch bản tái lập hoàn tất không lỗi trong `295s`.
- **Xác nhận lại đăng ký SNS sau khi tái lập hạ tầng:** Khi thực thi `--clean-first`, SNS topic cũ bị xóa và `04_sns.sh` tạo topic mới khiến đăng ký email quay về trạng thái `PendingConfirmation`. Đã bổ sung cảnh báo nhắc tự động ở cuối `verify_reproducibility.sh` và xác nhận lại email trước phiên ghi hình demo.
- **Kiểm soát tính nhất quán giữa dữ liệu đánh giá và báo cáo (`14/18` và `13/18`):** Bổ sung bài kiểm thử `test_week3_eval_results_consistency` vào `tests/test_evaluate.py` nhằm tự động đối chiếu số trường đạt `F1 = 1.0000` (`13/18`), Macro Avg và Error Catch Rate trong mỗi lần chạy `pytest`.
- **Giới hạn quyền truy cập mục `Bills` trên AWS Academy Learner Lab:** Tài khoản Learner Lab giới hạn quyền xem trang `Bills` chi tiết nhưng cho phép truy cập `Billing and Cost Management home` và `Cost Explorer`. Đã kết hợp minh chứng từ Billing Home (`$6.06` phân tách theo dịch vụ), Cost Explorer (tháng 12/2026) và thanh ngân sách Learner Lab (`$6.10 / $50.00`) để đối chiếu chi phí.

---

## 6. Minh chứng Thực thi Tuần 4

Toàn bộ 9 ảnh minh chứng Tuần 4 được lưu tại `docs/screenshots/week4/`, hiển thị đầy đủ Account ID `5500-1690-3850`, Region `us-east-1` và thời gian thực thi (`30/12` – `31/12/2026`).

![Kết quả chạy Live AWS Reproducibility](screenshots/week4/01-reproducibility-live-terminal.png)
*Hình 1: Kết quả thực thi infra/verify_reproducibility.sh --live --clean-first (Account 550016903850, us-east-1, 30/12/2026): đạt 4/4 lớp Deny S3 trên bucket mới, kiểm thử E2E INV_001.jpg trả về PROCESSED, xuất CSV mã hóa SSE-KMS (BucketKey=True), CloudWatch sẵn sàng với tổng thời gian 295s.*

![S3 Bucket mới tái lập trên AWS Console](screenshots/week4/02-s3-rebuilt-bucket.png)
*Hình 2: Giao diện Amazon S3 Console (Account 5500-1690-3850, us-east-1) hiển thị bucket mới docdigitize-550016903850-1518 khởi tạo lúc December 30, 2026, 21:39:35 (UTC+07:00).*

![Bản ghi DynamoDB sau tái lập trên AWS Console](screenshots/week4/03-dynamodb-rebuilt-item.png)
*Hình 3: Giao diện Amazon DynamoDB Console bảng Documents (Account 5500-1690-3850, us-east-1) hiển thị bản ghi kiểm thử doc_id 467708ec7fce2d03 (incoming/invoice/INV_001.jpg, status=PROCESSED, avg_confidence=99.98, min_confidence=99.83, expires_at TTL 90 ngày, processed_at 2026-12-30T14:41:51Z).*

![Chi phí thực tế AWS Academy Learner Lab](screenshots/week4/04-learner-lab-cost.png)
*Hình 4: Giao diện AWS Academy Learner Lab ngày 30/12/2026 ghi nhận mức sử dụng Used $5.9 of $50 (cập nhật $6.1 of $50 ngày 31/12) kèm trạng thái xác nhận SNS Subscription confirmed.*

![AWS Billing and Cost Management Home](screenshots/week4/05-billing-home-cost-breakdown.png)
*Hình 5: AWS Billing and Cost Management Home (Account 5500-1690-3850, 31/12/2026) hiển thị Month-to-date cost $6.06 và biểu đồ phân tách chi phí theo dịch vụ (Amazon Textract, AWS KMS, Amazon CloudWatch, S3, DynamoDB).*

![AWS Cost Explorer tháng 12/2026](screenshots/week4/06-cost-explorer-dec2026.png)
*Hình 6: AWS Cost Explorer giai đoạn 2026-12-01 đến 2026-12-31 (Account 5500-1690-3850) liệt kê đầy đủ các dịch vụ phát sinh trong tháng 12 và chi phí ròng $0.00 sau khi khấu trừ AWS Academy Credit.*

![S3 Buckets sau khi giải phóng tài nguyên](screenshots/week4/07-cleanup-s3-empty.png)
*Hình 7: Amazon S3 Console (Account 5500-1690-3850, us-east-1, 31/12/2026) xác nhận General purpose buckets (0) sau khi giải phóng bucket dự án.*

![DynamoDB Tables sau khi giải phóng tài nguyên](screenshots/week4/08-cleanup-dynamodb-empty.png)
*Hình 8: Amazon DynamoDB Console (Account 5500-1690-3850, us-east-1, December 31, 2026, 23:34 UTC+7:00) xác nhận Tables (0) sau khi xóa bảng Documents.*

![KMS Customer Managed Keys ở trạng thái Pending deletion](screenshots/week4/09-cleanup-kms-pending-deletion.png)
*Hình 9: AWS KMS Console (Account 5500-1690-3850, us-east-1, 31/12/2026) xác nhận cả 2 khóa docdigitize-s3 và docdigitize-ddb đã chuyển sang trạng thái Pending deletion (7 ngày — Crypto-Shredding).*

---

## 7. Khai báo Sử dụng AI

| Công cụ / Model | Prompt đã dùng | Phần AI tạo (khung / gợi ý) | Phần sinh viên tự kiểm tra, chỉnh sửa và áp dụng |
| :--- | :--- | :--- | :--- |
| Antigravity (`Gemini`) | 1. Tham khảo cách viết script kiểm thử tái lập hỗ trợ cả chế độ cục bộ (`bash -n`, `pytest`) và chế độ giải phóng rồi khởi tạo lại trên AWS (`--live --clean-first`).<br>2. Gợi ý viết unit test tự động đối chiếu chéo `per_field_metrics.csv`, `evaluation_summary.json` và `error_cases.json`.<br>3. Tra cứu đơn giá dịch vụ AWS tại `us-east-1` và rà soát tính đồng bộ giữa tài liệu với mã nguồn. | - Khung script Bash `infra/verify_reproducibility.sh` và đề xuất bổ sung lệnh chờ xóa bảng DynamoDB trong `infra/cleanup.sh`.<br>- Khung hàm `test_week3_eval_results_consistency` trong `tests/test_evaluate.py`.<br>- Bảng đơn giá tham khảo `us-east-1` và khung trình bày cho `docs/cost-analysis.md`, `docs/Baocao_Tuan4.md`. | - Xử lý lỗi `ResourceInUseException` khi xóa bảng bất đồng bộ bằng `wait table-not-exists` cho cả `Documents` và `Documents-restored`; bổ sung kiểm tra `total_documents >= 1`, `head-object` (`SSE=aws:kms`, `BucketKey=True`), dọn tệp JSON tạm và chạy kiểm chứng thực tế trên `us-east-1` (`17/17` syntax, tái lập trọn bộ `01..06` cùng kiểm thử S3 4 lớp và E2E trong `295s`).<br>- Đối chiếu từng dòng trong `eval/results/per_field_metrics.csv` xác nhận chính xác `13/18` trường đạt `F1=1.0000`, đính chính `docs/worklog/week3.md` và chạy `pytest -v` đạt `13/13`.<br>- Kiểm tra trực tiếp AWS Billing Home (`$6.06`), Cost Explorer và Learner Lab (`$6.10 / $50.00`), đối chiếu đơn giá dịch vụ, thực hiện ghi hình Video Demo trực tiếp trên AWS, chạy `cleanup.sh --delete-kms` chuyển 2 khóa KMS sang `Pending deletion`, thu thập đủ 9 ảnh minh chứng và rà soát toàn bộ tài liệu khớp với nhật ký thực đo. |
