### FixAssist – qb_shunting_yard
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.59s)
  - S: FAIL (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 1/2 hợp lệ
  - `repro` shunting_yard: failing
  - `generalize/differential` shunting_yard: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug

> Gợi ý tự động – người review quyết định. Không auto-merge.