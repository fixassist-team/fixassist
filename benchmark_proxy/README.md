# Benchmark proxy (owner #6)
Mỗi bug: `bugs/<id>/bug.json` + `bugs/<id>/test_g.py`. Bắt buộc VALID qua `harness/validate_bug.py`.
Nguồn: (1) BugsInPy 10–15 bug nhỏ; (2) repo `mini-claim` tự viết, cài ~15 bug cùng loại repo thật:
crash khi thiếu field · int vs Decimal · parse tiền "1.234.567,5" · list/chuỗi rỗng · sai page index · IoU +1 · dedupe.

## (2) mini-claim: 5/15 bug VALID (mc_001, 004, 007, 010, 012)
Repo [`fixassist-team/mini-claim`](https://github.com/fixassist-team/mini-claim), dựng theo `docs/mini_claim_spec.md`.
`main` = tag `base` (code đúng + 19 test cơ bản); mỗi bug một nhánh `bug/<id>` tách từ `base` gồm 2 commit B → G.
Test cơ bản PASS ở mọi B và G; `test_g.py` chỉ nằm ở đây, không có trong mini-claim.
```bash
git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim
python harness/validate_bug.py --config configs/mini_claim.yaml benchmark_proxy/bugs/mc_*      # Windows: PYTHONUTF8=1
python run.py --config configs/mini_claim.yaml --bug mc_001        # không dùng --all: bugs_dir có cả toy/BugsInPy
```
| Bug | Module | Loại | Ở B (giá trị test_g thấy) | Cổng 2 trên G |
|---|---|---|---|---|
| mc_001 | money | parse tiền, nhiều biểu hiện | `"1.234.567,50"` → `123456750` | LOW |
| mc_004 | policy | off-by-one ngày | ngày cuối hợp đồng bị từ chối | LOW |
| mc_007 | claims | bỏ quên số lượng | 2 × 150.000 → `150000` | LOW |
| mc_010 | eligibility | quên tham số `used` | chi `5000000` thay vì `2000000` | LOW |
| mc_012 | policy ← eligibility | S3 đổi thứ tự tham số, quên 1 caller | mọi hồ sơ chi `0`, không lỗi | LOW (sửa caller) |

Kiểm: 3 lần chạy liên tiếp đều VALID; B fail bằng `AssertionError` trong thân test (không phải lỗi import/collect).
Ví dụ bug.json:
```json
{"id": "mc_001", "repo": "mini-claim", "B": "<sha>", "G": "<sha>",
 "files": ["mini_claim/money.py"],
 "issue_text": "Số tiền '1.234.567' bị đọc thành 1.234 thay vì 1234567"}
```
