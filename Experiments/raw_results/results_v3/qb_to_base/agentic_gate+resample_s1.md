### FixAssist – qb_to_base
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.12s)
  - S: PASS (1.06s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` to_base: bug_discriminating
  - `generalize/differential` Differential oracle against an independent base-conversion reference over many i: bug_discriminating
  - `preserve` to_base: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.