### FixAssist – mc_001
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.63s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` parse_amount: bug_discriminating
  - `generalize/property` parse_amount: bug_discriminating
  - `preserve` parse_amount: preserved
  - `caller` parse_amount: preserved
  - `generalize/property` parse_amount: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.