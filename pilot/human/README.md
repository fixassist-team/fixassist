# Hồ sơ pilot người thật (A/B within-subject)

Trạng thái 16/12/2026: kết quả pilot 3 người × 12 MR trong báo cáo được ghi là **thăm dò** vì hồ sơ từng quyết định chưa được lưu cùng mã.
Để nâng thành kết quả có kiểm chứng (đánh giá lần 2, P0), điền `decisions.csv` theo đúng cột dưới đây rồi chạy `python pilot/human/analyze.py`.

- `decisions.csv`: một dòng một quyết định (36 dòng cho 3 người × 12 MR).
  - `reviewer` (R1..R3, ẩn danh), `role` (leader/dev/reviewer), `is_author` (1 nếu là tác giả hệ thống)
  - `mr` (M01..M12, ẩn danh), `truth` (correct/wrong, theo test ẩn), `truth_source` (test_g / đọc tay)
  - `order` (thứ tự xem 1..12), `condition` (A = chỉ diff, B = diff + bằng chứng FixAssist)
  - `decision` (approve/reject), `minutes` (thời gian đọc, phút, đo bằng đồng hồ; để trống nếu không đo)
  - `likert_g1`, `likert_g2`, `likert_caller`, `likert_nodebug` (1–5, chỉ điều kiện B)
- Không ghi tên người, mã nguồn hay nội dung MR.
