# results_v2_rescored — cùng các lượt của results_v2, engine agentic, chấm lại sau khi sửa lỗi sàn diff thô

- Không gọi lại LLM. Với mỗi lượt `fixed=false`, lấy đúng diff đã lưu, chuẩn hoá bằng `precheck` (git apply → --recount →
  dựng lại từng hunk, giống engine procedural) rồi chạy lại test ẩn. Lệnh: `eval/rescore_floor.py` (xem docstring).
- Mỗi JSON đã chấm lại có thêm khoá `rescore` (`raw_applies`, `precheck_error`, `fixed_before`, `fixed_after`).
- `rescore_summary_public.csv`: từng lượt được chấm lại (không gồm GreenNode).
- Kết quả: 87/122 lượt fixed=false của agentic (gộp cả GreenNode) là bản vá đúng bị chấm sai vì diff không áp được.
