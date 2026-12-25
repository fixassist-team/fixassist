# Đọc tay bản vá vượt test ẩn (P2)

60 bản vá lấy ngẫu nhiên (seed 0) trong các lượt đã đề xuất và vượt test ẩn của mini-claim, QuixBugs, BugsInPy
(agentic từ `results_v2_rescored/`, procedural từ `results_v2/`). Hai thành viên đọc độc lập diff trong tệp JSON ở cột `json`,
ghi nhãn `correct` / `overfit` / `unsure` vào cột của mình, không xem cột người kia. Sau đó: `python eval/manual_review/kappa.py eval/manual_review/manual_review.csv`.
Trạng thái 25/12/2026: **một lượt đọc đồng thuận** — hai kỹ sư ngoài nhóm M8 (P1, P2; cùng một nhóm làm việc, công ty khác) đọc chung và thống nhất nhãn, ghi ở cột `consensus` (lý do ở cột `note`): **59 correct, 1 overfit** (V034, `bip_youtube-dl_7`, procedural gate+feedback). Vì không phải hai lượt độc lập, cột `reviewer1`/`reviewer2` để trống và **không báo Cohen κ**; κ cần hai người đọc riêng.
