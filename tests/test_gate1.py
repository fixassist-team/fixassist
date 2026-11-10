from fixassist.gate1_bsg import classify
from fixassist.schema import TestRun


def t(st, ok): return TestRun(state=st, passed=ok, returncode=0 if ok else 1, seconds=0)


def test_roles():
    assert classify(t("B", False), t("S", True)) == "bug_discriminating"
    assert classify(t("B", True), t("S", True)) == "regression_only"
    assert classify(t("B", False), t("S", False)) == "failing"
    assert classify(t("B", False), t("S", True), t("G", False)) == "misleading"


def test_error_when_command_missing():
    bad = TestRun(state="S", passed=False, returncode=127, seconds=0)
    assert classify(t("B", False), bad) == "error"


def test_resolve_python(tmp_path):
    import sys
    from fixassist.gate1_bsg.gate import resolve_python
    assert resolve_python("python") == sys.executable
    venv = tmp_path / "venv"
    exe = venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    exe.parent.mkdir(parents=True)
    exe.write_text("")
    assert resolve_python(str(venv)) == str(exe)          # thư mục venv → interpreter bên trong
    assert resolve_python(str(exe)) == str(exe)           # đường dẫn file giữ nguyên
