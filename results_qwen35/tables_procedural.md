# Bảng kết quả — engine procedural (296 lượt)

## 1. Tóm tắt theo benchmark × mode (Wilson 95%)

| benchmark | mode | fix% [CI] | độ chính xác đề xuất P(đúng∣đề xuất) | chấp nhận sai P(đề xuất∣sai) | từ chối sai P(không đề xuất∣đúng) |
|---|---|---|---|---|---|
| BugsInPy | gate | 19% [7;43] (3/16) | 100% [34;100] (2/2) | 0% [0;23] (0/13) | 33% [6;79] (1/3) |
| BugsInPy | gate+feedback | 12% [3;36] (2/16) | 100% [34;100] (2/2) | 0% [0;22] (0/14) | 0% [0;66] (0/2) |
| BugsInPy | gate+resample | 19% [7;43] (3/16) | 100% [44;100] (3/3) | 0% [0;23] (0/13) | 0% [0;56] (0/3) |
| BugsInPy | no-gate | 12% [3;36] (2/16) | 12% [3;36] (2/16) | 100% [78;100] (14/14) | 0% [0;66] (0/2) |
| GreenNode | gate | 21% [8;48] (3/14) | 100% [34;100] (2/2) | 0% [0;26] (0/11) | 33% [6;79] (1/3) |
| GreenNode | gate+feedback | 21% [8;48] (3/14) | 75% [30;95] (3/4) | 9% [2;38] (1/11) | 0% [0;56] (0/3) |
| GreenNode | gate+resample | 43% [21;67] (6/14) | 71% [36;92] (5/7) | 25% [7;59] (2/8) | 17% [3;56] (1/6) |
| GreenNode | no-gate | 29% [12;55] (4/14) | 29% [12;55] (4/14) | 100% [72;100] (10/10) | 0% [0;49] (0/4) |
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
| GreenNode | no-gate vs gate | 3 | 2 | 1.000 |
| GreenNode | gate vs gate+feedback | 1 | 1 | 1.000 |
| GreenNode | gate+resample vs gate+feedback | 3 | 0 | 0.250 |
| QuixBugs | no-gate vs gate | 5 | 3 | 0.727 |
| QuixBugs | gate vs gate+feedback | 3 | 7 | 0.344 |
| QuixBugs | gate+resample vs gate+feedback | 1 | 3 | 0.625 |
| mini-claim | no-gate vs gate | 3 | 2 | 1.000 |
| mini-claim | gate vs gate+feedback | 0 | 6 | 0.031 * |
| mini-claim | gate+resample vs gate+feedback | 1 | 3 | 0.625 |

## 3. Gộp bốn benchmark theo lượt + chi phí mỗi lượt

| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai | token TB / trung vị | giây TB / trung vị |
|---|---|---|---|---|---|---|
| gate | 31% [22;42] (23/74) | 100% [81;100] (16/16) | 0% [0;7] (0/51) | 30% [16;51] (7/23) | 11k / 4.5k | 38 / 19 |
| gate+feedback | 43% [33;55] (32/74) | 96% [80;99] (23/24) | 2% [0;12] (1/42) | 28% [16;45] (9/32) | 32k / 12.9k | 139 / 70 |
| gate+resample | 43% [33;55] (32/74) | 87% [70;95] (26/30) | 10% [4;22] (4/42) | 19% [9;35] (6/32) | 28k / 13.7k | 115 / 61 |
| no-gate | 35% [25;46] (26/74) | 35% [25;46] (26/74) | 100% [93;100] (48/48) | 0% [0;13] (0/26) | 11k / 3.3k | 39 / 17 |

## 4. McNemar gộp mọi benchmark (ghép cặp theo (bug, seed) trên toàn bộ lỗi; = cộng số cặp lệch của bảng 2)

| benchmark | so sánh (A vs B) | A đúng/B sai | B đúng/A sai | p (McNemar) |
|---|---|---|---|---|
| gộp | no-gate vs gate | 11 | 8 | 0.648 |
| gộp | gate vs gate+feedback | 5 | 14 | 0.064 |
| gộp | gate+resample vs gate+feedback | 6 | 6 | 1.000 |
