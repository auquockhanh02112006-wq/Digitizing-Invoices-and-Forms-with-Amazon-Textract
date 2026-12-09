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

## 1. Tổng quan & 4 Hạng mục Nâng cao (Production-Grade)

Hệ thống tự động hóa số hóa hóa đơn (`invoice`), biên lai (`receipt`) và biểu mẫu hành chính (`form`) theo kiến trúc serverless `S3 -> Lambda -> Amazon Textract -> DynamoDB` kèm xuất CSV định chuẩn và **4 hạng mục nâng cao**:

1. **Quality Monitoring (Giám sát chất lượng 3 tầng):**
   - Kiểm tra **3 tầng** độc lập: (1) Đầy đủ trường bắt buộc `REQUIRED_FIELDS`, (2) `avg_confidence >= 90%`, (3) Từng trường `>= 82%`.
   - Hỗ trợ nhận diện ô tích Checkbox (`SELECTED` / `NOT_SELECTED`) và bảng lưới (`TABLES`) trên biểu mẫu.
   - Tự động gắn trạng thái `NEEDS_REVIEW`, gửi cảnh báo tức thì qua **Amazon SNS**, đẩy custom metrics lên **CloudWatch** (`DocDigitize`) và tính **Manual Review Rate (%)** bằng Metric Math Dashboard + Alarms.
2. **Security & Privacy (Bảo mật KMS tách biệt & Quyền xóa dữ liệu):**
   - Sử dụng **2 khóa Customer-Managed KMS Keys (CMK) tách biệt** (`alias/docdigitize-s3` và `alias/docdigitize-ddb`) bật xoay khóa tự động hằng năm (*blast-radius isolation*).
   - Bật S3 Block Public Access, S3 Bucket Key (giảm ~99% request gọi KMS), và **S3 Bucket Policy 4 lớp** từ chối tuyệt đối mọi upload không qua TLS, thiếu header mã hóa, dùng `AES256` hoặc sai CMK.
   - Chính sách vòng đời dữ liệu tự động (S3 Lifecycle 30d/14d, DynamoDB TTL 90d, CloudWatch Logs 14d), quy trình **Right-to-Delete** và **Crypto-Shredding** tại [docs/retention-deletion.md](docs/retention-deletion.md).
3. **Scaled Accuracy Evaluation (Đánh giá trên 66 tài liệu / 3 loại):**
   - Bộ dữ liệu **66 tài liệu tiếng Anh giả lập** (22 invoices, 22 receipts, 22 forms; 2–3 layout/loại; **0% dữ liệu cá nhân thật**; 12/66 mẫu cố ý làm mờ/nghiêng để kiểm định `NEEDS_REVIEW`).
   - *Lưu ý kỹ thuật:* Amazon Textract không hỗ trợ tiếng Việt có dấu, nên bộ mẫu được sinh bằng tiếng Anh (`Faker("en_US")`) để đánh giá khách quan Precision/Recall/F1.
   - Script [eval/evaluate.py](eval/evaluate.py) tính **Per-Field Precision, Recall, F1-Score**, chuẩn hóa tiền tệ bằng `Decimal`, chuẩn hóa ngày về ISO `YYYY-MM-DD` và thống kê ma trận hiệu quả của Quality Gate (**Error Catch Rate %**).
4. **Disaster Recovery Drill (DynamoDB PITR + SHA-256):**
   - Bật **DynamoDB Point-in-Time Recovery (PITR)** ngay khi khởi tạo bảng `Documents`.
   - Script [infra/dr_drill.sh](infra/dr_drill.sh) tự động chụp mã băm **SHA-256** toàn bảng, giả lập xóa toàn bộ bản ghi, khôi phục PITR sang `Documents-restored` (mã hóa CMK, polling 10s không bị timeout 500s), xác minh khớp 100% SHA-256, bật lại Tags/PITR/TTL, cutover 2 Lambda và đo **Actual RPO & Actual RTO**.

---

## 2. Kiến trúc hệ thống (System Architecture)

![System Architecture](docs/architecture.png)

```mermaid
flowchart LR
    subgraph Local["1. Local Tooling & Evaluation"]
        Gen["Dataset Generator\n66 English Docs (3 Types)\n+ ground_truth/*.json"]
        Eval["Accuracy Evaluator\nPer-Field Precision/Recall/F1\n+ Review Catch Rate"]
        Admin["Reviewer / Admin"]
    end

    subgraph KMSLayer["2. Dual KMS CMKs (Blast-Radius Isolation)"]
        KMSS3["KMS CMK #1\nalias/docdigitize-s3\n(Auto-Rotation)"]
        KMSDDB["KMS CMK #2\nalias/docdigitize-ddb\n(Auto-Rotation)"]
    end

    subgraph S3Layer["3. Encrypted Storage"]
        S3["Amazon S3 Bucket\nBlock Public Access + Bucket Key\n4-Layer Deny Non-TLS & Non-KMS\nincoming/{invoice,receipt,form}/ | exports/"]
    end

    subgraph ComputeAI["4. Serverless Pipeline & AI/ML"]
        LProc["Lambda: docdigitize-process-document\n(Execution Role: LabRole)"]
        Textract["Amazon Textract (Sync)\nAnalyzeExpense | AnalyzeDocument"]
        LExp["Lambda: docdigitize-export-csv\n(Execution Role: LabRole)"]
    end

    subgraph DataDR["5. Database & PITR DR"]
        DDB[("DynamoDB: Documents\nPAY_PER_REQUEST + GSI\nPITR (35d) + TTL (90d)")]
        DDBRest[("DynamoDB: Documents-restored\nPITR Target + SHA-256 Verified")]
    end

    subgraph Ops["6. Monitoring & Alerting"]
        CW["CloudWatch\nNamespace: DocDigitize\nMetric Math Dashboard & Alarms"]
        SNS["SNS Topic\ntextract-manual-review"]
    end

    Gen -->|"HTTPS + SSE-KMS"| S3
    S3 -.->|"Encrypt / Decrypt"| KMSS3
    S3 -->|"ObjectCreated (incoming/)"| LProc
    LProc <-->|"Sync API"| Textract
    LProc -->|"Idempotent PutItem"| DDB
    DDB -.->|"CMK + Grants"| KMSDDB
    LProc -->|"needs_review == True"| SNS
    LProc -->|"PutMetricData"| CW
    CW -->|"Failed>=1 or ReviewRate>35%"| SNS
    SNS -->|"Email Alert"| Admin
    DDB -->|"Paginated Scan"| LExp
    LExp -->|"PutObject (SSE-KMS)\n3 CSVs + quality_summary.json"| S3
    DDB -->|"Compare Predictions"| Eval
    DDB -.->|"PITR Restore Drill"| DDBRest
```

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
│   ├── test_security.sh                 # Chạy 3 lệnh test chặn upload không mã hóa / AES256
│   ├── upload_samples.sh                # Upload hàng loạt 66 tài liệu với header SSE-KMS
│   ├── dr_drill.sh                      # Diễn tập DR PITR tự động đo RPO/RTO + SHA-256
│   ├── cleanup.sh                       # Dọn dẹp tài nguyên sạch theo đúng thứ tự phụ thuộc
│   ├── key-policy.json                  # KMS Key Policy cho root + LabRole (có CreateGrant)
│   └── bucket-policy.json               # S3 Bucket Policy 4 lớp
├── lambda/
│   ├── process_document/app.py          # Core Pipeline + 3-Tier Quality Gate + SNS + CloudWatch
│   └── export_csv/app.py                # Xuất 3 CSV + quality_summary.json (có SSE-KMS)
├── eval/
│   ├── generate_samples.py              # Sinh 66 mẫu tiếng Anh (3 loại x 22) + Ground Truth
│   ├── ground_truth/                    # 66 file JSON đáp án chuẩn
│   ├── evaluate.py                      # Đánh giá Per-Field Precision/Recall/F1 & Catch Rate
│   └── results/                         # Kết quả đánh giá per_field_metrics.csv
├── samples/                             # 66 ảnh chứng từ mẫu (invoice/, receipt/, form/)
├── tests/                               # Unit tests tự động (pytest) kiểm chứng toàn bộ logic
└── docs/
    ├── BaoCao_CuoiKy_24110246_DocDigitize_Textract.pdf  # Báo cáo cuối kỳ hoàn chỉnh (PDF A4 — 19 trang)
    ├── final-report.md                  # Báo cáo cuối kỳ bản Markdown đầy đủ số liệu & ảnh
    ├── architecture.png                 # Sơ đồ kiến trúc độ phân giải cao
    ├── render_architecture.py           # Script xuất sơ đồ kiến trúc
    ├── retention-deletion.md            # Chính sách Retention, Right-to-Delete & Crypto-shredding
    ├── dr-drill-report.md               # Biên bản diễn tập DR kèm bảng tính RPO/RTO thực đo
    ├── dr-drill-log.txt                 # Log UTC thực thi diễn tập DR trên AWS Learner Lab
    ├── worklog/                         # Nhật ký công việc cá nhân tuần 1–4 (>= 8h/tuần)
    └── screenshots/                     # Đủ 11 ảnh minh chứng AWS Console & CLI (01..11)
```

---

## 4. Hướng dẫn Cài đặt & Triển khai (Runbook)

### Bước 0: Chuẩn bị môi trường cục bộ & cấu hình cá nhân
```bash
# 1. Cài đặt thư viện Python
python -m pip install -r requirements.txt

# 2. Chạy unit test kiểm chứng toàn bộ logic trước khi deploy lên AWS
pytest -v

# 3. (Tùy chọn) Tái sinh 66 mẫu & Ground Truth nếu cần
python eval/generate_samples.py

# 4. Tạo file cấu hình cá nhân (đã được .gitignore loại trừ khỏi Git)
cp infra/.env.local.example infra/.env.local
# Chỉnh sửa infra/.env.local điền đúng MSSV (OWNER) và Email nhận cảnh báo (ALERT_EMAIL)
```

### Bước 1: Smoke-Test & Dựng toàn bộ hạ tầng AWS (Git Bash / WSL / CloudShell)
> Đảm bảo AWS Academy Learner Lab đang ở trạng thái **Active** và đã cập nhật `~/.aws/credentials` (Region `us-east-1`).

```bash
bash infra/00_smoke_test.sh   # Kiểm tra STS, KMS, S3, DynamoDB, Textract
bash infra/01_kms.sh          # Tạo 2 CMK tách biệt + Auto-Rotation + Key Policy
bash infra/02_s3.sh           # Tạo S3 Bucket + Bucket Key + Policy 4 lớp + Lifecycle
bash infra/03_dynamodb.sh     # Tạo bảng Documents + GSI + CMK + PITR + TTL
bash infra/04_sns.sh          # Tạo SNS Topic & gửi mail Confirm Subscription (hãy bấm xác nhận!)
bash infra/05_lambda.sh       # Deploy 2 Lambda + S3 Trigger incoming/ + Log retention 14d
bash infra/06_cloudwatch.sh   # Tạo CloudWatch Dashboard Metric Math + 2 Alarms
```

### Bước 2: Kiểm chứng bảo mật S3 KMS (Advanced Requirement #2)
```bash
bash infra/test_security.sh
```
Kết quả bắt buộc:
- Upload thiếu header mã hóa -> **`AccessDenied`** (`DenyMissingEncryptionHeader`)
- Upload `--sse AES256` -> **`AccessDenied`** (`DenyNonKMSEncryptionAlgorithm`)
- Upload `--sse aws:kms --sse-kms-key-id "$S3_KEY_ARN"` -> **Thành công** & `head-object` xác nhận `SSE=aws:kms`, `BucketKey=True`.

### Bước 3: Chạy Batch 66 tài liệu, Xuất CSV & Đánh giá độ chính xác (Core + Adv #1 + Adv #3)
```bash
# Upload toàn bộ 66 tài liệu có mã hóa KMS
bash infra/upload_samples.sh

# Đợi ~60 giây để Lambda + Textract xử lý xong toàn bộ 66 bản ghi, sau đó gọi hàm xuất CSV:
aws lambda invoke --function-name docdigitize-export-csv out_export.json && cat out_export.json

# Chạy đánh giá Per-Field Precision / Recall / F1 & Quality Gate Catch Rate
python eval/evaluate.py --table Documents --gt eval/ground_truth --out eval/results/per_field_metrics.csv
```

### Bước 4: Diễn tập Khôi phục Thảm họa PITR (Advanced Requirement #4)
```bash
bash infra/dr_drill.sh
```
Script tự động ghi log đầy đủ timestamp UTC vào `docs/dr-drill-log.txt`, kiểm chứng khớp 100% mã băm **SHA-256** giữa `Documents` (baseline) và `Documents-restored`, chuyển hướng 2 hàm Lambda và tính **Actual RPO / Actual RTO**.

### Bước 5: Dọn dẹp tài nguyên sau khi hoàn thành Demo & Báo cáo
```bash
# Xóa tài nguyên chạy (giữ lại KMS nếu vẫn cần chụp ảnh / demo)
bash infra/cleanup.sh

# Khi kết thúc hoàn toàn môn học (Crypto-shredding: đặt lịch hủy 2 CMK sau 7 ngày)
bash infra/cleanup.sh --delete-kms
```

---

## 5. Kết quả Thực nghiệm trên AWS Learner Lab (`550016903850` / `us-east-1`)

| Hạng mục kiểm chứng | Kết quả thực đo | Minh chứng |
| :--- | :--- | :--- |
| **Bảo mật S3 KMS 4 lớp** | PASS 3/3 (chặn upload thiếu header & `AES256`; cho phép `aws:kms` + CMK, `BucketKey=True`) | [03-s3-security-test.png](docs/screenshots/03-s3-security-test.png) |
| **Xử lý Batch 66 tài liệu** | 66/66 thành công (`39 PROCESSED`, `27 NEEDS_REVIEW` = `40.91%`, `0 FAILED`) | [05-pipeline-processed-vs-review.png](docs/screenshots/05-pipeline-processed-vs-review.png), [08-csv-exports.png](docs/screenshots/08-csv-exports.png) |
| **Độ chính xác OCR (66 docs)** | **Macro Precision:** `0.9669` \| **Macro Recall:** `0.9646` \| **Macro F1:** **`0.9658`** | [per_field_metrics.csv](eval/results/per_field_metrics.csv), [09-eval-66-docs.png](docs/screenshots/09-eval-66-docs.png) |
| **Quality Gate Error Catch Rate** | **`76.92%`** (`error_and_flagged=10`, `error_not_flagged=3`, `clean_and_flagged=17`, `clean_not_flagged=36`) | [06-sns-email-alert.png](docs/screenshots/06-sns-email-alert.png), [07-cloudwatch-dashboard-alarms.png](docs/screenshots/07-cloudwatch-dashboard-alarms.png) |
| **Diễn tập DR (DynamoDB PITR)** | **SHA-256 Match: 100%** (`66:6d942346...`) \| **Actual RPO:** `296.64s` \| **Actual RTO:** `291s` | [dr-drill-report.md](docs/dr-drill-report.md), [10-dr-drill-pitr.png](docs/screenshots/10-dr-drill-pitr.png) |
| **Dọn dẹp tài nguyên** | Đã dọn sạch S3, DynamoDB, Lambda, SNS, CloudWatch (`cleanup.sh`) | [11-billing-and-cleanup.png](docs/screenshots/11-billing-and-cleanup.png) |

---

## 6. Dự toán Chi phí (4 tuần trên `us-east-1`)

| Dịch vụ AWS | Khối lượng ước tính | Chi phí dự kiến |
| :--- | :--- | :---: |
| **Amazon Textract** | ~100 trang `AnalyzeExpense` + ~50 trang `AnalyzeDocument (FORMS+TABLES)` | ~\$4.25 |
| **AWS KMS** | 2 CMK (`s3`, `ddb`, tính prorated) + < 5,000 API calls | ~\$1.60 – \$2.00 |
| **Amazon S3** | < 100 MB + ~1,000 requests (đã bật **S3 Bucket Key** giảm ~99% gọi KMS) | < \$0.05 |
| **Lambda & DynamoDB** | < 1,000 invocations; `PAY_PER_REQUEST` (< 5 MB) + PITR | < \$0.10 |
| **SNS & CloudWatch** | < 50 email alerts, 1 Dashboard, 2 Alarms, Logs retention 14 ngày | ~\$0.00 – \$0.40 |
| **Tổng dự kiến** | **Toàn bộ dự án 4 tuần** | **~\$6.00 – \$6.80** |

---

## 7. Khai báo sử dụng AI (AI Assistance Declaration)

| Hạng mục | Công cụ AI tham khảo | Mức độ sử dụng | Người chịu trách nhiệm giải thích & kiểm chứng |
| :--- | :--- | :--- | :--- |
| Kiến trúc, đặc tả & rà soát IAM/KMS Policy | AI Coding Assistant | Gợi ý cấu trúc Policy 4 lớp, thiết kế Quality Gate 3 tầng & DR runbook | Âu Quốc Khánh (24110246) |
| Script `infra/*.sh`, Lambda & `eval/*.py` | AI Coding Assistant | Hỗ trợ khung code Python/Bash, unit test & tối ưu hóa tương thích Windows | Âu Quốc Khánh (24110246) |

*(Cam kết: Toàn bộ mã nguồn đều được kiểm thử tự động, trực tiếp triển khai, chạy thật và thu thập minh chứng trên AWS Academy Learner Lab bởi sinh viên thực hiện).*
