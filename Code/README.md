# Code — mã nguồn FixAssist

Toàn bộ mã nguồn, cấu hình, kiểm thử và dữ liệu đặc tả bug của công cụ. **Mọi lệnh ở tài liệu chạy từ
thư mục này** (`cd Code`).

## Bố cục

| Thư mục/tệp | Nội dung |
|---|---|
| `fixassist/` | Gói Python: `agentic/` (engine LangGraph), `agent/` (engine procedural), `gate1_bsg/` (Cổng 1), `gate2_impact/` (Cổng 2), `validate/` (bộ validate cố định), `ci/` (comment MR, replay, shadow, intake), `schema.py`, `config.py` |
| `run.py` | Harness chạy một/nhiều bug (`--engine`, `--mode`, `--seeds`) |
| `run.sh`, `run_compare.sh` | Script so sánh engine/chế độ |
| `harness/` | `validate_bug.py` (xác thực bug: B=FAIL, G=PASS) |
| `prompts/` | Prompt fixer / validator / repair / mail |
| `configs/` | Cấu hình (mẫu `example.yaml`, `proxy.yaml`); config trỏ endpoint nội bộ `*_glm.yaml` KHÔNG commit |
| `tests/` | 144 test (`PYTHONPATH=. python -m pytest -q`) |
| `eval/` | Phân tích/sinh bảng: `make_tables.py`, `metrics.py`, `gate2_eval.py`, `rescore_floor.py`, `run_matrix.py` |
| `scripts/` | Công cụ vận hành: `rerun_matrix.py`, `asis_gitstats.py`, `anon_greennode.py`, `build_quixbugs.py`, `shadow_cron.sh`… |
| `benchmark_proxy/` | Đặc tả bug (dataset): `bugs/` (mc_, qb_, bip_, toy_ — `bug.json` + `test_g.py`), `toy/make_toy.py` |
| `examples/` | `demo_gate1.py` |
| `docker/` | `Dockerfile`, `entrypoint.sh` |
| `docs/` | Tài liệu kỹ thuật: `architecture.md`, `design_rationale.md`, `test_plan.md`, `llm_providers.md`, `mini_claim_spec.md`, `search_log/`… |
| `pyproject.toml`, `.env.example`, `.dockerignore` | Cấu hình gói và môi trường |

## Cài & chạy nhanh

```bash
cd Code
python3.10 -m venv ../.venv && source ../.venv/bin/activate
pip install -e ".[dev,agentic,ci]"
PYTHONPATH=. python -m pytest -q                 # 144 test
python benchmark_proxy/toy/make_toy.py
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback
```

Chi tiết: [`../INSTALL.md`](../INSTALL.md), [`../USAGE.md`](../USAGE.md), [`../REPRODUCE.md`](../REPRODUCE.md).
Dữ liệu kết quả: `../Experiments/raw_results/`. Hồ sơ triển khai: `../Industrial_Evaluation/`.
