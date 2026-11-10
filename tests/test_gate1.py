import shutil, tempfile
from pathlib import Path

import pytest

from fixassist.gate1_bsg import classify, gate1
from fixassist.gate1_bsg import gate as gatemod
from fixassist.gate1_bsg.gate import RC_TIMEOUT, RC_PATCH_FAILED, RC_ENV_ERROR
from fixassist.config import Config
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


def test_timeout_and_patchfail_classify_as_error():
    timeout = TestRun(state="S", passed=False, returncode=RC_TIMEOUT, seconds=0)
    assert classify(t("B", False), timeout) == "error"
    patchfail = TestRun(state="S", passed=False, returncode=RC_PATCH_FAILED, seconds=0)
    assert classify(t("B", False), patchfail) == "error"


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


# ---- Hạ tầng giả lập cho gate1 (không cần git): worktree = thư mục tạm, run_tests bị thay thế ----

def _cfg() -> Config:
    return Config(repo="x", test_cmd="python {tests}", bugs_dir="y", timeout=5)


class _FakeWT:
    """Thay cho Worktree: __enter__ trả thư mục tạm thật (để ghi test file), __exit__ luôn dọn.
    Ghi lại các path đã tạo để kiểm tra việc dọn dẹp."""
    apply_ok = True
    enter_raises = False
    created: list[Path] = []

    def __init__(self, repo, commit):
        self.path = None

    def __enter__(self):
        if _FakeWT.enter_raises:
            raise RuntimeError("git worktree add failed (giả lập)")
        self.path = Path(tempfile.mkdtemp(prefix="fake_wt_"))
        _FakeWT.created.append(self.path)
        return self.path

    def __exit__(self, *exc):
        if self.path:
            shutil.rmtree(self.path, ignore_errors=True)

    @staticmethod
    def apply(path, diff):
        return _FakeWT.apply_ok


@pytest.fixture
def fake_env(monkeypatch):
    _FakeWT.apply_ok = True
    _FakeWT.enter_raises = False
    _FakeWT.created = []
    monkeypatch.setattr(gatemod, "Worktree", _FakeWT)
    return _FakeWT


def test_timeout_exhausts_retries_and_returns_error(fake_env, monkeypatch):
    """Mọi lần chạy đều timeout → role 'error', chạy lại đủ số lần cho phép."""
    monkeypatch.setattr(gatemod, "run_tests",
                        lambda cfg, wd, tf, st: TestRun(state=st, passed=False, returncode=RC_TIMEOUT, seconds=0))
    r = gate1(_cfg(), "repo", "B", "diff", "code", retries=3)
    assert r.role == "error" and not r.ok
    assert r.attempts == 3                       # đã retry tới hết hạn mức
    assert "timeout" in r.feedback.lower()


def test_flaky_retries_until_stable(fake_env, monkeypatch):
    """Lần chạy đầu bị timeout ở S (flaky), lần sau ổn định → bug_discriminating, ghi 2 lần chạy."""
    attempt = {"i": 0}

    def flaky(cfg, wd, tf, st):
        if st == "B":
            attempt["i"] += 1
            return TestRun(state="B", passed=False, returncode=1, seconds=0)   # FAIL@B
        if attempt["i"] == 1:                     # lần 1: S timeout → transient → retry
            return TestRun(state="S", passed=False, returncode=RC_TIMEOUT, seconds=0)
        return TestRun(state="S", passed=True, returncode=0, seconds=0)        # lần 2: PASS@S

    monkeypatch.setattr(gatemod, "run_tests", flaky)
    r = gate1(_cfg(), "repo", "B", "diff", "code", retries=3)
    assert r.role == "bug_discriminating" and r.ok
    assert r.attempts == 2                        # ghi số lần đã chạy lại


def test_patch_not_applied_is_error_without_retry(fake_env, monkeypatch):
    """git apply thất bại là lỗi xác định → 'error' và KHÔNG chạy lại (chỉ 1 lần)."""
    _FakeWT.apply_ok = False
    monkeypatch.setattr(gatemod, "run_tests",
                        lambda cfg, wd, tf, st: TestRun(state=st, passed=False, returncode=1, seconds=0))
    r = gate1(_cfg(), "repo", "B", "diff", "code", retries=3)
    assert r.role == "error" and not r.ok
    assert r.attempts == 1                        # không retry vì lỗi xác định
    assert "apply" in r.feedback.lower()


def test_worktree_exception_becomes_error_and_cleans_up(fake_env, monkeypatch):
    """Dựng worktree ném exception → chuyển thành lỗi môi trường (transient), gate không sập."""
    _FakeWT.enter_raises = True
    monkeypatch.setattr(gatemod, "run_tests",
                        lambda cfg, wd, tf, st: TestRun(state=st, passed=True, returncode=0, seconds=0))
    r = gate1(_cfg(), "repo", "B", "diff", "code", retries=2)
    assert r.role == "error" and not r.ok
    assert all(run.returncode == RC_ENV_ERROR for run in r.runs)
    assert r.attempts == 2                        # ENV_ERROR là transient → có retry


def test_successful_run_records_single_attempt(fake_env, monkeypatch):
    """Kết quả dứt khoát ngay lần đầu → attempts == 1, không chạy lại thừa."""
    def good(cfg, wd, tf, st):
        return TestRun(state=st, passed=(st != "B"), returncode=(1 if st == "B" else 0), seconds=0)
    monkeypatch.setattr(gatemod, "run_tests", good)
    r = gate1(_cfg(), "repo", "B", "diff", "code", retries=3)
    assert r.role == "bug_discriminating" and r.ok and r.attempts == 1
