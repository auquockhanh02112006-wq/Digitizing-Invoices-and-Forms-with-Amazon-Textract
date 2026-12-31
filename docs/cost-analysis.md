# Thống kê Chi phí AWS Thực tế & Ước tính Vận hành (`DocDigitize-Textract`)

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246`
- **Môi trường triển khai:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1`
- **Thời điểm ghi nhận cuối:** `31/12/2026` (sau khi hoàn tất Tuần 1–3, tái lập hạ tầng, quay Video Demo và trước khi dọn tài nguyên)
- **Ảnh minh chứng chi phí:**
  - Ngân sách Learner Lab: [`docs/screenshots/week4/04-learner-lab-cost.png`](screenshots/week4/04-learner-lab-cost.png) (`$5.9 / $50` ngày 30/12; cập nhật `$6.1 / $50` ngày 31/12)
  - AWS Billing and Cost Management Home: [`docs/screenshots/week4/05-billing-home-cost-breakdown.png`](screenshots/week4/05-billing-home-cost-breakdown.png) (`Month-to-date cost: $6.06`, phân tách theo dịch vụ)
  - AWS Cost Explorer (Tháng 12/2026): [`docs/screenshots/week4/06-cost-explorer-dec2026.png`](screenshots/week4/06-cost-explorer-dec2026.png) (`$0.00` ròng sau khi khấu trừ AWS Academy Credit)

---

## 1. Chi phí Thực tế trên AWS Academy Learner Lab

| Chỉ số chi phí | Giá trị thực tế | Tỷ lệ trên hạn mức |
| :--- | :---: | :---: |
| Hạn mức tài khoản Learner Lab | `$50.00` | `100.0%` |
| Chi phí Month-to-date trên AWS Billing Home (`01/12` – `31/12/2026`) | `$6.06` | `12.1%` |
| Chi phí ghi nhận trên thanh ngân sách Learner Lab (`31/12/2026`) | `$6.10` | `12.2%` |
| Chi phí ròng trên Cost Explorer sau AWS Academy Credit | `$0.00` | `0.0%` |
| Ngân sách Learner Lab còn lại | `$43.90` | `87.8%` |

Nhận xét: Suốt 4 tuần thực hiện đồ án (dựng hạ tầng, kiểm thử S3 4 lớp, chạy batch 66 chứng từ, thử Right-to-Delete, diễn tập DR PITR tạo bảng `Documents-restored`, xóa dựng lại toàn bộ hạ tầng và chạy live cho Video Demo), tổng chi phí ghi nhận chỉ khoảng `$6.06` trên AWS Billing Home (`$6.10` trên thanh budget Learner Lab, tương đương `12.2%` hạn mức `$50.00`). Biểu đồ phân tách trên AWS Billing Home cho thấy 3 khoản chính là Amazon Textract, AWS Key Management Service (2 khóa CMK) và Amazon CloudWatch; các dịch vụ S3, DynamoDB, Lambda và SNS phát sinh chi phí không đáng kể.

---

## 2. Đối chiếu Đơn giá AWS (`us-east-1`) theo từng Dịch vụ

*(Ghi chú: Tài khoản Learner Lab khóa quyền truy cập trang `Bills` chi tiết, nhưng cho phép xem `Billing and Cost Management home` và `Cost Explorer`. Bảng dưới đối chiếu theo đơn giá công khai tại `us-east-1` và biểu đồ phân tách dịch vụ trên Billing Home.)*

| Dịch vụ AWS | Mức sử dụng thực tế (Tuần 1 đến Tuần 4) | Đơn giá tham khảo (`us-east-1`) | Tỷ trọng / Ước tính |
| :--- | :--- | :--- | :-: |
| Amazon Textract (`AnalyzeExpense` + `AnalyzeDocument`) | ~55 trang `AnalyzeExpense` (`invoice`/`receipt`) và ~26 trang `AnalyzeDocument FORMS+TABLES` (`form`) tính cả các lần chạy lặp và Demo | `$0.010 / trang` (`AnalyzeExpense`), `$0.065 / trang` (`FORMS+TABLES`) | Khoản lớn nhất (~`$3.9` theo biểu đồ Billing Home) |
| AWS KMS (2 khóa CMK tách biệt) | `alias/docdigitize-s3` và `alias/docdigitize-ddb` hoạt động 22 ngày (`09/12` – `31/12`), ít request nhờ S3 Bucket Key | `$1.00 / khóa / tháng` + `$0.03 / 10,000 requests` | Khoản thứ hai (~`$1.4` theo biểu đồ Billing Home) |
| Amazon CloudWatch | 1 Dashboard (`DocDigitize-Textract-Dashboard`), 2 Alarms, 4 Custom Metrics (`DocDigitize`), Log lưu 14 ngày | Dashboard `$3.00/tháng`, Alarm `$0.10/tháng`, Custom Metric `$0.30/tháng` | Khoản thứ ba (~`$0.65` theo biểu đồ Billing Home) |
| Amazon DynamoDB (`PAY_PER_REQUEST` + `PITR`) | Bảng `Documents` và `Documents-restored` (~150 KB), PITR bật 22 ngày, 1 lần Restore PITR | `$1.25 / 1M WRU`, `$0.25 / 1M RRU`, PITR `$0.20 / GB-tháng` | `< $0.05` |
| Amazon S3 (`Standard`) | ~10 MB ảnh mẫu và file CSV xuất, dưới 600 lệnh PUT/GET, Lifecycle 30 ngày / 14 ngày | `$0.023 / GB-tháng`, PUT `$0.005 / 1,000` | `< $0.01` |
| AWS Lambda (`256 MB`, `Python 3.12`) | ~110 lượt chạy (`process-document` và `export-csv`), thời gian trung bình ~3 giây | `$0.20 / 1M requests` + `$0.00001667 / GB-giây` | `< $0.01` |
| Amazon SNS (Email) | ~45 email cảnh báo (`NEEDS_REVIEW` và CloudWatch Alarm) | 1,000 email đầu miễn phí | `$0.00` |
| **Tổng thực đo (`31/12/2026`)** | **Toàn bộ 4 tuần phát triển, kiểm thử và Demo** | **AWS Billing Home: `$6.06` / Learner Lab bar: `$6.10`** | **`$6.06` – `$6.10`** |

---

## 3. Các Cách Giảm Chi phí đã Áp dụng

1. **Bật S3 Bucket Key (`BucketKeyEnabled: true`):** Giảm khoảng 99% số lần S3 phải gọi trực tiếp sang AWS KMS khi tải lên hoặc xuất hàng loạt file, giảm phí API KMS và tránh giới hạn tốc độ gọi.
2. **Chọn đúng API Textract theo loại giấy tờ:** Hóa đơn và biên lai chỉ gọi `AnalyzeExpense` (`$0.010/trang`), rẻ hơn 6.5 lần so với `AnalyzeDocument(FORMS, TABLES)` (`$0.065/trang`) vốn chỉ dùng cho biểu mẫu.
3. **DynamoDB On-Demand (`PAY_PER_REQUEST`) kết hợp TTL 90 ngày:** Chỉ tính phí theo lượt đọc/ghi thực tế thay vì trả phí năng lực cố định mỗi giờ; thuộc tính `expires_at` tự xóa bản ghi quá hạn mà không tính WCU.
4. **Đặt hạn lưu trữ tự động cho S3 và Logs:** Ảnh gốc trong `incoming/` tự xóa sau 30 ngày, file CSV trong `exports/` tự xóa sau 14 ngày, multipart upload dở dang hủy sau 3 ngày và CloudWatch Logs giữ tối đa 14 ngày.
5. **Dọn dẹp tài nguyên và đặt lịch xóa khóa KMS (`31/12/2026`):** Đã chạy `bash infra/cleanup.sh --delete-kms` xóa sạch S3, DynamoDB, Lambda, CloudWatch, SNS và đưa cả 2 khóa KMS sang trạng thái `Pending deletion` (7 ngày) để ngừng ngay phí duy trì `$2.00/tháng`.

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
