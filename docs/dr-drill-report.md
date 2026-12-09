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

## 3. Kết quả Diễn tập Thực tế *(Điền số liệu từ `docs/dr-drill-log.txt` sau khi chạy trên Learner Lab)*

| Mốc sự kiện / Chỉ số | Giá trị thực đo (UTC / Kết quả) | Ghi chú |
| :--- | :--- | :--- |
| **AWS Account ID & Region** | `[Điền từ sts get-caller-identity]` (`us-east-1`) | Xác nhận môi trường thực thi |
| **Baseline Snapshot (`Count:SHA-256`)** | `66:<baseline-sha256>` | Chụp trước khi giả lập xóa |
| **Safe `RESTORE_POINT`** | `[YYYY-MM-DDTHH:MM:SSZ]` | Lấy từ `LatestRestorableDateTime` |
| **Thời điểm sự cố (`T_FAIL`)** | `[YYYY-MM-DDTHH:MM:SSZ]` | Ngay trước lệnh xóa hàng loạt |
| **Post-Failure Snapshot** | `0:<empty-list-sha256>` | Xác nhận bảng chính bị xóa sạch |
| **Thời gian Restore API (`ACTIVE`)** | `[X] giây` | Polling 10s (tránh timeout 500s) |
| **Restored Snapshot (`Count:SHA-256`)** | `66:<restored-sha256>` | So sánh với Baseline |
| **Kết quả đối chiếu SHA-256** | `[ ] PASS (100% Match)` | Khớp hoàn toàn cả số lượng lẫn nội dung |
| **Re-apply Tags + PITR + TTL + Cutover** | `[ ] DONE` | Cập nhật `TABLE_NAME=Documents-restored` |
| **Actual RPO** | `[X] giây` | `T_FAIL - LatestRestorableDateTime` |
| **Actual RTO** | `[Y] giây (~Z phút)` | `T_CUTOVER_DONE - T_FAIL` |

---

## 4. Các bài học vận hành & Kiểm chứng sau Cutover

1. **Tại sao không dùng `aws dynamodb wait table-exists`:** Lệnh wait mặc định của AWS CLI timeout sau 500 giây (~8.3 phút), trong khi PITR restore trên AWS thường kéo dài 6–12 phút. Vòng lặp kiểm tra `TableStatus == ACTIVE` mỗi 10 giây đảm bảo script không bị ngắt giữa chừng và ghi nhận RTO chính xác.
2. **Cấu hình bắt buộc tái lập sau PITR:** Theo thiết kế của AWS DynamoDB, PITR tạo ra bảng mới và chỉ sao chép schema, dữ liệu và GSI — **không tự sao chép** PITR, TTL, Tags, Streams hay CloudWatch Alarms. Script `dr_drill.sh` tự động bật lại toàn bộ các thiết lập này trước khi tuyên bố hoàn tất Cutover.
3. **Kiểm chứng hoạt động sau Cutover:** Sau khi chạy xong `dr_drill.sh`, gọi thử `aws lambda invoke --function-name docdigitize-export-csv out_post_dr.json` để xác nhận hàm Lambda đọc dữ liệu thành công từ bảng `Documents-restored`.
