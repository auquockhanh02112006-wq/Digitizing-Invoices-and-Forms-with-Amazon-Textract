# Digitizing Invoices and Forms with Amazon Textract

> **Nhóm chủ đề:** AI/ML  
> **Học phần:** Cloud Computing (HK1 2026–2027)  
> **Giảng viên hướng dẫn (GVHD):** Huỳnh Xuân Phụng  
> **Hình thức thực hiện:** Cá nhân (Solo Project — 1 sinh viên)  
> **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246`  
> **Email:** `24110246@student.hcmute.edu.vn`  
> **Nền tảng triển khai:** AWS Academy Learner Lab — Region: **`us-east-1`** | Execution Role: **`LabRole`**  
> **Tags bắt buộc:** `Project=DocDigitize-Textract`, `Owner=24110246`

---

## 1. Tổng quan & 4 Hạng mục Nâng cao

Hệ thống tự động hóa số hóa hóa đơn (`invoice`), biên lai (`receipt`) và biểu mẫu hành chính (`form`) theo kiến trúc serverless `S3 -> Lambda -> Amazon Textract -> DynamoDB` kèm xuất CSV định chuẩn và **4 hạng mục nâng cao**:

1. **Quality Monitoring (Giám sát chất lượng 3 tầng + đối soát số học):**
   - Kiểm tra **3 tầng** độc lập: (1) Đầy đủ trường bắt buộc `REQUIRED_FIELDS`, (2) `avg_confidence >= 90%`, (3) Từng trường `SummaryFields`, từng `LineItem` và ô bảng `TABLES` `>= 82%`, cộng thêm kiểm tra số học `SUBTOTAL + TAX == TOTAL` cho hóa đơn/biên lai.
   - Hỗ trợ nhận diện ô tích Checkbox (`SELECTED` / `NOT_SELECTED`) và bảng lưới (`TABLES`) trên biểu mẫu.
   - Tự động gắn trạng thái `NEEDS_REVIEW`, gửi cảnh báo tức thì qua **Amazon SNS**, đẩy custom metrics lên **CloudWatch** (`DocDigitize`) và tính **Manual Review Rate (%)** bằng Metric Math Dashboard + Alarms.
2. **Security & Privacy (Bảo mật KMS tách biệt & Quyền xóa dữ liệu):**
   - Sử dụng **2 khóa Customer-Managed KMS Keys (CMK) tách biệt** (`alias/docdigitize-s3` và `alias/docdigitize-ddb`) bật xoay khóa tự động hằng năm (*blast-radius isolation*).
   - Bật S3 Block Public Access, S3 Bucket Key (giảm ~99% request gọi KMS), và **S3 Bucket Policy 4 lớp** từ chối tuyệt đối mọi request không qua TLS, thiếu header mã hóa, dùng `AES256` hoặc sai CMK.
   - Chính sách vòng đời dữ liệu tự động (S3 Lifecycle 30d/14d, DynamoDB TTL 90d, CloudWatch Logs 14d), quy trình **Right-to-Delete** và **Crypto-Shredding** tại [docs/retention-deletion.md](docs/retention-deletion.md).
3. **Scaled Accuracy Evaluation (Đánh giá trên 66 tài liệu / 3 loại — Tuần 3):**
   - Bộ dữ liệu **66 tài liệu tiếng Anh giả lập** (22 invoices, 22 receipts, 22 forms; 2–3 layout/loại; **0% dữ liệu cá nhân thật**; 12/66 mẫu cố ý làm mờ/nghiêng để kiểm định `NEEDS_REVIEW`).
   - *Lưu ý kỹ thuật:* Amazon Textract không hỗ trợ tiếng Việt có dấu, nên bộ mẫu được sinh bằng tiếng Anh (`Faker("en_US")`) để đánh giá khách quan Precision/Recall/F1.
   - Script [eval/evaluate.py](eval/evaluate.py) tính **Per-Field Precision, Recall, F1-Score**, chuẩn hóa tiền tệ bằng `Decimal`, chuẩn hóa ngày về ISO `YYYY-MM-DD` và thống kê ma trận hiệu quả của Quality Gate (**Error Catch Rate %**).
4. **Disaster Recovery Drill (DynamoDB PITR + SHA-256 — Tuần 3):**
   - Bật **DynamoDB Point-in-Time Recovery (PITR)** ngay khi khởi tạo bảng `Documents`.
   - Script [infra/dr_drill.sh](infra/dr_drill.sh) tự động chụp mã băm **SHA-256** toàn bảng, giả lập xóa toàn bộ bản ghi, khôi phục PITR sang `Documents-restored`, xác minh khớp 100% SHA-256, cutover 2 Lambda và đo **Actual RPO & Actual RTO**.

---

## 2. Kiến trúc hệ thống (System Architecture)

![System Architecture](docs/architecture.png)

---

## 3. Cấu trúc Repository

```text
Digitizing-Invoices-and-Forms-with-Amazon-Textract/
├── README.md                            # Tài liệu tổng quan & runbook triển khai
├── requirements.txt                     # Thư viện Python (boto3, Pillow, Faker, pytest)
├── infra/
│   ├── 00_env.sh                        # Biến môi trường, Tags, MSYS_NO_PATHCONV=1
│   ├── .env.local.example               # Mẫu điền MSSV & Email (copy sang infra/.env.local)
│   ├── 00_smoke_test.sh                 # Kiểm tra nhanh quyền LabRole, KMS, S3, DDB, Textract
│   ├── 01_kms.sh                        # Tạo 2 CMK (s3, ddb), bật Rotation, áp Key Policy
│   ├── 02_s3.sh                         # Tạo S3 Bucket, SSE-KMS, Bucket Key, Policy 4 lớp, Lifecycle
│   ├── 03_dynamodb.sh                   # Tạo bảng Documents, GSI, CMK, bật PITR & TTL
│   ├── 04_sns.sh                        # Tạo SNS Topic & đăng ký Email nhận cảnh báo
│   ├── 05_lambda.sh                     # Đóng gói & deploy 2 Lambda + S3 Trigger + Logs 14d
│   ├── 06_cloudwatch.sh                 # Tạo CloudWatch Dashboard (Metric Math) & 2 Alarms
│   ├── verify_week1_infra.sh            # Kiểm chứng tổng hợp hạ tầng nền Tuần 1 (KMS, S3, DDB, SNS)
│   ├── test_security.sh                 # Kiểm chứng đủ 4 lớp Deny S3 Bucket Policy + 1 ca chuẩn
│   ├── test_week2_flows.sh              # Kiểm thử 3 luồng invoice/receipt/form + tải 4 file export
│   ├── upload_samples.sh                # Upload hàng loạt 66 tài liệu với header SSE-KMS
│   ├── verify_week3_batch.sh            # Kiểm chứng CloudWatch Dashboard/Alarms + Batch 66 + Export CSV
│   ├── test_right_to_delete.sh          # Audit Retention & thực thi 5 bước Right-to-Delete SOP
│   ├── dr_drill.sh                      # Diễn tập DR PITR tự động đo RPO/RTO + SHA-256
│   ├── verify_reproducibility.sh        # Kiểm thử tái lập hạ tầng & nhất quán báo cáo (Tuần 4)
│   ├── cleanup.sh                       # Dọn dẹp tài nguyên sạch theo đúng thứ tự phụ thuộc
│   ├── key-policy.json                  # KMS Key Policy cho root + LabRole (có CreateGrant)
│   └── bucket-policy.json               # S3 Bucket Policy 4 lớp
├── lambda/
│   ├── process_document/app.py          # Core Pipeline + 3-Tier Quality Gate + Arithmetic Check + SNS + CW
│   └── export_csv/app.py                # Xuất 3 file CSV + quality_summary.json (có SSE-KMS)
├── eval/
│   ├── generate_samples.py              # Sinh 66 mẫu tiếng Anh (3 loại x 22) + Ground Truth
│   ├── ground_truth/                    # 66 file JSON đáp án chuẩn
│   ├── evaluate.py                      # Đánh giá Per-Field Precision/Recall/F1, Catch Rate & error_cases.json
│   └── results/                         # Kết quả đánh giá 66 mẫu (per_field_metrics.csv, summary, error_cases)
├── samples/                             # 66 ảnh chứng từ mẫu (invoice/, receipt/, form/)
├── tests/                               # Unit tests tự động (pytest — 13/13 PASS)
└── docs/
    ├── Baocao_Tuan1.pdf                 # Báo cáo Tuần 1
    ├── weekly-report.md                 # Nguồn Markdown cho Báo cáo Tuần 1
    ├── Baocao_Tuan2.pdf                 # Báo cáo Tuần 2
    ├── Baocao_Tuan2.md                  # Nguồn Markdown cho Báo cáo Tuần 2
    ├── Baocao_Tuan3.pdf                 # Báo cáo Tuần 3
    ├── Baocao_Tuan3.md                  # Nguồn Markdown cho Báo cáo Tuần 3
    ├── dr-drill-log.txt                 # Nhật ký timestamp UTC thực đo DR Drill PITR
    ├── dr-drill-report.md               # Biên bản diễn tập DR PITR (SHA-256, RPO/RTO)
    ├── week2-outputs/                   # Kết quả xuất ra của Tuần 2 (6 mẫu, logs)
    ├── week3-outputs/                   # Kết quả xuất ra của Tuần 3 (Batch 66, CloudWatch, Eval, Right-to-Delete, DR)
    ├── week4-outputs/                   # Kết quả kiểm thử tái lập, chi phí & dọn dẹp Tuần 4
    ├── architecture.png                 # Sơ đồ kiến trúc hệ thống
    ├── render_architecture.py           # Script xuất sơ đồ kiến trúc
    ├── retention-deletion.md            # Chính sách Retention, Right-to-Delete & Crypto-shredding
    ├── worklog/                         # Nhật ký công việc tuần 1–4
    └── screenshots/
        ├── README.md                    # Danh mục ảnh minh chứng theo từng tuần
        ├── week1/                       # Ảnh minh chứng Tuần 1 (5 ảnh AWS)
        ├── week2/                       # Ảnh minh chứng Tuần 2 (9 ảnh AWS)
        └── week3/                       # Ảnh minh chứng Tuần 3 (8 ảnh AWS)
```

---

## 4. Tiến độ & Kết quả Thực nghiệm (Account `550016903850` / `us-east-1`)

| Tuần | Hạng mục kiểm chứng | Kết quả thực đo | Minh chứng |
| :-: | :--- | :--- | :--- |
| **Tuần 1** | Smoke test & Hạ tầng nền (KMS, S3, DynamoDB `Documents`, SNS) | PASS — Textract `67 blocks` trên `INV_001.jpg`; 2 CMK bật rotation 365 ngày; S3 Policy 4 lớp + BucketKey; DynamoDB `Documents` (GSI, PITR, TTL); SNS `Confirmed` | [Baocao_Tuan1.pdf](docs/Baocao_Tuan1.pdf), [docs/screenshots/week1/](docs/screenshots/week1/) |
| **Tuần 2** | Deploy 2 Lambda + S3 Trigger `incoming/` + Logs 14d | PASS — `docdigitize-process-document` & `docdigitize-export-csv` (`Python 3.12`, `LabRole`), trigger `DocDigitizeIncomingTrigger` (`Prefix: incoming/`) | [01a-lambda-functions-list.png](docs/screenshots/week2/01a-lambda-functions-list.png), [01b-lambda-s3-trigger.png](docs/screenshots/week2/01b-lambda-s3-trigger.png) |
| **Tuần 2** | Kiểm chứng S3 Bucket Policy 4 lớp (`test_security.sh`) | PASS 4/4 lớp `Deny` (`AccessDenied` từ resource-based policy: Non-TLS HTTP, không header SSE, `AES256`, sai CMK `docdigitize-ddb`) + ca chuẩn `aws:kms` (`BucketKey=True`) | [02-s3-4layer-security-test.png](docs/screenshots/week2/02-s3-4layer-security-test.png), [security_test_output.txt](docs/week2-outputs/security_test_output.txt) |
| **Tuần 2** | 3 luồng `invoice` / `receipt` / `form` + Quality Gate + Export + SNS | PASS — 6 mẫu đại diện (`2 PROCESSED`, `4 NEEDS_REVIEW`); bắt cả lỗi `LineItem < 82%` trên `RCP_021.jpg` và `Arithmetic mismatch` trên `INV_021.jpg`; xuất đủ 4 file CSV/JSON (`SSE-KMS`) và nhận đủ 3 email SNS thật | [Baocao_Tuan2.pdf](docs/Baocao_Tuan2.pdf), [docs/week2-outputs/](docs/week2-outputs/), [docs/screenshots/week2/](docs/screenshots/week2/) |
| **Tuần 3** | Batch 66 mẫu, CloudWatch Metric Math + 2 Alarms, Eval F1, Right-to-Delete & DR Drill PITR | PASS — 66/66 (`35 PROCESSED`, `31 NEEDS_REVIEW`, `0 FAILED`, `46.97%`); Alarm `HighManualReviewRate` chuyển `ALARM` (`45.31% > 35%`, gửi email SNS); Macro **P=0.9669 / R=0.9646 / F1=0.9658**, **Error Catch Rate=84.62%**; Right-to-Delete sạch `0` vết trên S3/DDB/CSV; DR PITR khớp **100% SHA-256** (`Actual RPO=289.64s`, `Actual RTO=264s`, cutover 2 Lambda) | [Baocao_Tuan3.pdf](docs/Baocao_Tuan3.pdf), [dr-drill-report.md](docs/dr-drill-report.md), [eval/results/](eval/results/), [docs/week3-outputs/](docs/week3-outputs/), [docs/screenshots/week3/](docs/screenshots/week3/) |
| **Tuần 4** | Reproducibility, Báo cáo cuối kỳ, Video Demo & Cleanup | Đang triển khai (29/12–31/12) — PASS kiểm thử tái lập cục bộ (`17/17` bash syntax, `13/13` pytest, khớp `13/18` trường `F1=1.0000`); tiếp tục tái lập Live AWS, Báo cáo cuối kỳ, Video Demo & Cleanup | [docs/worklog/week4.md](docs/worklog/week4.md), [reproducibility_output.txt](docs/week4-outputs/reproducibility_output.txt) |

---

## 5. Runbook Triển khai & Tái lập End-to-End (Tuần 1 → Tuần 4)

```bash
# Bước 0: Cài thư viện & kiểm thử cục bộ (syntax + unit test + nhất quán kết quả đánh giá)
python -m pip install -r requirements.txt
pytest -v
bash infra/verify_reproducibility.sh

# Bước 1: Dựng hạ tầng nền & kiểm chứng Tuần 1 (AWS Academy Learner Lab - us-east-1)
bash infra/00_smoke_test.sh
bash infra/01_kms.sh
bash infra/02_s3.sh
bash infra/03_dynamodb.sh
bash infra/04_sns.sh                 # Xác nhận email Confirm subscription
bash infra/verify_week1_infra.sh

# Bước 2: Triển khai & kiểm chứng Tuần 2 (2 Lambda, Bucket Policy 4 lớp, 3 luồng + Export)
bash infra/05_lambda.sh
bash infra/test_security.sh
bash infra/test_week2_flows.sh

# Bước 3: Giám sát CloudWatch, Batch 66 mẫu, Đánh giá F1, Right-to-Delete & DR Drill (Tuần 3)
bash infra/06_cloudwatch.sh
bash infra/upload_samples.sh
bash infra/verify_week3_batch.sh
python eval/evaluate.py --table Documents --region us-east-1 --gt eval/ground_truth --out eval/results/per_field_metrics.csv
bash infra/test_right_to_delete.sh
PITR_WAIT_SECONDS=360 bash infra/dr_drill.sh

# Bước 4: Kiểm thử tái lập sạch (Reproducibility) & Dọn dẹp tài nguyên / Crypto-Shredding (Tuần 4)
bash infra/verify_reproducibility.sh --live --clean-first
bash infra/cleanup.sh                # Dọn tài nguyên, giữ 2 khóa CMK nếu còn demo/bảo vệ
bash infra/cleanup.sh --delete-kms   # Đặt lịch hủy 2 khóa CMK sau 7 ngày (Crypto-Shredding)
```

---

## 6. Khai báo sử dụng AI (AI Assistance Declaration)

| Hạng mục | Công cụ AI tham khảo | Mức độ sử dụng | Người chịu trách nhiệm giải thích & kiểm chứng |
| :--- | :--- | :--- | :--- |
| Kiến trúc, rà soát IAM/KMS/S3 Policy & gỡ lỗi CLI | AI Coding Assistant | Tra cứu ràng buộc `LabRole`, gợi ý cú pháp Policy JSON và hướng dẫn gỡ lỗi | Âu Quốc Khánh (24110246) |
| Khung code Lambda, script Bash & unit test | AI Coding Assistant | Gợi ý cấu trúc parse Textract, khung `pytest` và tối ưu script kiểm thử | Âu Quốc Khánh (24110246) |

*(Cam kết: Toàn bộ mã nguồn đều được sinh viên rà soát, chỉnh sửa theo bài toán thực tế, chạy unit test cục bộ và trực tiếp triển khai, kiểm chứng trên AWS Academy Learner Lab).*
