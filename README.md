# FixAssist – LLM Fix Assistant có cổng kiểm chứng

Đồ án môn học (Đề tài 4 – Chương 12), ứng dụng vào quy trình xử lý bug & code review tại GreenNode.

```
Bug ticket ─► Agent (patch + test tái hiện) ─► Cổng 1: BSG evidence ─► Cổng 2: repo impact ─► Comment MR ─► Reviewer quyết định
                         ▲                         │ test PASS trên code lỗi?
                         └──── feedback ───────────┘
```
- **Cổng 1** (arXiv 2607.28871): test của agent phải FAIL trên code lỗi (B) và PASS sau patch (S).
- **Cổng 2** (arXiv 2610.24790): thay đổi signature/contract + caller bị ảnh hưởng → LOW / REVIEW / HIGH.
- **Thiết kế** (arXiv 2506.23749): paradigm Procedural + vòng phản hồi, không fine-tune.

## Bắt đầu nhanh
```bash
python3.10 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
python benchmark_proxy/toy/make_toy.py       # tạo repo đồ chơi + 3 bug mẫu (chạy được ngay, không cần chờ ai)
export FIXASSIST_LLM_KEY=...                 # key free của bạn, xem docs/llm_providers.md
python harness/validate_bug.py --config configs/proxy.yaml benchmark_proxy/bugs/*
python run.py --config configs/proxy.yaml --bug toy_001 --mode gate+feedback
python eval/metrics.py results/
```

## Cổng 2 trên một Merge Request (comment-only, không bao giờ merge)
```bash
python -m fixassist.ci.gate_mr --repo benchmark_repos/toy-claim --base <B> --head <G>
python -m fixassist.ci.gate_mr --repo benchmark_repos/toy-claim --base <B> --diff-file some.diff
# post báo cáo thành note: không có --gitlab-url → mock, ghi ra results/mr_notes/
python -m fixassist.ci.gate_mr --repo ... --base <B> --head <G> --post --project grp/app --mr 12
# GitLab thật (token trong env GITLAB_TOKEN, không hard-code)
python -m fixassist.ci.gate_mr --repo ... --project grp/app --mr 12 --gitlab-url https://gitlab.example.com --post
```
Khi nhãn HIGH, báo cáo có mục **"Caller cần rà/sửa"**: `file:line`, lời gọi, và gợi ý cần sửa gì.

Đo precision/recall của Cổng 2 trên mini-claim (ground truth theo `docs/mini_claim_spec.md`):
```bash
git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim
python eval/gate2_eval.py --repo benchmark_repos/mini-claim --out results/gate2_eval.md
```

**Cổng 2 lai (rule + LLM) là mặc định** của `gate_mr` – cần `pip install -e ".[agentic]"` và key LLM (mục `llm`
trong config). Thiếu langchain/config/key thì tự lùi về Cổng 2 rule (in cảnh báo, không chặn CI). Tắt hẳn bằng `--no-llm`.
Rule AST chạy trước; LLM được hỏi khi rule ra HIGH/REVIEW/INCONCLUSIVE (tuỳ chọn cả LOW) để bắt lỗi ngữ nghĩa rule
không thấy (đổi thứ tự tham số, đổi kiểu trả về...) và kiểm chứng nhãn HIGH.
- Nâng nhãn: confidence ≥ `--min-conf` (0.6); ra HIGH phải chỉ đúng `file:line` caller có thật.
- Hạ HIGH: confidence ≥ `--min-conf-down` (0.9) **và** chỉ rõ mọi caller rule đánh HIGH là an toàn; hạ tối đa về REVIEW.
- Các nhãn khác không bị hạ; LLM lỗi → giữ nhãn rule.
```bash
python -m fixassist.ci.gate_mr --repo ... --base <B> --head <G> --config configs/proxy.yaml   # lai, mặc định
python -m fixassist.ci.gate_mr --repo ... --base <B> --head <G> --no-llm                       # chỉ rule
python eval/gate2_eval.py --repo benchmark_repos/mini-claim --llm --config configs/proxy.yaml --consult REVIEW,INCONCLUSIVE,LOW
```

## Cấu trúc & owner
| Đường dẫn | Owner |
|---|---|
| `fixassist/schema.py`, `fixassist/config.py`, `run.py` | #1 Leader |
| `fixassist/agent/` | #3 |
| `fixassist/gate1_bsg/`, `harness/` | #4 |
| `fixassist/gate2_impact/`, `fixassist/ci/` | #5 |
| `eval/`, `tools/`, `benchmark_proxy/` | #6 |
| `prompts/` | #2 |
| `docs/` | #2, #7 |

Xem [CONTRIBUTING.md](CONTRIBUTING.md) để biết quy trình làm việc.
