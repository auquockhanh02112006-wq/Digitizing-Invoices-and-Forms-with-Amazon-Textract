# Thống kê Chi phí AWS Thực tế & Ước tính Vận hành (`DocDigitize-Textract`)

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246`
- **Môi trường triển khai:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1`
- **Thời điểm ghi nhận:** `30/12/2026` (sau khi chạy xong Tuần 1–3 và diễn tập tái lập hạ tầng Tuần 4)
- **Ảnh chụp ngân sách Learner Lab:** [`docs/screenshots/week4/04-learner-lab-cost.png`](screenshots/week4/04-learner-lab-cost.png)

---

## 1. Chi phí Thực tế trên AWS Academy Learner Lab

| Chỉ số ngân sách | Giá trị thực tế | Tỷ lệ |
| :--- | :---: | :---: |
| Hạn mức tài khoản Learner Lab | `$50.00` | `100.0%` |
| Chi phí đã dùng (`09/12/2026` đến `30/12/2026`) | `$5.90` | `11.8%` |
| Ngân sách còn lại | `$44.10` | `88.2%` |

Nhận xét: Suốt gần 4 tuần làm bài (gồm bước dựng hạ tầng, kiểm thử bảo mật 4 lớp, chạy batch 66 chứng từ, thử Right-to-Delete, diễn tập DR PITR tạo bảng `Documents-restored` và xóa dựng lại toàn bộ ở Tuần 4), tài khoản chỉ tiêu `$5.90` trên hạn mức `$50.00`. Do toàn bộ hệ thống chạy serverless và không bật EC2 hay RDS chạy nền, chi phí phát sinh chủ yếu đến từ các lượt gọi Textract, 2 khóa KMS và CloudWatch.

---

## 2. Đối chiếu Đơn giá AWS (`us-east-1`) theo từng Dịch vụ

*(Tài khoản Learner Lab không áp dụng Free Tier giống tài khoản cá nhân mới và tính phí theo thời gian tài nguyên tồn tại từ `09/12` đến `30/12/2026`.)*

| Dịch vụ AWS | Mức sử dụng thực tế (Tuần 1 đến Tuần 4) | Đơn giá tham khảo (`us-east-1`) | Ước tính thành phần |
| :--- | :--- | :--- | :-: |
| Amazon Textract (`AnalyzeExpense`) | ~50 trang (`invoice` và `receipt`: Tuần 2 `4`, Batch Tuần 3 `44`, Right-to-Delete `1`, Repro Tuần 4 `1`) | `$0.010 / trang` (`$10 / 1,000 trang`) | `~$0.50` |
| Amazon Textract (`AnalyzeDocument` `FORMS+TABLES`) | ~24 trang (`form`: Tuần 2 `2`, Batch Tuần 3 `22`) | `$0.050 (FORMS) + $0.015 (TABLES) = $0.065 / trang` | `~$1.56` |
| Amazon Textract (`DetectDocumentText`) | 1 trang (Smoke test Tuần 1) | `$0.0015 / trang` | `< $0.01` |
| AWS KMS (2 khóa CMK tách biệt) | `alias/docdigitize-s3` và `alias/docdigitize-ddb` mở 21 ngày (`09/12` đến `30/12`), dưới 500 API request nhờ có S3 Bucket Key | `$1.00 / khóa / tháng` + `$0.03 / 10,000 requests` | `~$1.35 – $2.00` |
| Amazon CloudWatch | 1 Dashboard (`DocDigitize-Textract-Dashboard`), 2 Alarms, 4 Custom Metrics (`DocDigitize`), Log lưu 14 ngày | Dashboard `$3.00/tháng`, Alarm `$0.10/tháng`, Custom Metric `$0.30/tháng` | `~$1.00 – $1.80` |
| Amazon DynamoDB (`PAY_PER_REQUEST` + `PITR`) | Bảng `Documents` và `Documents-restored` (~150 KB), ~250 WRU / ~600 RRU, PITR bật 21 ngày, 1 lần Restore PITR | `$1.25 / 1M WRU`, `$0.25 / 1M RRU`, PITR `$0.20 / GB-tháng`, Restore `$0.15 / GB` | `< $0.05` |
| Amazon S3 (`Standard`) | ~10 MB ảnh mẫu và file CSV xuất, dưới 500 lệnh PUT/GET, Lifecycle 30 ngày / 14 ngày | `$0.023 / GB-tháng`, PUT `$0.005 / 1,000`, GET `$0.0004 / 1,000` | `< $0.01` |
| AWS Lambda (`256 MB`, `Python 3.12`) | ~100 lượt chạy (`process-document` và `export-csv`), thời gian trung bình ~3 giây (~75 GB-giây) | `$0.20 / 1M requests` + `$0.00001667 / GB-giây` | `< $0.01` |
| Amazon SNS (Email) | ~40 email cảnh báo (`NEEDS_REVIEW` và CloudWatch Alarm) | `$2.00 / 100,000` email (1,000 email đầu miễn phí) | `$0.00` |
| **Tổng thực đo trên Learner Lab** | **Tính cả quá trình phát triển và chạy thử lặp lại (`09/12` đến `30/12`)** | **Ghi nhận trực tiếp trên giao diện Learner Lab** | **`$5.90` thực tế** |

---

## 3. Các Cách Giảm Chi phí đã Áp dụng

1. **Bật S3 Bucket Key (`BucketKeyEnabled: true`):** Giảm khoảng 99% số lần S3 phải gọi trực tiếp sang AWS KMS khi tải lên hoặc xuất hàng loạt file, đỡ tốn phí API KMS và tránh giới hạn tốc độ gọi.
2. **Chọn đúng API Textract theo loại giấy tờ:** Hóa đơn và biên lai chỉ cần gọi `AnalyzeExpense` (`$0.010/trang`), rẻ hơn 6.5 lần so với gọi `AnalyzeDocument(FORMS, TABLES)` (`$0.065/trang`) vốn chỉ dùng cho biểu mẫu.
3. **DynamoDB On-Demand (`PAY_PER_REQUEST`) kết hợp TTL 90 ngày:** Chỉ tính phí theo số lần đọc/ghi thực tế thay vì trả phí năng lực cố định mỗi giờ; thuộc tính `expires_at` tự xóa bản ghi quá hạn mà không tính WCU.
4. **Đặt hạn lưu trữ tự động cho S3 và Logs:** Ảnh gốc trong `incoming/` tự xóa sau 30 ngày, file CSV trong `exports/` tự xóa sau 14 ngày, multipart upload dở dang hủy sau 3 ngày và CloudWatch Logs giữ tối đa 14 ngày.
5. **Dọn dẹp tài nguyên sau khi xong đồ án:** Chạy `bash infra/cleanup.sh --delete-kms` để xóa tài nguyên và hẹn lịch hủy 2 khóa KMS sau 7 ngày, tránh phát sinh tiếp phí duy trì `$2.00/tháng`.

---

## 4. Ước tính Chi phí Khi Vận hành `1,000` Chứng từ / Tháng

Giả sử mỗi tháng hệ thống xử lý `400` hóa đơn (`invoice`), `400` biên lai (`receipt`) và `200` biểu mẫu (`form`) tại `us-east-1` (tính theo đơn giá chuẩn, chưa trừ Free Tier):

| Hạng mục | Cách tính | Chi phí / tháng |
| :--- | :--- | :-: |
| Textract `AnalyzeExpense` (`800` trang) | `800 x $0.010` | `$8.00` |
| Textract `AnalyzeDocument` (`200` trang `FORMS+TABLES`) | `200 x $0.065` | `$13.00` |
| AWS KMS (2 CMK + Bucket Key) | `2 x $1.00` + phí request không đáng kể | `$2.00` |
| CloudWatch (1 Dashboard + 2 Alarms + 4 Custom Metrics) | `$3.00 + $0.20 + $1.20` | `$4.40` |
| S3 + DynamoDB (On-Demand + PITR) + Lambda + SNS | Lưu lượng 1,000 chứng từ (~150 MB) | `~$0.30` |
| **Tổng ước tính** | **Trung bình khoảng `$0.028 / chứng từ`** | **`~$27.70 / tháng`** |
