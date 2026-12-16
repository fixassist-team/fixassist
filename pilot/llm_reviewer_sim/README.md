# Pilot mô phỏng (25/11/2026) — người rà soát là LLM, KHÔNG phải người

- `review_pilot.py`: 20 bản vá (10 đúng, 10 sai theo test ẩn), mỗi bản vá hỏi một LLM đóng vai lập trình viên
  quyết định APPROVE/REJECT ở hai điều kiện: A chỉ thấy issue + diff; B thấy thêm bằng chứng FixAssist (Cổng 1, Cổng 2, checks).
- `review_pilot_out.json`, `review_pilot.log`: kết quả gốc. Lỗi GreenNode được đổi sang mã ẩn danh G01–G14 (cùng mã với results_greennode/).
- Kết quả: độ chính xác 12/20 → 13/20, duyệt nhầm bản vá sai 8/10 → 7/10; cột `sec` là giây của LLM, không phải thời gian người đọc.
- Đây là bộ số trên slide tuần 5. Bộ số trên slide tuần 4 (60→85%, 80→25%) là số dự kiến, không phải kết quả đo; nhóm đã rút lại.
