from __future__ import annotations
import re, shlex, subprocess, sys, time
from pathlib import Path
from ..config import Config
from ..schema import Gate1Result, TestRun
from .worktree import Worktree


def resolve_python(python: str) -> str:
    """cfg.python → đường dẫn interpreter tuyệt đối.
    "python"/"python3" → interpreter đang chạy FixAssist; thư mục venv → Scripts/python.exe hoặc bin/python;
    đường dẫn tương đối tính từ thư mục hiện tại (gốc repo fixassist)."""
    if python in ("python", "python3"):
        return sys.executable
    p = Path(python).resolve()
    if p.is_dir():
        for cand in (p / "Scripts" / "python.exe", p / "bin" / "python"):
            if cand.exists():
                return str(cand)
    return str(p)


def run_tests(cfg: Config, workdir: Path, test_files: list[str], state: str) -> TestRun:
    cmd = cfg.test_cmd.format(tests=" ".join(shlex.quote(t) for t in test_files))
    # `python ...` → interpreter của cfg.python (mặc định: venv đang chạy). Windows: cmd.exe không hiểu nháy đơn
    # của shlex.quote, và path có '\' nên phải thay bằng hàm (không phải chuỗi template của re.sub)
    py = resolve_python(cfg.python)
    exe = subprocess.list2cmdline([py]) if sys.platform == "win32" else shlex.quote(py)
    cmd = re.sub(r"^python3?(?=\s)", lambda _: exe, cmd)
    t0 = time.time()
    try:
        r = subprocess.run(cmd, shell=True, cwd=workdir, capture_output=True, text=True, timeout=cfg.timeout)
        rc, out = r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        rc, out = 124, "TIMEOUT"
    return TestRun(state=state, passed=(rc == 0), returncode=rc, seconds=round(time.time() - t0, 2),
                   log_tail=out[-1500:])


def classify(b: TestRun, s: TestRun, g: TestRun | None = None) -> str:
    """Phân vai bằng chứng của test do agent viết."""
    # 124 timeout · 126/127 không chạy được lệnh · pytest 3/4/5 = lỗi nội bộ/usage/không có test
    if {b.returncode, s.returncode} & {124, 126, 127} or s.returncode in (3, 4, 5):
        return "error"
    if not s.passed:
        return "failing"
    if b.passed:
        return "regression_only"          # pass cả trên code lỗi → không phân biệt được bug
    if g is not None and not g.passed:
        return "misleading"               # fail@B, pass@S nhưng FAIL trên bản sửa thật
    return "bug_discriminating"


def gate1(cfg: Config, repo: str, B: str, diff: str, test_code: str, G: str | None = None,
          test_name: str = "test_fixassist_agent.py") -> Gate1Result:
    runs: dict[str, TestRun] = {}
    for state, commit, patch in (("B", B, None), ("S", B, diff)) + ((("G", G, None),) if G else ()):
        with Worktree(repo, commit) as wt:
            if patch is not None and not Worktree.apply(wt, patch):
                runs[state] = TestRun(state=state, passed=False, returncode=-1, seconds=0, log_tail="PATCH_APPLY_FAILED")
                continue
            (wt / test_name).write_text(test_code)
            runs[state] = run_tests(cfg, wt, [test_name], state)
    role = classify(runs["B"], runs["S"], runs.get("G"))
    ok = role == "bug_discriminating"
    fb = ""
    if role == "regression_only":
        fb = "Test của bạn cũng PASS trên code lỗi ban đầu, nên không chứng minh được lỗi đã được sửa. Hãy viết test FAIL trên code hiện tại."
    elif role == "failing":
        fb = "Test vẫn FAIL sau khi áp patch:\n" + runs["S"].log_tail[-800:]
    return Gate1Result(runs=list(runs.values()), role=role, ok=ok, feedback=fb)
