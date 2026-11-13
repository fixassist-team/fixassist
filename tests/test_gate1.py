import shutil, subprocess, tempfile
from pathlib import Path

import pytest

from fixassist.gate1_bsg import classify, gate1
from fixassist.gate1_bsg import gate as gatemod
from fixassist.gate1_bsg.gate import RC_TIMEOUT, RC_PATCH_FAILED, RC_ENV_ERROR
from fixassist.gate1_bsg.worktree import Worktree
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


def _git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


def test_apply_passes_diff_as_bytes_not_text(monkeypatch):
    """Lõi của fix #14: diff phải được truyền cho `git apply` dạng BYTES, không `text=True`.

    Trên Windows, subprocess ở text mode tự đổi mọi '\\n' → '\\r\\n' trong input trước khi ghi vào
    `git apply`, làm diff (sinh ra theo LF) không khớp blob → "patch does not apply". Test này chốt
    hợp đồng đó một cách xác định trên mọi nền tảng: FAIL trên code cũ (text=True + input chuỗi),
    PASS trên code mới (input=bytes). (Lỗi gốc chỉ tái hiện thật trên Windows vì phụ thuộc os.linesep.)
    """
    import fixassist.gate1_bsg.worktree as wtmod
    calls = []

    class _R:
        returncode = 0
        stderr = b""

    monkeypatch.setattr(wtmod.subprocess, "run", lambda cmd, **kw: (calls.append((cmd, kw)), _R())[1])
    assert Worktree.apply(Path("x"), "diff --git a/m.py b/m.py\n") is True
    apply_call = next((cmd, kw) for cmd, kw in calls if "apply" in cmd)
    _, kw = apply_call
    assert kw.get("text") is not True             # không dùng text mode (nguồn lỗi \n→\r\n trên Windows)
    assert isinstance(kw.get("input"), (bytes, bytearray))   # diff truyền nguyên văn dạng bytes


def test_apply_multiline_diff_patches_worktree_autocrlf(tmp_path):
    """Chức năng end-to-end với core.autocrlf=true (giả lập checkout CRLF kiểu Windows):
    áp diff nhiều dòng rồi kiểm tra working tree đã được vá đúng (qua index + checkout-index)."""
    r = tmp_path / "repo"; r.mkdir()
    _git(r, "init", "-q"); _git(r, "config", "user.email", "t@t"); _git(r, "config", "user.name", "t")
    _git(r, "config", "core.autocrlf", "true")             # working tree checkout dạng CRLF
    v1 = "def f():\n    a = 1\n    b = 2\n    return a + b\n"
    v2 = "def f():\n    a = 10\n    b = 2\n    c = 3\n    return a + b + c\n"
    (r / "m.py").write_text(v1, encoding="utf-8")
    _git(r, "add", "-A"); _git(r, "commit", "-qm", "v1")
    B = _git(r, "rev-parse", "HEAD")
    (r / "m.py").write_text(v2, encoding="utf-8")
    _git(r, "add", "-A"); _git(r, "commit", "-qm", "v2")
    # Giữ newline cuối của diff (unified diff phải kết thúc bằng newline, nếu không git báo "corrupt patch").
    diff = subprocess.run(["git", "-C", str(r), "diff", B, "HEAD"],
                          check=True, capture_output=True, text=True).stdout   # diff LF (B → HEAD)

    with Worktree(r, B) as wt:
        assert Worktree.apply(wt, diff) is True            # áp được
        content = (wt / "m.py").read_text(encoding="utf-8").replace("\r\n", "\n")
        assert "a = 10" in content and "c = 3" in content  # working tree đã thực sự được vá
        # index cũng được cập nhật (fix áp vào index trước) — bằng chứng đã đi qua blob LF chuẩn
        assert _git(wt, "diff", "--cached", "--name-only", "HEAD") == "m.py"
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


# ---- Nhánh G=None cho chạy thật (#24): không có bản sửa gốc → không đánh giá "misleading" ----

def test_classify_without_g_skips_misleading():
    """Khi thiếu G, bộ ba (FAIL@B, PASS@S) phải là bug_discriminating — KHÔNG thể là misleading.
    Các vai còn lại vẫn phân đúng mà không cần G."""
    assert classify(t("B", False), t("S", True)) == "bug_discriminating"   # không có G → không misleading
    assert classify(t("B", False), t("S", True), None) == "bug_discriminating"
    assert classify(t("B", True), t("S", True)) == "regression_only"
    assert classify(t("B", False), t("S", False)) == "failing"
    # Cùng dữ liệu B/S nhưng CÓ G fail → mới là misleading (đối chứng, chứng tỏ G mới mở nhánh này)
    assert classify(t("B", False), t("S", True), t("G", False)) == "misleading"


def test_gate1_without_g_runs_only_b_and_s(fake_env, monkeypatch):
    """gate1 với G=None chỉ chạy B và S (không dựng worktree cho G) và trả bug_discriminating."""
    seen = []

    def rec(cfg, wd, tf, st):
        seen.append(st)
        return TestRun(state=st, passed=(st != "B"), returncode=(1 if st == "B" else 0), seconds=0)

    monkeypatch.setattr(gatemod, "run_tests", rec)
    r = gate1(_cfg(), "repo", "B", "diff", "code", G=None)      # chạy thật: không có G
    assert seen == ["B", "S"]                                   # KHÔNG chạy state G
    assert [run.state for run in r.runs] == ["B", "S"]
    assert r.role == "bug_discriminating" and r.ok


def test_gate1_with_g_detects_misleading(fake_env, monkeypatch):
    """Đối chứng: khi CÓ G và test FAIL@G, gate1 phát hiện 'misleading' (nhánh G vẫn hoạt động)."""
    def rec(cfg, wd, tf, st):
        # FAIL@B, PASS@S, FAIL@G
        passed = st == "S"
        return TestRun(state=st, passed=passed, returncode=(0 if passed else 1), seconds=0)

    monkeypatch.setattr(gatemod, "run_tests", rec)
    r = gate1(_cfg(), "repo", "B", "diff", "code", G="Gsha")
    assert [run.state for run in r.runs] == ["B", "S", "G"]
    assert r.role == "misleading" and not r.ok
