# Biên bản Diễn tập Phục hồi Thảm họa (DynamoDB PITR DR Drill)

- **Đề tài:** Digitizing Invoices and Forms with Amazon Textract
- **Sinh viên thực hiện:** Âu Quốc Khánh — **MSSV:** `24110246`
- **Môi trường AWS:** AWS Academy Learner Lab — Account `550016903850` — Region `us-east-1`
- **Script thực thi:** [`infra/dr_drill.sh`](../infra/dr_drill.sh)
- **Log thực đo gốc:** [`docs/dr-drill-log.txt`](dr-drill-log.txt)

---

## 1. Mục tiêu & Kịch bản Diễn tập

- **Kịch bản sự cố giả lập:** Xóa nhầm toàn bộ 66 bản ghi chứng từ trong bảng chính DynamoDB `Documents`.
- **Cơ chế khôi phục:** Sử dụng **DynamoDB Point-in-Time Recovery (PITR)** khôi phục sang bảng mới `Documents-restored` được mã hóa bằng cùng Customer-Managed KMS Key `alias/docdigitize-ddb`, đối chiếu toàn vẹn dữ liệu bằng mã băm **SHA-256** theo thứ tự xác định (`doc_id` sorted), thiết lập lại các cấu hình không tự sao chép (Tags, PITR, TTL `expires_at`), chuyển đổi (`cutover`) cả 2 hàm Lambda sang bảng mới và kiểm thử gọi `docdigitize-export-csv`.

---

## 2. Nhật ký mốc thời gian thực đo (UTC — 2026-12-24)

| Bước | Thời điểm (UTC) | Hoạt động | Kết quả thực đo |
| :-: | :--- | :--- | :--- |
| 1 | `15:00:09Z` | Khởi động diễn tập & xác thực STS | Account `550016903850`, Region `us-east-1`, SourceTable `Documents`. |
| 2 | `15:00:15Z` | Chụp Baseline Snapshot (`count:sha256`) | `66:677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` |
| 3 | `15:00:15Z → 15:06:19Z` | Chờ đồng bộ `LatestRestorableDateTime` (`360s`) | `RESTORE_POINT = 2026-12-24T22:01:26.579000+07:00` (`15:01:26Z`), đã vượt mốc xóa bản ghi test Right-to-Delete (`14:59:15Z`). |
| 4 | `15:06:19Z` | **Giả lập thảm họa** (xóa 66 bản ghi khỏi `Documents`) | `Deleted 66 items from Documents`; `LatestRestorableDateTime` tại thời điểm lỗi là `15:01:29.357Z`. |
| 5 | `15:06:35Z` | Chụp Post-failure Snapshot & kích hoạt PITR | Bảng `Documents` còn `0` bản ghi (`0:4f53cda1...`); gọi `restore-table-to-point-in-time` → `Documents-restored` (`SSEType=KMS`, `alias/docdigitize-ddb`). |
| 6 | `15:10:18Z` | Bảng `Documents-restored` chuyển `ACTIVE` | Thời gian riêng của PITR Restore API: **`223` giây** (3 phút 43 giây). |
| 7 | `15:10:23Z` | Kiểm chứng toàn vẹn SHA-256 trên `Documents-restored` | `66:677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` — **KHỚP 100%**. |
| 8 | `15:10:23Z → 15:10:43Z` | Bật lại Tags, PITR, TTL & Cutover 2 hàm Lambda | `docdigitize-process-document` & `docdigitize-export-csv` cập nhật `TABLE_NAME=Documents-restored`. |
| 9 | `15:10:57Z` | Smoke test sau cutover (`docdigitize-export-csv`) | `StatusCode: 200`, `total_documents: 66`, `manual_review_count: 31` (`46.97%`), xuất vào `exports/2026-12-24T15-10-57Z/`. |

---

## 3. Bảng tổng hợp RPO, RTO & Toàn vẹn dữ liệu

| Chỉ số | Mục tiêu thiết kế | Kết quả thực đo | Đánh giá |
| :--- | :---: | :---: | :---: |
| **Toàn vẹn số lượng bản ghi** | `66 / 66` | **`66 / 66`** | Đạt 100% |
| **Toàn vẹn mã băm SHA-256** | Khớp tuyệt đối Baseline | `677bb36f31f47efe945e63c3c6377d72b92b5216755fd1575c98dc3817df8ea3` (Baseline == Restored) | Đạt 100% |
| **Actual RPO** *(khoảng cách `T_fail - LatestRestorableDateTime`)* | `<= 300s` (5 phút) | **`289.64 giây`** (~4 phút 50 giây); thực tế mất **0 bản ghi** | Đạt |
| **Actual RTO** *(từ `T_fail` đến xong Cutover 2 Lambda)* | `<= 900s` (15 phút) | **`264 giây`** (4 phút 24 giây) | Đạt (vượt mục tiêu) |
| **Bảo mật bảng khôi phục** | CMK `alias/docdigitize-ddb`, Tags, PITR, TTL | Đã áp dụng đầy đủ CMK, `Project`/`Owner`, PITR `ENABLED`, TTL `expires_at` | Đạt |

---

## 4. Ghi chú tuân thủ Right-to-Delete khi diễn tập DR

- Chứng từ kiểm thử Right-to-Delete (`incoming/invoice/INV_RTD_TEST.jpg`, `doc_id: 33cd14a2b23d45b5`) đã bị xóa lúc `14:59:15Z`, trước mốc `RESTORE_POINT` (`15:01:26Z`), nên bảng khôi phục `Documents-restored` **không chứa** bản ghi đã xóa này (chỉ khôi phục đúng 66 bản ghi hợp lệ).
- Theo quy định tại [`docs/retention-deletion.md`](retention-deletion.md), trong trường hợp khôi phục về mốc thời gian trước khi xóa, quản trị viên phải chạy lại `DeleteItem` theo danh sách `doc_id` trong biên bản kiểm toán (`right_to_delete_audit.json`).
