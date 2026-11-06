# Benchmark proxy (owner #6)
Mỗi bug: `bugs/<id>/bug.json` + `bugs/<id>/test_g.py`. Bắt buộc VALID qua `harness/validate_bug.py`.
Nguồn: (1) BugsInPy 10–15 bug nhỏ; (2) repo `mini-claim` tự viết, cài ~15 bug cùng loại repo thật:
crash khi thiếu field · int vs Decimal · parse tiền "1.234.567,5" · list/chuỗi rỗng · sai page index · IoU +1 · dedupe.
Ví dụ bug.json:
```json
{"id": "mc_001", "repo": "mini-claim", "B": "<sha>", "G": "<sha>",
 "files": ["mini_claim/money.py"],
 "issue_text": "Số tiền '1.234.567' bị đọc thành 1.234 thay vì 1234567"}
```
