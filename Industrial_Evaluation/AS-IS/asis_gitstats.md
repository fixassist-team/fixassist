# Số liệu hiện trạng từ git (2026-09-01 → 2026-11-30)

Nguồn: `git log --all` của kho dịch vụ, MR nhận diện qua dòng `See merge request …!N` của GitLab (mỗi MR đếm một lần). Không dùng GitLab API nên không có số vòng review.

| Tháng | MR đã merge | MR có commit sửa lỗi | Trung vị commit đầu → merge (giờ) | Commit sửa lỗi | ... có sửa/thêm test |
|---|---|---|---|---|---|
| 2026-09 | 51 | 24 | 0.4 | 33 | 0 (0%) |
| 2026-10 | 18 | 12 | 14.4 | 20 | 0 (0%) |
| 2026-11 | 11 | 5 | 66.6 | 140 | 1 (1%) |

Mọi commit (không chỉ commit nằm trong MR; nhiều commit được đẩy thẳng hoặc merge cục bộ):

| Tháng | Commit (không tính merge) | Commit sửa lỗi | ... có đụng tệp test |
|---|---|---|---|
| 2026-09 | 180 | 60 (33%) | 0 (0%) |
| 2026-10 | 178 | 80 (45%) | 1 (1%) |
| 2026-11 | 144 | 49 (34%) | 0 (0%) |

- Tổng: 80 MR, 41 MR có commit sửa lỗi; trung vị commit đầu → merge 0.6 giờ (MR sửa lỗi: 0.3 giờ).
- Commit sửa lỗi nằm trong các MR (đếm theo MR, một commit có thể thuộc nhiều MR): 193, trong đó 1 có đụng tới tệp test.
- Commit sửa lỗi toàn kho: 189, trong đó 1 (0.5%) có đụng tới tệp test.
- Commit revert trong giai đoạn: 3.
- Commit có dấu AI trong message (Co-Authored-By Claude / Generated with …): 52 (cận dưới; phần lớn công cụ AI không để dấu nên không đo được tỉ lệ bản vá do AI sinh từ git).
