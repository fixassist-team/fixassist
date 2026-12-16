"""Mode agentic end-to-end với fixer/validator giả (không gọi LLM): git, pytest, Cổng 1/2 chạy thật."""
import pytest

pytest.importorskip("langgraph")
from dataclasses import replace  # noqa: E402
from fixassist.agentic.graph import run_agentic  # noqa: E402
from fixassist.schema import Gate2Result, GeneratedCheck, Patch  # noqa: E402
from test_validate import FIX, PRESERVE, REPRO, WEAK, cfg  # noqa: E402

NOOP = ("return int(float(s))", "return int(float(s.strip()))")                 # không sửa được lỗi
BREAK = ("return int(float(s))", "return int(s.replace('.', '')) if '.' in s else 0")   # sửa lỗi nhưng phá hành vi cũ


def run(toy, diffs, checks, attempts=3, gated=True, gate2_fn=None, gate2_feedback=True):
    feedbacks, validator_calls = [], []

    def fixer(c, b, wd, feedback, attempt):
        feedbacks.append(feedback)
        return Patch(bug_id=b.id, diff=diffs[attempt - 1], test_code="", tokens=10)

    def validator(c, b, wd, diff, changed):
        validator_calls.append(changed)
        return [GeneratedCheck(kind, code) for kind, code in checks], 5, 2

    c = cfg(toy, attempts)
    if not gate2_feedback:
        c = replace(c, gate2_feedback=False)
    s = run_agentic(c, toy.bug(), toy.path, fixer=fixer, validator=validator, gated=gated, gate2_fn=gate2_fn)
    return s, feedbacks, validator_calls


def _fake_gate2(labels):
    """gate2_fn giả: trả nhãn theo thứ tự mỗi lần gọi (điều khiển vòng feedback mà không cần LLM)."""
    seq = iter(labels)

    def fn(B, diff):
        lab = next(seq)
        return Gate2Result(label=lab, items=[], reasons=([f"{lab}: demo caller gãy"] if lab != "LOW" else []))
    return fn


def test_gate2_high_loops_back_to_fixer(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX), toy.diff(*FIX)], [("repro", REPRO), ("preserve", PRESERVE)],
                     gate2_fn=_fake_gate2(["HIGH", "LOW"]))
    assert s["attempt"] == 2                                   # HIGH lần 1 → quay lại fixer
    assert s["gate2"].label == "LOW" and s["proposed"]
    assert "Gate 2" in fbs[1] and "HIGH" in fbs[1]             # feedback Cổng 2 được bơm vào fixer


def test_gate2_inconclusive_also_loops(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX), toy.diff(*FIX)], [("repro", REPRO), ("preserve", PRESERVE)],
                     gate2_fn=_fake_gate2(["INCONCLUSIVE", "LOW"]))
    assert s["attempt"] == 2 and s["gate2"].label == "LOW"


def test_gate2_feedback_off_no_gate2_node(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX)], [("repro", REPRO), ("preserve", PRESERVE)],
                     gate2_fn=_fake_gate2(["HIGH"]), gate2_feedback=False)
    assert s["attempt"] == 1 and "gate2" not in s and s["proposed"]   # cờ tắt → không có vòng Cổng 2


def test_gate2_high_until_last_attempt_still_proposed(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX), toy.diff(*FIX)], [("repro", REPRO), ("preserve", PRESERVE)],
                     attempts=2, gate2_fn=_fake_gate2(["HIGH", "HIGH"]))
    assert s["attempt"] == 2 and s["gate2"].label == "HIGH" and s["proposed"]   # hết lượt vẫn đề xuất, để người review


def test_good_fix_is_proposed(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX)], [("repro", REPRO), ("preserve", PRESERVE)])
    assert s["proposed"] and s["attempt"] == 1 and vc == [["parse_money"]]
    assert s["gate1"].role == "bug_discriminating" and [r.state for r in s["gate1"].runs] == ["B", "S"]
    assert [c.role for c in s["checks"]] == ["bug_discriminating", "preserved"]
    assert s["patch"].tokens == 15 and s["patch"].tool_calls == 2               # fixer + validator


def test_wrong_fix_gets_feedback_and_checks_are_reused(toy):
    s, fbs, vc = run(toy, [toy.diff(*NOOP), toy.diff(*FIX)], [("repro", REPRO)])
    assert s["proposed"] and s["attempt"] == 2
    assert "still FAILS" in fbs[1] and REPRO in fbs[1] and len(vc) == 1           # validator chỉ chạy 1 lần
    assert s["patch"].tokens == 25                                              # cộng dồn 2 vòng fixer + validator


def test_regression_blocks_proposal(toy):
    s, fbs, vc = run(toy, [toy.diff(*BREAK)], [("repro", REPRO), ("preserve", PRESERVE)], attempts=1)
    assert s["gate1"].ok and not s["proposed"]
    assert s["checks"][1].role == "regressed" and "breaks existing behavior" in s["feedback"]


def test_weak_repro_is_not_evidence(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX)], [("repro", WEAK)], attempts=1)
    assert s["checks"][0].valid is False and not s["gate1"].ok and not s["proposed"]


def test_unusable_diff_goes_back_to_fixer(toy):
    s, fbs, vc = run(toy, ["không phải diff", toy.diff(*FIX)], [("repro", REPRO)])
    assert s["proposed"] and s["attempt"] == 2 and "Patch not usable" in fbs[1]


def test_unusable_diff_on_last_attempt_ends(toy):
    s, fbs, vc = run(toy, [""], [("repro", REPRO)], attempts=1)
    assert not s["proposed"] and s["precheck_error"] and vc == []


def test_no_gate_stops_after_validator(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX)], [("repro", REPRO)], gated=False)
    assert len(vc) == 1 and "gate1" not in s and s["checks"][0].valid and s["checks"][0].role == ""


# ── Hồi quy lỗi floor diff thô (đánh giá lần 2, ý 1): sàn phải là diff ĐÃ qua precheck ──
import re  # noqa: E402
from fixassist.gate1_bsg import Worktree  # noqa: E402


def _miscount(d):
    """Diff kiểu LLM: sai số dòng ở header hunk. git apply thường bỏ qua, nhưng khi
    có ngữ cảnh phía sau thì áp cụt/hỏng; precheck (--recount/rebuild) sửa được."""
    return re.sub(r"@@ -(\d+),(\d+) \+(\d+),(\d+) @@",
                  lambda m: f"@@ -{m[1]},{int(m[2])+2} +{m[3]},{int(m[4])+2} @@", d, count=1)


def _applies(toy, diff):
    with Worktree(str(toy.path), toy.B) as wt:
        return Worktree.apply(wt, diff)


def test_no_gate_floor_is_prechecked_diff(toy):
    """no-gate agentic phải trả diff ĐÃ chuẩn hoá (áp được), không phải diff thô.
    Lỗi cũ: floor lưu diff thô ở n_fixer → revert về nó → test ẩn (Worktree.apply) fail → 'không sửa'."""
    raw = _miscount(toy.diff(*FIX))
    s, _, _ = run(toy, [raw], [("repro", REPRO), ("preserve", PRESERVE)], attempts=1, gated=False)
    assert _applies(toy, s["patch"].diff), "bản vá no-gate không áp được → bị chấm sai là 'không sửa'"


def test_gate_rejected_floor_is_prechecked_diff(toy):
    """Khi Cổng 1 từ chối (repro yếu), revert về sàn vẫn phải là diff chuẩn, áp được."""
    raw = _miscount(toy.diff(*FIX))
    s, _, _ = run(toy, [raw], [("repro", WEAK)], attempts=1, gated=True)
    assert not s["proposed"] and _applies(toy, s["patch"].diff)
