# Bảng kết quả — engine procedural (240 lượt)

## 1. Tóm tắt theo benchmark × mode (Wilson 95%)

| benchmark | mode | fix% [CI] | độ chính xác đề xuất P(đúng∣đề xuất) | chấp nhận sai P(đề xuất∣sai) | từ chối sai P(không đề xuất∣đúng) |
|---|---|---|---|---|---|
| BugsInPy | gate | 19% [7;43] (3/16) | 100% [34;100] (2/2) | 0% [0;23] (0/13) | 33% [6;79] (1/3) |
| BugsInPy | gate+feedback | 12% [3;36] (2/16) | 100% [34;100] (2/2) | 0% [0;22] (0/14) | 0% [0;66] (0/2) |
| BugsInPy | gate+resample | 19% [7;43] (3/16) | 100% [44;100] (3/3) | 0% [0;23] (0/13) | 0% [0;56] (0/3) |
| BugsInPy | no-gate | 12% [3;36] (2/16) | 12% [3;36] (2/16) | 100% [78;100] (14/14) | 0% [0;66] (0/2) |
| QuixBugs | gate | 38% [23;56] (11/29) | 100% [65;100] (7/7) | 0% [0;18] (0/18) | 36% [15;65] (4/11) |
| QuixBugs | gate+feedback | 52% [34;69] (15/29) | 100% [72;100] (10/10) | 0% [0;22] (0/14) | 33% [15;58] (5/15) |
| QuixBugs | gate+resample | 45% [28;62] (13/29) | 85% [58;96] (11/13) | 12% [3;36] (2/16) | 15% [4;42] (2/13) |
| QuixBugs | no-gate | 45% [28;62] (13/29) | 45% [28;62] (13/29) | 100% [81;100] (16/16) | 0% [0;23] (0/13) |
| mini-claim | gate | 40% [20;64] (6/15) | 100% [57;100] (5/5) | 0% [0;30] (0/9) | 17% [3;56] (1/6) |
| mini-claim | gate+feedback | 80% [55;93] (12/15) | 100% [68;100] (8/8) | 0% [0;56] (0/3) | 33% [14;61] (4/12) |
| mini-claim | gate+resample | 67% [42;85] (10/15) | 100% [65;100] (7/7) | 0% [0;43] (0/5) | 30% [11;60] (3/10) |
| mini-claim | no-gate | 47% [25;70] (7/15) | 47% [25;70] (7/15) | 100% [68;100] (8/8) | 0% [0;35] (0/7) |

## 2. So sánh ghép cặp fix% theo (bug, seed) — McNemar

Cột B/C là số cặp lệch; `*` = p < 0,05. Nếu B≈C và p lớn: chênh lệch chỉ là nhiễu lấy mẫu.

| benchmark | so sánh (A vs B) | A đúng/B sai | B đúng/A sai | p (McNemar) |
|---|---|---|---|---|
| BugsInPy | no-gate vs gate | 0 | 1 | 1.000 |
| BugsInPy | gate vs gate+feedback | 1 | 0 | 1.000 |
| BugsInPy | gate+resample vs gate+feedback | 1 | 0 | 1.000 |
| QuixBugs | no-gate vs gate | 5 | 3 | 0.727 |
| QuixBugs | gate vs gate+feedback | 3 | 7 | 0.344 |
| QuixBugs | gate+resample vs gate+feedback | 1 | 3 | 0.625 |
| mini-claim | no-gate vs gate | 3 | 2 | 1.000 |
| mini-claim | gate vs gate+feedback | 0 | 6 | 0.031 * |
| mini-claim | gate+resample vs gate+feedback | 1 | 3 | 0.625 |

## 3. Gộp bốn benchmark theo lượt + chi phí mỗi lượt

| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai | token TB / trung vị | giây TB / trung vị |
|---|---|---|---|---|---|---|
| gate | 33% [23;46] (20/60) | 100% [78;100] (14/14) | 0% [0;9] (0/40) | 30% [15;52] (6/20) | 11k / 2.7k | 34 / 16 |
| gate+feedback | 48% [36;61] (29/60) | 100% [84;100] (20/20) | 0% [0;11] (0/31) | 31% [17;49] (9/29) | 33k / 9.3k | 135 / 53 |
| gate+resample | 43% [32;56] (26/60) | 91% [73;98] (21/23) | 6% [2;19] (2/34) | 19% [9;38] (5/26) | 29k / 13.0k | 116 / 44 |
| no-gate | 37% [26;49] (22/60) | 37% [26;49] (22/60) | 100% [91;100] (38/38) | 0% [0;15] (0/22) | 11k / 2.6k | 37 / 15 |

## 4. McNemar gộp mọi benchmark (ghép cặp theo (bug, seed) trên toàn bộ lỗi; = cộng số cặp lệch của bảng 2)

| benchmark | so sánh (A vs B) | A đúng/B sai | B đúng/A sai | p (McNemar) |
|---|---|---|---|---|
| gộp | no-gate vs gate | 8 | 6 | 0.791 |
| gộp | gate vs gate+feedback | 4 | 13 | 0.049 * |
| gộp | gate+resample vs gate+feedback | 3 | 6 | 0.508 |
