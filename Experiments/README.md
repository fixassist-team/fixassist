# Experiments — chỉ mục

Thư mục chỉ mục trỏ tới các thành phần thực nghiệm (giữ nguyên vị trí gốc để không phá liên kết với
script sinh bảng và gói tái lập). Xem [`../REPRODUCE.md`](../REPRODUCE.md) để biết cách chạy lại và tính lại.

| Mục trong cấu trúc đề xuất | Vị trí thật trong kho |
|---|---|
| `Experiments/datasets/` | `benchmark_proxy/bugs/` (mc_, qb_, bip_, toy — đặc tả bug + test ẩn), `benchmark_repos/` (mini-claim, quixbugs, youtube-dl, toy-claim) |
| `Experiments/protocols/` | `REPRODUCE.md`, `configs/`, `docs/test_plan.md` |
| `Experiments/raw_results/` | `results_v2/`, `results_v2_rescored/`, `results_v3/`, `results_qwen35/`, `results_greennode/` (ẩn danh), `pilot/` |
| `Experiments/analysis/` | `eval/` (`make_tables.py`, `metrics.py`, `rescore_floor.py`, `gate2_eval.py`), `tools/` |
| `Experiments/tables/` | bảng sinh bằng `eval/make_tables.py` (nguồn LaTeX trong `Report/src/`) |
| `Experiments/figures/` | `figures/`, `docs/asis.svg`, `docs/tobe.svg` |

**Bảng dữ liệu ↔ script:** xem bảng đối chiếu kết luận → dữ liệu → lệnh kiểm chứng trong `REPRODUCE.md` (Mục 3).
Thí nghiệm dùng LLM có tính ngẫu nhiên; nhóm báo số lượt chạy và sinh mọi bảng tất định từ JSON đã lưu.
