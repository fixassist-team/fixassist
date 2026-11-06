# Kiến trúc v0
- `BugSpec` (bug.json) → `run.py` tạo worktree tại B → `agent.propose_patch` → `Patch`
- `gate1(B, diff, test)` → chạy test trên B và S (và G khi đánh giá) → `Gate1Result.role`
  - bug_discriminating: FAIL@B, PASS@S (ok) · regression_only: PASS@B · failing: FAIL@S · misleading: FAIL@G
- `gate2(before, after)` → signature diff + caller (AST) → LOW/REVIEW/HIGH/INCONCLUSIVE
- Chấm ẩn: `test_g.py` trên S → `fixed`
- Modes: `no-gate` (đề xuất luôn) · `gate` (chỉ đề xuất khi Cổng 1 ok) · `gate+feedback` (≤3 vòng, trả feedback B cho agent)
- Output: `results/<bug>/<mode>_s<seed>.json|.md` → `eval/metrics.py`
