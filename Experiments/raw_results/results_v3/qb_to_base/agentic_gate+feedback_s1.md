### FixAssist – qb_to_base
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.99s)
  - S: PASS (1.06s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` to_base: bug_discriminating
  - `generalize/differential` Differential oracle: to_base must equal an independent base-conversion reference: bug_discriminating
  - `preserve` Single-digit conversions (num < b) are already correct and must remain unchanged: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.