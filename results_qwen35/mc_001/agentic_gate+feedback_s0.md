### FixAssist – mc_001
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` parse_amount: bug_discriminating
  - `generalize/differential` parse_amount: bug_discriminating
  - `preserve` parse_amount: preserved
  - `caller` parse_amount: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` parse_amount: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.