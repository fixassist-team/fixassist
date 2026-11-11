import subprocess
from pathlib import Path

from fixassist.gate1_bsg import classify
from fixassist.gate1_bsg.worktree import Worktree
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
