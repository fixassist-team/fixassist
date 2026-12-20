### FixAssist – qb_bitcount
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (60.64s)
  - S: PASS (0.57s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro/literal` bitcount: bug_discriminating
  - `generalize/differential` bitcount: bug_discriminating
  - `preserve/literal` bitcount: preserved
  - `caller/literal` bitcount: preserved
  - `repro/literal` bitcount: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.