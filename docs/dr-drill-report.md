# Disaster Recovery (DR) Drill Report — DynamoDB PITR

> **Hạng mục:** Advanced Requirement #4 — Disaster Recovery (DR Drill)  
> **Phương pháp:** DynamoDB Point-in-Time Recovery (PITR) + Kiểm chứng toàn vẹn dữ liệu bằng mã băm **SHA-256**  
> **Script tự động hóa:** [infra/dr_drill.sh](../infra/dr_drill.sh)  
> **Log chi tiết thực chạy:** `docs/dr-drill-log.txt` *(sinh tự động khi chạy `bash infra/dr_drill.sh` trên AWS Learner Lab)*

---

## 1. Mục tiêu & Phạm vi Diễn tập

1. Xác minh DynamoDB PITR bảo vệ được toàn bộ 66 bản ghi chứng từ trong bảng `Documents` khi xảy ra sự cố xóa dữ liệu hàng loạt (*accidental mass deletion*).
2. Khôi phục dữ liệu sang bảng mới `Documents-restored` được mã hóa bằng đúng Customer-Managed KMS Key (`alias/docdigitize-ddb`).
3. Kiểm chứng tính toàn vẹn **100%** ở mức từng byte bằng thuật toán so khớp `Count + SHA-256` chuẩn hóa theo thứ tự `doc_id`.
4. Tái lập đầy đủ các cấu hình vận hành mà PITR **không tự động sao chép** (`Tags`, `PITR`, `TTL`) và thực hiện **Cutover** 2 hàm Lambda (`docdigitize-process-document`, `docdigitize-export-csv`) sang bảng mới.
5. Đo thực tế **Actual RPO** và **Actual RTO**.

---

## 2. Công thức đo lường RPO & RTO

- **Actual RPO (Recovery Point Objective):**
  $$\text{Actual RPO} = T_{\text{FAIL}} - \text{LatestRestorableDateTime}_{\text{at } T_{\text{FAIL}}}$$
  Đo khoảng trễ thực tế của luồng sao lưu liên tục PITR ngay tại thời điểm thảm họa xảy ra (lượng dữ liệu tối đa có nguy cơ mất).
- **Actual RTO (Recovery Time Objective):**
  $$\text{Actual RTO} = T_{\text{CUTOVER\_DONE}} - T_{\text{FAIL}}$$
  Đo tổng thời gian từ lúc xảy ra sự cố cho đến khi bảng `Documents-restored` đạt trạng thái `ACTIVE`, hoàn tất kiểm tra khớp SHA-256, bật lại PITR/TTL/Tags và chuyển hướng xong 2 hàm Lambda.

---

## 3. Kết quả Diễn tập Thực tế *(Trích xuất từ [docs/dr-drill-log.txt](dr-drill-log.txt) chạy trên AWS Academy Learner Lab)*

| Mốc sự kiện / Chỉ số | Giá trị thực đo (UTC / Kết quả) | Ghi chú |
| :--- | :--- | :--- |
| **AWS Account ID & Region** | `550016903850` (`us-east-1`) | `voclabs/user5779302=24110246@student.hcmute.edu.vn` |
| **Baseline Snapshot (`Count:SHA-256`)** | `66:6d94234675d9a825f31adf1f3b4ae0c988859257dde7b3cff00b931b54698de6` | Chụp lúc `2026-12-09T14:48:48Z` trước khi giả lập xóa |
| **Safe `RESTORE_POINT`** | `2026-12-09T21:49:22.485000+07:00` (`14:49:22Z`) | Lấy từ `LatestRestorableDateTime` sau 330s chờ PITR |
| **Thời điểm sự cố (`T_FAIL`)** | `2026-12-09T14:54:21Z` | Ngay trước lệnh xóa hàng loạt 66 bản ghi khỏi `Documents` |
| **Post-Failure Snapshot** | `0:4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945` | Xác nhận bảng chính bị xóa sạch (`0` items) lúc `14:54:32Z` |
| **Thời gian Restore API (`ACTIVE`)** | `265 giây` (~4.42 phút) | Polling 10s (`14:54:32Z` → `14:58:57Z`) |
| **Restored Snapshot (`Count:SHA-256`)** | `66:6d94234675d9a825f31adf1f3b4ae0c988859257dde7b3cff00b931b54698de6` | So sánh trực tiếp với Baseline |
| **Kết quả đối chiếu SHA-256** | `[x] PASS (100% Match)` | Khớp hoàn toàn cả 66 bản ghi lẫn nội dung từng byte |
| **Re-apply Tags + PITR + TTL + Cutover** | `[x] DONE` (`14:59:12Z`) | Đã bật CMK, Tags, PITR, TTL và cutover 2 Lambda sang `Documents-restored` |
| **Actual RPO** | **`296.64 giây`** (~4.94 phút) | `T_FAIL - LatestRestorableDateTime` (`14:49:24.358Z` tại thời điểm sự cố) |
| **Actual RTO** | **`291 giây`** (~4.85 phút) | `T_CUTOVER_DONE - T_FAIL` (đạt mục tiêu RTO < 15 phút) |

---

## 4. Các bài học vận hành & Kiểm chứng sau Cutover

1. **Tại sao không dùng `aws dynamodb wait table-exists`:** Lệnh wait mặc định của AWS CLI timeout sau 500 giây (~8.3 phút), trong khi PITR restore trên AWS thường kéo dài 6–12 phút. Vòng lặp kiểm tra `TableStatus == ACTIVE` mỗi 10 giây đảm bảo script không bị ngắt giữa chừng và ghi nhận RTO chính xác.
2. **Cấu hình bắt buộc tái lập sau PITR:** Theo thiết kế của AWS DynamoDB, PITR tạo ra bảng mới và chỉ sao chép schema, dữ liệu và GSI — **không tự sao chép** PITR, TTL, Tags, Streams hay CloudWatch Alarms. Script `dr_drill.sh` tự động bật lại toàn bộ các thiết lập này trước khi tuyên bố hoàn tất Cutover.
3. **Kiểm chứng hoạt động sau Cutover:** Sau khi chạy xong `dr_drill.sh`, gọi thử `aws lambda invoke --function-name docdigitize-export-csv out_post_dr.json` để xác nhận hàm Lambda đọc dữ liệu thành công từ bảng `Documents-restored`.
