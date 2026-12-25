# BÁO CÁO TUẦN 3 — HỌC PHẦN CLOUD COMPUTING

**Sinh viên thực hiện: Âu Quốc Khánh — MSSV: `24110246` (Cá nhân)**

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract (Nhóm chủ đề: AI/ML)
- **Email:** `24110246@student.hcmute.edu.vn`
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1` — Role `LabRole`
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`
- **Repository:** [https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract)
- **Các commit thực hiện theo ngày làm việc trong Tuần 3:**
  - [`981dd0b`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/981dd0bd0e132cdd168b2dfc518d33299eb13179) — Triển khai CloudWatch Dashboard (Metric Math) + 2 Alarms, chạy Batch 66 chứng từ, lưu 4 tệp export tại `docs/week3-outputs/` và 5 ảnh minh chứng đầu tiên (`docs/screenshots/week3/01..05*.png`).
  - [`c4bdb32`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/c4bdb3222ab1850eab1e94c79a06be05ba06d658) — Bổ sung trích xuất ca lỗi `error_cases.json` vào `eval/evaluate.py` + unit test, chạy đánh giá Per-Field Precision/Recall/F1 và Error Catch Rate trên toàn bộ 66 chứng từ (`eval/results/`).
  - [`59f9736`](https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract/commit/59f9736ea37f879e40d8afc1388bf627498b1d19) — Kiểm toán Retention tự động + diễn tập 5 bước Right-to-Delete SOP (`infra/test_right_to_delete.sh`, `right_to_delete_audit.json`) và diễn tập DR Drill DynamoDB PITR (`docs/dr-drill-log.txt`, `docs/dr-drill-report.md`, smoke test sau cutover và 3 ảnh minh chứng `docs/screenshots/week3/06..08*.png`).
  - Commit chốt báo cáo Tuần 3 — Hoàn thiện worklog Tuần 3 (`docs/worklog/week3.md`), cập nhật `README.md`, danh mục ảnh (`docs/screenshots/README.md`) và xuất báo cáo `docs/Baocao_Tuan3.md` & `docs/Baocao_Tuan3.pdf`.

---

## 1. Mục tiêu Tuần 3

- Triển khai **Amazon CloudWatch Dashboard** sử dụng biểu thức **Metric Math** (`Manual Review Rate %`) cùng **2 CloudWatch Alarms** (`FailedDocuments` và `HighManualReviewRate`) kết nối SNS.
- Chạy xử lý **batch đủ 66 chứng từ** (22 `invoice`, 22 `receipt`, 22 `form`) qua pipeline `S3 (SSE-KMS) -> Lambda -> Textract -> DynamoDB` và xuất đầy đủ 4 tệp CSV/JSON đối chiếu.
- Thực hiện **đánh giá định lượng trên 66 chứng từ** theo từng trường (`Per-Field Precision, Recall, F1-Score`), tính **Quality Gate Error Catch Rate (%)** và phân tích nguyên nhân gốc rễ các ca OCR còn sai.
- Kiểm toán cấu hình vòng đời lưu trữ tự động (**Retention**) và chạy thực tế quy trình **Right-to-Delete SOP 5 bước** (xác minh trước/sau trên S3, DynamoDB, CSV tái xuất sạch và biên bản kiểm toán không chứa PII).
- Diễn tập **DR Drill với DynamoDB PITR**: chụp mã băm **SHA-256** toàn bảng, giả lập xóa toàn bộ 66 bản ghi, khôi phục sang `Documents-restored` mã hóa CMK `alias/docdigitize-ddb`, xác minh khớp 100% SHA-256, cutover 2 hàm Lambda và đo **Actual RPO / Actual RTO**.

---

## 2. Tổng hợp công việc đã thực hiện

| STT | Hạng mục công việc | Nội dung thực hiện & đường dẫn tệp đối chiếu | Thời lượng | Trạng thái |
| :-: | :--- | :--- | :-: | :-: |
| 1 | CloudWatch Dashboard (Metric Math) & 2 Alarms | Chạy `infra/06_cloudwatch.sh` tạo Dashboard `DocDigitize-Textract-Dashboard` (4 widget, biểu thức Metric Math `100 * (m_review / FILL(m_total, 1))`) và 2 Alarms (`DocDigitize-Textract-FailedDocuments`, `DocDigitize-Textract-HighManualReviewRate`) gắn SNS. Log: `docs/week3-outputs/cloudwatch_output.txt`. | 1.0h | Hoàn thành |
| 2 | Chạy Batch 66 chứng từ & Xuất CSV/JSON | Xóa 6 bản ghi thử nghiệm Tuần 2, chạy `infra/upload_samples.sh` upload 66 mẫu với SSE-KMS và kiểm chứng bằng `infra/verify_week3_batch.sh`: 66/66 thành công (`35 PROCESSED`, `31 NEEDS_REVIEW`, `0 FAILED`, tỷ lệ duyệt `46.97%`); xuất 4 tệp vào `docs/week3-outputs/` và xác nhận Alarm `HighManualReviewRate` chuyển `ALARM` (`45.3125% > 35%`, gửi email SNS). | 1.0h | Hoàn thành |
| 3 | Đánh giá Precision / Recall / F1 & Error Catch Rate | Bổ sung `collect_error_cases()` vào `eval/evaluate.py` và unit test trong `tests/test_evaluate.py` (`pytest` 12/12). Chạy đánh giá trực tiếp trên bảng `Documents` (66 mẫu / 18 trường): Macro **P=0.9669, R=0.9646, F1=0.9658**, **Error Catch Rate=84.62%** (`11/13`). Kết quả: `eval/results/per_field_metrics.csv`, `evaluation_summary.json`, `error_cases.json`. | 2.5h | Hoàn thành |
| 4 | Kiểm toán Retention & Diễn tập Right-to-Delete SOP | Xây dựng & chạy `infra/test_right_to_delete.sh`: xác nhận S3 Lifecycle (30d/14d), DynamoDB TTL (`expires_at`), PITR (`ENABLED`), CW Logs (14d); diễn tập 5 bước xóa chứng từ mẫu `incoming/invoice/INV_RTD_TEST.jpg` (`doc_id: 33cd14a2b23d45b5`) → `404` trên S3, `NOT_FOUND` trên DynamoDB, `0` vết trên 3 tệp CSV tái xuất sạch (`66` bản ghi). Log & biên bản: `docs/week3-outputs/right_to_delete_output.txt`, `right_to_delete_audit.json`. | 1.5h | Hoàn thành |
| 5 | Diễn tập DR Drill PITR & Cutover 2 Lambda | Chạy `PITR_WAIT_SECONDS=360 bash infra/dr_drill.sh`: Baseline `66:677bb36f...`, xóa giả lập 66 bản ghi trên `Documents`, khôi phục PITR sang `Documents-restored` (CMK `alias/docdigitize-ddb`, Restore API `223s`), khớp **100% SHA-256**, bật lại Tags/PITR/TTL, cutover 2 Lambda và smoke test `export-csv` (`66` bản ghi, `StatusCode: 200`). Đo thực tế **RPO = 289.64s**, **RTO = 264s**. Log & báo cáo: `docs/dr-drill-log.txt`, `docs/dr-drill-report.md`. | 2.5h | Hoàn thành |

**Tổng thời lượng thực hiện Tuần 3:** **8.5 giờ**.

---

## 3. Kết quả triển khai và kiểm thử chi tiết

### 3.1. CloudWatch Dashboard (Metric Math) và 2 Alarms

Triển khai bằng `infra/06_cloudwatch.sh` lúc `2026-12-24T14:42:55Z` **trước** khi chạy Batch 66 để ghi nhận trực tiếp dữ liệu thật (log chi tiết tại `docs/week3-outputs/cloudwatch_output.txt`):

| Thành phần CloudWatch | Tên tài nguyên | Cấu hình / Biểu thức | Trạng thái sau Batch 66 |
| :--- | :--- | :--- | :--- |
| Dashboard (4 widgets) | `DocDigitize-Textract-Dashboard` | Widget 1 Metric Math: `100 * (m_review / FILL(m_total, 1))` với đường ngưỡng đỏ `35%`; Widget 2 Volume (`Processed/NeedsReview/Failed`); Widget 3 `AvgConfidence` theo `DocType` (ngưỡng `90%`); Widget 4 Lambda Health (`Invocations/Errors/Duration`). | Hoạt động (Hình 1) |
| Alarm 1 (Lỗi xử lý) | `DocDigitize-Textract-FailedDocuments` | `DocDigitize / DocumentsFailed` (`Sum`, `300s`, `>= 1`, `notBreaching`) → SNS `textract-manual-review`. | **`OK`** (`0` tài liệu lỗi — Hình 2) |
| Alarm 2 (Metric Math) | `DocDigitize-Textract-HighManualReviewRate` | `e_rate = 100 * (m_review / FILL(m_total, 1))` (`300s`, `> 35.0%`, `notBreaching`) → SNS `textract-manual-review`. | **`ALARM`** (`45.3125% > 35.0%` lúc `14:48:10Z`, gửi email SNS — Hình 2 & 3) |

### 3.2. Kết quả Batch 66 chứng từ và Xuất CSV/JSON

Chạy `infra/upload_samples.sh` và `infra/verify_week3_batch.sh` (`2026-12-24T14:43:51Z → 14:48:25Z`, log tại `docs/week3-outputs/batch66_output.txt`):

| Loại chứng từ | Tổng số mẫu | `PROCESSED` | `NEEDS_REVIEW` | `FAILED` | Manual Review Rate |
| :--- | :-: | :-: | :-: | :-: | :-: |
| `invoice` (`AnalyzeExpense`) | 22 | 15 | 7 | 0 | 31.82% |
| `receipt` (`AnalyzeExpense`) | 22 | 20 | 2 | 0 | 9.09% |
| `form` (`AnalyzeDocument`) | 22 | 0 | 22 | 0 | 100.00% |
| **Tổng cộng** | **66** | **35** | **31** | **0** | **46.97%** |

- **Xuất báo cáo SSE-KMS:** Lambda `docdigitize-export-csv` xuất đủ 4 tệp lên `s3://docdigitize-550016903850-7195/exports/2026-12-24T14-48-24Z/` (`documents.csv` 14.5 KB, `fields.csv` 29.6 KB, `line_items.csv` 33.2 KB, `quality_summary.json` 453 B) với `ServerSideEncryption=aws:kms`, `KMSKey=d273d5e8-...`, `BucketKey=True` (Hình 4 & 5). Bản đối chiếu lưu tại `docs/week3-outputs/`.

### 3.3. Đánh giá Per-Field Precision / Recall / F1 và Error Catch Rate (66 chứng từ)

Chạy `eval/evaluate.py --table Documents --region us-east-1 --gt eval/ground_truth --out eval/results/per_field_metrics.csv` lúc `2026-12-24T14:49:01Z` (log tại `docs/week3-outputs/evaluation_output.txt`):

| Loại | Trường (`field`) | TP | FP | FN | Precision | Recall | F1-Score |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| `form` | `Applicant ID` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `form` | `Department` | 14 | 8 | 8 | 0.6364 | 0.6364 | 0.6364 |
| `form` | `Estimated Budget` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `form` | `Full Name` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `form` | `Request Date` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `form` | `Urgent Request` (Checkbox) | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `invoice` | `INVOICE_RECEIPT_DATE` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `invoice` | `INVOICE_RECEIPT_ID` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `invoice` | `SUBTOTAL` | 21 | 1 | 1 | 0.9545 | 0.9545 | 0.9545 |
| `invoice` | `TAX` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `invoice` | `TOTAL` | 21 | 1 | 1 | 0.9545 | 0.9545 | 0.9545 |
| `invoice` | `VENDOR_NAME` | 19 | 2 | 3 | 0.9048 | 0.8636 | 0.8837 |
| `receipt` | `INVOICE_RECEIPT_DATE` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `receipt` | `INVOICE_RECEIPT_ID` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `receipt` | `SUBTOTAL` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `receipt` | `TAX` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `receipt` | `TOTAL` | 22 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 |
| `receipt` | `VENDOR_NAME` | 21 | 1 | 1 | 0.9545 | 0.9545 | 0.9545 |
| **MACRO AVG** | **ALL 18 FIELDS (66 DOCS)** | — | — | — | **0.9669** | **0.9646** | **0.9658** |

**Ma trận hiệu quả Quality Gate (`eval/results/evaluation_summary.json`):**

| Phân loại thực tế vs Quality Gate | Bị gắn cờ `NEEDS_REVIEW` | Không gắn cờ (`PROCESSED`) | Tổng |
| :--- | :-: | :-: | :-: |
| **Chứng từ có lỗi OCR (>= 1 trường sai/thiếu)** | **11** (`error_and_flagged`) | **2** (`error_not_flagged`) | **13** |
| **Chứng từ trích xuất đúng 100% trường chuẩn** | **20** (`clean_and_flagged`) | **33** (`clean_not_flagged`) | **53** |
| **Tổng cộng** | **31** | **35** | **66** |

- **Quality Gate Error Catch Rate:** `11 / 13 =` **`84.62%`**.
- **Phân tích nguyên nhân 13 ca lỗi (`eval/results/error_cases.json`):**
  1. **Nhầm ký tự `I` hoa thành `l` thường trên font sans-serif (7 ca — `FRM_002, 006, 007, 009, 012, 014, 018`):** `"AI Research"` đọc thành `"Al Research"` — cả 7/7 đều bị bắt bởi Quality Gate.
  2. **Ảo giác dấu thanh OCR (1 ca — `FRM_015`):** `"Finance Ops"` đọc thành `"Fínance Ops"` — bị bắt bởi Quality Gate.
  3. **Bỏ sót trường bắt buộc (1 ca — `INV_002`):** `VENDOR_NAME = "Bailey-Duarte"` bị bỏ trống — bị bắt bởi tầng 1 (`Missing required fields`).
  4. **Sai chữ số do làm mờ mạnh (1 ca — `INV_021`):** `SUBTOTAL` `$1637.09 -> $1637.00` và `TOTAL` `$1800.80 -> $1800.00` — bị bắt nhờ kiểm tra số học `SUBTOTAL + TAX != TOTAL` bổ sung từ Tuần 2.
  5. **Đảo thứ tự dòng / cắt dòng trên `VENDOR_NAME` nhiều dòng khi ảnh xoay nghiêng nặng (3 ca — `INV_019`, `INV_020`, `RCP_020`):** `INV_020` bị bắt (`min_confidence = 47.22%`); riêng **`INV_019.jpg`** (`"Johns and Campbell\nEspinoza,"`) và **`RCP_020.jpg`** (`"Morris and Villanueva Mart"`, thiếu `"Hoffman,"`) là **2 ca duy nhất lọt cổng** vì Textract chấm độ tin cậy từng từ tới `98.95%–99.95%` dù bố cục dòng bị lệch.

### 3.4. Kiểm toán Retention tự động và Diễn tập Right-to-Delete SOP

Chạy `infra/test_right_to_delete.sh` lúc `2026-12-24T14:58:32Z` trên bản sao mẫu riêng `incoming/invoice/INV_RTD_TEST.jpg` (`doc_id: 33cd14a2b23d45b5`) nhằm giữ nguyên 66 mẫu chuẩn (log: `docs/week3-outputs/right_to_delete_output.txt`, biên bản kiểm toán không PII: `docs/week3-outputs/right_to_delete_audit.json`):

- **Kiểm toán Retention đang bật:** S3 Lifecycle `expire-incoming-raw` (`30` ngày) & `expire-csv-exports` (`14` ngày), DynamoDB TTL `expires_at` (`ENABLED`), PITR (`ENABLED`, từ `2026-12-16`), CloudWatch Logs (`14` ngày cho cả 2 Lambda).
- **Đối chiếu Trước / Sau khi thực thi 5 bước Right-to-Delete SOP:**

| Hạng mục kiểm chứng | Trạng thái TRƯỚC khi xóa | Trạng thái SAU khi xóa | Kết luận |
| :--- | :--- | :--- | :-: |
| Ảnh gốc trên S3 (`incoming/invoice/INV_RTD_TEST.jpg`) | `FOUND` (`65,827` bytes, `SSE=aws:kms`) | `HeadObject -> 404 NotFound` | **ĐẠT** |
| Bản ghi DynamoDB (`doc_id: 33cd14a2b23d45b5`) | `FOUND` (`status=PROCESSED`) | `GetItem -> NOT_FOUND` | **ĐẠT** |
| Bản xuất CSV trên S3 (`exports/`) | `67` tài liệu (`1` lần xuất hiện `doc_id`) | Dọn `exports/` cũ, tái xuất `exports/2026-12-24T14-59-22Z/` gồm **`66` tài liệu**, **`0` vết** trên cả 3 tệp CSV (Hình 8) | **ĐẠT** |
| Biên bản kiểm toán (`right_to_delete_audit.json`) | — | Chỉ ghi `doc_id`, timestamp UTC `14:59:32Z`, trạng thái kiểm chứng (`pii_stored_in_audit: false`) & ghi chú tuân thủ PITR 35 ngày | **ĐẠT** |

### 3.5. Diễn tập DR Drill với DynamoDB PITR

Chạy `PITR_WAIT_SECONDS=360 bash infra/dr_drill.sh` (`2026-12-24T15:00:09Z → 15:10:57Z`, log gốc `docs/dr-drill-log.txt`, biên bản chi tiết `docs/dr-drill-report.md`):

| Chỉ số diễn tập DR | Kết quả thực đo trên AWS (`us-east-1`) |
| :--- | :--- |
| **Baseline Snapshot (`Documents`, `15:00:15Z`)** | `66:677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` |
| **Giả lập thảm họa (`15:06:19Z`)** | Xóa sạch `66` bản ghi → Post-failure Snapshot = `0:4f53cda1...` |
| **Safe `RESTORE_POINT` (`LatestRestorableDateTime`)** | `2026-12-24T22:01:26.579000+07:00` (`15:01:26Z` — sau mốc xóa Right-to-Delete) |
| **Khôi phục PITR → `Documents-restored` (CMK `docdigitize-ddb`)** | `ACTIVE` lúc `15:10:18Z` (riêng Restore API mất **`223` giây** — Hình 6) |
| **Restored Snapshot (`Documents-restored`, `15:10:23Z`)** | `66:677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` (**Khớp 100% SHA-256**) |
| **Actual RPO** | **`289.64 giây`** (~4 phút 50 giây — độ trễ tự nhiên ~5 phút của PITR; thực tế mất **0 bản ghi**) |
| **Actual RTO** | **`264 giây`** (4 phút 24 giây — vượt xa mục tiêu SLA `<= 15` phút) |
| **Cutover 2 Lambda & Post-cutover Smoke Test (`15:10:57Z`)** | Cả 2 Lambda trỏ `TABLE_NAME=Documents-restored` (Hình 7); gọi `export-csv` trả `StatusCode: 200`, `66` tài liệu (`exports/2026-12-24T15-10-57Z/`, Hình 8) |

---

## 4. Khó khăn gặp phải và cách xử lý

- **Sắp xếp thứ tự thực thi để CloudWatch Alarm kích hoạt trên dữ liệu thật:** Nếu chạy `infra/06_cloudwatch.sh` sau `upload_samples.sh`, hai Alarm sẽ ở trạng thái `INSUFFICIENT_DATA` vì không có điểm dữ liệu mới. Đã dựng Dashboard + 2 Alarms trước, dọn 6 bản ghi thử nghiệm cũ từ Tuần 2 rồi mới chạy Batch 66 → Alarm `HighManualReviewRate` ghi nhận đúng datapoint `45.3125% > 35.0%`, chuyển `ALARM` và gửi email SNS tức thì.
- **Tỷ lệ `NEEDS_REVIEW` của loại `form` đạt 100% (22/22) dù 14/22 biểu mẫu trích xuất đúng hết trường chính:** Nguyên nhân là `AnalyzeDocument` (`FORMS, TABLES`) thường trả độ tin cậy `30%–75%` cho các ô bảng (`CELL`) và ô tích (`SELECTION_ELEMENT`), nên bị chặn bởi ngưỡng chung `FIELD_CONF_THRESHOLD = 82%` và `AVG_CONF_THRESHOLD = 90%`. Trong hệ thống thực tế nên tách ngưỡng theo loại chứng từ (ví dụ ngưỡng riêng cho `SELECTION_ELEMENT`/`CELL` trên `form` so với `AnalyzeExpense`).
- **Hạn chế của cổng kiểm tra theo độ tin cậy trên 2 ca xoay nghiêng (`INV_019`, `RCP_020`):** Hai mẫu này có độ tin cậy từng từ `>= 98.95%` nên không kích hoạt `NEEDS_REVIEW`, nhưng tên nhà cung cấp nhiều dòng bị đảo thứ tự/cắt dòng do góc xoay ảnh. Hướng cải thiện cho giai đoạn vận hành là tiền xử lý xoay thẳng ảnh (*deskew*) trước khi gọi Textract và đối chiếu danh mục nhà cung cấp (*vendor lookup*).
- **Đồng bộ cửa sổ PITR sau kiểm thử Right-to-Delete:** Vì `INV_RTD_TEST.jpg` vừa bị xóa lúc `14:59:15Z`, nếu khôi phục PITR ngay thì `LatestRestorableDateTime` có thể vẫn nằm trước thời điểm xóa hoặc chứa bản ghi cũ. Đã tăng thời gian chờ đồng bộ PITR lên `PITR_WAIT_SECONDS=360` để `RESTORE_POINT` (`15:01:26Z`) chắc chắn nằm sau mốc xóa, đảm bảo `Documents-restored` khớp 100% SHA-256 trên đúng 66 bản ghi sạch.

---

## 5. Minh chứng thực thi Tuần 3

Toàn bộ 8 ảnh chụp màn hình Tuần 3 lưu tại `docs/screenshots/week3/`, thể hiện đầy đủ **Account ID `5500-1690-3850`**, **Region `us-east-1`** và **thời gian thực thi**.

![CloudWatch Dashboard Metric Math](screenshots/week3/01-cloudwatch-dashboard-metric-math.png)
*Hình 1: CloudWatch Dashboard DocDigitize-Textract-Dashboard (khung 1h, Account 5500-1690-3850, us-east-1, 2026-12-24) hiển thị biểu đồ Metric Math Manual Review Rate (%) vượt ngưỡng 35%, Volume 66 tài liệu, AvgConfidence theo loại và Lambda Health.*

![CloudWatch 2 Alarms](screenshots/week3/02-cloudwatch-alarms.png)
*Hình 2: Danh sách 2 CloudWatch Alarms (2026-12-24 14:48:10 UTC, Account 5500-1690-3850): DocDigitize-Textract-HighManualReviewRate chuyển In alarm và DocDigitize-Textract-FailedDocuments giữ trạng thái OK.*

![Email SNS CloudWatch Alarm](screenshots/week3/03-sns-alarm-email.png)
*Hình 3: Email cảnh báo SNS từ CloudWatch Alarm ALARM: "DocDigitize-Textract-HighManualReviewRate" nhận lúc 21:48 (24/12/2026) ghi rõ datapoint 45.3125 > 35.0 và biểu thức Metric Math 100 * (m_review / FILL(m_total, 1)).*

![DynamoDB 66 bản ghi](screenshots/week3/04-dynamodb-66-docs.png)
*Hình 4: DynamoDB Console bảng Documents (Scan started December 24, 2026, 21:56:22 — Account 5500-1690-3850) hiển thị trang 1 (50 mục đầu tiên kèm Retrieve next page trên tổng 66 bản ghi).*

![S3 Exports Batch 66](screenshots/week3/05-s3-batch66-exports.png)
*Hình 5: S3 Console thư mục exports/2026-12-24T14-48-24Z/ (December 24, 2026, 21:48:25 UTC+07:00) chứa 4 tệp export batch 66 chứng từ.*

![DynamoDB DR Restored Table](screenshots/week3/06-dynamodb-dr-restored.png)
*Hình 6: DynamoDB Console (December 24, 2026, 22:14 UTC+07:00) xác nhận bảng khôi phục PITR Documents-restored ở trạng thái Active cùng 1 GSI tương đương bảng gốc Documents.*

![Lambda Cutover to Documents-restored](screenshots/week3/07-lambda-cutover-restored-table.png)
*Hình 7: Lambda Console hàm docdigitize-process-document (Last updated 12/24/2026, 10:15:17 PM GMT+7) xác nhận biến môi trường TABLE_NAME đã cutover sang Documents-restored.*

![S3 Exports after Right-to-Delete and DR](screenshots/week3/08-s3-exports-after-rtd-and-dr.png)
*Hình 8: S3 Console thư mục exports/ xác nhận bản export cũ chứa chứng từ bị xóa đã được dọn sạch, chỉ còn 2 thư mục sạch sau Right-to-Delete (2026-12-24T14-59-22Z/) và sau DR Cutover (2026-12-24T15-10-57Z/).*

---

## 6. Khai báo sử dụng AI

| Công cụ / Model | Prompt đã dùng | Phần AI tạo (khung / gợi ý ban đầu) | Phần sinh viên tự thực hiện, chỉnh sửa & kiểm chứng (tách biệt) |
| :--- | :--- | :--- | :--- |
| Antigravity (`Gemini`) | 1. Gợi ý script Bash kiểm tra đủ 66 bản ghi DynamoDB, tải tệp export và kiểm tra trạng thái 2 CloudWatch Alarms.<br>2. Gợi ý script tự động hóa 5 bước Right-to-Delete SOP và ghi biên bản JSON không lưu PII.<br>3. Gợi ý bổ sung hàm xuất danh sách ca lỗi `error_cases.json` vào `eval/evaluate.py` mà không làm vỡ unit test cũ. | - Khung lệnh Bash và đoạn Python nhúng trong bản nháp `infra/verify_week3_batch.sh` và `infra/test_right_to_delete.sh`.<br>- Khung hàm `collect_error_cases()` và bổ sung assert kiểm thử trong `tests/test_evaluate.py`.<br>- Dàn ý mẫu trình bày bảng đối chiếu trong `docs/dr-drill-report.md` và `docs/Baocao_Tuan3.md`. | - Khởi tạo phiên AWS Academy Learner Lab (`Account 550016903850`), tự kiểm tra hiện trạng tài nguyên Tuần 1–2 và chạy kiểm thử cục bộ (`pytest` 12/12, `bash -n`).<br>- Quyết định chạy `06_cloudwatch.sh` trước `upload_samples.sh` và xóa 6 bản ghi cũ của Tuần 2 trước batch để kích hoạt thành công Alarm Metric Math thật (`45.3125% > 35%`).<br>- Thiết kế dùng bản sao mẫu riêng `INV_RTD_TEST.jpg` khi diễn tập Right-to-Delete để không làm hụt tập chuẩn 66 mẫu; tự nâng `PITR_WAIT_SECONDS=360` cho `dr_drill.sh` để mốc `RESTORE_POINT` vượt qua thời điểm xóa Right-to-Delete và bổ sung smoke test `export-csv` sau cutover.<br>- Tự phân tích nguyên nhân 13 ca lỗi OCR (nhầm `I/l`, ảo giác dấu, 2 ca đảo dòng `INV_019`/`RCP_020`), trực tiếp chụp toàn bộ 8 ảnh minh chứng AWS Console/Gmail và chia commit rải theo từng ngày làm việc. |

---

## 7. Kế hoạch Tuần 4

| STT | Hạng mục dự kiến (Tuần 4) | Nội dung thực hiện | Thời lượng dự kiến |
| :-: | :--- | :--- | :-: |
| 1 | Kiểm thử tái lập hạ tầng (Reproducibility) | Rà soát toàn bộ runbook `infra/00` → `06` + `cleanup.sh`, kiểm tra tính nhất quán giữa `README.md`, mã nguồn và test tự động (`pytest`). | 2.0h |
| 2 | Báo cáo tổng kết cuối kỳ | Tổng hợp toàn bộ kiến trúc, bảo mật 4 lớp, đánh giá 66 mẫu, kết quả DR PITR và phân tích chi phí ước tính AWS vào Báo cáo cuối kỳ. | 3.0h |
| 3 | Quay Video Demo & Dọn dẹp (Crypto-Shredding) | Quay video demo ngắn luồng xử lý + CloudWatch + DR PITR; chạy `bash infra/cleanup.sh --delete-kms` đặt lịch hủy 2 khóa CMK (7 ngày) để không phát sinh chi phí và hoàn tất Crypto-Shredding. | 3.5h |

**Tổng thời lượng dự kiến Tuần 4:** **8.5 giờ**.
