# Digitizing Invoices and Forms with Amazon Textract

- **Nhóm chủ đề:** AI/ML
- **Học phần:** Điện toán đám mây (Cloud Computing — HK1 2026–2027)
- **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng
- **Hình thức thực hiện:** Cá nhân (1 sinh viên)
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246`
- **Email:** `24110246@student.hcmute.edu.vn`
- **Môi trường triển khai:** AWS Academy Learner Lab (`us-east-1`, IAM Role: `LabRole`)
- **Tags tài nguyên:** `Project=DocDigitize-Textract`, `Owner=24110246`

---

## 1. Giới thiệu & 4 Hạng mục Nâng cao

Dự án xây dựng luồng số hóa hóa đơn (`invoice`), biên lai (`receipt`) và biểu mẫu (`form`) theo hướng serverless trên AWS (`S3 -> Lambda -> Amazon Textract -> DynamoDB`), xuất kết quả ra CSV/JSON và bổ sung 4 phần nâng cao:

1. **Giám sát chất lượng (Quality Monitoring):**
   - Kiểm tra kết quả OCR theo 3 mức: thiếu trường bắt buộc (`REQUIRED_FIELDS`), độ tin cậy trung bình dưới `90%`, hoặc có trường/dòng `LineItem`/ô bảng `TABLES` dưới `82%`. Với hóa đơn và biên lai, hệ thống kiểm tra thêm phép cộng `SUBTOTAL + TAX == TOTAL` (sai số cho phép `0.02`).
   - Hỗ trợ đọc ô chọn Checkbox (`SELECTED` / `NOT_SELECTED`) và bảng lưới trên biểu mẫu.
   - Chứng từ không đạt điều kiện được gắn trạng thái `NEEDS_REVIEW`, gửi email cảnh báo qua Amazon SNS, đẩy custom metric lên CloudWatch (`DocDigitize`) và tính tỷ lệ cần duyệt thủ công (`Manual Review Rate %`) bằng Metric Math trên Dashboard và Alarm.
2. **Bảo mật & Quyền riêng tư (Security & Privacy):**
   - Tách 2 khóa Customer-Managed KMS Key (`alias/docdigitize-s3` và `alias/docdigitize-ddb`), bật xoay khóa tự động mỗi năm để giới hạn phạm vi ảnh hưởng khi một khóa gặp sự cố.
   - Bật S3 Block Public Access, S3 Bucket Key và áp S3 Bucket Policy 4 lớp để chặn request không dùng HTTPS, thiếu header mã hóa, dùng `AES256` hoặc dùng sai khóa KMS.
   - Cấu hình tự xóa dữ liệu theo thời hạn (S3 Lifecycle 30 ngày cho ảnh gốc và 14 ngày cho file xuất, DynamoDB TTL 90 ngày, CloudWatch Logs 14 ngày), quy trình xóa theo yêu cầu (Right-to-Delete) và hủy khóa (Crypto-Shredding) ghi chi tiết trong [docs/retention-deletion.md](docs/retention-deletion.md).
3. **Đánh giá độ chính xác trên 66 chứng từ (Tuần 3):**
   - Tập kiểm thử gồm 66 ảnh tiếng Anh giả lập sinh bằng `Faker("en_US")` (22 hóa đơn, 22 biên lai, 22 biểu mẫu; 2–3 bố cục cho mỗi loại; không chứa dữ liệu cá nhân thật; 12/66 ảnh được làm mờ hoặc xoay nghiêng để thử Quality Gate).
   - Do Amazon Textract không hỗ trợ tốt tiếng Việt có dấu, bộ dữ liệu dùng tiếng Anh để đo Precision, Recall và F1 sát thực tế hơn.
   - Script [eval/evaluate.py](eval/evaluate.py) tính Precision, Recall, F1 theo từng trường, chuẩn hóa tiền tệ bằng `Decimal`, chuẩn hóa ngày về `YYYY-MM-DD` và tính tỷ lệ bắt lỗi của Quality Gate (`Error Catch Rate %`).
4. **Diễn tập phục hồi thảm họa với DynamoDB PITR (Tuần 3):**
   - Bật Point-in-Time Recovery (PITR) cho bảng `Documents`.
   - Script [infra/dr_drill.sh](infra/dr_drill.sh) tính mã băm SHA-256 toàn bảng trước khi xóa, xóa giả lập toàn bộ bản ghi, khôi phục sang bảng `Documents-restored`, đối chiếu SHA-256, chuyển đổi biến môi trường của 2 hàm Lambda và đo thực tế RPO, RTO.

---

## 2. Sơ đồ Kiến trúc Hệ thống

![System Architecture](docs/architecture.png)

---

## 3. Cấu trúc Thư mục

```text
Digitizing-Invoices-and-Forms-with-Amazon-Textract/
├── README.md                            # Giới thiệu và hướng dẫn chạy
├── requirements.txt                     # Thư viện Python (boto3, Pillow, Faker, pytest)
├── infra/
│   ├── 00_env.sh                        # Biến môi trường, Tags, MSYS_NO_PATHCONV=1
│   ├── .env.local.example               # File mẫu cấu hình MSSV và Email
│   ├── 00_smoke_test.sh                 # Kiểm tra nhanh quyền LabRole, KMS, S3, DDB, Textract
│   ├── 01_kms.sh                        # Tạo 2 khóa KMS (s3, ddb), bật Rotation và áp Key Policy
│   ├── 02_s3.sh                         # Tạo S3 Bucket, SSE-KMS, Bucket Key, Policy 4 lớp, Lifecycle
│   ├── 03_dynamodb.sh                   # Tạo bảng Documents, GSI, CMK, bật PITR và TTL
│   ├── 04_sns.sh                        # Tạo SNS Topic và đăng ký email nhận cảnh báo
│   ├── 05_lambda.sh                     # Đóng gói và triển khai 2 hàm Lambda + S3 Trigger + Logs 14 ngày
│   ├── 06_cloudwatch.sh                 # Tạo CloudWatch Dashboard (Metric Math) và 2 Alarms
│   ├── verify_week1_infra.sh            # Kiểm tra hạ tầng nền Tuần 1 (KMS, S3, DDB, SNS)
│   ├── test_security.sh                 # Kiểm thử 4 lớp Deny của S3 Bucket Policy + 1 ca hợp lệ
│   ├── test_week2_flows.sh              # Kiểm thử 3 luồng invoice/receipt/form và tải 4 file xuất
│   ├── upload_samples.sh                # Upload 66 chứng từ mẫu kèm header SSE-KMS
│   ├── verify_week3_batch.sh            # Kiểm tra CloudWatch, batch 66 chứng từ và file xuất CSV
│   ├── test_right_to_delete.sh          # Kiểm tra Retention và chạy thử 5 bước Right-to-Delete
│   ├── dr_drill.sh                      # Diễn tập DR PITR đo RPO/RTO và kiểm tra SHA-256
│   ├── verify_reproducibility.sh        # Kiểm thử tái lập hạ tầng và đối chiếu kết quả đánh giá
│   ├── cleanup.sh                       # Dọn dẹp tài nguyên AWS theo đúng thứ tự phụ thuộc
│   ├── key-policy.json                  # KMS Key Policy cho root và LabRole (có CreateGrant)
│   └── bucket-policy.json               # S3 Bucket Policy 4 lớp
├── lambda/
│   ├── process_document/app.py          # Xử lý Textract, Quality Gate 3 mức, kiểm tra số học, SNS và CW
│   └── export_csv/app.py                # Xuất 3 file CSV và quality_summary.json lên S3 (SSE-KMS)
├── eval/
│   ├── generate_samples.py              # Sinh 66 ảnh chứng từ mẫu và Ground Truth
│   ├── ground_truth/                    # 66 file JSON đáp án chuẩn
│   ├── evaluate.py                      # Tính Precision/Recall/F1, Catch Rate và xuất error_cases.json
│   └── results/                         # Kết quả đánh giá (per_field_metrics.csv, summary, error_cases)
├── samples/                             # 66 ảnh mẫu (invoice/, receipt/, form/)
├── tests/                               # Unit tests tự động (pytest — 13/13 đạt)
└── docs/
    ├── Baocao_Tuan1.pdf                 # Báo cáo Tuần 1
    ├── weekly-report.md                 # Nguồn Markdown Báo cáo Tuần 1
    ├── Baocao_Tuan2.pdf                 # Báo cáo Tuần 2
    ├── Baocao_Tuan2.md                  # Nguồn Markdown Báo cáo Tuần 2
    ├── Baocao_Tuan3.pdf                 # Báo cáo Tuần 3
    ├── Baocao_Tuan3.md                  # Nguồn Markdown Báo cáo Tuần 3
    ├── Baocao_Tuan4.pdf                 # Báo cáo Tuần 4
    ├── Baocao_Tuan4.md                  # Nguồn Markdown Báo cáo Tuần 4
    ├── cost-analysis.md                 # Thống kê chi phí thực tế AWS ($6.06 Billing / $6.10 Lab) và ước tính us-east-1
    ├── dr-drill-log.txt                 # Log thực đo diễn tập DR PITR (UTC)
    ├── dr-drill-report.md               # Biên bản diễn tập DR PITR
    ├── week2-outputs/                   # Kết quả kiểm thử Tuần 2 (6 mẫu và logs)
    ├── week3-outputs/                   # Kết quả Tuần 3 (Batch 66, CloudWatch, Eval, Right-to-Delete, DR)
    ├── week4-outputs/                   # Log tái lập hạ tầng (295s) và dọn dẹp tài nguyên (--delete-kms) Tuần 4
    ├── architecture.png                 # Sơ đồ kiến trúc hệ thống
    ├── render_architecture.py           # Script vẽ sơ đồ kiến trúc
    ├── retention-deletion.md            # Chính sách lưu trữ, Right-to-Delete và Crypto-shredding
    ├── worklog/                         # Nhật ký công việc tuần 1–4
    └── screenshots/
        ├── README.md                    # Danh sách ảnh chụp minh chứng theo tuần
        ├── week1/                       # Ảnh minh chứng Tuần 1 (5 ảnh)
        ├── week2/                       # Ảnh minh chứng Tuần 2 (9 ảnh)
        ├── week3/                       # Ảnh minh chứng Tuần 3 (8 ảnh)
        └── week4/                       # Ảnh minh chứng Tuần 4 (9 ảnh: Reproducibility, Billing/Cost, Cleanup)
```

---

## 4. Tiến độ & Kết quả Thực nghiệm (Account `550016903850` / `us-east-1`)

| Tuần | Hạng mục kiểm chứng | Kết quả ghi nhận | Minh chứng |
| :-: | :--- | :--- | :--- |
| **Tuần 1** | Smoke test & Hạ tầng nền (KMS, S3, DynamoDB `Documents`, SNS) | Đạt — Textract đọc `67 blocks` trên `INV_001.jpg`; tạo 2 CMK bật rotation 365 ngày; S3 Policy 4 lớp và BucketKey; bảng `Documents` (GSI, PITR, TTL); SNS đã xác nhận email | [Baocao_Tuan1.pdf](docs/Baocao_Tuan1.pdf), [docs/screenshots/week1/](docs/screenshots/week1/) |
| **Tuần 2** | Triển khai 2 Lambda + S3 Trigger `incoming/` + Logs 14 ngày | Đạt — `docdigitize-process-document` và `docdigitize-export-csv` (`Python 3.12`, `LabRole`), trigger `DocDigitizeIncomingTrigger` (`Prefix: incoming/`) | [01a-lambda-functions-list.png](docs/screenshots/week2/01a-lambda-functions-list.png), [01b-lambda-s3-trigger.png](docs/screenshots/week2/01b-lambda-s3-trigger.png) |
| **Tuần 2** | Kiểm thử S3 Bucket Policy 4 lớp (`test_security.sh`) | Đạt 4/4 lớp `Deny` (`AccessDenied` với Non-TLS HTTP, thiếu header SSE, `AES256`, sai khóa `docdigitize-ddb`) và ca hợp lệ `aws:kms` (`BucketKey=True`) | [02-s3-4layer-security-test.png](docs/screenshots/week2/02-s3-4layer-security-test.png), [security_test_output.txt](docs/week2-outputs/security_test_output.txt) |
| **Tuần 2** | 3 luồng `invoice` / `receipt` / `form` + Quality Gate + Export + SNS | Đạt — 6 mẫu thử (`2 PROCESSED`, `4 NEEDS_REVIEW`), bắt được lỗi `LineItem < 82%` trên `RCP_021.jpg` và sai cộng tiền trên `INV_021.jpg`; xuất đủ 4 file CSV/JSON (`SSE-KMS`) và nhận đủ 3 email SNS | [Baocao_Tuan2.pdf](docs/Baocao_Tuan2.pdf), [docs/week2-outputs/](docs/week2-outputs/), [docs/screenshots/week2/](docs/screenshots/week2/) |
| **Tuần 3** | Batch 66 mẫu, CloudWatch Metric Math + 2 Alarms, Eval F1, Right-to-Delete & DR PITR | Đạt — 66/66 (`35 PROCESSED`, `31 NEEDS_REVIEW`, `0 FAILED`, `46.97%`); Alarm `HighManualReviewRate` kích hoạt ở `45.3125% > 35%` và gửi SNS; Macro `P=0.9669 / R=0.9646 / F1=0.9658` (`13/18` trường `F1=1.0000`), Error Catch Rate `84.62%` (`11/13`); Right-to-Delete sạch trên S3/DDB/CSV; DR PITR khớp 100% SHA-256 (`RPO=289.64s`, `RTO=264s`, cutover 2 Lambda) | [Baocao_Tuan3.pdf](docs/Baocao_Tuan3.pdf), [dr-drill-report.md](docs/dr-drill-report.md), [eval/results/](eval/results/), [docs/week3-outputs/](docs/week3-outputs/), [docs/screenshots/week3/](docs/screenshots/week3/) |
| **Tuần 4** | Tái lập hạ tầng, Chi phí thực tế, Video Demo, Cleanup (`--delete-kms`) & Báo cáo Tuần 4 | Đạt (`29/12–31/12`) — Cục bộ `17/17` bash syntax, `13/13` pytest, khớp `13/18` trường `F1=1.0000`; tái lập sạch Live AWS `295s` (bucket `1518`, 4/4 Deny S3, `INV_001.jpg` `PROCESSED`); chi phí thực tế `$6.06` Billing Home (`$6.10 / $50` Learner Lab); quay xong [Video Demo](https://drive.google.com/drive/folders/1B9_RRdyO0CrK228_uti6uySIMvZTHI_6?usp=sharing); dọn sạch `0` S3 bucket, `0` bảng DynamoDB, `0` Lambda và 2 khóa KMS `Pending deletion` (7 ngày) | [Baocao_Tuan4.pdf](docs/Baocao_Tuan4.pdf), [cost-analysis.md](docs/cost-analysis.md), [reproducibility_output.txt](docs/week4-outputs/reproducibility_output.txt), [cleanup_output.txt](docs/week4-outputs/cleanup_output.txt), [docs/screenshots/week4/](docs/screenshots/week4/) |

---

## 5. Hướng dẫn Triển khai & Tái lập (Tuần 1 đến Tuần 4)

```bash
# Bước 0: Cài thư viện và kiểm thử cục bộ (syntax, unit test, đối chiếu eval/results)
python -m pip install -r requirements.txt
pytest -v
bash infra/verify_reproducibility.sh

# Bước 1: Dựng hạ tầng nền Tuần 1 (AWS Academy Learner Lab - us-east-1)
bash infra/00_smoke_test.sh
bash infra/01_kms.sh
bash infra/02_s3.sh
bash infra/03_dynamodb.sh
bash infra/04_sns.sh                 # Mở email bấm Confirm subscription
bash infra/verify_week1_infra.sh

# Bước 2: Triển khai 2 Lambda và kiểm thử Tuần 2
bash infra/05_lambda.sh
bash infra/test_security.sh
bash infra/test_week2_flows.sh

# Bước 3: CloudWatch, Batch 66 mẫu, Đánh giá F1, Right-to-Delete và DR PITR (Tuần 3)
bash infra/06_cloudwatch.sh
bash infra/upload_samples.sh
bash infra/verify_week3_batch.sh
python eval/evaluate.py --table Documents --region us-east-1 --gt eval/ground_truth --out eval/results/per_field_metrics.csv
bash infra/test_right_to_delete.sh
PITR_WAIT_SECONDS=360 bash infra/dr_drill.sh

# Bước 4: Kiểm thử tái lập từ đầu và dọn dẹp tài nguyên (Tuần 4)
bash infra/verify_reproducibility.sh --live --clean-first
bash infra/cleanup.sh                # Xóa tài nguyên, giữ lại 2 khóa KMS nếu còn demo/bảo vệ
bash infra/cleanup.sh --delete-kms   # Đặt lịch xóa 2 khóa KMS sau 7 ngày (Crypto-Shredding)
```

---

## 6. Khai báo Sử dụng AI

| Hạng mục | Công cụ AI tham khảo | Phạm vi sử dụng | Người kiểm tra & chịu trách nhiệm |
| :--- | :--- | :--- | :--- |
| Kiến trúc, rà soát IAM/KMS/S3 Policy và gỡ lỗi CLI | AI Coding Assistant | Tra cứu giới hạn `LabRole`, cú pháp Policy JSON và hướng dẫn xử lý lỗi CLI | Âu Quốc Khánh (`24110246`) |
| Khung code Lambda, script Bash và unit test | AI Coding Assistant | Tham khảo cấu trúc parse dữ liệu Textract, viết khung `pytest` và script kiểm thử | Âu Quốc Khánh (`24110246`) |

*Cam kết: Toàn bộ mã nguồn và script đều được sinh viên tự rà soát, chỉnh sửa theo yêu cầu đề tài, chạy kiểm thử cục bộ và triển khai trực tiếp trên tài khoản AWS Academy Learner Lab cá nhân.*
