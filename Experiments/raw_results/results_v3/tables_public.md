# Bảng kết quả — engine agentic (480 lượt)

## 1. Tóm tắt theo benchmark × mode (Wilson 95%)

| benchmark | mode | fix% [CI] | độ chính xác đề xuất P(đúng∣đề xuất) | chấp nhận sai P(đề xuất∣sai) | từ chối sai P(không đề xuất∣đúng) |
|---|---|---|---|---|---|
| BugsInPy | gate | 81% [65;91] (26/32) | 95% [77;99] (20/21) | 17% [3;56] (1/6) | 23% [11;42] (6/26) |
| BugsInPy | gate+feedback | 97% [84;99] (31/32) | 97% [84;99] (30/31) | 100% [21;100] (1/1) | 3% [1;16] (1/31) |
| BugsInPy | gate+resample | 88% [72;95] (28/32) | 92% [76;98] (24/26) | 50% [15;85] (2/4) | 14% [6;31] (4/28) |
| BugsInPy | no-gate | 81% [65;91] (26/32) | 81% [65;91] (26/32) | 100% [61;100] (6/6) | 0% [0;13] (0/26) |
| QuixBugs | gate | 91% [81;96] (53/58) | 96% [87;99] (49/51) | 40% [12;77] (2/5) | 8% [3;18] (4/53) |
| QuixBugs | gate+feedback | 93% [84;97] (54/58) | 95% [85;98] (52/55) | 75% [30;95] (3/4) | 4% [1;13] (2/54) |
| QuixBugs | gate+resample | 93% [84;97] (54/58) | 94% [84;98] (48/51) | 75% [30;95] (3/4) | 11% [5;22] (6/54) |
| QuixBugs | no-gate | 88% [77;94] (51/58) | 88% [77;94] (51/58) | 100% [65;100] (7/7) | 0% [0;7] (0/51) |
| mini-claim | gate | 100% [89;100] (30/30) | 100% [88;100] (28/28) | - | 7% [2;21] (2/30) |
| mini-claim | gate+feedback | 100% [89;100] (30/30) | 100% [88;100] (28/28) | - | 7% [2;21] (2/30) |
| mini-claim | gate+resample | 100% [89;100] (30/30) | 100% [88;100] (28/28) | - | 7% [2;21] (2/30) |
| mini-claim | no-gate | 97% [83;99] (29/30) | 97% [83;99] (29/30) | 100% [21;100] (1/1) | 0% [0;12] (0/29) |

## 2. So sánh ghép cặp fix% theo (bug, seed) — McNemar

Cột B/C là số cặp lệch; `*` = p < 0,05. Nếu B≈C và p lớn: chênh lệch chỉ là nhiễu lấy mẫu.

| benchmark | so sánh (A vs B) | A đúng/B sai | B đúng/A sai | p (McNemar) |
|---|---|---|---|---|
| BugsInPy | no-gate vs gate | 3 | 3 | 1.000 |
| BugsInPy | gate vs gate+feedback | 0 | 5 | 0.062 |
| BugsInPy | gate+resample vs gate+feedback | 0 | 3 | 0.250 |
| QuixBugs | no-gate vs gate | 3 | 5 | 0.727 |
| QuixBugs | gate vs gate+feedback | 1 | 2 | 1.000 |
| QuixBugs | gate+resample vs gate+feedback | 2 | 2 | 1.000 |
| mini-claim | no-gate vs gate | 0 | 1 | 1.000 |
| mini-claim | gate vs gate+feedback | 0 | 0 | 1.000 |
| mini-claim | gate+resample vs gate+feedback | 0 | 0 | 1.000 |

## 3. Gộp bốn benchmark theo lượt + chi phí mỗi lượt

| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai | token TB / trung vị | giây TB / trung vị |
|---|---|---|---|---|---|---|
| gate | 91% [84;95] (109/120) | 97% [92;99] (97/100) | 27% [10;57] (3/11) | 11% [6;18] (12/109) | 53k / 37.4k | 249 / 237 |
| gate+feedback | 96% [91;98] (115/120) | 96% [91;99] (110/114) | 80% [38;96] (4/5) | 4% [2;10] (5/115) | 61k / 41.8k | 279 / 243 |
| gate+resample | 93% [87;97] (112/120) | 95% [89;98] (100/105) | 62% [31;86] (5/8) | 11% [6;18] (12/112) | 53k / 36.5k | 277 / 236 |
| no-gate | 88% [81;93] (106/120) | 88% [81;93] (106/120) | 100% [78;100] (14/14) | 0% [0;3] (0/106) | 52k / 40.0k | 233 / 226 |
