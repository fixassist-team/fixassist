### FixAssist – mc_006
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.34s)
  - S: PASS (1.3s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` Policy.is_service_excluded: bug_discriminating
  - `generalize/differential` Exclusion matching must be case- and whitespace-insensitive for many codes, matc: bug_discriminating
  - `preserve` Policy.is_service_excluded: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.