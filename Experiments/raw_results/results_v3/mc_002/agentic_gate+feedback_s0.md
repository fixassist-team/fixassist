### FixAssist – mc_002
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.13s)
  - S: PASS (1.01s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` round_vnd: bug_discriminating
  - `generalize/differential` round_vnd: bug_discriminating
  - `preserve` round_vnd / format_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.