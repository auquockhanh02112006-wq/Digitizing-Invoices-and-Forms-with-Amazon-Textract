# Biên bản Diễn tập Phục hồi Thảm họa (DynamoDB PITR DR Drill)

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract
- **Sinh viên thực hiện:** Âu Quốc Khánh — MSSV: `24110246`
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1`
- **Script thực thi:** [`infra/dr_drill.sh`](../infra/dr_drill.sh)
- **Log thực đo gốc:** [`docs/dr-drill-log.txt`](dr-drill-log.txt)

---

## 1. Kịch bản Diễn tập

- **Sự cố giả lập:** Xóa nhầm toàn bộ 66 bản ghi chứng từ trong bảng DynamoDB `Documents`.
- **Cách khôi phục:** Dùng tính năng DynamoDB Point-in-Time Recovery (PITR) để phục hồi sang bảng mới `Documents-restored` mã hóa bằng cùng khóa CMK `alias/docdigitize-ddb`, đối chiếu toàn vẹn dữ liệu bằng mã băm SHA-256 (sắp xếp theo `doc_id`), gắn lại các cấu hình PITR không tự sao chép (Tags, PITR, TTL `expires_at`), chuyển biến môi trường của 2 hàm Lambda sang bảng mới rồi gọi thử `docdigitize-export-csv`.

---

## 2. Nhật ký Thời gian Thực đo (UTC — 24/12/2026)

| Bước | Thời điểm (UTC) | Hoạt động | Kết quả ghi nhận |
| :-: | :--- | :--- | :--- |
| 1 | `15:00:09Z` | Bắt đầu diễn tập và kiểm tra STS | Account `550016903850`, Region `us-east-1`, SourceTable `Documents`. |
| 2 | `15:00:15Z` | Tính Baseline Snapshot (`count:sha256`) | `66:677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` |
| 3 | `15:00:15Z → 15:06:19Z` | Chờ đồng bộ `LatestRestorableDateTime` (`360s`) | `RESTORE_POINT = 2026-12-24T22:01:26.579000+07:00` (`15:01:26Z`), đã qua mốc xóa bản ghi thử Right-to-Delete (`14:59:15Z`). |
| 4 | `15:06:19Z` | Giả lập sự cố xóa toàn bộ 66 bản ghi khỏi `Documents` | `Deleted 66 items from Documents`; `LatestRestorableDateTime` tại lúc lỗi là `15:01:29.357Z`. |
| 5 | `15:06:35Z` | Chụp Post-failure Snapshot và gọi PITR Restore | Bảng `Documents` còn `0` bản ghi (`0:4f53cda1...`); gọi `restore-table-to-point-in-time` sang `Documents-restored` (`SSEType=KMS`, `alias/docdigitize-ddb`). |
| 6 | `15:10:18Z` | Bảng `Documents-restored` chuyển `ACTIVE` | Thời gian riêng của lệnh Restore API là `223s` (3 phút 43 giây). |
| 7 | `15:10:23Z` | Đối chiếu SHA-256 trên `Documents-restored` | `66:677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` — khớp 100%. |
| 8 | `15:10:23Z → 15:10:43Z` | Bật lại Tags, PITR, TTL và chuyển đổi 2 hàm Lambda | Cả `docdigitize-process-document` và `docdigitize-export-csv` cập nhật `TABLE_NAME=Documents-restored`. |
| 9 | `15:10:57Z` | Gọi thử `docdigitize-export-csv` sau cutover | `StatusCode: 200`, `total_documents: 66`, `manual_review_count: 31` (`46.97%`), xuất vào `exports/2026-12-24T15-10-57Z/`. |

---

## 3. Tổng hợp RPO, RTO & Toàn vẹn Dữ liệu

| Chỉ số | Mục tiêu đặt ra | Kết quả thực đo | Đánh giá |
| :--- | :---: | :---: | :---: |
| Số lượng bản ghi | `66 / 66` | `66 / 66` | Đạt |
| Mã băm SHA-256 | Khớp mã băm Baseline | `677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` (Baseline == Restored) | Đạt |
| Actual RPO (`T_fail - LatestRestorableDateTime`) | `<= 300s` (5 phút) | `289.64 giây` (~4 phút 50 giây); thực tế mất `0` bản ghi | Đạt |
| Actual RTO (từ `T_fail` đến xong Cutover 2 Lambda) | `<= 900s` (15 phút) | `264 giây` (4 phút 24 giây) | Đạt (dưới mức 15 phút) |
| Cấu hình bảng khôi phục | CMK `alias/docdigitize-ddb`, Tags, PITR, TTL | Đã bật lại đủ CMK, `Project`/`Owner`, PITR `ENABLED`, TTL `expires_at` | Đạt |

---

## 4. Ghi chú về Right-to-Delete khi Khôi phục DR

- Bản ghi thử Right-to-Delete (`incoming/invoice/INV_RTD_TEST.jpg`, `doc_id: 33cd14a2b23d45b5`) đã bị xóa lúc `14:59:15Z`, trước mốc `RESTORE_POINT` (`15:01:26Z`), nên bảng `Documents-restored` chỉ khôi phục đúng 66 bản ghi hợp lệ và không chứa bản ghi đã xóa.
- Theo quy trình trong [`docs/retention-deletion.md`](retention-deletion.md), nếu phải khôi phục về thời điểm trước khi xóa, người vận hành cần chạy lại `DeleteItem` theo danh sách `doc_id` lưu trong `right_to_delete_audit.json`.
