# BÁO CÁO TUẦN 2 — HỌC PHẦN CLOUD COMPUTING

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` (Cá nhân)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** [https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract)
- **Các commit thực hiện trong tuần:**
  - [`cb8938a`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec) — sắp xếp lại ảnh minh chứng theo từng tuần và cập nhật báo cáo Tuần 1 ([`docs/Baocao_Tuan1.pdf`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/docs/Baocao_Tuan1.pdf)).
  - [`98db6e4`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/98db6e452ff1472e5a3f8f4fc746920132d28457) — cập nhật Quality Gate, script kiểm thử bảo mật S3 4 lớp, kiểm thử 3 luồng tài liệu, các file kết quả xuất ra tại [`docs/week2-outputs/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs) và ảnh minh chứng tại [`docs/screenshots/week2/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/screenshots/week2).

---

## 1. Mục tiêu Tuần 2

- Sắp xếp lại thư mục ảnh minh chứng theo từng tuần (`docs/screenshots/week1/`, `docs/screenshots/week2/`), loại bỏ các tệp kết quả của các tuần sau chưa đến tiến độ và cập nhật lại báo cáo Tuần 1.
- Đóng gói và triển khai 2 hàm Lambda (`docdigitize-process-document`, `docdigitize-export-csv`), cấu hình S3 trigger cho prefix `incoming/` và đặt thời hạn lưu trữ CloudWatch Logs 14 ngày.
- Kiểm thử thực tế cả 4 điều kiện chặn trong S3 Bucket Policy (Non-TLS HTTP, thiếu header mã hóa, dùng `AES256`, dùng nhầm khóa KMS `docdigitize-ddb`) và trường hợp upload hợp lệ với `aws:kms`.
- Chạy kiểm thử end-to-end cho đủ 3 luồng `invoice`, `receipt`, `form` (gồm cả mẫu đạt chuẩn và mẫu bị gắn cờ `NEEDS_REVIEW`), thu thập file export từ S3 và kiểm tra email cảnh báo SNS nhận được cho từng luồng.

---

## 2. Công việc đã thực hiện

| STT | Hạng mục công việc | Nội dung thực hiện và đường dẫn tệp đối chiếu | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | Chuẩn hóa minh chứng Tuần 1 & triển khai 2 Lambda + S3 Trigger | Phân tách thư mục ảnh theo từng tuần tại [`docs/screenshots/README.md`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/screenshots/README.md) và cập nhật `Baocao_Tuan1.pdf` (`cb8938a`). Chạy [`infra/05_lambda.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/05_lambda.sh) triển khai `docdigitize-process-document` ([`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py)) và `docdigitize-export-csv` ([`lambda/export_csv/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/export_csv/app.py)), gắn S3 trigger `DocDigitizeIncomingTrigger` (`Prefix: incoming/`) và đặt Log Retention 14 ngày. | 2.0h | Hoàn thành |
| 2 | Kiểm thử S3 Bucket Policy 4 lớp | Mở rộng [`infra/test_security.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_security.sh) kiểm tra từng statement trong [`infra/bucket-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/bucket-policy.json): (1) request HTTP không TLS, (2) upload thiếu header `--sse`, (3) upload dùng `--sse AES256`, (4) upload dùng nhầm CMK `alias/docdigitize-ddb`. Cả 4 trường hợp đều trả về `AccessDenied` từ resource-based policy; trường hợp hợp lệ `aws:kms` + `alias/docdigitize-s3` thành công và `head-object` xác nhận `BucketKey=True`. Log lưu tại [`docs/week2-outputs/security_test_output.txt`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/security_test_output.txt). | 2.0h | Hoàn thành |
| 3 | Cải thiện Quality Gate & kiểm thử 3 luồng tài liệu | Bổ sung kiểm tra độ tin cậy cho từng dòng `LineItem` / ô `TABLE` dưới `82.0%` và đối soát tổng tiền `SUBTOTAL + TAX == TOTAL` trong [`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py), bổ sung unit test tại [`tests/test_process_document.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/tests/test_process_document.py) (`pytest` đạt 12/12). Chạy [`infra/test_week2_flows.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_week2_flows.sh) upload 6 mẫu đại diện (`INV_001/021`, `RCP_001/021`, `FRM_001/022`) và đối chiếu kết quả trên bảng DynamoDB `Documents`. | 2.5h | Hoàn thành |
| 4 | Xuất dữ liệu CSV/JSON & xác nhận cảnh báo SNS | Gọi hàm `docdigitize-export-csv` xuất 4 tệp lên `s3://docdigitize-550016903850-7195/exports/2026-12-16T02-44-30Z/` (`SSE=aws:kms`, `BucketKey=True`) và tải về lưu tại [`documents.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/documents.csv), [`fields.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/fields.csv), [`line_items.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/line_items.csv), [`quality_summary.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/quality_summary.json). Kiểm tra hộp thư `24110246@student.hcmute.edu.vn` đã nhận đủ email cảnh báo SNS cho cả 3 luồng. | 2.0h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 2:** 8.5 giờ.

---

## 3. Kết quả kiểm thử 3 luồng tài liệu và dữ liệu xuất ra

| Luồng / Mẫu (`doc_id`) / API | Trạng thái & Độ tin cậy | Dữ liệu trích xuất chính (từ `fields.csv` & `line_items.csv`) | Cờ `NEEDS_REVIEW` & Email SNS |
| :--- | :--- | :--- | :--- |
| **`invoice`**<br>`INV_001.jpg` (`1f3b3422eb1874d7`)<br>`AnalyzeExpense` | `PROCESSED`<br>Avg: `99.98%`<br>Min: `99.83%` | `VENDOR_NAME`: Howell, Fisher and Armstrong; `SUBTOTAL`: `$1267.31`; `TAX`: `$126.73`; `TOTAL`: `$1394.04`; 2 dòng hàng hóa khớp nội dung gốc | Không gắn cờ, không gửi SNS |
| **`invoice`**<br>`INV_021.jpg` (`b419ee8d47024dca`)<br>`AnalyzeExpense` | `NEEDS_REVIEW`<br>Avg: `94.44%`<br>Min: `52.29%` | Textract đọc nhầm `SUBTOTAL=$1637.00` (`99.89%`) và `TOTAL=$1800.00` (`99.99%`), trong khi `TAX=$163.71` (`99.95%`); 4 dòng `line_items` | Gắn cờ do `LineItem[3..4] < 82%` và `Arithmetic mismatch: 1637.00 + 163.71 != 1800.00` -> Đã nhận Email SNS (Hình 7) |
| **`receipt`**<br>`RCP_001.jpg` (`e356ee8412a26ca3`)<br>`AnalyzeExpense` | `PROCESSED`<br>Avg: `99.95%`<br>Min: `99.74%` | `VENDOR_NAME`: Ho Group Mart; `ID`: `RCP-9001`; `SUBTOTAL`: `$80.22`; `TAX`: `$6.42`; `TOTAL`: `$86.64`; 3 dòng hàng hóa | Không gắn cờ, không gửi SNS |
| **`receipt`**<br>`RCP_021.jpg` (`90ef071fcc83724e`)<br>`AnalyzeExpense` | `NEEDS_REVIEW`<br>Avg: `96.24%`<br>Min: `62.78%` | `VENDOR_NAME`: Drake and Sons Mart; `ID`: `RCP-9021`; `TOTAL`: `$51.92`; dòng hàng hóa thứ 2 bị mờ (`min=62.78%`) | Gắn cờ do `Fields below 82.0%: LineItem[2].PRICE, LineItem[2].EXPENSE_ROW` -> Đã nhận Email SNS (Hình 8) |
| **`form`**<br>`FRM_001.png` (`dc7ecf367ec0ed97`)<br>`AnalyzeDocument` (`FORMS,TABLES`) | `NEEDS_REVIEW`<br>Avg: `68.30%`<br>Min: `38.79%` | `Full Name`: Patrick Douglas; `Applicant ID`: `EMP-202601`; `Urgent Request`: `NOT_SELECTED` (`66.11%`); bảng `Requested Resources Schedule` 3x3 | Gắn cờ do `Avg 68.30% < 90.0%`, `Urgent Request` và các ô bảng `< 82%` -> Đã nhận Email SNS |
| **`form`**<br>`FRM_022.png` (`cc7cbe280f1eba75`)<br>`AnalyzeDocument` (`FORMS,TABLES`) | `NEEDS_REVIEW`<br>Avg: `91.68%`<br>Min: `74.95%` | `Full Name`: Crystal Harding; `Applicant ID`: `EMP-202622`; `Urgent Request`: `SELECTED` (`74.95%`); bảng `KMS Dedicated Key / CloudWatch Dashboard` | Gắn cờ do `Fields below 82.0%: Urgent Request` -> Đã nhận Email SNS (Hình 9) |

**Trích nội dung tệp [`docs/week2-outputs/quality_summary.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/quality_summary.json) do `docdigitize-export-csv` xuất ra:**
```json
{
  "generated_at": "2026-12-16T02-44-30Z",
  "total_documents": 6,
  "manual_review_count": 4,
  "manual_review_proportion_pct": 66.67,
  "by_doc_type": {
    "form":    { "total": 2, "needs_review": 2, "proportion_pct": 100.0 },
    "invoice": { "total": 2, "needs_review": 1, "proportion_pct": 50.0  },
    "receipt": { "total": 2, "needs_review": 1, "proportion_pct": 50.0  }
  }
}
```

---

## 4. Khó khăn gặp phải và cách xử lý

- **Kiểm thử lớp `DenyNonTLSRequests` bị trả về `InvalidArgument` trước khi qua Bucket Policy:** Khi chạy `aws s3 cp ... --endpoint-url http://s3.us-east-1.amazonaws.com --sse aws:kms`, S3 trả về lỗi `InvalidArgument` vì KMS yêu cầu kết nối HTTPS ngay ở bước kiểm tra tham số đầu vào. Đã đổi phép thử lớp 1 trong [`infra/test_security.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_security.sh) sang `aws s3api list-objects-v2` qua `http://` để đi thẳng vào statement `DenyNonTLSRequests` và nhận `AccessDenied (with an explicit deny in a resource-based policy)` giống 3 lớp còn lại.
- **Biên lai mờ (`RCP_021.jpg`) và hóa đơn sai tổng tiền (`INV_021.jpg`) bị lọt qua tầng 3 Quality Gate:** Ban đầu, hàm `parse_expense()` có gom độ tin cậy của `LineItemExpenseFields` vào `all_confs`, nhưng `evaluate_quality_gate()` chỉ kiểm tra `SummaryFields`. Vì vậy `RCP_021.jpg` có `min_confidence = 62.78%` (`< 82%`) vẫn ra `PROCESSED`; ngoài ra trên `INV_021.jpg`, Textract tự tin `99.89%–99.99%` nhưng đọc sai `$1637.09 -> $1637.00` và `$1800.80 -> $1800.00`. Đã sửa [`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py) bổ sung `collect_expense_detail_confs()`, `collect_form_table_confs()` và kiểm tra số học `|SUBTOTAL + TAX - TOTAL| > 0.02`, kèm unit test mới trong [`tests/test_process_document.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/tests/test_process_document.py).
- **Tránh vòng lặp S3 Trigger và đáp ứng Bucket Policy 4 lớp khi xuất CSV:** Do Bucket Policy chặn mọi `PutObject` thiếu header KMS hoặc sai CMK ARN, hàm [`lambda/export_csv/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/export_csv/app.py) cần truyền tường minh `ServerSideEncryption="aws:kms"` và `SSEKMSKeyId=KMS_KEY_ARN`; đồng thời tách prefix `incoming/` (có trigger) với `exports/` (không có trigger) và giữ kiểm tra `if not key.startswith("incoming/"): continue` trong `process_document`.

---

## 5. Minh chứng thực thi Tuần 2

![Danh sách 2 hàm Lambda trên AWS Console](screenshots/week2/01a-lambda-functions-list.png)
*Hình 1: Hai hàm Lambda docdigitize-process-document và docdigitize-export-csv (Python 3.12 — Account 5500-1690-3850, Region us-east-1, Last updated 12/16/2026 9:51:51 AM GMT+7).*

![Cấu hình S3 Trigger prefix incoming/](screenshots/week2/01b-lambda-s3-trigger.png)
*Hình 2: S3 Trigger DocDigitizeIncomingTrigger (Event s3:ObjectCreated:*, Prefix: incoming/, Statement ID: s3invoke, Account 550016903850) gắn vào docdigitize-process-document.*

![Kiểm thử S3 Bucket Policy 4 lớp](screenshots/week2/02-s3-4layer-security-test.png)
*Hình 3: Kết quả chạy infra/test_security.sh (Account 550016903850, us-east-1, 2026-12-16T02:40:14Z) xác nhận cả 4 lớp Deny trả về AccessDenied từ resource-based policy và trường hợp aws:kms + docdigitize-s3 thành công (BucketKey=True).*

![Kiểm thử 3 luồng tài liệu và xuất CSV/JSON](screenshots/week2/03-week2-3flows-and-export.png)
*Hình 4: Kết quả chạy infra/test_week2_flows.sh (Account 550016903850, us-east-1, 2026-12-16T02:43:42Z): kiểm tra 2 Lambda, S3 Trigger incoming/, Log Retention 14 ngày, bảng 6 chứng từ thuộc 3 luồng, gọi export-csv và HeadObject SSE=aws:kms.*

![Bảng DynamoDB Documents chứa 6 bản ghi](screenshots/week2/04-dynamodb-documents-3flows.png)
*Hình 5: DynamoDB Console bảng Documents (Scan started on December 16, 2026 09:59:42 — Account 5500-1690-3850, Region us-east-1) hiển thị đủ 6 bản ghi thuộc 3 luồng invoice, receipt và form.*

![Thư mục exports trên S3 Console](screenshots/week2/05-s3-exports-console.png)
*Hình 6: S3 Console thư mục exports/2026-12-16T02-44-30Z/ (December 16, 2026 09:44:31 UTC+07:00 — Account 5500-1690-3850, us-east-1) chứa 4 tệp documents.csv, fields.csv, line_items.csv và quality_summary.json.*

![Email cảnh báo SNS luồng invoice](screenshots/week2/06a-sns-email-invoice.png)
*Hình 7: Email cảnh báo SNS nhận được cho luồng invoice (INV_021.jpg, 09:44, arn:aws:sns:us-east-1:550016903850:textract-manual-review) nêu rõ lỗi LineItem dưới 82% và sai lệch tổng tiền.*

![Email cảnh báo SNS luồng receipt](screenshots/week2/06b-sns-email-receipt.png)
*Hình 8: Email cảnh báo SNS nhận được cho luồng receipt (RCP_021.jpg, 09:44, arn:aws:sns:us-east-1:550016903850:textract-manual-review) nêu rõ trường LineItem[2].PRICE dưới 82.0%.*

![Email cảnh báo SNS luồng form](screenshots/week2/06c-sns-email-form.png)
*Hình 9: Email cảnh báo SNS nhận được cho luồng form (FRM_022.png, 09:44, arn:aws:sns:us-east-1:550016903850:textract-manual-review) nêu rõ ô tích Urgent Request dưới 82.0%.*

---

## 6. Kế hoạch Tuần 3

| STT | Hạng mục dự kiến (Tuần 3) | Nội dung thực hiện | Thời lượng dự kiến |
| :-: | :--- | :--- | :-: |
| 1 | Chạy Batch 66 chứng từ & CloudWatch Monitoring | Chạy `infra/upload_samples.sh` cho đủ 66 mẫu (22 mẫu/loại) và `infra/06_cloudwatch.sh` dựng Dashboard Metric Math (`Manual Review Rate %`) cùng 2 CloudWatch Alarms gửi về SNS. | 2.0h |
| 2 | Đánh giá độ chính xác theo từng trường (66 mẫu) | Chạy `eval/evaluate.py` tính Precision, Recall, F1 từng trường và Error Catch Rate của Quality Gate; phân tích nguyên nhân các ca OCR còn sai. | 2.5h |
| 3 | Kiểm thử xóa dữ liệu (Right-to-Delete) | Thực hiện xóa dữ liệu mẫu trên S3/DynamoDB theo quy trình tại `docs/retention-deletion.md` và đối chiếu vòng đời dữ liệu. | 1.5h |
| 4 | Diễn tập DR Drill với DynamoDB PITR | Chạy `infra/dr_drill.sh` giả lập xóa dữ liệu bảng `Documents`, khôi phục PITR sang `Documents-restored`, đối chiếu mã băm SHA-256 và đo RPO/RTO thực tế. | 2.5h |

**Tổng thời lượng dự kiến Tuần 3:** 8.5 giờ.
