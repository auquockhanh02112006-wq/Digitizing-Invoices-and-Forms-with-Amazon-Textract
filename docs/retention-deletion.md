# Data Retention, Privacy & Deletion Policy (`DocDigitize-Textract`)

> **Tài liệu đáp ứng:** Advanced Requirement #2 — Security & Privacy  
> **Phạm vi áp dụng:** Toàn bộ dữ liệu chứng từ đầu vào (`S3`), dữ liệu trích xuất có cấu trúc (`DynamoDB`), báo cáo xuất (`CSV/JSON`), nhật ký vận hành (`CloudWatch Logs`) và sao lưu liên tục (`PITR`).  
> **Nguyên tắc dữ liệu học thuật:** 100% tập dữ liệu kiểm thử (66 tài liệu) là dữ liệu giả lập tiếng Anh (`Faker("en_US")`), **không chứa thông tin định danh cá nhân (PII) thật**.

---

## 1. Kiến trúc mã hóa & Cô lập phạm vi ảnh hưởng (Blast-Radius Isolation)

Hệ thống tách biệt **2 Customer-Managed KMS Keys (CMK)** có bật xoay khóa tự động hằng năm (`enable-key-rotation`):

| Thành phần | KMS Key Alias | Cơ chế bảo vệ bổ sung |
| :--- | :--- | :--- |
| **Amazon S3 (`incoming/`, `exports/`)** | `alias/docdigitize-s3` | Block Public Access = ON; S3 Bucket Key = ON; Bucket Policy 4 lớp chặn non-TLS, thiếu header mã hóa, `AES256` và sai CMK ARN. |
| **Amazon DynamoDB (`Documents`, `Documents-restored`)** | `alias/docdigitize-ddb` | Server-Side Encryption với CMK; KMS Key Policy chỉ cấp `kms:CreateGrant` cho `LabRole` với điều kiện `kms:GrantIsForAWSResource=true`. |

---

## 2. Ma trận Vòng đời Lưu trữ Tự động (Automated Retention Matrix)

| Kho lưu trữ / Prefix | Loại dữ liệu | Thời gian lưu trữ | Cơ chế tự động xóa | Ghi chú chi phí & tuân thủ |
| :--- | :--- | :---: | :--- | :--- |
| `s3://<BUCKET>/incoming/` | Ảnh chứng từ gốc (JPG/PNG) | **30 ngày** | S3 Lifecycle (`expire-incoming-raw`) | Kèm `AbortIncompleteMultipartUpload` sau 3 ngày. |
| `s3://<BUCKET>/exports/` | File xuất `documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json` | **14 ngày** | S3 Lifecycle (`expire-csv-exports`) | Hạn chế tồn đọng bản sao dữ liệu rời. |
| `DynamoDB: Documents` | Metadata & trường trích xuất có cấu trúc | **90 ngày** | DynamoDB TTL (thuộc tính `expires_at` – Unix epoch) | Xóa nền tự động, **không tốn WCU**. |
| `CloudWatch Logs` | Log thực thi 2 hàm Lambda | **14 ngày** | `put-retention-policy --retention-in-days 14` | Không ghi nội dung nhạy cảm của chứng từ vào log. |
| `DynamoDB PITR Backups` | Sao lưu liên tục phục hồi theo điểm thời gian | **Tối đa 35 ngày** | Cửa sổ trượt cố định do AWS quản lý | Dữ liệu trong PITR được mã hóa bằng `alias/docdigitize-ddb`. |

---

## 3. Quy trình Xóa theo Yêu cầu (Right-to-Delete SOP — 1 Chứng từ cụ thể)

Khi có yêu cầu xóa vĩnh viễn một chứng từ cụ thể (ví dụ `incoming/invoice/INV_001.jpg`), thực hiện tuần tự 5 bước sau:

### Bước 1: Xác định khóa định danh `doc_id`
```bash
source infra/00_env.sh
TARGET_KEY="incoming/invoice/INV_001.jpg"
DOC_ID=$($PYTHON_BIN -c "import hashlib; print(hashlib.sha256('${BUCKET}/${TARGET_KEY}'.encode()).hexdigest()[:16])")
echo "Target doc_id = ${DOC_ID}"
```

### Bước 2: Xóa tệp chứng từ gốc trên Amazon S3
```bash
aws s3 rm "s3://${BUCKET}/${TARGET_KEY}"
```

### Bước 3: Xóa bản ghi có cấu trúc trong Amazon DynamoDB
```bash
aws dynamodb delete-item \
  --table-name "$TABLE" \
  --key "{\"doc_id\":{\"S\":\"${DOC_ID}\"}}"
```

### Bước 4: Làm sạch bản xuất CSV cũ & tái tạo bản xuất sạch
```bash
# Xóa các bản export cũ có thể còn chứa bản ghi đã bị xóa
aws s3 rm "s3://${BUCKET}/exports/" --recursive

# Kích hoạt lại Lambda export-csv để xuất tập báo cáo sạch mới (mã hóa SSE-KMS)
aws lambda invoke --function-name docdigitize-export-csv out_clean_export.json
cat out_clean_export.json
```

### Bước 5: Ghi nhận biên bản xóa & Minh bạch phạm vi PITR
- Lưu nhật ký kiểm toán xóa tối giản gồm: `doc_id`, thời điểm xóa (UTC), người thực hiện (**tuyệt đối không lưu lại nội dung chứng từ hay PII**).
- **Lưu ý về PITR:** Bản ghi đã xóa khỏi bảng chính `Documents` vẫn có thể tồn tại ở trạng thái **mã hóa bằng CMK** trong luồng sao lưu liên tục PITR cho tới khi cửa sổ trượt 35 ngày tự động đào thải (hoặc bị vô hiệu hóa ngay lập tức bằng Crypto-Shredding khi đóng hệ thống). Nếu thực hiện khôi phục DR trước thời điểm bản ghi hết hạn khỏi PITR, quản trị viên phải chạy lại Bước 3 trên bảng khôi phục đối chiếu theo danh sách `doc_id` đã xóa (*suppression list*).

---

## 4. Hủy dữ liệu bằng Mật mã học (Crypto-Shredding khi kết thúc dự án)

Sau khi hoàn tất Demo, thu thập đủ minh chứng và nộp báo cáo cuối kỳ, thực hiện xóa toàn bộ tài nguyên và đặt lịch hủy 2 khóa CMK:

```bash
bash infra/cleanup.sh --delete-kms
```

Lệnh này thực thi `aws kms schedule-key-deletion --pending-window-in-days 7` cho cả `alias/docdigitize-s3` và `alias/docdigitize-ddb`. Sau 7 ngày chờ bắt buộc của AWS KMS, vật liệu khóa bị hủy vĩnh viễn, đảm bảo mọi dữ liệu hoặc bản sao lưu mã hóa còn sót lại hoàn toàn không thể giải mã.
