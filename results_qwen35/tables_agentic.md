# Bảng kết quả — engine agentic (592 lượt)

## 1. Tóm tắt theo benchmark × mode (Wilson 95%)

| benchmark | mode | fix% [CI] | độ chính xác đề xuất P(đúng∣đề xuất) | chấp nhận sai P(đề xuất∣sai) | từ chối sai P(không đề xuất∣đúng) |
|---|---|---|---|---|---|
| BugsInPy | gate | 16% [7;32] (5/32) | 80% [38;96] (4/5) | 4% [1;18] (1/27) | 20% [4;62] (1/5) |
| BugsInPy | gate+feedback | 28% [16;45] (9/32) | 100% [65;100] (7/7) | 0% [0;14] (0/23) | 22% [6;55] (2/9) |
| BugsInPy | gate+resample | 28% [16;45] (9/32) | 100% [65;100] (7/7) | 0% [0;14] (0/23) | 22% [6;55] (2/9) |
| BugsInPy | no-gate | 9% [3;24] (3/32) | 9% [3;24] (3/32) | 100% [88;100] (29/29) | 0% [0;56] (0/3) |
| GreenNode | gate | 25% [13;43] (7/28) | 80% [38;96] (4/5) | 5% [1;23] (1/21) | 43% [16;75] (3/7) |
| GreenNode | gate+feedback | 36% [21;54] (10/28) | 38% [14;69] (3/8) | 28% [12;51] (5/18) | 70% [40;89] (7/10) |
| GreenNode | gate+resample | 36% [21;54] (10/28) | 88% [53;98] (7/8) | 6% [1;26] (1/18) | 30% [11;60] (3/10) |
| GreenNode | no-gate | 18% [8;36] (5/28) | 18% [8;36] (5/28) | 100% [86;100] (23/23) | 0% [0;43] (0/5) |
| QuixBugs | gate | 41% [30;54] (24/58) | 94% [72;99] (15/16) | 3% [1;15] (1/34) | 38% [21;57] (9/24) |
| QuixBugs | gate+feedback | 48% [36;61] (28/58) | 96% [79;99] (22/23) | 3% [1;17] (1/30) | 21% [10;40] (6/28) |
| QuixBugs | gate+resample | 57% [44;69] (33/58) | 92% [76;98] (24/26) | 8% [2;25] (2/25) | 27% [15;44] (9/33) |
| QuixBugs | no-gate | 48% [36;61] (28/58) | 48% [36;61] (28/58) | 100% [89;100] (30/30) | 0% [0;12] (0/28) |
| mini-claim | gate | 60% [42;75] (18/30) | 100% [72;100] (10/10) | 0% [0;24] (0/12) | 44% [25;66] (8/18) |
| mini-claim | gate+feedback | 77% [59;88] (23/30) | 100% [83;100] (19/19) | 0% [0;35] (0/7) | 17% [7;37] (4/23) |
| mini-claim | gate+resample | 93% [79;98] (28/30) | 100% [84;100] (20/20) | 0% [0;66] (0/2) | 29% [15;47] (8/28) |
| mini-claim | no-gate | 57% [39;73] (17/30) | 57% [39;73] (17/30) | 100% [77;100] (13/13) | 0% [0;18] (0/17) |

## 2. So sánh ghép cặp fix% theo (bug, seed) — McNemar

Cột B/C là số cặp lệch; `*` = p < 0,05. Nếu B≈C và p lớn: chênh lệch chỉ là nhiễu lấy mẫu.

| benchmark | so sánh (A vs B) | A đúng/B sai | B đúng/A sai | p (McNemar) |
|---|---|---|---|---|
| BugsInPy | no-gate vs gate | 0 | 2 | 0.500 |
| BugsInPy | gate vs gate+feedback | 0 | 4 | 0.125 |
| BugsInPy | gate+resample vs gate+feedback | 3 | 3 | 1.000 |
| GreenNode | no-gate vs gate | 2 | 4 | 0.688 |
| GreenNode | gate vs gate+feedback | 3 | 6 | 0.508 |
| GreenNode | gate+resample vs gate+feedback | 4 | 4 | 1.000 |
| QuixBugs | no-gate vs gate | 13 | 9 | 0.523 |
| QuixBugs | gate vs gate+feedback | 11 | 15 | 0.557 |
| QuixBugs | gate+resample vs gate+feedback | 10 | 5 | 0.302 |
| mini-claim | no-gate vs gate | 6 | 7 | 1.000 |
| mini-claim | gate vs gate+feedback | 3 | 8 | 0.227 |
| mini-claim | gate+resample vs gate+feedback | 6 | 1 | 0.125 |

## 3. Gộp bốn benchmark theo lượt + chi phí mỗi lượt

| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai | token TB / trung vị | giây TB / trung vị |
|---|---|---|---|---|---|---|
| gate | 36% [29;44] (54/148) | 92% [78;97] (33/36) | 3% [1;9] (3/94) | 39% [27;52] (21/54) | 184k / 168.4k | 307 / 232 |
| gate+feedback | 47% [39;55] (70/148) | 89% [79;95] (51/57) | 8% [4;16] (6/78) | 27% [18;39] (19/70) | 525k / 521.9k | 455 / 363 |
| gate+resample | 54% [46;62] (80/148) | 95% [87;98] (58/61) | 4% [2;12] (3/68) | 28% [19;38] (22/80) | 186k / 180.3k | 580 / 485 |
| no-gate | 36% [29;44] (53/148) | 36% [29;44] (53/148) | 100% [96;100] (95/95) | 0% [0;7] (0/53) | 176k / 165.5k | 267 / 198 |

## 4. McNemar gộp mọi benchmark (ghép cặp theo (bug, seed) trên toàn bộ lỗi; = cộng số cặp lệch của bảng 2)

| benchmark | so sánh (A vs B) | A đúng/B sai | B đúng/A sai | p (McNemar) |
|---|---|---|---|---|
| gộp | no-gate vs gate | 21 | 22 | 1.000 |
| gộp | gate vs gate+feedback | 17 | 33 | 0.033 * |
| gộp | gate+resample vs gate+feedback | 23 | 13 | 0.132 |
