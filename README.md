# FixAssist – LLM Fix Assistant có cổng kiểm chứng

Đồ án môn học (Đề tài 4 – Chương 12), ứng dụng vào quy trình xử lý bug & code review tại GreenNode.

```
Bug ticket ─► Engine sinh patch ─► precheck ─► Cổng 1: BSG evidence ─► Cổng 2: repo impact ─► Comment MR ─► Reviewer quyết định
              (agentic | procedural)            │ test FAIL trên B, PASS trên S?
                     ▲                          │
                     └──────── feedback ────────┘  (tối đa 3 vòng)
```
- **Nguyên tắc**: LLM chỉ sinh diff và sinh test/check; harness chạy, chấm và quyết định. LLM không tự báo PASS/FAIL.
- **Cổng 1** (arXiv 2607.28871): test tái hiện phải FAIL trên code lỗi (B) và PASS sau patch (S = B + patch).
- **Cổng 2** (arXiv 2610.24790): thay đổi signature/contract + caller bị ảnh hưởng → LOW / REVIEW / HIGH.
- **Thiết kế** (arXiv 2506.23749): không fine-tune; nhóm thống nhất dùng engine **agentic**, giữ **procedural** làm baseline.

## Hai engine sinh patch, một harness
`run.py --engine {agentic|procedural}` (mặc định `agentic`): cả hai chạy qua cùng precheck, Cổng 1 (`gate1_bsg.gate1`), Cổng 2 và chấm ẩn `test_g`.

**agentic** (`fixassist/agentic/`, LangGraph + LangChain) – mặc định của nhóm
```
fixer ─► precheck ─► validator ─► run_checks ─► gate1 ─► decide ─► END
  ▲      [cố định]   (sinh check)  [chạy B/S]   [chung]      │
  └──── feedback: diff không áp được / repro vẫn FAIL / check preserve bị phá ◄┘
```
- **fixer agent**: chỉ nhận issue + tên file gợi ý, tự đọc repo bằng tool chỉ-đọc (`read_file`, `grep`, `list_files`, `find_callers`), trả về diff. Prompt `prompts/fixer_v2.txt`.
- **validator agent**: độc lập với fixer, viết check pytest `repro` / `preserve` / `caller`; chỉ được chạy thử trên B (`run_on_base`), nộp qua `propose_check`. Prompt `prompts/validator_v1.txt`.
- **Bộ validate cố định** (`fixassist/validate/`): precheck (áp được, compile được), hợp đồng tại B (repro FAIL, preserve/caller PASS), chạy check trên S, Cổng 1.
- Graph bên ngoài là routing tất định; phần "agent" là vòng ReAct bên trong fixer và validator.

**procedural** (`fixassist/agent/repair.py`) – baseline
- Mỗi vòng 1 lần gọi LLM, prompt chứa sẵn mã nguồn các file gợi ý (`prompts/repair_v1.txt`), trả về 1 diff + 1 test repro.

**Mode** (áp dụng cho cả hai engine): `no-gate` (1 vòng, không cổng) · `gate` (1 vòng + Cổng 1) · `gate+feedback` (tối đa 3 vòng).

## Bắt đầu nhanh
```bash
python3.10 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,agentic]"
pytest -q
python benchmark_proxy/toy/make_toy.py       # tạo repo đồ chơi + 3 bug mẫu (chạy được ngay, không cần chờ ai)
cp .env.example .env                         # điền FIXASSIST_LLM_KEY; không commit .env. Xem docs/llm_providers.md
set -a && source .env && set +a              # BASE_URL / MODEL để trống → mặc định trong configs/proxy.yaml
python harness/validate_bug.py --config configs/proxy.yaml benchmark_proxy/bugs/*
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback
python run.py --config configs/proxy.yaml --bug toy_001 --engine procedural --mode gate+feedback
python eval/metrics.py results/
```
- `-v` / `-vv`: log từng bước của agent (tool call, kết quả tool).
- Kết quả: `results/<bug>/<engine>_<mode>_s<seed>.json` (patch, gate1, gate2, fixed, proposed, tokens, tool_calls, seconds).

## So sánh engine
```bash
WORKERS=4 bash run_compare.sh                # 2 engine × 3 mode trên mini-claim (5 bug) + BugsInPy youtube-dl (12 bug)
ENGINES=agentic SEEDS=3 bash run_compare.sh  # chỉ agentic, 3 seed; job đã có kết quả thì bỏ qua
```
Bảng tổng hợp: `results_compare/{mini_claim,bugsinpy}.csv` (fix_rate, proposed_rate, bug_discriminating_rate, avg_tokens, avg_tool_calls, avg_seconds).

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
| Đường dẫn | Nội dung | Owner |
|---|---|---|
| `fixassist/schema.py`, `fixassist/config.py`, `run.py` | schema JSON, config, harness `--engine` | #1 Leader |
| `fixassist/agentic/` | engine agentic: graph, fixer, validator, tool | #1 Leader |
| `fixassist/validate/` | bộ validate cố định (precheck, hợp đồng B/S của check) | #1 Leader |
| `fixassist/agent/` | engine procedural (baseline) | #3 |
| `fixassist/gate1_bsg/`, `harness/` | Cổng 1, worktree B/S/G | #4 |
| `fixassist/gate2_impact/`, `fixassist/ci/` | Cổng 2, comment MR | #5 |
| `eval/`, `tools/`, `benchmark_proxy/`, `run_compare.sh` | metric, benchmark, so sánh engine | #6 |
| `prompts/` | prompt fixer / validator / repair | #2 |
| `docs/` | tài liệu | #2, #7 |

Xem [CONTRIBUTING.md](CONTRIBUTING.md) để biết quy trình làm việc.

## Hồ sơ quy trình và kiểm thử (issue #27)

Xem [bộ tài liệu chương 3](docs/README.md): BPMN as-is/to-be (draw.io, SVG và PNG), test plan và bản nháp chương 3.

## Cấu trúc kho nộp môn (IT5440 – Đề tài 04-TT, Nhóm M8)

Kho này đồng thời là mã nguồn đồ án và nơi nộp tài liệu môn học. Bố cục theo hướng dẫn của giảng viên:

| Thư mục | Nội dung |
|---|---|
| **`Code`** | Mã nguồn FixAssist **nằm ở gốc kho** (`fixassist/`, `prompts/`, `eval/`, `harness/`, `run.py`…). Toàn bộ kho chính là phần Code. |
| **`Reference/`** | Tài liệu tham khảo (PDF) nhóm đã nghiên cứu: 3 bài arXiv nền tảng cho thiết kế hai cổng. |
| **`Paper/`** | Báo cáo tiểu luận (LaTeX nguồn + `main.pdf`), hướng tới bản đủ để nộp arXiv. |
| **`Presentation/`** | Các bản trình bày theo tuần (`Nhóm_M8_week1..4.pdf`). |

**Reference – tài liệu tham khảo chính**
- `2506.23749` – Survey LLM Program Repair (định hướng thiết kế: không fine-tune).
- `2607.28871` – Validation Evidence, BSG-VA (cơ sở **Cổng 1**: test FAIL@B, PASS@S).
- `2610.24790` – Refactorings Ripple / phân tích tác động (cơ sở **Cổng 2**).

Thành viên Nhóm M8 xem slide tiêu đề trong `Presentation/`.
