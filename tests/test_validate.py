from fixassist.config import Config
from fixassist.schema import GeneratedCheck
from fixassist.validate.fixed import changed_functions, gate1_for_checks, precheck
from fixassist.validate.generated import judge_base, judge_patch, lint_check, run_at

REPRO = "from m.calc import parse_money\n\ndef test_r():\n    assert parse_money('1.234.567') == 1234567\n"
PRESERVE = "from m.calc import parse_money\n\ndef test_p():\n    assert parse_money(' 42 ') == 42\n"
WEAK = "from m.calc import parse_money\n\ndef test_w():\n    assert parse_money('5') == 5\n"
FIX = ("return int(float(s))", "return int(s.replace('.', ''))")


def cfg(toy, attempts=3):
    return Config(repo=str(toy.path), test_cmd="python -m pytest -q -p no:cacheprovider {tests}", bugs_dir="",
                  max_attempts=attempts)


def test_lint_accepts_plain_test_and_raises():
    assert lint_check(REPRO) == ""
    assert lint_check("import pytest\n\ndef test_x():\n    with pytest.raises(ValueError):\n        int('a')\n") == ""


def test_lint_rejects_cheating():
    assert "assert" in lint_check("def test_x():\n    pass\n")
    assert "test_" in lint_check("assert 1\n")
    assert "skip" in lint_check("import pytest\n\n@pytest.mark.skip\ndef test_x():\n    assert 0\n")
    assert "subprocess" in lint_check("import subprocess\n\ndef test_x():\n    assert 1\n")
    assert "writing files" in lint_check("def test_x():\n    open('a.py', 'w')\n    assert 1\n")
    assert "syntax error" in lint_check("def test_x(:\n")


def test_lint_rejects_mocking_patched_function():
    mp = "def test_x(monkeypatch):\n    monkeypatch.setattr('m.calc.parse_money', lambda s: 1)\n    assert 1\n"
    po = "from unittest import mock\nfrom m import calc\n\ndef test_x():\n    with mock.patch.object(calc, 'parse_money'):\n        assert 1\n"
    assert "parse_money" in lint_check(mp, ["parse_money"])
    assert "parse_money" in lint_check(po, ["parse_money"])
    assert lint_check(mp, ["fmt"]) == ""


def test_changed_functions():
    before = "def a():\n    return 1\n\nclass C:\n    def m(self):\n        return 1\n"
    after = "def a():\n    return 1\n\nclass C:\n    def m(self):\n        return 2\n\ndef b():\n    pass\n"
    assert changed_functions(before, after) == ["C.m", "b"]


def test_precheck_ok_and_recount(toy):
    good = toy.diff(*FIX)
    pc = precheck(cfg(toy), toy.B, good)
    assert pc.error == "" and pc.changed == ["parse_money"] and "+    return int(s.replace" in pc.diff
    bad_counts = good.replace("@@ -1,6 +1,6 @@", "@@ -1,9 +1,11 @@")
    assert bad_counts != good
    assert precheck(cfg(toy), toy.B, bad_counts).error == ""


def test_precheck_recount_when_short_hunk_truncates(toy):
    # LLM khai thiếu số dòng: git apply vẫn "thành công" nhưng cắt cụt hunk → lỗi cú pháp; --recount áp đủ
    # hunk ở cuối file (không có ngữ cảnh phía sau): các dòng '+' vượt số khai báo bị coi là rác cuối patch, bỏ qua
    short = ('--- a/m/calc.py\n+++ b/m/calc.py\n@@ -4,4 +4,4 @@\n \n \n def fmt(n: int) -> str:\n'
             '-    return f"{n:,}"\n+    if n < 0:\n+        return "-" + fmt(-n)\n+    return f"{n:,}"\n')
    pc = precheck(cfg(toy), toy.B, short)
    assert pc.error == "" and '+        return "-" + fmt(-n)' in pc.diff


def test_precheck_errors(toy):
    assert "```diff" in precheck(cfg(toy), toy.B, "").error
    assert "git apply" in precheck(cfg(toy), toy.B, "--- a/m/calc.py\n+++ b/m/calc.py\n@@ -1 +1 @@\n-nope\n+x\n").error
    assert "syntax error" in precheck(cfg(toy), toy.B, toy.diff(*FIX[:1], "return int(")).error


def test_checks_contract_and_gate1(toy):
    c = cfg(toy)
    checks = [GeneratedCheck("repro", REPRO), GeneratedCheck("preserve", PRESERVE), GeneratedCheck("repro", WEAK)]
    run_at(c, toy.B, checks)
    for k in checks:
        judge_base(k)
    assert [k.valid for k in checks] == [True, True, False]
    assert "PASSES on the buggy code" in checks[2].reject_reason
    valid = checks[:2]
    run_at(c, toy.B, valid, toy.diff(*FIX))
    for k in valid:
        judge_patch(k)
    assert [k.role for k in valid] == ["bug_discriminating", "preserved"]
    g1 = gate1_for_checks(c, toy.B, toy.diff(*FIX), checks)                     # gate1_bsg.gate1 dùng chung
    assert g1.ok and [r.state for r in g1.runs] == ["B", "S"]


def test_gate1_without_valid_repro(toy):
    g1 = gate1_for_checks(cfg(toy), toy.B, toy.diff(*FIX),
                          [GeneratedCheck("repro", WEAK, valid=False), GeneratedCheck("preserve", PRESERVE, valid=True)])
    assert not g1.ok and "reproduction" in g1.feedback
