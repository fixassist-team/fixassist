"""#24 — Contract `gate1_result` dùng chung cho cả hai engine (procedural và agentic).

Cả hai đường đều trả về `Gate1Result` với đúng bộ field {role, ok, attempts, feedback, runs},
để run.py của hai engine ghi JSON giống nhau và eval/metrics.py đọc chung được.
"""
from dataclasses import asdict, fields

from fixassist.schema import Gate1Result, TestRun, GeneratedCheck
from fixassist.gate1_bsg.gate import classify
from fixassist.validate.fixed import gate1_from_checks

CONTRACT_KEYS = {"runs", "role", "ok", "feedback", "attempts"}


def _procedural_gate1() -> Gate1Result:
    """Dựng Gate1Result đúng như gate1() procedural tạo (FAIL@B, PASS@S → bug_discriminating)."""
    b = TestRun(state="B", passed=False, returncode=1, seconds=0)
    s = TestRun(state="S", passed=True, returncode=0, seconds=0)
    role = classify(b, s)                      # G=None: chạy thật
    return Gate1Result(runs=[b, s], role=role, ok=(role == "bug_discriminating"), feedback="", attempts=1)


def _agentic_gate1() -> Gate1Result:
    """Dựng Gate1Result từ check của validator agent (một repro hợp lệ, bug_discriminating)."""
    c = GeneratedCheck(
        kind="repro", code="def test_x():\n    assert True\n", valid=True, role="bug_discriminating",
        runs=[TestRun(state="B", passed=False, returncode=1, seconds=0),
              TestRun(state="S", passed=True, returncode=0, seconds=0)])
    return gate1_from_checks([c])


def test_contract_keys_match_schema():
    """Bộ field của Gate1Result đúng bằng contract đã công bố cho 2 engine."""
    assert {f.name for f in fields(Gate1Result)} == CONTRACT_KEYS


def test_both_engines_emit_same_gate1_json_shape():
    proc = asdict(_procedural_gate1())
    agen = asdict(_agentic_gate1())
    assert set(proc) == set(agen) == CONTRACT_KEYS           # cùng bộ khoá JSON cấp cao
    for d in (proc, agen):
        assert d["role"] == "bug_discriminating" and d["ok"] is True and d["attempts"] == 1
        assert isinstance(d["runs"], list) and {r["state"] for r in d["runs"]} == {"B", "S"}
        # mỗi run đúng schema TestRun
        assert {k for r in d["runs"] for k in r} == {"state", "passed", "returncode", "seconds", "log_tail"}


def test_metrics_reader_works_on_both_engines():
    """Mô phỏng đúng biểu thức eval/metrics.py đọc trên BugResult JSON của cả hai engine."""
    for g in (_procedural_gate1(), _agentic_gate1()):
        row = {"gate1": asdict(g), "proposed": True}
        # metrics.py: inad = not (gate1 and gate1["ok"]) ; disc = gate1["role"] == "bug_discriminating"
        assert row["gate1"]["ok"] is True
        assert row["gate1"]["role"] == "bug_discriminating"


def test_agentic_without_evidence_is_error_but_same_contract():
    """Không có repro hợp lệ → role 'error', nhưng vẫn đủ bộ field contract (đọc chung không vỡ)."""
    g = gate1_from_checks([])
    d = asdict(g)
    assert set(d) == CONTRACT_KEYS
    assert d["role"] == "error" and d["ok"] is False and d["attempts"] == 1
