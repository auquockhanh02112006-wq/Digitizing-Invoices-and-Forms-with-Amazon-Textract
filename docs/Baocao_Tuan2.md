# BÁO CÁO TUẦN 2 — HỌC PHẦN CLOUD COMPUTING

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` (Cá nhân / Solo)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Commit đồng bộ minh chứng Tuần 1 (mục III.1):** [`cb8938a`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec) — gỡ ảnh/file Tuần 3–4, chuẩn hóa 5 ảnh AWS Tuần 1 đủ Account ID, Region, Thời gian và cập nhật [`docs/Baocao_Tuan1.pdf`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/docs/Baocao_Tuan1.pdf)
- **Commit triển khai & thực nghiệm Tuần 2 (mục III.2 & III.3):** [`98db6e4`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/98db6e452ff1472e5a3f8f4fc746920132d28457) — 2 Lambda + S3 trigger, test Bucket Policy 4 lớp, 3 luồng `invoice`/`receipt`/`form`, file export CSV/JSON và 9 ảnh AWS chuẩn tại [`docs/screenshots/week2/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/screenshots/week2)

---

## 1. Mục tiêu Tuần 2 & Phản hồi góp ý Tuần 1

- **Đồng bộ minh chứng Tuần 1 (góp ý III.1):** Loại bỏ toàn bộ ảnh/kết quả thuộc Tuần 3–4 (đánh giá 66 tài liệu, DR Drill `Documents-restored`, Cleanup) khỏi thư mục minh chứng; tổ chức rõ theo `docs/screenshots/week1/` (5 ảnh AWS chuẩn) và `docs/screenshots/week2/` (9 ảnh AWS chuẩn), đảm bảo mọi ảnh đều hiển thị rõ **Account ID (`550016903850`)**, **Region (`us-east-1`)** và **Thời gian**.
- **Triển khai 2 hàm Lambda & S3 Trigger:** Deploy `docdigitize-process-document` và `docdigitize-export-csv` bằng `LabRole`, cấu hình S3 event notification chỉ kích hoạt ở prefix `incoming/` và đặt thời hạn CloudWatch Logs 14 ngày.
- **Kiểm chứng S3 Bucket Policy đủ 4 lớp:** Chạy thực tế cả 4 điều kiện `Deny` (Non-TLS HTTP, thiếu header mã hóa, dùng `AES256`, dùng nhầm khóa KMS `docdigitize-ddb`) và 1 ca hợp lệ `aws:kms` + `docdigitize-s3`.
- **Kiểm thử đủ 3 luồng `invoice` / `receipt` / `form`:** Chạy end-to-end bản sạch (`PROCESSED`) và bản mờ/lỗi (`NEEDS_REVIEW`) cho từng luồng, đối chiếu DynamoDB bảng `Documents`, xuất 4 file CSV/JSON thật lên S3 (`SSE-KMS`) và kiểm chứng email cảnh báo SNS thực tế nhận được cho đủ cả 3 luồng.

---

## 2. Công việc đã thực hiện & Đường dẫn đối chiếu trực tiếp

| STT | Hạng mục công việc | Nội dung thực hiện & File đối chiếu tại commit `98db6e4` | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | Đồng bộ minh chứng Tuần 1 & triển khai 2 Lambda + S3 Trigger | Chuẩn hóa 5 ảnh Tuần 1 (`cb8938a`) và cập nhật [`docs/screenshots/README.md`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/screenshots/README.md). Chạy [`infra/05_lambda.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/05_lambda.sh) đóng gói & deploy `docdigitize-process-document` ([`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py)) và `docdigitize-export-csv` ([`lambda/export_csv/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/export_csv/app.py)), gắn S3 trigger `DocDigitizeIncomingTrigger` (`Prefix: incoming/`) và Log Retention 14 ngày. | 2.0h | Hoàn thành |
| 2 | Kiểm chứng S3 Bucket Policy đủ 4 lớp | Nâng cấp [`infra/test_security.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_security.sh) test riêng từng statement trong [`infra/bucket-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/bucket-policy.json): (1) HTTP không TLS, (2) không có header `--sse`, (3) `--sse AES256`, (4) dùng sai CMK (`alias/docdigitize-ddb`) -> cả 4 đều trả `AccessDenied` từ resource-based policy; ca chuẩn `aws:kms` + `alias/docdigitize-s3` thành công (`BucketKey=True`). Log lưu tại [`docs/week2-outputs/security_test_output.txt`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/security_test_output.txt). | 2.0h | Hoàn thành |
| 3 | Nâng cấp Quality Gate & kiểm thử 3 luồng (`invoice` / `receipt` / `form`) | Bổ sung kiểm tra độ tin cậy từng `LineItem` / ô `TABLE` dưới `82.0%` và đối soát số học `SUBTOTAL + TAX == TOTAL` trong [`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py), bổ sung unit test tại [`tests/test_process_document.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/tests/test_process_document.py) (`pytest` 12/12 PASS). Chạy [`infra/test_week2_flows.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_week2_flows.sh) upload 6 mẫu (`INV_001/021`, `RCP_001/021`, `FRM_001/022`) qua S3 Trigger -> Textract -> DynamoDB bảng `Documents`. | 2.5h | Hoàn thành |
| 4 | Xuất CSV/JSON (SSE-KMS) & xác nhận Email SNS cho cả 3 luồng | Gọi `docdigitize-export-csv` xuất 4 file lên `s3://docdigitize-550016903850-7195/exports/2026-12-16T02-44-30Z/` (`SSE=aws:kms`, `BucketKey=True`) và lưu bản đối chiếu tại [`documents.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/documents.csv), [`fields.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/fields.csv), [`line_items.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/line_items.csv), [`quality_summary.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/quality_summary.json). Xác nhận nhận đủ 3 email cảnh báo SNS thực tế cho `invoice`, `receipt`, `form` tại `24110246@student.hcmute.edu.vn`. | 2.0h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 2:** 8.5 giờ.

---

## 3. Kết quả kiểm thử chi tiết 3 luồng (`invoice` / `receipt` / `form`) kèm Output & Email SNS

| Luồng / Mẫu (`doc_id`) / API | Trạng thái & Confidence | Output trích xuất tiêu biểu (từ `fields.csv` & `line_items.csv`) | Cờ `NEEDS_REVIEW` & Email SNS nhận được |
| :--- | :--- | :--- | :--- |
| **`invoice`**<br>`INV_001.jpg` (`1f3b3422eb1874d7`)<br>`AnalyzeExpense` | `PROCESSED`<br>Avg: `99.98%`<br>Min: `99.83%` | `VENDOR_NAME`: Howell, Fisher and Armstrong; `SUBTOTAL`: `$1267.31`; `TAX`: `$126.73`; `TOTAL`: `$1394.04`; 2 dòng hàng hóa chuẩn | Không gắn cờ, không gửi SNS |
| **`invoice`**<br>`INV_021.jpg` (`b419ee8d47024dca`)<br>`AnalyzeExpense` | `NEEDS_REVIEW`<br>Avg: `94.44%`<br>Min: `52.29%` | Textract đọc nhầm `SUBTOTAL=$1637.00` (`99.89%`), `TOTAL=$1800.00` (`99.99%`) trong khi `TAX=$163.71` (`99.95%`); 4 dòng `line_items` | Bắt `LineItem[3..4] < 82%` **và** `Arithmetic mismatch: 1637.00 + 163.71 != 1800.00` -> **Nhận Email SNS** (Hình 7) |
| **`receipt`**<br>`RCP_001.jpg` (`e356ee8412a26ca3`)<br>`AnalyzeExpense` | `PROCESSED`<br>Avg: `99.95%`<br>Min: `99.74%` | `VENDOR_NAME`: Ho Group Mart; `ID`: `RCP-9001`; `SUBTOTAL`: `$80.22`; `TAX`: `$6.42`; `TOTAL`: `$86.64`; 3 dòng hàng hóa | Không gắn cờ, không gửi SNS |
| **`receipt`**<br>`RCP_021.jpg` (`90ef071fcc83724e`)<br>`AnalyzeExpense` | `NEEDS_REVIEW`<br>Avg: `96.24%`<br>Min: `62.78%` | `VENDOR_NAME`: Drake and Sons Mart; `ID`: `RCP-9021`; `TOTAL`: `$51.92`; dòng 2 bị mờ (`min=62.78%`) | Bắt `Fields below 82.0%: LineItem[2].PRICE, LineItem[2].EXPENSE_ROW` -> **Nhận Email SNS** (Hình 8) |
| **`form`**<br>`FRM_001.png` (`dc7ecf367ec0ed97`)<br>`AnalyzeDocument` (`FORMS,TABLES`) | `NEEDS_REVIEW`<br>Avg: `68.30%`<br>Min: `38.79%` | `Full Name`: Patrick Douglas; `Applicant ID`: `EMP-202601`; `Urgent Request`: **`NOT_SELECTED`** (`66.11%`); bảng `Requested Resources Schedule` 3x3 | Bắt `Avg 68.30% < 90.0%`, `Urgent Request` & ô bảng `< 82%` -> **Nhận Email SNS** |
| **`form`**<br>`FRM_022.png` (`cc7cbe280f1eba75`)<br>`AnalyzeDocument` (`FORMS,TABLES`) | `NEEDS_REVIEW`<br>Avg: `91.68%`<br>Min: `74.95%` | `Full Name`: Crystal Harding; `Applicant ID`: `EMP-202622`; `Urgent Request`: **`SELECTED`** (`74.95%`); bảng `KMS Dedicated Key / CloudWatch Dashboard` | Bắt `Fields below 82.0%: Urgent Request` -> **Nhận Email SNS** (Hình 9) |

**Trích output [`docs/week2-outputs/quality_summary.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/quality_summary.json) (xuất từ `docdigitize-export-csv`):**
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

## 4. Khó khăn gặp phải & cách xử lý

- **Layer 1 (`DenyNonTLSRequests`) bị chặn bởi `InvalidArgument` trước khi tới Bucket Policy:** Khi thử chạy `aws s3 cp ... --endpoint-url http://s3.us-east-1.amazonaws.com --sse aws:kms`, S3 trả về lỗi `InvalidArgument` do dịch vụ KMS mặc định chặn request không mã hóa TLS trước khi đánh giá Bucket Policy. Đã đổi kịch bản Layer 1 trong [`infra/test_security.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_security.sh) sang `aws s3api list-objects-v2` qua `http://` -> chạm đúng statement `DenyNonTLSRequests` và nhận `AccessDenied (with an explicit deny in a resource-based policy)` đồng nhất ở cả 4 lớp.
- **Lọt biên lai mờ (`RCP_021.jpg`) và sai số tổng tiền (`INV_021.jpg`) qua Quality Gate tầng 3:** Ở phiên bản ban đầu, `parse_expense()` có đưa confidence của các dòng hàng hóa (`LineItemExpenseFields`) vào `all_confs`, nhưng hàm `evaluate_quality_gate()` ở tầng 3 chỉ kiểm tra `SummaryFields`. Do đó biên lai mờ `RCP_021.jpg` có `min_confidence = 62.78%` (`< 82%`) vẫn lọt trạng thái `PROCESSED`; đồng thời trên `INV_021.jpg`, Textract tự tin `99.89–99.99%` nhưng đọc sai `$1637.09 -> $1637.00` và `$1800.80 -> $1800.00`. Đã nâng cấp [`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py) thêm `collect_expense_detail_confs()`, `collect_form_table_confs()` và hàm `check_expense_arithmetic()` đối soát `|SUBTOTAL + TAX - TOTAL| > 0.02`, đồng thời bổ sung unit test tại [`tests/test_process_document.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/tests/test_process_document.py) (`12/12 PASSED`).
- **Đảm bảo `export-csv` vượt qua Bucket Policy 4 lớp mà không gây vòng lặp S3 Trigger:** Bucket Policy chặn mọi `PutObject` thiếu header KMS hoặc sai CMK ARN, nên [`lambda/export_csv/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/export_csv/app.py) phải truyền tường minh `ServerSideEncryption="aws:kms"` và `SSEKMSKeyId=KMS_KEY_ARN`; đồng thời tách biệt prefix `incoming/` (có S3 Trigger) với `exports/` (không có Trigger) và giữ chốt kiểm tra `if not key.startswith("incoming/"): continue` trong `process_document`.

---

## 5. Minh chứng thực thi Tuần 2 (9 ảnh AWS chuẩn — đồng bộ 1-1 với `docs/screenshots/week2/`)

![Danh sách 2 hàm Lambda trên AWS Console](screenshots/week2/01a-lambda-functions-list.png)
*Hình 1: Hai hàm Lambda docdigitize-process-document và docdigitize-export-csv (Python 3.12 — Account 5500-1690-3850, Region us-east-1, Last updated 12/16/2026 9:51:51 AM GMT+7).*

![Cấu hình S3 Trigger prefix incoming/](screenshots/week2/01b-lambda-s3-trigger.png)
*Hình 2: S3 Trigger DocDigitizeIncomingTrigger (Event s3:ObjectCreated:*, Prefix: incoming/, Statement ID: s3invoke, Account 550016903850) gắn vào docdigitize-process-document.*

![Kiểm chứng S3 Bucket Policy 4 lớp](screenshots/week2/02-s3-4layer-security-test.png)
*Hình 3: Kết quả chạy infra/test_security.sh (Account 550016903850, us-east-1, UTC Time 2026-12-16T02:40:14Z) xác nhận cả 4 lớp Deny trả AccessDenied từ resource-based policy và ca chuẩn aws:kms + docdigitize-s3 thành công (BucketKey=True).*

![Kiểm thử 3 luồng và xuất CSV/JSON](screenshots/week2/03-week2-3flows-and-export.png)
*Hình 4: Kết quả chạy infra/test_week2_flows.sh (Account 550016903850, us-east-1, UTC Time 2026-12-16T02:43:42Z): kiểm tra 2 Lambda, S3 Trigger incoming/, Log Retention 14 ngày, bảng kết quả 6 chứng từ 3 luồng, gọi export-csv và HeadObject SSE=aws:kms.*

![Bảng DynamoDB Documents chứa 6 bản ghi 3 luồng](screenshots/week2/04-dynamodb-documents-3flows.png)
*Hình 5: DynamoDB Console bảng gốc Documents (Scan started on December 16, 2026 09:59:42 — Account 5500-1690-3850, Region us-east-1) lưu đủ 6 bản ghi thuộc cả 3 luồng invoice, receipt, form.*

![Thư mục exports trên S3 Console](screenshots/week2/05-s3-exports-console.png)
*Hình 6: S3 Console thư mục exports/2026-12-16T02-44-30Z/ (December 16, 2026 09:44:31 UTC+07:00 — Account 5500-1690-3850, us-east-1) chứa đủ 4 file documents.csv, fields.csv, line_items.csv và quality_summary.json.*

![Email SNS cảnh báo luồng invoice](screenshots/week2/06a-sns-email-invoice.png)
*Hình 7: Email cảnh báo SNS thực tế luồng invoice (INV_021.jpg, 09:44, arn:aws:sns:us-east-1:550016903850:textract-manual-review) chỉ rõ LineItem thấp và Arithmetic mismatch.*

![Email SNS cảnh báo luồng receipt](screenshots/week2/06b-sns-email-receipt.png)
*Hình 8: Email cảnh báo SNS thực tế luồng receipt (RCP_021.jpg, 09:44, arn:aws:sns:us-east-1:550016903850:textract-manual-review) chỉ rõ LineItem[2].PRICE dưới 82.0%.*

![Email SNS cảnh báo luồng form](screenshots/week2/06c-sns-email-form.png)
*Hình 9: Email cảnh báo SNS thực tế luồng form (FRM_022.png, 09:44, arn:aws:sns:us-east-1:550016903850:textract-manual-review) chỉ rõ trường checkbox Urgent Request dưới 82.0%.*

---

## 6. Kế hoạch Tuần 3

| STT | Hạng mục dự kiến (Tuần 3) | Nội dung thực hiện | Thời lượng dự kiến |
| :-: | :--- | :--- | :-: |
| 1 | Chạy Batch 66 chứng từ & CloudWatch Monitoring | Chạy `infra/upload_samples.sh` cho đủ 66 mẫu (22/loại) và `infra/06_cloudwatch.sh` dựng Dashboard Metric Math (`Manual Review Rate %`) cùng 2 CloudWatch Alarms nối về SNS. | 2.0h |
| 2 | Đánh giá độ chính xác Per-Field (66 mẫu) | Chạy `eval/evaluate.py` tính Precision, Recall, F1 từng trường và Error Catch Rate của bộ Quality Gate đã nâng cấp; phân tích các ca OCR sai còn lại. | 2.5h |
| 3 | Tài liệu hóa & kiểm chứng Right-to-Delete | Kiểm thử xóa dữ liệu trên S3/DynamoDB theo quy trình `docs/retention-deletion.md` và đối chiếu vòng đời dữ liệu. | 1.5h |
| 4 | Diễn tập DR Drill với DynamoDB PITR | Chạy `infra/dr_drill.sh` giả lập xóa toàn bộ bảng `Documents`, khôi phục PITR sang `Documents-restored`, đối chiếu 100% SHA-256 và đo thực tế RPO/RTO. | 2.5h |

**Tổng thời lượng dự kiến Tuần 3:** 8.5 giờ.
