# Chính sách Lưu trữ, Quyền riêng tư & Xóa dữ liệu (`DocDigitize-Textract`)

- **Hạng mục đáp ứng:** Advanced Requirement #2 — Security & Privacy
- **Phạm vi áp dụng:** Ảnh chứng từ gốc trên S3, dữ liệu trích xuất trong DynamoDB, file báo cáo CSV/JSON, log CloudWatch và bản sao lưu PITR.
- **Dữ liệu kiểm thử:** Toàn bộ 66 chứng từ đều là dữ liệu tiếng Anh giả lập sinh bằng `Faker("en_US")`, không chứa thông tin cá nhân thật (PII).

---

## 1. Tách riêng 2 Khóa KMS cho S3 và DynamoDB

Hệ thống dùng 2 Customer-Managed KMS Key riêng và đều bật xoay khóa tự động hàng năm (`enable-key-rotation`) để giới hạn phạm vi ảnh hưởng nếu một khóa gặp sự cố:

| Thành phần | KMS Key Alias | Cơ chế bảo vệ đi kèm |
| :--- | :--- | :--- |
| Amazon S3 (`incoming/`, `exports/`) | `alias/docdigitize-s3` | Block Public Access = ON; S3 Bucket Key = ON; Bucket Policy 4 lớp chặn non-TLS, thiếu header mã hóa, dùng `AES256` và dùng sai CMK ARN. |
| Amazon DynamoDB (`Documents`, `Documents-restored`) | `alias/docdigitize-ddb` | Mã hóa tĩnh bằng CMK; Key Policy chỉ cấp `kms:CreateGrant` cho `LabRole` khi `kms:GrantIsForAWSResource=true`. |

---

## 2. Thời hạn Lưu trữ Tự động (Retention Matrix)

| Vị trí lưu trữ | Loại dữ liệu | Thời hạn | Cơ chế tự xóa | Ghi chú |
| :--- | :--- | :---: | :--- | :--- |
| `s3://<BUCKET>/incoming/` | Ảnh chứng từ gốc (JPG/PNG) | 30 ngày | S3 Lifecycle (`expire-incoming-raw`) | Tự hủy multipart upload dở dang sau 3 ngày. |
| `s3://<BUCKET>/exports/` | File xuất `documents.csv`, `fields.csv`, `line_items.csv`, `quality_summary.json` | 14 ngày | S3 Lifecycle (`expire-csv-exports`) | Hạn chế giữ lâu các bản sao CSV. |
| DynamoDB `Documents` | Metadata và dữ liệu trích xuất | 90 ngày | DynamoDB TTL (thuộc tính `expires_at` kiểu Unix epoch) | Xóa nền tự động và không tính WCU. |
| CloudWatch Logs | Log chạy của 2 hàm Lambda | 14 ngày | `put-retention-policy --retention-in-days 14` | Không in nội dung nhạy cảm của chứng từ ra log. |
| DynamoDB PITR | Bản sao lưu liên tục theo điểm thời gian | Tối đa 35 ngày | Cửa sổ trượt 35 ngày của AWS | Được mã hóa bằng `alias/docdigitize-ddb`. |

---

## 3. Quy trình Xóa theo Yêu cầu (Right-to-Delete SOP cho 1 Chứng từ)

Khi cần xóa hẳn một chứng từ cụ thể (ví dụ `incoming/invoice/INV_001.jpg`), thực hiện lần lượt 5 bước:

### Bước 1: Tính mã `doc_id` của chứng từ
```bash
source infra/00_env.sh
TARGET_KEY="incoming/invoice/INV_001.jpg"
DOC_ID=$($PYTHON_BIN -c "import hashlib; print(hashlib.sha256('${BUCKET}/${TARGET_KEY}'.encode()).hexdigest()[:16])")
echo "Target doc_id = ${DOC_ID}"
```

### Bước 2: Xóa ảnh gốc trên S3
```bash
aws s3 rm "s3://${BUCKET}/${TARGET_KEY}"
```

### Bước 3: Xóa bản ghi trong DynamoDB
```bash
aws dynamodb delete-item \
  --table-name "$TABLE" \
  --key "{\"doc_id\":{\"S\":\"${DOC_ID}\"}}"
```

### Bước 4: Xóa bản CSV cũ và xuất lại bản mới
```bash
# Xóa các file export cũ có thể còn dính bản ghi vừa xóa
aws s3 rm "s3://${BUCKET}/exports/" --recursive

# Gọi lại Lambda export-csv để tạo bộ file xuất mới (mã hóa SSE-KMS)
aws lambda invoke --function-name docdigitize-export-csv out_clean_export.json
cat out_clean_export.json
```

### Bước 5: Lưu log xóa tối giản và ghi chú phạm vi PITR
- File log xóa chỉ ghi `doc_id`, thời gian xóa (UTC) và người thực hiện, không lưu lại nội dung chứng từ hay thông tin cá nhân.
- **Lưu ý về PITR:** Bản ghi vừa xóa trên bảng chính vẫn có thể còn trong bản sao lưu PITR (ở trạng thái mã hóa CMK) cho đến khi hết cửa sổ trượt 35 ngày hoặc khi hủy khóa KMS. Nếu cần khôi phục DR về thời điểm trước khi xóa, người vận hành phải chạy lại Bước 3 trên bảng khôi phục theo danh sách `doc_id` đã xóa.

---

## 4. Hủy Khóa Mã hóa khi Kết thúc Dự án (Crypto-Shredding)

Sau khi quay xong Video Demo, lưu đủ ảnh minh chứng và hoàn tất bảo vệ, chạy lệnh dọn tài nguyên kèm đặt lịch hủy 2 khóa KMS:

```bash
bash infra/cleanup.sh --delete-kms
```

Lệnh này gọi `aws kms schedule-key-deletion --pending-window-in-days 7` cho cả `alias/docdigitize-s3` và `alias/docdigitize-ddb`. Sau 7 ngày chờ bắt buộc của AWS KMS, khóa bị xóa vĩnh viễn và mọi dữ liệu mã hóa còn sót lại không thể giải mã lại được.
