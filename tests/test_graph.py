"""Mode agentic end-to-end với fixer/validator giả (không gọi LLM): git, pytest, Cổng 1/2 chạy thật."""
import pytest

pytest.importorskip("langgraph")
from fixassist.agentic.graph import run_agentic  # noqa: E402
from fixassist.schema import BugSpec, GeneratedCheck, Patch  # noqa: E402
from test_validate import FIX, PRESERVE, REPRO, WEAK, cfg  # noqa: E402

NOOP = ("return int(float(s))", "return int(float(s.strip()))")                 # không sửa được lỗi
BREAK = ("return int(float(s))", "return int(s.replace('.', '')) if '.' in s else 0")   # sửa lỗi nhưng phá hành vi cũ


def bug(toy):
    return BugSpec(id="t1", repo="toy", B=toy.B, G=toy.B, files=["m/calc.py"], issue_text="'1.234.567' đọc sai")


def run(toy, diffs, checks, attempts=3):
    feedbacks, validator_calls = [], []

    def fixer(c, b, wd, feedback, attempt):
        feedbacks.append(feedback)
        return Patch(bug_id=b.id, diff=diffs[attempt - 1], test_code="", tokens=10)

    def validator(c, b, wd, diff, changed):
        validator_calls.append(changed)
        return [GeneratedCheck(kind, code) for kind, code in checks], 5

    s = run_agentic(cfg(toy, attempts), bug(toy), toy.path, fixer=fixer, validator=validator)
    return s, feedbacks, validator_calls


def test_good_fix_is_proposed(toy):
    s, fbs, vc = run(toy, [toy.diff(*FIX)], [("repro", REPRO), ("preserve", PRESERVE)])
    assert s["proposed"] and s["attempt"] == 1 and vc == [["parse_money"]]
    assert s["gate1"].role == "bug_discriminating" and s["gate2"].label == "LOW"
    assert [c.role for c in s["checks"]] == ["bug_discriminating", "preserved"]
    assert s["patch"].tokens == 15                                              # fixer + validator


def test_wrong_fix_gets_feedback_and_checks_are_reused(toy):
    s, fbs, vc = run(toy, [toy.diff(*NOOP), toy.diff(*FIX)], [("repro", REPRO)])
    assert s["proposed"] and s["attempt"] == 2
    assert "still FAILS" in fbs[1] and len(vc) == 1                               # validator chỉ chạy 1 lần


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
