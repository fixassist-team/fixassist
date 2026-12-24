# results_qwen35 — mô hình thứ hai: Qwen3.5-4B (17/12/2026)

- Đánh giá lần 2, mục "Thêm một LLM thứ hai": chạy lại cùng ma trận trên 74 lỗi với mô hình mở `Qwen3.5-4B` (bản gốc), phục vụ cục bộ bằng vLLM 0.25.1, tắt chế độ suy nghĩ (thinking), tool parser `qwen3_coder`, `temperature = 0.2`, `max_tokens = 8192`, `max_attempts = 3`, context 64k (12 ô chạy lại với context 128k sau lỗi timeout/vượt context: 8 agentic + 4 procedural, đều là `bip_youtube-dl_11`). Mã, prompt, hai cổng và cách chấm giữ nguyên như `results_v3`.
- Agentic: 74 lỗi × 4 chế độ × 2 lượt = 592 lượt. Procedural: 74 lỗi × 4 chế độ × 1 lượt = 296 lượt.
- Driver: `scripts/rerun_matrix.py` (mỗi ô một tiến trình `run.py`). Mỗi tệp `<bug>/<engine>_<mode>_s<s>.json` là một lượt; `.md` là bình luận MR tương ứng.
- Ở đây có 60 lỗi công khai (mini-claim, QuixBugs, BugsInPy: 480 lượt agentic + 240 lượt procedural). 14 lỗi GreenNode (112 + 56 lượt) chứa diff trên mã nội bộ nên giữ ngoài repo, chỉ công bố số tổng hợp (các dòng GreenNode và các dòng gộp trong `tables_agentic.md`, `tables_procedural.md`). Không đưa `_logs/`, `_smoke/`, `_drivers/` (log chạy và log driver, không cần để tái tạo bảng; `_smoke/` và `_drivers/` có lẫn log của các ô GreenNode), như cách `results_v3` bỏ `_logs/` và `driver_*.txt`.
- Config (`configs/*_qwen35.yaml`) không commit, theo quy ước của thư mục `configs/`; endpoint là `http://localhost:8041/v1`, model `qwen35-4b`.

## Tái tạo bảng

```
python eval/make_tables.py results_qwen35 --engine agentic    > results_qwen35/tables_public_agentic.md
python eval/make_tables.py results_qwen35 --engine procedural > results_qwen35/tables_public_procedural.md
```

`tables_agentic.md` và `tables_procedural.md` (dùng trong báo cáo và bài) là đầu ra của cùng lệnh trên thư mục gộp 60 lỗi công khai + 14 lỗi GreenNode (nội bộ). Mục 4 của mỗi bảng là McNemar gộp mọi benchmark, ghép cặp theo (lỗi, lượt).

## Gộp bốn benchmark (gồm GreenNode)

Agentic, 148 lượt mỗi chế độ:

| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai |
|---|---|---|---|---|
| gate | 36% [29;44] (54/148) | 92% [78;97] (33/36) | 3% [1;9] (3/94) | 39% [27;52] (21/54) |
| gate+feedback | 47% [39;55] (70/148) | 89% [79;95] (51/57) | 8% [4;16] (6/78) | 27% [18;39] (19/70) |
| gate+resample | 54% [46;62] (80/148) | 95% [87;98] (58/61) | 4% [2;12] (3/68) | 28% [19;38] (22/80) |
| no-gate | 36% [29;44] (53/148) | 36% [29;44] (53/148) | 100% [96;100] (95/95) | 0% [0;7] (0/53) |

Procedural, 74 lượt mỗi chế độ:

| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai |
|---|---|---|---|---|
| gate | 31% [22;42] (23/74) | 100% [81;100] (16/16) | 0% [0;7] (0/51) | 30% [16;51] (7/23) |
| gate+feedback | 43% [33;55] (32/74) | 96% [80;99] (23/24) | 2% [0;12] (1/42) | 28% [16;45] (9/32) |
| gate+resample | 43% [33;55] (32/74) | 87% [70;95] (26/30) | 10% [4;22] (4/42) | 19% [9;35] (6/32) |
| no-gate | 35% [25;46] (26/74) | 35% [25;46] (26/74) | 100% [93;100] (48/48) | 0% [0;13] (0/26) |

McNemar gộp bốn benchmark (A đúng/B sai vs B đúng/A sai):

| so sánh | agentic | procedural |
|---|---|---|
| no-gate vs gate | 21/22, p = 1,000 | 11/8, p = 0,648 |
| gate vs gate+feedback | 17/33, p = 0,033 | 5/14, p = 0,064 |
| gate+resample vs gate+feedback | 23/13, p = 0,132 | 6/6, p = 1,000 |
