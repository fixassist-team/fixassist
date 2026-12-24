# GreenNode — bảng ẩn danh (sinh bằng scripts/anon_greennode.py)

Không chứa mã, message commit, tên tệp hay id commit nội bộ; id R/S/G là mã ẩn danh theo thứ tự.

## Replay: 121 commit fix trong khoảng, chạy 30

| Kết luận | Số commit |
|---|---|
| evidence | 24 |
| unconfirmed | 5 |
| regressed | 1 |

Lý do bỏ qua: ngoài --limit: 40; diff .py quá lớn: 29; mô tả quá ngắn: 10; không phải lỗi hành vi: 7; không sửa file .py: 5

## Shadow: 21 commit fix trên MR đã merge

| Kết luận | Số commit |
|---|---|
| evidence | 15 |
| unconfirmed | 4 |
| regressed | 1 |
| no_repro | 1 |

Chi tiết từng dòng: replay_anon.csv, shadow_anon.csv, greennode_bugs_anon.csv.
