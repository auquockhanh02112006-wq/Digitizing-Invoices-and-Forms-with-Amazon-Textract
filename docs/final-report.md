# BÁO CÁO ĐỒ ÁN CUỐI KỲ MÔN HỌC CLOUD COMPUTING

## ĐỀ TÀI: DIGITIZING INVOICES AND FORMS WITH AMAZON TEXTRACT
### Quality Monitoring · KMS Security & Privacy · Scaled Accuracy Evaluation (66 Docs) · DynamoDB PITR DR Drill

---

| Thông tin chung | Chi tiết |
| :--- | :--- |
| **Trường** | Trường Đại học Sư phạm Kỹ thuật TP. Hồ Chí Minh (HCMUTE) |
| **Học phần** | Cloud Computing — HK1 2026–2027 |
| **Giảng viên hướng dẫn (GVHD)** | Huỳnh Xuân Phụng |
| **Nhóm chủ đề** | AI/ML |
| **Hình thức thực hiện** | Cá nhân (Solo Project — 1 sinh viên) |
| **Sinh viên thực hiện** | **Âu Quốc Khánh** — MSSV: **`24110246`** |
| **Email** | `24110246@student.hcmute.edu.vn` |
| **Nền tảng triển khai** | AWS Academy Learner Lab (`Account ID: 550016903850`) |
| **Region & Execution Role** | `us-east-1` (US East — N. Virginia) \| `arn:aws:iam::550016903850:role/LabRole` |
| **Tags quản trị bắt buộc** | `Project=DocDigitize-Textract`, `Owner=24110246` |
| **GitHub Repository** | https://github.com/auquockhanh02112006-wq/Digitizing-Invoices-and-Forms-with-Amazon-Textract |

---

## Mục lục

1. [Tổng quan bài toán & Mục tiêu đồ án](#1-tổng-quan-bài-toán--mục-tiêu-đồ-án)
2. [Kiến trúc hệ thống & Xử lý ràng buộc AWS Learner Lab](#2-kiến-trúc-hệ-thống--xử-lý-ràng-buộc-aws-learner-lab)
3. [Triển khai chi tiết 4 hạng mục nâng cao & Minh chứng thực tế](#3-triển-khai-chi-tiết-4-hạng-mục-nâng-cao--minh-chứng-thực-tế)
   - [3.1. Hạng mục nâng cao #1: Quality Monitoring 3 tầng, SNS & CloudWatch](#31-hạng-mục-nâng-cao-1-quality-monitoring-3-tầng-sns--cloudwatch)
   - [3.2. Hạng mục nâng cao #2: Security & Privacy (Dual KMS CMK, S3 Policy 4 lớp, Retention & Deletion)](#32-hạng-mục-nâng-cao-2-security--privacy-dual-kms-cmk-s3-policy-4-lớp-retention--deletion)
   - [3.3. Hạng mục nâng cao #3: Scaled Accuracy Evaluation trên 66 tài liệu (3 loại)](#33-hạng-mục-nâng-cao-3-scaled-accuracy-evaluation-trên-66-tài-liệu-3-loại)
   - [3.4. Hạng mục nâng cao #4: Disaster Recovery Drill (DynamoDB PITR + SHA-256)](#34-hạng-mục-nâng-cao-4-disaster-recovery-drill-dynamodb-pitr--sha-256)
4. [Kiểm thử tự động, Dự toán chi phí & Dọn dẹp tài nguyên](#4-kiểm-thử-tự-động-dự-toán-chi-phí--dọn-dẹp-tài-nguyên)
5. [Nhật ký làm việc 4 tuần, Kịch bản Demo, Khai báo AI & Kết luận](#5-nhật-ký-làm-việc-4-tuần-kịch-bản-demo-khai-báo-ai--kết-luận)

---

## 1. Tổng quan bài toán & Mục tiêu đồ án

### 1.1. Đặt vấn đề & Bối cảnh kế thừa
Trong quy trình kế toán và hành chính doanh nghiệp, việc nhập liệu thủ công từ hóa đơn (*invoice*), biên lai (*receipt*) và biểu mẫu giấy (*form*) vừa tốn nhân lực, vừa dễ sai sót số liệu. Giải pháp số hóa tự động theo hướng **Serverless AI/ML trên AWS** cho phép xử lý chứng từ ngay khi tải lên, bóc tách cấu trúc bảng/khóa-giá trị và lưu trữ tập trung sẵn sàng cho phân tích hoặc xuất báo cáo CSV.

Kế thừa nền tảng luồng cơ bản `S3 -> Lambda -> Amazon Textract -> DynamoDB` từ các đợt trước, đồ án này hoàn thiện toàn bộ pipeline lõi và mở rộng **4 hạng mục nâng cao đạt chuẩn Production**:

| Hạng mục | Mô tả triển khai | Minh chứng thực chạy |
| :--- | :--- | :--- |
| **Core Pipeline & Export** | Tự động kích hoạt Lambda khi upload `incoming/{invoice,receipt,form}/`, phân nhánh `AnalyzeExpense` & `AnalyzeDocument (FORMS, TABLES)`, lưu DynamoDB idempotent và xuất 3 CSV + `quality_summary.json` | [05-pipeline-processed-vs-review.png](screenshots/05-pipeline-processed-vs-review.png), [08-csv-exports.png](screenshots/08-csv-exports.png) |
| **Adv #1 — Quality Monitoring** | Bộ kiểm duyệt chất lượng 3 tầng (`REQUIRED_FIELDS`, `avg_confidence >= 90%`, từng trường `>= 82%`), gắn cờ `NEEDS_REVIEW`, gửi email **Amazon SNS**, đẩy custom metrics lên **CloudWatch** (`DocDigitize`), Dashboard Metric Math & 2 Alarms | [06-sns-email-alert.png](screenshots/06-sns-email-alert.png), [07-cloudwatch-dashboard-alarms.png](screenshots/07-cloudwatch-dashboard-alarms.png) |
| **Adv #2 — Security & Privacy** | Tách biệt **2 khóa Customer-Managed KMS Keys (CMK)** (`alias/docdigitize-s3`, `alias/docdigitize-ddb`) bật xoay khóa tự động, **S3 Bucket Policy 4 lớp**, S3 Bucket Key, Lifecycle 30d/14d, DynamoDB TTL 90d, Logs 14d, SOP Right-to-Delete & Crypto-Shredding | [01-identity-and-tags.png](screenshots/01-identity-and-tags.png), [02-kms-cmks.png](screenshots/02-kms-cmks.png), [03-s3-security-test.png](screenshots/03-s3-security-test.png), [04-dynamodb-table.png](screenshots/04-dynamodb-table.png) |
| **Adv #3 — Scaled Evaluation** | Bộ **66 tài liệu tiếng Anh giả lập** (22 invoices, 22 receipts, 22 forms; 2–3 layout/loại; 12/66 mẫu cố ý làm mờ/nghiêng; **0% PII thật**), script `eval/evaluate.py` tính Per-Field Precision/Recall/F1 và Quality Gate Error Catch Rate | [per_field_metrics.csv](../eval/results/per_field_metrics.csv), [09-eval-66-docs.png](screenshots/09-eval-66-docs.png) |
| **Adv #4 — DR Drill (PITR)** | Bật **DynamoDB PITR**, diễn tập xóa toàn bộ 66 bản ghi, khôi phục sang `Documents-restored` mã hóa CMK, kiểm chứng khớp **100% SHA-256**, tái lập Tags/PITR/TTL, cutover 2 Lambda và đo **Actual RPO / Actual RTO** | [dr-drill-report.md](dr-drill-report.md), [dr-drill-log.txt](dr-drill-log.txt), [10-dr-drill-pitr.png](screenshots/10-dr-drill-pitr.png) |

---

## 2. Kiến trúc hệ thống & Xử lý ràng buộc AWS Learner Lab

### 2.1. Sơ đồ kiến trúc tổng thể

![Sơ đồ kiến trúc hệ thống DocDigitize-Textract](architecture.png)

Luồng xử lý dữ liệu đi qua 6 lớp độc lập:
1. **Local Tooling & Evaluation:** Sinh 66 mẫu chứng từ giả lập tiếng Anh + 66 file Ground Truth JSON (`eval/generate_samples.py`) và chạy đánh giá độ chính xác (`eval/evaluate.py`).
2. **Dual KMS CMKs (Blast-Radius Isolation):** Hai khóa CMK tách biệt cho S3 (`alias/docdigitize-s3`) và DynamoDB (`alias/docdigitize-ddb`), đều bật `enable-key-rotation` (chu kỳ 365 ngày).
3. **Encrypted Storage (Amazon S3):** Bucket `docdigitize-550016903850-7195` bật Block Public Access, Default SSE-KMS, S3 Bucket Key và Bucket Policy 4 lớp từ chối mọi upload không qua HTTPS hoặc sai thuật toán/khóa KMS. Phân vùng rõ `incoming/{invoice,receipt,form}/` và `exports/<UTC-Timestamp>/`.
4. **Serverless Compute & AI/ML:**
   - `docdigitize-process-document` (Python 3.12, 256 MB, timeout 60s, `LabRole`): Nhận sự kiện `s3:ObjectCreated:*` chỉ trên prefix `incoming/` (tránh vòng lặp vô hạn khi `export-csv` ghi vào `exports/`), gọi `AnalyzeExpense` cho `invoice`/`receipt` và `AnalyzeDocument(FORMS, TABLES)` cho `form`.
   - `docdigitize-export-csv`: Quét phân trang toàn bộ bảng DynamoDB và ghi 4 file báo cáo lên `exports/` kèm tường minh header `ServerSideEncryption="aws:kms"` và `SSEKMSKeyId`.
5. **Database & DR (Amazon DynamoDB):** Bảng `Documents` (`PAY_PER_REQUEST`), Partition Key `doc_id = sha256(bucket/key)[:16]` bảo đảm tính **idempotent** trước cơ chế gửi *at-least-once* của S3 Event; GSI `status-processed_at-index` cho phép truy vấn nhanh danh sách `NEEDS_REVIEW`; bật sẵn **PITR** và **TTL** (`expires_at`, 90 ngày).
6. **Monitoring & Alerting:** Đẩy 4 custom metrics (`DocumentsProcessed`, `DocumentsNeedsReview`, `DocumentsFailed`, `AvgConfidence` theo `DocType`) lên namespace `DocDigitize`, tính `Manual Review Rate (%)` bằng Metric Math trên CloudWatch Dashboard và gửi cảnh báo email qua Amazon SNS.

### 2.2. Giải pháp xử lý các ràng buộc đặc thù của AWS Academy Learner Lab

| Ràng buộc / Thách thức kỹ thuật | Giải pháp áp dụng |
| :--- | :--- |
| **Không được tạo IAM User/Role mới** | Sử dụng `LabRole` hiện có cho cả 2 Lambda; KMS Key Policy cấp quyền tường minh cho `root` và `LabRole`, bao gồm `kms:CreateGrant` kèm điều kiện `kms:GrantIsForAWSResource=true` để DynamoDB hoạt động với CMK và PITR. |
| **Amazon Textract chưa hỗ trợ dấu tiếng Việt** | Toàn bộ 66 tài liệu mẫu được sinh bằng tiếng Anh (`Faker("en_US")`) để đánh giá khách quan Precision/Recall/F1 mà không bị nhiễu lỗi dấu. |
| **API Async (`Start*`) không hỗ trợ chỉnh Trust Policy cho `LabRole`** | Dùng Sync API (`AnalyzeExpense`, `AnalyzeDocument`) cho tài liệu 1 trang JPG/PNG, độ trễ thấp (~1.7–2.5s/tài liệu) và tương thích hoàn toàn với `LabRole`. |
| **DynamoDB không chấp nhận kiểu `float` của Python** | Tính toán ngưỡng chất lượng bằng `float`, sau đó chuyển đổi đệ quy sang `Decimal(str(round(x, 2)))` khi ghi vào DynamoDB. |
| **Timeout 500s của `aws dynamodb wait table-exists` khi khôi phục PITR** | Viết vòng lặp polling trạng thái `TableStatus == ACTIVE` mỗi 10 giây trong `infra/dr_drill.sh` để không bị gián đoạn giữa chừng. |
| **Tương thích Windows Git Bash (MSYS2)** | Đặt `export MSYS_NO_PATHCONV=1` trong `infra/00_env.sh` để ngăn Git Bash tự biến đổi đường dẫn Log Group `/aws/lambda/...`. |

---

## 3. Triển khai chi tiết 4 hạng mục nâng cao & Minh chứng thực tế

### 3.1. Hạng mục nâng cao #1: Quality Monitoring 3 tầng, SNS & CloudWatch

Hàm `docdigitize-process-document` áp dụng bộ lọc chất lượng **3 tầng độc lập**:
1. **Tầng 1 (Đầy đủ trường bắt buộc — `REQUIRED_FIELDS`):** Nếu thiếu bất kỳ trường cốt lõi nào (ví dụ `VENDOR_NAME`, `TOTAL` trên hóa đơn/biên lai hoặc `Applicant ID`, `Full Name`, `Department`, `Estimated Budget`, `Urgent Request` trên biểu mẫu), chứng từ bị gắn cờ `NEEDS_REVIEW` ngay cả khi điểm trung bình các trường còn lại đạt 99%.
2. **Tầng 2 (Ngưỡng trung bình — `avg_confidence < 90.0%`):** Bắt toàn bộ bản scan bị mờ/nhòe diện rộng.
3. **Tầng 3 (Ngưỡng từng trường — `field_confidence < 82.0%`):** Bắt lỗi cục bộ như một ô số bị nhòe hoặc ô Checkbox (`SELECTION_ELEMENT`) khó đọc.

**Kết quả vận hành thực tế trên 66 tài liệu:**
- Tổng số bản ghi xử lý thành công: **66/66** (`0 FAILED`).
- Phân bổ chất lượng: **39 `PROCESSED`** (`59.09%`) và **27 `NEEDS_REVIEW`** (`40.91%`).
  - `receipt`: 22/22 `PROCESSED` (`0%` review).
  - `invoice`: 17 `PROCESSED`, 5 `NEEDS_REVIEW` (`22.73%` review — bắt các hóa đơn cố ý làm mờ/nghiêng hoặc thiếu `VENDOR_NAME`).
  - `form`: 22/22 `NEEDS_REVIEW` (`100%` review — do Textract chấm điểm tự tin cho phần tử Checkbox `Urgent Request` / một số khóa-giá trị dưới ngưỡng 82%, kích hoạt đúng cơ chế bảo vệ dữ liệu).
- **SNS Alerting:** Mỗi tài liệu `NEEDS_REVIEW` gửi tức thì một thông báo JSON kèm `doc_id`, `s3_uri`, `avg_confidence`, `min_confidence` và danh sách `reasons` về email `24110246@student.hcmute.edu.vn`.
- **CloudWatch Dashboard & Alarms:** Biểu đồ Metric Math `100 * (m_review / FILL(m_total, 1))` ghi nhận rõ đỉnh tỷ lệ `Manual Review Rate (%)` vượt ngưỡng cảnh báo đỏ **35%**, hai Alarm `DocDigitize-Textract-HighManualReviewRate` và `DocDigitize-Textract-FailedDocuments` hoạt động đúng cấu hình.

![So sánh bản ghi PROCESSED và NEEDS_REVIEW trong DynamoDB](screenshots/05-pipeline-processed-vs-review.png)
*Hình 3.1: So sánh bản ghi DynamoDB `PROCESSED` (`INV_013.jpg`, `avg_confidence = 99.82%`) và `NEEDS_REVIEW` (`FRM_012.png`, `avg_confidence = 67.43%`, `min_confidence = 30.59%`).*

![Email cảnh báo thực tế từ Amazon SNS](screenshots/06-sns-email-alert.png)
*Hình 3.2: Email cảnh báo thật từ Amazon SNS gửi về hộp thư `24110246@student.hcmute.edu.vn` cho `FRM_022.png` kèm lý do `"Fields below 82.0%: Urgent Request"`.*

![CloudWatch Dashboard và Alarms](screenshots/07-cloudwatch-dashboard-alarms.png)
*Hình 3.3: CloudWatch Dashboard `DocDigitize-Textract-Dashboard` (Metric Math `Manual Review Rate %` vượt ngưỡng 35%, 4 widget theo UTC) và 2 CloudWatch Alarms.*

---

### 3.2. Hạng mục nâng cao #2: Security & Privacy (Dual KMS CMK, S3 Policy 4 lớp, Retention & Deletion)

#### A. Xác thực danh tính, phân tách khóa KMS & mã hóa đầu-cuối
- **Smoke Test (`infra/00_smoke_test.sh`):** Xác nhận Account `550016903850`, Region `us-east-1`, truy cập thành công KMS, S3, DynamoDB và Textract (`67 blocks detected on INV_001.jpg`).
- **2 khóa KMS CMK tách biệt** (đều bật `Automatic key rotation = Enabled`, chu kỳ 365 ngày và gắn đủ Tags `Project=DocDigitize-Textract`, `Owner=24110246`):
  - `alias/docdigitize-s3`: `arn:aws:kms:us-east-1:550016903850:key/d273d5e8-fac9-4761-8bb5-60435d4faaa7`
  - `alias/docdigitize-ddb`: `arn:aws:kms:us-east-1:550016903850:key/6099188f-33d5-4912-bf31-9cb2ea7ddc83`

#### B. Kiểm chứng S3 Bucket Policy 4 lớp (`infra/test_security.sh`)
Bucket Policy áp dụng 4 câu lệnh `Deny` kết hợp: `DenyNonTLSRequests`, `DenyMissingEncryptionHeader` (`Null: true`), `DenyNonKMSEncryptionAlgorithm` (`StringNotEquals: aws:kms`), `DenyWrongKMSKeyId` (`StringNotEqualsIfExists`). Kết quả kiểm thử trực tiếp trên AWS:
1. Upload **không truyền header mã hóa** → **`AccessDenied`** (*explicit deny*).
2. Upload với **`--sse AES256`** → **`AccessDenied`** (*explicit deny*).
3. Upload với **`--sse aws:kms --sse-kms-key-id <S3_CMK_ARN>`** → **Thành công**, `head-object` xác nhận `SSE = aws:kms`, `BucketKey = True`.

#### C. Chính sách lưu trữ, Right-to-Delete & Crypto-Shredding
Chi tiết được tài liệu hóa đầy đủ tại [docs/retention-deletion.md](retention-deletion.md):
- S3 Lifecycle: `incoming/` tự động hết hạn sau **30 ngày** (abort multipart sau 3 ngày), `exports/` sau **14 ngày**.
- DynamoDB TTL: tự động xóa bản ghi sau **90 ngày** theo thuộc tính `expires_at`.
- CloudWatch Logs: giới hạn lưu trữ **14 ngày** cho cả 2 Log Group Lambda.
- Crypto-Shredding: hỗ trợ cờ `bash infra/cleanup.sh --delete-kms` đặt lịch hủy vĩnh viễn 2 khóa CMK sau 7 ngày chờ bắt buộc của AWS KMS khi đóng hoàn toàn hệ thống.

![Smoke test xác thực danh tính và quyền AWS](screenshots/01-identity-and-tags.png)
*Hình 3.4: Kết quả `infra/00_smoke_test.sh` xác nhận Account `550016903850`, Region `us-east-1`, Tags và Textract.*

![Hai khóa KMS CMK tách biệt](screenshots/02-kms-cmks.png)
*Hình 3.5: Hai khóa KMS CMK tách biệt (`docdigitize-s3`, `docdigitize-ddb`), bật Auto-Rotation (365 ngày) và gắn đủ Tags `Project`, `Owner`.*

![Kiểm chứng bảo mật S3 KMS 4 lớp](screenshots/03-s3-security-test.png)
*Hình 3.6: Kết quả chạy `infra/test_security.sh` — PASS cả 3/3 kịch bản kiểm thử S3 Bucket Policy 4 lớp.*

![Cấu hình bảng DynamoDB mã hóa CMK, PITR, TTL và GSI](screenshots/04-dynamodb-table.png)
*Hình 3.7: Cấu hình bảng DynamoDB `Documents-restored` — mã hóa CMK `docdigitize-ddb`, PITR `On`, TTL `expires_at` `On`, GSI `status-processed_at-index` `Active`, Live item count = `66`.*

---

### 3.3. Hạng mục nâng cao #3: Scaled Accuracy Evaluation trên 66 tài liệu (3 loại)

Sau khi upload hàng loạt 66 chứng từ mẫu (`22 invoices`, `22 receipts`, `22 forms`), gọi hàm `docdigitize-export-csv` xuất 4 file chuẩn (`documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json`) vào `s3://docdigitize-550016903850-7195/exports/2026-12-09T14-48-14Z/` và chạy script `eval/evaluate.py` đối chiếu toàn bộ dự đoán với 66 file Ground Truth JSON (chuẩn hóa tiền tệ bằng `Decimal`, ngày tháng về chuẩn ISO `YYYY-MM-DD`).

#### A. Bảng kết quả Per-Field Precision, Recall, F1-Score (66 tài liệu — 18 trường)

| Loại chứng từ | Trường dữ liệu (Field) | TP | FP | FN | Precision | Recall | F1-Score |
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
| **`MACRO_AVG`** | **`ALL_FIELDS (18 fields)`** | — | — | — | **`0.9669`** | **`0.9646`** | **`0.9658`** |

#### B. Ma trận hiệu quả Quality Gate & Phân tích lỗi OCR thực tế
- **Quality Gate Matrix (trên 66 tài liệu):**
  - `error_and_flagged` (có lỗi OCR & bị gắn cờ `NEEDS_REVIEW`): **10**
  - `error_not_flagged` (có lỗi OCR nhưng lọt qua): **3**
  - `clean_and_flagged` (đọc đúng nhưng điểm tự tin thấp nên bị gắn cờ kiểm tra): **17**
  - `clean_not_flagged` (đọc đúng & duyệt tự động `PROCESSED`): **36**
  - **Quality Gate Error Catch Rate:** `10 / (10 + 3) = 76.92%`.
- **Phân tích lỗi thực tế:**
  - 13/18 trường đạt **F1 = 1.0000**, bao gồm toàn bộ trường số tiền/ngày trên biên lai (`receipt`) và nhận diện ô tích Checkbox `Urgent Request` (`22/22` chính xác tuyệt đối).
  - Trường `form.Department` có 8 lỗi (`F1 = 0.6364`) chủ yếu xuất phát từ các giá trị viết tắt hoặc ký tự đặc biệt (ví dụ `&` trong tên phòng ban như `R&D`, `IT & Security`) hoặc mẫu cố ý làm mờ/nghiêng khiến Textract tách/ghép chuỗi giá trị hơi lệch so với Ground Truth.
  - Trường `invoice.VENDOR_NAME` (`F1 = 0.8837`, 2 FP / 3 FN) phát sinh trên các mẫu hóa đơn bị làm nhiễu/nghiêng làm Textract không gắn nhãn ngữ nghĩa `VENDOR_NAME` (bị Tầng 1 `REQUIRED_FIELDS` bắt ngay lập tức) hoặc ghép kèm khẩu hiệu phụ đề.
  - 3 trường hợp `error_not_flagged` cho thấy Textract đôi khi tự tin cao (`> 90%`) dù nhầm 1 ký tự trong tên công ty hoặc 1 chữ số mờ — chứng minh trong môi trường thực tế nên kết hợp thêm **kiểm tra ràng buộc nghiệp vụ** (*cross-field arithmetic check*: `SUBTOTAL + TAX == TOTAL`) ở giai đoạn mở rộng.

![Bốn file CSV và JSON xuất lên S3](screenshots/08-csv-exports.png)
*Hình 3.8: Thư mục `s3://docdigitize-550016903850-7195/exports/2026-12-09T14-48-14Z/` chứa đủ 4 file báo cáo mã hóa SSE-KMS.*

![Kết quả đánh giá độ chính xác 66 tài liệu](screenshots/09-eval-66-docs.png)
*Hình 3.9: Kết quả chạy `eval/evaluate.py` — Macro Precision `0.9669`, Macro Recall `0.9646`, Macro F1 `0.9658`, Error Catch Rate `76.92%`.*

---

### 3.4. Hạng mục nâng cao #4: Disaster Recovery Drill (DynamoDB PITR + SHA-256)

Diễn tập khôi phục thảm họa được tự động hóa hoàn toàn bằng script [infra/dr_drill.sh](../infra/dr_drill.sh) và ghi biên bản chi tiết tại [docs/dr-drill-report.md](dr-drill-report.md) cùng log gốc [docs/dr-drill-log.txt](dr-drill-log.txt):

| Mốc sự kiện / Chỉ số | Giá trị thực đo (UTC) | Ghi chú |
| :--- | :--- | :--- |
| **Account ID & Region** | `550016903850` (`us-east-1`) | Bảng nguồn `Documents` |
| **Baseline Snapshot (`Count:SHA-256`)** | `66:6d94234675d9a825f31adf1f3b4ae0c988859257dde7b3cff00b931b54698de6` | `14:48:48Z` trước khi giả lập xóa |
| **Safe `RESTORE_POINT`** | `2026-12-09T21:49:22.485000+07:00` (`14:49:22Z`) | Lấy từ `LatestRestorableDateTime` |
| **Simulated Failure (`T_FAIL`)** | `2026-12-09T14:54:21Z` | Xóa sạch 66/66 bản ghi khỏi `Documents` |
| **Post-Failure Snapshot** | `0:4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945` | Xác nhận mất dữ liệu hoàn toàn (`0` items) |
| **PITR Restore (`ACTIVE`)** | `265 giây` (~4.42 phút) | `14:54:32Z` → `14:58:57Z`, mã hóa bằng `alias/docdigitize-ddb` |
| **Restored Snapshot (`Count:SHA-256`)** | `66:6d94234675d9a825f31adf1f3b4ae0c988859257dde7b3cff00b931b54698de6` | **PASS — Khớp 100% cả 66 bản ghi & từng byte SHA-256** |
| **Re-apply Tags/PITR/TTL & Cutover** | Hoàn tất lúc `14:59:12Z` | Chuyển hướng cả 2 Lambda sang `Documents-restored` |
| **Actual RPO** | **`296.64 giây`** (~4.94 phút) | `T_FAIL - LatestRestorableDateTime` |
| **Actual RTO** | **`291 giây`** (~4.85 phút) | `T_CUTOVER_DONE - T_FAIL` (vượt mục tiêu < 15 phút) |

![Diễn tập khôi phục thảm họa DynamoDB PITR](screenshots/10-dr-drill-pitr.png)
*Hình 3.10: Log diễn tập PITR DR (`100% Item Count & SHA-256 Hash Match!`, Actual RPO `296.64s`, Actual RTO `291s`) và bảng `Documents-restored` trên AWS Console.*

---

## 4. Kiểm thử tự động, Dự toán chi phí & Dọn dẹp tài nguyên

### 4.1. Bộ kiểm thử đơn vị & tích hợp tự động (`pytest`)
Toàn bộ logic phân tích JSON Textract, bộ kiểm duyệt 3 tầng, đóng gói Lambda zip, xuất CSV mã hóa KMS, chuẩn hóa tiền tệ/ngày tháng và kiểm chứng toàn bộ 66 mẫu + Ground Truth đều có test tự động trong thư mục `tests/`:
- Kết quả chạy `.venv\Scripts\python.exe -m pytest -v`: **12/12 tests PASSED** (`4.13s`).

### 4.2. Dự toán chi phí & Tối ưu hóa chi phí trên AWS Learner Lab

| Dịch vụ AWS | Khối lượng thực dùng | Tối ưu hóa đã áp dụng | Chi phí ước tính |
| :--- | :--- | :--- | :---: |
| **Amazon Textract** | 44 trang `AnalyzeExpense` + 22 trang `AnalyzeDocument (FORMS+TABLES)` + 2 trang smoke/security test | Phân nhánh `AnalyzeExpense` (rẻ hơn `AnalyzeDocument`) cho invoice/receipt | ~\$1.75 – \$2.50 |
| **AWS KMS** | 2 CMK (`s3`, `ddb`) + < 2,000 API calls | **S3 Bucket Key** giảm ~99% số lượng gọi KMS | ~\$0.10 – \$2.00 |
| **Amazon S3** | ~10 MB (66 ảnh + 4 file export) | S3 Lifecycle tự xóa sau 30d/14d; dọn sạch bằng `cleanup.sh` | < \$0.01 |
| **Lambda & DynamoDB** | ~70 invocations, `PAY_PER_REQUEST`, PITR 2 bảng | `PAY_PER_REQUEST` không tốn chi phí cố định khi rảnh, TTL 90 ngày | < \$0.05 |
| **SNS & CloudWatch** | 27 email alerts, 1 Dashboard, 2 Alarms, Logs 14 ngày | Giới hạn Log Retention 14 ngày | < \$0.20 |
| **Tổng chi phí thực tế** | **Toàn bộ chu trình triển khai, đánh giá & DR Drill** | *(Learner Lab Budget cập nhật chậm ~24h; hiện `Used $0 of $50`)* | **~ \$2.00 – \$4.80** |

### 4.3. Dọn dẹp tài nguyên (`infra/cleanup.sh`)
Sau khi hoàn tất thu thập đủ 11 ảnh minh chứng, đã thực thi `infra/cleanup.sh` xóa sạch toàn bộ S3 Bucket (kèm toàn bộ object), 2 bảng DynamoDB (`Documents`, `Documents-restored`), 2 hàm Lambda, SNS Topic, CloudWatch Dashboard, Alarms và Log Groups (tạm giữ 2 CMK đến sau buổi bảo vệ, sau đó sẽ chạy `bash infra/cleanup.sh --delete-kms` để hoàn tất Crypto-Shredding).

![Ngân sách Learner Lab và kết quả dọn dẹp tài nguyên](screenshots/11-billing-and-cleanup.png)
*Hình 4.1: Ngân sách AWS Academy Learner Lab (`Used $0 of $50`) và kết quả chạy `infra/cleanup.sh` (`=== Cleanup complete! ===`).*

---

## 5. Nhật ký làm việc 4 tuần, Kịch bản Demo, Khai báo AI & Kết luận

### 5.1. Tổng hợp Nhật ký làm việc 4 tuần (Solo Project — >= 8h/tuần)

| Tuần | Nội dung công việc chính | Thời lượng | Trạng thái | Chi tiết |
| :-: | :--- | :-: | :-: | :--- |
| **Tuần 1** | Thiết kế kiến trúc, viết bộ script IaC `infra/00..06`, lập trình 2 Lambda & bộ sinh 66 mẫu + Ground Truth, chạy smoke-test & dựng KMS/S3/DynamoDB/SNS | **9.5h** | Hoàn thành | [week1.md](worklog/week1.md) |
| **Tuần 2** | Deploy Lambda + S3 Trigger, kiểm chứng S3 Bucket Policy 4 lớp, test `AnalyzeExpense` & `AnalyzeDocument`, xác minh Quality Gate & email SNS thật | **8.5h** | Hoàn thành | [week2.md](worklog/week2.md) |
| **Tuần 3** | Batch 66 tài liệu, CloudWatch Dashboard & Alarms, xuất CSV, đánh giá Per-Field Precision/Recall/F1, tài liệu hóa Retention/Right-to-Delete & diễn tập DR PITR SHA-256 | **8.5h** | Hoàn thành | [week3.md](worklog/week3.md) |
| **Tuần 4** | Kiểm thử tái lập & unit test (`pytest` 12/12), tổng hợp báo cáo cuối kỳ + 11 ảnh minh chứng, dọn dẹp tài nguyên & chuẩn bị Video Demo / Vấn đáp | **8.5h** | Đang chuẩn bị bảo vệ | [week4.md](worklog/week4.md) |

### 5.2. Kịch bản Video Demo (<= 10 phút)
1. **00:00 – 01:00:** Giới thiệu đề tài, kiến trúc tổng thể (`docs/architecture.png`), chạy `infra/00_smoke_test.sh` xác nhận Account ID `550016903850` & Region `us-east-1`.
2. **01:00 – 02:30:** Trình bày 2 khóa KMS CMK (Auto-Rotation + Tags) và chạy live `infra/test_security.sh` (chặn upload thường & `AES256`, cho phép `aws:kms` + CMK + `BucketKey=True`).
3. **02:30 – 04:30:** Trình bày luồng `AnalyzeExpense` vs `AnalyzeDocument`, mở DynamoDB so sánh `PROCESSED` vs `NEEDS_REVIEW` và mở hộp thư thật nhận email cảnh báo SNS.
4. **04:30 – 05:30:** Mở CloudWatch Dashboard (Metric Math `Manual Review Rate %` vượt ngưỡng 35%) + 2 Alarms và 4 file CSV/JSON xuất trong S3 `exports/`.
5. **05:30 – 07:15:** Giới thiệu 66 mẫu tiếng Anh giả lập, phân tích bảng `per_field_metrics.csv` (`Macro F1 = 0.9658`) và `Error Catch Rate = 76.92%`.
6. **07:15 – 09:00:** Trình bày kết quả diễn tập DR PITR (`100% SHA-256 Match`, `Actual RPO = 296.64s`, `Actual RTO = 291s`, cutover Lambda).
7. **09:00 – 09:30:** Trình bày chi phí Learner Lab, dọn dẹp tài nguyên (`cleanup.sh`) và kết luận.

### 5.3. Khai báo sử dụng AI (AI Assistance Declaration)

| Hạng mục | Công cụ AI tham khảo | Mức độ sử dụng | Người chịu trách nhiệm kiểm chứng & giải thích |
| :--- | :--- | :--- | :--- |
| Kiến trúc, đặc tả & rà soát IAM/KMS Policy | AI Coding Assistant | Gợi ý cấu trúc S3 Policy 4 lớp, thiết kế Quality Gate 3 tầng & DR runbook | Âu Quốc Khánh (`24110246`) |
| Script `infra/*.sh`, Lambda, `eval/*.py` & chuẩn hóa báo cáo | AI Coding Assistant | Hỗ trợ khung code Python/Bash, unit test `pytest` & rà soát tương thích Windows | Âu Quốc Khánh (`24110246`) |

*(Cam kết: Toàn bộ hạ tầng, kiểm thử bảo mật, batch 66 tài liệu, đánh giá độ chính xác và diễn tập PITR DR đều được triển khai, chạy thật và thu thập minh chứng trực tiếp trên AWS Academy Learner Lab Account `550016903850`.)*

### 5.4. Kết luận & Hướng phát triển
Hệ thống **DocDigitize-Textract** đã hoàn thành đầy đủ pipeline số hóa chứng từ tự động cùng cả **4 hạng mục nâng cao cấp Production**: giám sát chất lượng 3 tầng với CloudWatch Metric Math & SNS, bảo mật mã hóa tách biệt Dual KMS CMK + S3 Policy 4 lớp, đánh giá định lượng trên 66 chứng từ đạt **Macro F1 = 0.9658** (`76.92%` Error Catch Rate), và diễn tập khôi phục thảm họa DynamoDB PITR khớp **100% SHA-256** với **Actual RPO = 296.64s** và **Actual RTO = 291s**.

**Hướng phát triển trong thực tế doanh nghiệp:**
- Bổ sung **Cross-Field Validation** (kiểm tra `SUBTOTAL + TAX == TOTAL` và định dạng ngày hợp lệ) nhằm nâng Error Catch Rate tiến tới > 95%.
- Tích hợp **Amazon A2I (Augmented AI)** hoặc giao diện web review để nhân sự duyệt/sửa trực tiếp các hồ sơ `NEEDS_REVIEW` và cập nhật lại DynamoDB.
- Hỗ trợ chứng từ nhiều trang (multi-page PDF) bằng `StartDocumentAnalysis` + SQS/Step Functions khi triển khai trên tài khoản AWS Production có toàn quyền tạo IAM Service Role.
