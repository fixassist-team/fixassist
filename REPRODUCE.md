# Gói tái lập thực nghiệm — Reproducibility Package

Tài liệu này hướng dẫn kiểm tra lại các kết quả chính của báo cáo và bài báo. Mỗi bảng số liệu quan
trọng đều truy nguyên được tới dữ liệu nguồn và chương trình xử lý tương ứng (Mục 3).

> **Chạy mọi lệnh từ `Code/`** (`cd Code`). Kết quả thô ở `../Experiments/raw_results/`, script phân tích ở
> `Code/eval/`, script vận hành ở `Code/scripts/`.

Nguyên tắc minh bạch: các thí nghiệm dùng LLM **có tính ngẫu nhiên** dù đặt `temperature=0.2` (endpoint
không nhận seed). Vì vậy chạy lại có thể lệch nhẹ so với số đã công bố; nhóm báo **số lượt chạy** (2 lượt
nền; mô hình thứ hai thêm lượt riêng) và sinh mọi bảng bằng script từ tệp JSON đã lưu, để kết quả tất định
(tỉ lệ, khoảng tin cậy, kiểm định) tái lập **khớp đến giới hạn làm tròn**.

## 1. Chạy lại một ví dụ nhỏ để kiểm tra môi trường

```bash
PYTHONPATH=. python -m pytest -q                    # 144 test, không cần khóa LLM
python benchmark_proxy/toy/make_toy.py              # repo đồ chơi + 3 bug
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback
```
Thành công khi test PASS toàn bộ và có `results/toy_001/agentic_gate+feedback_s0.json`.

## 2. Tính lại chỉ số và tái tạo bảng kết quả chính từ dữ liệu đã lưu

Không cần gọi LLM — chỉ đọc tệp JSON kết quả đã lưu và sinh bảng:

```bash
# (chạy trong Code/) — mọi lệnh chỉ đọc JSON đã lưu, không gọi LLM.
# Mỗi lệnh in dòng đầu "# Bảng kết quả — engine <X> (<N> lượt)"; số lượt mong đợi ghi ở cuối dòng.

# Bảng RQ1–RQ2 CHÍNH của báo cáo: agentic lấy từ results_v2_rescored (đã chấm lại sàn),
# procedural lấy từ results_v2.
python eval/make_tables.py ../Experiments/raw_results/results_v2_rescored --engine agentic     # 480 lượt
python eval/make_tables.py ../Experiments/raw_results/results_v2 --engine procedural            # 480 lượt

# Đợt chạy lại 16/12 bằng mã đã sửa lỗi sàn diff thô (CHỈ agentic) — dùng để báo mức dao động giữa hai đợt.
# results_v3 KHÔNG chứa engine procedural → không chạy "--engine procedural" trên thư mục này.
python eval/make_tables.py ../Experiments/raw_results/results_v3 --engine agentic               # 480 lượt

# Mô hình thứ hai Qwen3.5-4B
python eval/make_tables.py ../Experiments/raw_results/results_qwen35 --engine agentic           # 480 lượt
python eval/make_tables.py ../Experiments/raw_results/results_qwen35 --engine procedural         # 240 lượt

# Cổng 2 (RQ3): precision/recall/F1 trên 42 ca ground truth
git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim
python eval/gate2_eval.py --repo benchmark_repos/mini-claim --out results/gate2_eval.md

# Số liệu hiện trạng (as-is) đếm từ lịch sử git — mốc 01/09–30/11/2026 (khớp báo cáo §3.1)
python scripts/asis_gitstats.py <repo> --since 2026-09-01 --until 2026-11-30
```

> **Lưu ý tái lập.** Các thư mục `results_*` công khai chỉ gồm **60 lỗi** của ba benchmark công khai
> (mini-claim 15, QuixBugs 29, BugsInPy 16): mỗi engine **480 lượt** = 60 lỗi × 4 chế độ × 2 lượt
> (riêng Qwen procedural 1 lượt = **240**). 14 lỗi GreenNode là nội bộ, **không** nằm trong các thư mục này,
> nên các **dòng gộp có GreenNode** trong bảng báo cáo không tái tạo được từ dữ liệu công khai; phần đó chỉ
> công bố dạng bảng ẩn danh (Mục 3, hàng replay/shadow).

Khoảng Wilson 95% và McNemar chính xác hai phía được tính trong `eval/make_tables.py` (Wilson z=1,96;
McNemar: tổng nhị thức hai đuôi trên các cặp lệch). Lượt gặp lỗi hạ tầng được coi là "không sửa" thay vì
bỏ đi.

## 3. Bảng đối chiếu kết luận → bằng chứng

| Kết luận chính | Bảng/hình | Dữ liệu nguồn | Lệnh/tệp kiểm chứng | Trạng thái |
|---|---|---|---|---|
| Cổng 1 **lọc** nâng độ chính xác của đề xuất (RQ1) | Bảng RQ1 (ch.3 §3.1) | agentic: `results_v2_rescored/`; procedural: `results_v2/` (đợt 16/12: `results_v3/` agentic) | `eval/make_tables.py ../Experiments/raw_results/results_v2_rescored --engine agentic` và `.../results_v2 --engine procedural` | Tái lập (benchmark công khai) |
| Phản hồi so với thử lại không phản hồi; agentic so procedural, chi phí (RQ2) | Bảng RQ2, bảng token | agentic: `results_v2_rescored/`; procedural: `results_v2/` | `eval/make_tables.py` (như hàng RQ1) | Tái lập (công khai) |
| Lỗi sàn diff thô ở agentic và ảnh hưởng tới fix% no-gate | §threats, `tab:rerun` | `../Experiments/raw_results/results_v2/`, `.../results_v2_rescored/` | `eval/rescore_floor.py` + test hồi quy `tests/test_graph.py::test_no_gate_floor_is_prechecked_diff` | Tái lập (công khai) |
| Cổng 2 rule vs rule+LLM (RQ3) | Bảng RQ3 (42 ca) | kho `mini-claim` công khai | `eval/gate2_eval.py` | Tái lập (cần clone mini-claim) |
| Mô hình thứ hai (Qwen3.5-4B) cho xu hướng tương tự | bảng so mô hình | `../Experiments/raw_results/results_qwen35/` | `eval/make_tables.py ../Experiments/raw_results/results_qwen35` | Tái lập (công khai) |
| Replay commit fix thật có bằng chứng (RQ4) | Bảng replay | `../Industrial_Evaluation/Evaluation/` (ẩn danh) | `scripts/anon_greennode.py` | Chỉ bảng ẩn danh (dữ liệu GreenNode nội bộ) |
| Shadow MR thật (RQ4) | Bảng shadow | `../Industrial_Evaluation/Evaluation/` (ẩn danh) | `scripts/anon_greennode.py` | Chỉ bảng ẩn danh |
| Khảo sát người dùng (pilot) | §3.5.2 | `../Industrial_Evaluation/Pilot/` | xem README trong thư mục Pilot | Thăm dò; xem ghi chú giới hạn trong báo cáo |
| Số liệu hiện trạng (as-is) từ GitLab/git | Bảng as-is (ch.1) | `../Industrial_Evaluation/AS-IS/asis_gitstats.{md,csv}` | `scripts/asis_gitstats.py` | Tái lập trên repo có quyền truy cập |
| Nhật ký tìm tài liệu | Bảng nhật ký tìm (ch.1) | `Code/docs/search_log/` | `Code/docs/search_log/run_2026-12-16.txt` | Tái lập |

## 4. Thực hiện lại toàn bộ thực nghiệm (khi có đủ dữ liệu, thời gian, tài nguyên)

Cần khóa LLM và endpoint cấu hình trong `configs/*.yaml` (Mục 5 `INSTALL.md`). Chạy lại ma trận đầy đủ:

```bash
# ma trận: 2 engine × 4 chế độ × các benchmark × 2 seed (chạy trong Code/)
python scripts/rerun_matrix.py --config configs/mini_claim.yaml --engines agentic,procedural \
    --modes no-gate,gate,gate+feedback,gate+resample --seeds 2 --out results_new
python eval/make_tables.py results_new --engine agentic
```

- Bộ QuixBugs dựng lại từ nguồn gốc: `python scripts/build_quixbugs.py <đường dẫn QuixBugs>` → `benchmark_proxy/bugs/qb_*`.
- Dữ liệu và endpoint của GreenNode **không** đi kèm kho; phần RQ4 chỉ công bố dạng bảng tổng hợp đã ẩn danh.

## 5. Phân biệt mức độ kết quả (theo yêu cầu minh bạch)

- **Đã kiểm chứng, tái lập được công khai:** RQ1, RQ2, RQ3 trên mini-claim, QuixBugs, BugsInPy; mô hình thứ hai; lỗi sàn diff thô (có test hồi quy).
- **Chỉ công bố dạng ẩn danh:** replay/shadow và 14 lỗi GreenNode (dữ liệu nội bộ, ràng buộc bảo mật).
- **Thăm dò, chưa đủ mạnh:** pilot người dùng (cỡ mẫu nhỏ, có tác giả trong nhóm rà soát) — xem mục giới hạn trong báo cáo.
- **Dự kiến phát triển:** chạy shadow liên tục dài ngày, mở rộng số reviewer độc lập (ghi ở hướng phát triển).

Những kết quả không đạt kỳ vọng vẫn được báo trung thực và phân tích, không bị loại bỏ chọn lọc.
