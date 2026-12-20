# results_v2 — dữ liệu thô của lần chạy 08–09/12/2026 (bảng RQ1–RQ2 trong báo cáo nộp 14/12)

- Mỗi tệp `<engine>/<mode>/<bug>/sN.json` là một lượt chạy (BugResult): bản vá, kết quả Cổng 1/Cổng 2, `fixed` (test ẩn), `proposed`, token, giây.
- Mô hình `z-ai/glm-5.3`, `max_attempts = 3`, 2 lượt lặp, bốn chế độ, hai engine. Benchmark: mini-claim (`mc_*`), QuixBugs (`qb_*`), BugsInPy (`bip_*`).
- 14 lỗi GreenNode (`gn_*`) KHÔNG có ở đây vì chứa mã nội bộ; chỉ công bố dạng tổng hợp ẩn danh.
- Tái tạo bảng: `python eval/make_tables.py results_v2 --engine agentic` (hoặc `procedural`).
- Lưu ý: các lượt agentic có `fixed=false` ở đây bị ảnh hưởng bởi lỗi chấm sàn diff thô (đánh giá lần 2, ý 1). Bản đã chấm lại nằm ở `results_v2_rescored/`.
