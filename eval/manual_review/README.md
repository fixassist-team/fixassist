# Đọc tay bản vá vượt test ẩn (P2)

60 bản vá lấy ngẫu nhiên (seed 0) trong các lượt đã đề xuất và vượt test ẩn của mini-claim, QuixBugs, BugsInPy
(agentic từ `results_v2_rescored/`, procedural từ `results_v2/`). Hai thành viên đọc độc lập diff trong tệp JSON ở cột `json`,
ghi nhãn `correct` / `overfit` / `unsure` vào cột của mình, không xem cột người kia. Sau đó: `python eval/manual_review/kappa.py eval/manual_review/manual_review.csv`.
Trạng thái 16/12/2026: danh sách đã sinh, **chưa có người đọc**.
