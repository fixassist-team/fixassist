# Experiments — thực nghiệm

Dữ liệu kết quả thô và hình của các thực nghiệm. Script sinh bảng (`eval/`) và dữ liệu đặc tả bug
(`benchmark_proxy/`) nằm trong `../Code/` vì gắn với mã nguồn và bộ kiểm thử. Cách tái lập: xem
[`../REPRODUCE.md`](../REPRODUCE.md).

## Bố cục

| Thư mục | Nội dung |
|---|---|
| `raw_results/` | Kết quả thô từng lượt (JSON + md): `results_v2/` (08–09/12), `results_v2_rescored/` (chấm lại sau khi sửa lỗi sàn), `results_v3/` (chạy lại 16/12), `results_qwen35/` (mô hình thứ hai) |
| `figures/` | Hình xuất (as-is/to-be PNG) |
| `datasets/` → `../Code/benchmark_proxy/` | Đặc tả bug (mc_, qb_, bip_, toy_): `bug.json` + `test_g.py`; dựng QuixBugs bằng `../Code/scripts/build_quixbugs.py` |
| `analysis/` → `../Code/eval/` | `make_tables.py` (Wilson, McNemar), `metrics.py`, `gate2_eval.py`, `rescore_floor.py` |
| `protocols/` → [`../REPRODUCE.md`](../REPRODUCE.md) | Giao thức, cấu hình, tham số |
| `tables/` → `../Report/src/` | Nguồn LaTeX các bảng |

## Tính lại bảng từ dữ liệu đã lưu (không gọi LLM)

```bash
cd Code
python eval/make_tables.py ../Experiments/raw_results/results_v3 --engine agentic
python eval/make_tables.py ../Experiments/raw_results/results_v3 --engine procedural
python eval/make_tables.py ../Experiments/raw_results/results_qwen35 --engine agentic
```

Thí nghiệm dùng LLM có tính ngẫu nhiên (nhiệt độ 0,2, không truyền seed); nhóm báo số lượt chạy và sinh
mọi bảng tất định từ JSON đã lưu. Bảng đối chiếu kết luận → dữ liệu → script: `../REPRODUCE.md` (Mục 3).
