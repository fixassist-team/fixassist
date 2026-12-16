### FixAssist – mc_002
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.93s)
  - S: PASS (1.15s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` round_vnd: bug_discriminating
  - `generalize/differential` round_vnd must equal ROUND_HALF_UP quantization to integer over many inputs (hal: bug_discriminating
  - `preserve` round_vnd: preserved
  - `caller` round_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.