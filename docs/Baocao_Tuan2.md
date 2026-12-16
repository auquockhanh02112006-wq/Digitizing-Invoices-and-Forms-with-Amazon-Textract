# BÁO CÁO TUẦN 2 — HỌC PHẦN CLOUD COMPUTING

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246` (Cá nhân)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** [https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract)
- **Các commit thực hiện trong tuần:**
  - [`cb8938a`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec) — sắp xếp lại thư mục minh chứng theo từng tuần (`docs/screenshots/week1/`, 5 ảnh) và cập nhật [`docs/Baocao_Tuan1.pdf`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/cb8938a1ff8309941c6bfa4f220c1ccd76f14fec/docs/Baocao_Tuan1.pdf).
  - [`98db6e4`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/98db6e452ff1472e5a3f8f4fc746920132d28457) — cập nhật Quality Gate, mở rộng kiểm thử S3 Bucket Policy 4 lớp, chạy kiểm thử 3 luồng tài liệu, lưu các tệp kết quả xuất ra tại [`docs/week2-outputs/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs) và 9 ảnh minh chứng tại [`docs/screenshots/week2/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/screenshots/week2).

---

## 1. Mục tiêu Tuần 2

- Sắp xếp lại thư mục minh chứng theo từng tuần (`docs/screenshots/week1/`, `docs/screenshots/week2/`), gỡ các ảnh và tệp kết quả thuộc phạm vi Tuần 3–4 chưa đến tiến độ và cập nhật lại báo cáo Tuần 1.
- Đóng gói, triển khai 2 hàm Lambda (`docdigitize-process-document`, `docdigitize-export-csv`), gắn S3 trigger cho prefix `incoming/` và đặt thời hạn lưu trữ CloudWatch Logs 14 ngày.
- Kiểm thử đủ 4 lớp chặn của S3 Bucket Policy (`DenyNonTLSRequests`, `DenyMissingEncryptionHeader`, `DenyNonKMSEncryptionAlgorithm`, `DenyWrongKMSKeyId`) cùng trường hợp upload hợp lệ dùng `aws:kms`.
- Chạy kiểm thử end-to-end cho cả 3 luồng `invoice`, `receipt`, `form` (gồm bản đạt chuẩn và bản bị gắn cờ `NEEDS_REVIEW`), xuất các tệp CSV/JSON từ S3 và đối chiếu email cảnh báo SNS nhận được cho từng luồng.

---

## 2. Tổng hợp công việc đã thực hiện

| STT | Hạng mục công việc | Nội dung thực hiện và đường dẫn tệp đối chiếu (commit `98db6e4`) | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | Rà soát minh chứng Tuần 1 & triển khai 2 Lambda + S3 Trigger | Phân tách thư mục ảnh tại [`docs/screenshots/README.md`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/screenshots/README.md) và cập nhật `Baocao_Tuan1.pdf` (`cb8938a`). Chạy [`infra/05_lambda.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/05_lambda.sh) deploy `docdigitize-process-document` ([`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py)) và `docdigitize-export-csv` ([`lambda/export_csv/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/export_csv/app.py)), cấu hình S3 trigger `DocDigitizeIncomingTrigger` (`Prefix: incoming/`) và đặt Log Retention 14 ngày. | 2.0h | Hoàn thành |
| 2 | Kiểm thử S3 Bucket Policy 4 lớp | Cập nhật [`infra/test_security.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_security.sh) kiểm tra từng lớp trong [`infra/bucket-policy.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/bucket-policy.json) (HTTP không TLS, thiếu header `--sse`, `--sse AES256`, sai CMK `alias/docdigitize-ddb`) và ca hợp lệ `aws:kms` + `alias/docdigitize-s3`. Log chạy thực tế: [`docs/week2-outputs/security_test_output.txt`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/security_test_output.txt). | 2.0h | Hoàn thành |
| 3 | Hoàn thiện Quality Gate & chạy kiểm thử 3 luồng tài liệu | Bổ sung kiểm tra độ tin cậy từng `LineItem` / ô `TABLE` dưới `82.0%` và kiểm tra số học `SUBTOTAL + TAX == TOTAL` trong [`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py); bổ sung unit test tại [`tests/test_process_document.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/tests/test_process_document.py) (`pytest` 12/12). Chạy [`infra/test_week2_flows.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_week2_flows.sh) xử lý 6 mẫu đại diện của 3 luồng trên bảng DynamoDB `Documents`. | 2.5h | Hoàn thành |
| 4 | Xuất tệp CSV/JSON & xác nhận cảnh báo SNS | Gọi `docdigitize-export-csv` xuất 4 tệp lên `s3://docdigitize-550016903850-7195/exports/2026-12-16T02-44-30Z/` (`SSE=aws:kms`, `BucketKey=True`), tải bản đối chiếu vào [`documents.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/documents.csv), [`fields.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/fields.csv), [`line_items.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/line_items.csv), [`quality_summary.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/quality_summary.json) và xác nhận email SNS nhận được cho cả 3 luồng. | 2.0h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 2:** 8.5 giờ.

---

## 3. Kết quả triển khai và kiểm thử chi tiết

### 3.1. Triển khai 2 hàm Lambda và S3 Trigger (`incoming/`)

| Thành phần | Tên tài nguyên / cấu hình | Thông số triển khai trên AWS (`us-east-1`) | Tệp mã nguồn / script |
| :--- | :--- | :--- | :--- |
| Lambda xử lý tài liệu | `docdigitize-process-document` | `Python 3.12`, `LabRole`, Memory `256 MB`, Timeout `60s`; biến `TABLE_NAME=Documents`, `ALERT_TOPIC_ARN`, `AVG_CONF_THRESHOLD=90.0`, `FIELD_CONF_THRESHOLD=82.0`, `RETENTION_DAYS=90`. | [`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py) |
| Lambda xuất báo cáo | `docdigitize-export-csv` | `Python 3.12`, `LabRole`, Memory `256 MB`, Timeout `60s`; biến `TABLE_NAME=Documents`, `BUCKET`, `KMS_KEY_ARN` (`alias/docdigitize-s3`). | [`lambda/export_csv/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/export_csv/app.py) |
| S3 Event Notification | `DocDigitizeIncomingTrigger` | Event `s3:ObjectCreated:*`, bộ lọc `Prefix: incoming/`, Statement ID `s3invoke`, `Source account: 550016903850` (không kích hoạt trên `exports/`). | [`infra/05_lambda.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/05_lambda.sh) |
| CloudWatch Log Groups | `/aws/lambda/docdigitize-*` | Đã thiết lập `retentionInDays = 14` cho cả 2 hàm Lambda nhằm kiểm soát dung lượng log. | [`infra/05_lambda.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/05_lambda.sh) |

### 3.2. Kết quả kiểm thử S3 Bucket Policy 4 lớp

Script [`infra/test_security.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_security.sh) chạy lúc `2026-12-16T02:40:14Z` trên bucket `docdigitize-550016903850-7195` (log đầy đủ tại [`security_test_output.txt`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/security_test_output.txt), xem Hình 3):

| Lớp bảo vệ trong Policy | Kịch bản kiểm thử thực tế | Kết quả kỳ vọng | Kết quả thực đo trên AWS |
| :--- | :--- | :--- | :--- |
| Lớp 1: `DenyNonTLSRequests` | Gọi `list-objects-v2` qua kết nối thường `http://s3.us-east-1.amazonaws.com` | Chặn (`AccessDenied`) | **ĐẠT** — `AccessDenied (explicit deny in a resource-based policy)` |
| Lớp 2: `DenyMissingEncryptionHeader` | `aws s3 cp` không kèm tham số `--sse` | Chặn (`AccessDenied`) | **ĐẠT** — `AccessDenied (explicit deny in a resource-based policy)` |
| Lớp 3: `DenyNonKMSEncryptionAlgorithm` | `aws s3 cp --sse AES256` | Chặn (`AccessDenied`) | **ĐẠT** — `AccessDenied (explicit deny in a resource-based policy)` |
| Lớp 4: `DenyWrongKMSKeyId` | `aws s3 cp --sse aws:kms` dùng nhầm CMK của DynamoDB (`alias/docdigitize-ddb`) | Chặn (`AccessDenied`) | **ĐẠT** — `AccessDenied (explicit deny in a resource-based policy)` |
| Ca đối chứng hợp lệ | `aws s3 cp --sse aws:kms --sse-kms-key-id <docdigitize-s3>` qua HTTPS | Thành công & xác minh `head-object` | **ĐẠT** — Upload thành công; `SSE=aws:kms`, `KMSKey=d273d5e8-...`, `BucketKey=True` |

### 3.3. Kiểm thử 3 luồng `invoice`, `receipt`, `form` kèm output xuất ra và email SNS

Chạy [`infra/test_week2_flows.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_week2_flows.sh) lúc `2026-12-16T02:43:42Z`, upload 6 chứng từ đại diện (2 mẫu/loại) vào `incoming/{invoice,receipt,form}/`, sau đó gọi `docdigitize-export-csv` xuất 4 tệp vào `s3://docdigitize-550016903850-7195/exports/2026-12-16T02-44-30Z/`. Kết quả chi tiết theo từng luồng:

#### 3.3.1. Luồng `invoice` (API `AnalyzeExpense`)

- **Kết quả xử lý trên DynamoDB `Documents`:**
  - `INV_001.jpg` (`doc_id: 1f3b3422eb1874d7`): trạng thái **`PROCESSED`**, `avg_confidence = 99.98%`, `min_confidence = 99.83%`, không gắn cờ rà soát.
  - `INV_021.jpg` (`doc_id: b419ee8d47024dca`, mẫu làm mờ/nghiêng): trạng thái **`NEEDS_REVIEW`**, `avg_confidence = 94.44%`, `min_confidence = 52.29%`. Lý do gắn cờ: `LineItem[3].QUANTITY`, `LineItem[3].EXPENSE_ROW`, `LineItem[4].EXPENSE_ROW < 82.0%` và `Arithmetic mismatch: SUBTOTAL (1637.00) + TAX (163.71) != TOTAL (1800.00)`.
- **Trích output thực tế từ tệp export ([`documents.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/documents.csv), [`fields.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/fields.csv), [`line_items.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/line_items.csv)):**
```text
[fields.csv - INV_001.jpg] VENDOR_NAME="Howell, Fisher and Armstrong" (99.99) | SUBTOTAL=$1267.31 (100) | TAX=$126.73 (99.98) | TOTAL=$1394.04 (100)
[line_items.csv - INV_001] ITEM="Embrace Cloud Service", QTY=3, PRICE="$ 414.21"; ITEM="Deliver Cloud Service", QTY=5, PRICE="$ 853.10"
[fields.csv - INV_021.jpg] VENDOR_NAME="Johnson, Love and Weaver" (98.06) | SUBTOTAL=$1637.00 (99.89) | TAX=$163.71 (99.95) | TOTAL=$1800.00 (99.99)
```
- **Email SNS nhận được (Hình 7):** Tiêu đề `[DocDigitize] Manual Review Required: INV_021.jpg`, nhận lúc `09:44` tại `24110246@student.hcmute.edu.vn` từ `arn:aws:sns:us-east-1:550016903850:textract-manual-review`, nội dung JSON chứa đủ `doc_id`, `s3_uri`, `avg_confidence: 94.44`, `min_confidence: 52.29` và 2 lý do (`LineItem` dưới `82%` + `Arithmetic mismatch`).

#### 3.3.2. Luồng `receipt` (API `AnalyzeExpense`)

- **Kết quả xử lý trên DynamoDB `Documents`:**
  - `RCP_001.jpg` (`doc_id: e356ee8412a26ca3`): trạng thái **`PROCESSED`**, `avg_confidence = 99.95%`, `min_confidence = 99.74%`, không gắn cờ rà soát.
  - `RCP_021.jpg` (`doc_id: 90ef071fcc83724e`, mẫu biên lai mờ/nghiêng): trạng thái **`NEEDS_REVIEW`**, `avg_confidence = 96.24%`, `min_confidence = 62.78%`. Lý do gắn cờ: `Fields below 82.0%: LineItem[2].PRICE, LineItem[2].EXPENSE_ROW`.
- **Trích output thực tế từ tệp export ([`fields.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/fields.csv), [`line_items.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/line_items.csv)):**
```text
[fields.csv - RCP_001.jpg] VENDOR_NAME="Ho Group Mart" (99.9) | ID=RCP-9001 (99.74) | SUBTOTAL=$80.22 (100) | TAX=$6.42 (99.99) | TOTAL=$86.64 (99.99)
[line_items.csv - RCP_001] "Doctor Pack $ 35.99" | "Respond Pack $ 21.05" | "Movie Pack $ 23.18"
[fields.csv - RCP_021.jpg] VENDOR_NAME="Drake and Sons Mart" (99.9) | ID=RCP-9021 (98.22) | SUBTOTAL=$48.07 (99.96) | TAX=$3.85 (99.99) | TOTAL=$51.92 (100)
```
- **Email SNS nhận được (Hình 8):** Tiêu đề `[DocDigitize] Manual Review Required: RCP_021.jpg`, nhận lúc `09:44` tại `24110246@student.hcmute.edu.vn`, nội dung JSON chỉ rõ `avg_confidence: 96.24`, `min_confidence: 62.78` và lý do `Fields below 82.0%: LineItem[2].PRICE, LineItem[2].EXPENSE_ROW`.

#### 3.3.3. Luồng `form` (API `AnalyzeDocument` với `FORMS, TABLES`)

- **Kết quả xử lý trên DynamoDB `Documents`:**
  - `FRM_001.png` (`doc_id: dc7ecf367ec0ed97`): trạng thái **`NEEDS_REVIEW`**, `avg_confidence = 68.30%`, `min_confidence = 38.79%`; bóc tách đúng trường checkbox `Urgent Request = NOT_SELECTED` (`66.11%`) và bảng `Requested Resources Schedule` 3x3, gắn cờ do `avg_confidence < 90.0%` và độ tin cậy ô bảng dưới `82.0%`.
  - `FRM_022.png` (`doc_id: cc7cbe280f1eba75`, mẫu nghiêng/mờ): trạng thái **`NEEDS_REVIEW`**, `avg_confidence = 91.68%`, `min_confidence = 74.95%`; bóc tách đúng checkbox `Urgent Request = SELECTED` (`74.95%`) và bảng thiết bị, gắn cờ do `Fields below 82.0%: Urgent Request`.
- **Trích output thực tế từ tệp export ([`fields.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/fields.csv), [`line_items.csv`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/line_items.csv)):**
```text
[fields.csv - FRM_001.png] Full Name="Patrick Douglas" (94.93) | Applicant ID=EMP-202601 (95.24) | Department="Cloud Engineering" (95.43) | Urgent Request=NOT_SELECTED (66.11)
[line_items.csv - FRM_001] table_index=1: [["Resource Item","Quantity","Purpose"], ["GPU Compute Quota","2","Model Evaluation"], ["Encrypted Storage","1","Artifact Backup"]]
[fields.csv - FRM_022.png] Full Name="Crystal Harding" (95.30) | Applicant ID=EMP-202622 (95.65) | Estimated Budget=$1230.39 (95.65) | Urgent Request=SELECTED (74.95)
[line_items.csv - FRM_022] table_index=1: [["Resource Item","Quantity","Purpose"], ["KMS Dedicated Key","2","S3 & DDB Encryption"], ["CloudWatch Dashboard","1","Quality Monitoring"]]
```
- **Email SNS nhận được (Hình 9):** Tiêu đề `[DocDigitize] Manual Review Required: FRM_022.png`, nhận lúc `09:44` tại `24110246@student.hcmute.edu.vn`, nội dung JSON chỉ rõ `avg_confidence: 91.68`, `min_confidence: 74.95`, lý do `Fields below 82.0%: Urgent Request`.

#### 3.3.4. Tệp tổng hợp [`docs/week2-outputs/quality_summary.json`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/week2-outputs/quality_summary.json)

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

- **Phép thử lớp `DenyNonTLSRequests` bị trả về `InvalidArgument` trước khi tới Bucket Policy:** Khi gọi `aws s3 cp ... --endpoint-url http://s3.us-east-1.amazonaws.com --sse aws:kms`, S3 báo lỗi `InvalidArgument` ngay ở bước kiểm tra tham số vì KMS yêu cầu kết nối HTTPS. Đã đổi phép thử lớp 1 trong [`infra/test_security.sh`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/infra/test_security.sh) sang `aws s3api list-objects-v2` qua `http://` để đi thẳng vào statement `DenyNonTLSRequests` và nhận `AccessDenied (with an explicit deny in a resource-based policy)` giống 3 lớp còn lại.
- **Biên lai mờ (`RCP_021.jpg`) và hóa đơn sai tổng tiền (`INV_021.jpg`) bị lọt qua tầng 3 Quality Gate:** Ở phiên bản ban đầu, `parse_expense()` có đưa độ tin cậy của `LineItemExpenseFields` vào `all_confs`, nhưng `evaluate_quality_gate()` chỉ kiểm tra `SummaryFields`. Do đó `RCP_021.jpg` có `min_confidence = 62.78%` (`< 82%`) vẫn ra `PROCESSED`; đồng thời trên `INV_021.jpg`, Textract tự tin `99.89%–99.99%` nhưng đọc sai `$1637.09 -> $1637.00` và `$1800.80 -> $1800.00`. Đã sửa [`lambda/process_document/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/process_document/app.py) thêm `collect_expense_detail_confs()`, `collect_form_table_confs()` và hàm `check_expense_arithmetic()` đối soát `|SUBTOTAL + TAX - TOTAL| > 0.02`, kèm unit test trong [`tests/test_process_document.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/tests/test_process_document.py) (`pytest` 12/12).
- **Tránh vòng lặp S3 Trigger và đáp ứng Bucket Policy 4 lớp khi xuất CSV:** Do Bucket Policy chặn mọi `PutObject` thiếu header KMS hoặc sai CMK ARN, hàm [`lambda/export_csv/app.py`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/blob/98db6e452ff1472e5a3f8f4fc746920132d28457/lambda/export_csv/app.py) phải truyền tường minh `ServerSideEncryption="aws:kms"` và `SSEKMSKeyId=KMS_KEY_ARN`; đồng thời tách prefix `incoming/` (có trigger) với `exports/` (không có trigger) và giữ kiểm tra `if not key.startswith("incoming/"): continue` trong `process_document`.

---

## 5. Minh chứng thực thi Tuần 2

Toàn bộ 9 ảnh chụp màn hình Tuần 2 được lưu tại [`docs/screenshots/week2/`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/tree/98db6e452ff1472e5a3f8f4fc746920132d28457/docs/screenshots/week2), thể hiện **Account ID `550016903850`**, **Region `us-east-1`** và **thời gian thực thi**.

![Danh sách 2 hàm Lambda trên AWS Console](screenshots/week2/01a-lambda-functions-list.png)
*Hình 1: Hai hàm Lambda docdigitize-process-document và docdigitize-export-csv (Python 3.12 — Account 5500-1690-3850, Region us-east-1, Last updated 12/16/2026 9:51:51 AM GMT+7).*

![Cấu hình S3 Trigger prefix incoming/](screenshots/week2/01b-lambda-s3-trigger.png)
*Hình 2: S3 Trigger DocDigitizeIncomingTrigger (Event s3:ObjectCreated:*, Prefix: incoming/, Statement ID: s3invoke, Account 550016903850) gắn vào docdigitize-process-document.*

![Kiểm thử S3 Bucket Policy 4 lớp](screenshots/week2/02-s3-4layer-security-test.png)
*Hình 3: Kết quả chạy infra/test_security.sh (Account 550016903850, us-east-1, 2026-12-16T02:40:14Z) xác nhận cả 4 lớp Deny trả về AccessDenied từ resource-based policy và trường hợp aws:kms + docdigitize-s3 thành công (BucketKey=True).*

![Kiểm thử 3 luồng tài liệu và xuất CSV/JSON](screenshots/week2/03-week2-3flows-and-export.png)
*Hình 4: Kết quả chạy infra/test_week2_flows.sh (Account 550016903850, us-east-1, 2026-12-16T02:43:42Z): kiểm tra 2 Lambda, S3 Trigger incoming/, Log Retention 14 ngày, kết quả 6 chứng từ thuộc 3 luồng, gọi export-csv và HeadObject SSE=aws:kms.*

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

## 6. Khai báo sử dụng AI

| Công cụ / Model | Prompt đã dùng | Phần AI hỗ trợ / tạo ra | Phần sinh viên tự thực hiện và hoàn thiện |
| :--- | :--- | :--- | :--- |
| Antigravity (`Gemini`) | 1. Giải thích nguyên nhân phép thử `DenyNonTLSRequests` dùng `aws s3 cp --sse aws:kms` qua `http://` trả về `InvalidArgument` thay vì `AccessDenied`.<br>2. Gợi ý mở rộng `evaluate_quality_gate` kiểm tra thêm `LineItem`/`TABLE` dưới `82%` và đối soát `SUBTOTAL + TAX == TOTAL` bằng `Decimal`.<br>3. Gợi ý khung script Bash kiểm thử 3 luồng tài liệu và tải tệp export từ S3. | Giải thích thứ tự kiểm tra tham số KMS trước khi đánh giá Bucket Policy và gợi ý dùng `ListObjectsV2` qua `http://`; khung hàm mẫu `collect_expense_detail_confs()`, `check_expense_arithmetic()` và khung lệnh CLI kiểm tra Lambda/S3. | Rà soát, tách lại toàn bộ minh chứng Tuần 1–2 và cập nhật `Baocao_Tuan1.pdf` (`cb8938a`); phát hiện lỗi biên lai mờ `RCP_021.jpg` lọt tầng 3 và sai cộng tiền `INV_021.jpg`, trực tiếp tích hợp vào `lambda/process_document/app.py` và bổ sung unit test (`pytest` 12/12); hoàn thiện `test_security.sh` đủ 4 lớp `Deny`, triển khai 2 Lambda, xác nhận email SNS và trực tiếp chạy kiểm chứng 3 luồng, tải 4 tệp export CSV/JSON cùng 9 ảnh minh chứng trên AWS `us-east-1` (`98db6e4`). |

---

## 7. Kế hoạch Tuần 3

| STT | Hạng mục dự kiến (Tuần 3) | Nội dung thực hiện | Thời lượng dự kiến |
| :-: | :--- | :--- | :-: |
| 1 | Chạy Batch 66 chứng từ & CloudWatch Monitoring | Chạy `infra/upload_samples.sh` cho đủ 66 mẫu (22 mẫu/loại) và `infra/06_cloudwatch.sh` dựng Dashboard Metric Math (`Manual Review Rate %`) cùng 2 CloudWatch Alarms gửi về SNS. | 2.0h |
| 2 | Đánh giá độ chính xác theo từng trường (66 mẫu) | Chạy `eval/evaluate.py` tính Precision, Recall, F1 từng trường và Error Catch Rate của Quality Gate; phân tích nguyên nhân các ca OCR còn sai. | 2.5h |
| 3 | Kiểm thử xóa dữ liệu (Right-to-Delete) | Thực hiện xóa dữ liệu mẫu trên S3/DynamoDB theo quy trình tại `docs/retention-deletion.md` và đối chiếu vòng đời dữ liệu. | 1.5h |
| 4 | Diễn tập DR Drill với DynamoDB PITR | Chạy `infra/dr_drill.sh` giả lập xóa dữ liệu bảng `Documents`, khôi phục PITR sang `Documents-restored`, đối chiếu mã băm SHA-256 và đo RPO/RTO thực tế. | 2.5h |

**Tổng thời lượng dự kiến Tuần 3:** 8.5 giờ.
