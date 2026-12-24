# results_v3 — chạy lại toàn bộ ma trận agentic bằng mã đã sửa (16/12/2026)

- Đánh giá lần 2, ý 1: sau khi sửa lỗi chấm sàn diff thô (commit 49ab55a), nhóm chạy lại 74 lỗi × 4 chế độ × 2 lượt = 592 lượt mới, gọi LLM lại từ đầu (`z-ai/glm-5.3`, `max_attempts = 3`).
- Driver: `scripts/rerun_matrix.py` (mỗi ô một tiến trình `run.py --seeds 1 --seed-offset s`). Mỗi tệp `<bug>/agentic_<mode>_s<s>.json` là một lượt.
- Ở đây có 60 lỗi công khai (mini-claim, QuixBugs, BugsInPy = 480 lượt); 14 lỗi GreenNode (112 lượt) giữ nội bộ, chỉ công bố số tổng hợp bên dưới.
- Tái tạo bảng công khai: `python eval/make_tables.py results_v3 --engine agentic` → `tables_public.md`.
- `gate2_eval_glm_20261216.*`: chạy lại đánh giá Cổng 2 (42 ca) cùng ngày.

## Gộp bốn benchmark (gồm GreenNode), 148 lượt mỗi chế độ

| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai | token TB / trung vị | giây TB / trung vị |
|---|---|---|---|---|---|---|
| gate | 89% [82;93] (131/148) | 96% [91;98] (115/120) | 29% [13;53] (5/17) | 12% [8;19] (16/131) | 61k / 41.3k | 265 / 241 |
| gate+feedback | 96% [91;98] (142/148) | 96% [92;98] (133/138) | 83% [44;97] (5/6) | 6% [3;12] (9/142) | 71k / 48.6k | 301 / 250 |
| gate+resample | 94% [89;97] (139/148) | 95% [90;98] (124/130) | 67% [35;88] (6/9) | 11% [7;17] (15/139) | 64k / 43.3k | 303 / 239 |
| no-gate | 88% [82;92] (130/148) | 88% [82;92] (130/148) | 100% [82;100] (18/18) | 0% [0;3] (0/130) | 62k / 45.5k | 247 / 229 |

## GreenNode (tổng hợp, 28 lượt mỗi chế độ)

| benchmark | mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai |
|---|---|---|---|---|---|
| GreenNode | gate | 79% [60;90] (22/28) | 90% [70;97] (18/20) | 33% [10;70] (2/6) | 18% [7;39] (4/22) |
| GreenNode | gate+feedback | 96% [82;99] (27/28) | 96% [80;99] (23/24) | 100% [21;100] (1/1) | 15% [6;32] (4/27) |
| GreenNode | gate+resample | 96% [82;99] (27/28) | 96% [80;99] (24/25) | 100% [21;100] (1/1) | 11% [4;28] (3/27) |
| GreenNode | no-gate | 86% [69;94] (24/28) | 86% [69;94] (24/28) | 100% [51;100] (4/4) | 0% [0;14] (0/24) |

McNemar gộp bốn benchmark (cặp theo lỗi, lượt): no-gate vs gate 10/11 (p = 1,00); gate vs gate+feedback 1/12 (p = 0,003); gate+resample vs gate+feedback 3/6 (p = 0,51).
