from __future__ import annotations
import os, re, shlex, subprocess, sys, time
from pathlib import Path
from ..config import Config
from ..schema import Gate1Result, TestRun
from .worktree import Worktree

# Mã trả về đặc biệt (không phải exit code thật của pytest):
RC_TIMEOUT = 124        # hết giờ (transient — nên retry)
RC_ENV_ERROR = 125      # lỗi dựng worktree / exception môi trường (transient — nên retry)
RC_PATCH_FAILED = -1    # git apply thất bại (xác định — KHÔNG retry)
RC_CMD = (126, 127)     # lệnh không chạy được / không tìm thấy (transient)
PYTEST_INTERNAL = (3, 4, 5)   # pytest: lỗi nội bộ / sai usage / không thu được test

# Mã báo hiệu nên chạy lại (flaky/môi trường), phân biệt với lỗi xác định như patch không apply.
TRANSIENT = {RC_TIMEOUT, RC_ENV_ERROR, *RC_CMD}

# Test do LLM viết (từ issue/message có thể bị chèn lệnh) không được thấy token/key của harness
_SECRET = re.compile(r"TOKEN|SECRET|PASSWORD|PASSWD|API_?KEY|_KEY$|CREDENTIAL", re.I)


def sandbox_env(cfg: Config) -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not (_SECRET.search(k) or k == cfg.llm.api_key_env)}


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
        # Timeout mỗi lần chạy = cfg.timeout; quá giờ → RC_TIMEOUT → classify() trả "error".
        r = subprocess.run(cmd, shell=True, cwd=workdir, capture_output=True, text=True, timeout=cfg.timeout,
                           env=sandbox_env(cfg))
        rc, out = r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        rc, out = RC_TIMEOUT, "TIMEOUT"
    return TestRun(state=state, passed=(rc == 0), returncode=rc, seconds=round(time.time() - t0, 2),
                   log_tail=out[-1500:])


def _codes(b: TestRun, s: TestRun, g: TestRun | None) -> set[int]:
    return {b.returncode, s.returncode} | ({g.returncode} if g is not None else set())


def classify(b: TestRun, s: TestRun, g: TestRun | None = None) -> str:
    """Phân vai bằng chứng của test do agent viết."""
    codes = _codes(b, s, g)
    # Lỗi xác định/môi trường → "error": patch không apply, timeout, lệnh hỏng, pytest lỗi nội bộ.
    if RC_PATCH_FAILED in codes or (codes & TRANSIENT) or s.returncode in PYTEST_INTERNAL:
        return "error"
    if not s.passed:
        return "failing"
    if b.passed:
        return "regression_only"          # pass cả trên code lỗi → không phân biệt được bug
    if g is not None and not g.passed:
        return "misleading"               # fail@B, pass@S nhưng FAIL trên bản sửa thật
    return "bug_discriminating"


def _is_transient(runs: dict[str, TestRun]) -> bool:
    """True nếu kết quả có dấu hiệu flaky/môi trường (timeout, lỗi dựng worktree, lệnh hỏng) → nên chạy lại.
    Patch không apply (RC_PATCH_FAILED) là lỗi xác định nên KHÔNG tính là transient."""
    return any(r.returncode in TRANSIENT for r in runs.values())


def _evaluate(cfg: Config, repo: str, B: str, diff: str, test_code: str, G: str | None,
              test_name: str) -> dict[str, TestRun]:
    """Chạy test trên B, S (=B+patch) và (nếu có) G một lượt. Mỗi state cô lập trong 1 worktree,
    luôn được dọn kể cả khi có exception (context manager + __enter__ tự dọn khi lỗi)."""
    runs: dict[str, TestRun] = {}
    plan = (("B", B, None), ("S", B, diff)) + ((("G", G, None),) if G else ())
    for state, commit, patch in plan:
        try:
            with Worktree(repo, commit) as wt:
                if patch is not None and not Worktree.apply(wt, patch):
                    runs[state] = TestRun(state=state, passed=False, returncode=RC_PATCH_FAILED,
                                          seconds=0, log_tail="PATCH_APPLY_FAILED")
                    continue
                (wt / test_name).write_text(test_code, encoding="utf-8")
                runs[state] = run_tests(cfg, wt, [test_name], state)
        except Exception as e:  # lỗi dựng worktree / IO → coi là lỗi môi trường (transient), không làm sập gate
            runs[state] = TestRun(state=state, passed=False, returncode=RC_ENV_ERROR, seconds=0,
                                  log_tail=f"ENV_ERROR: {e!r}"[-1500:])
    return runs


def _feedback(role: str, runs: dict[str, TestRun], cfg: Config) -> str:
    if role == "regression_only":
        return ("Test của bạn cũng PASS trên code lỗi ban đầu, nên không chứng minh được lỗi đã được sửa. "
                "Hãy viết test FAIL trên code hiện tại.")
    if role == "failing":
        return "Test vẫn FAIL sau khi áp patch:\n" + runs["S"].log_tail[-800:]
    if role == "error":
        codes = _codes(runs["B"], runs["S"], runs.get("G"))
        if RC_PATCH_FAILED in codes:
            return "Patch (diff) không áp được bằng git apply. Kiểm tra lại định dạng/đường dẫn file trong diff."
        if RC_TIMEOUT in codes:
            return f"Chạy test quá thời gian cho phép ({cfg.timeout}s) — timeout."
        return "Lỗi môi trường khi chạy test (xem log):\n" + runs["S"].log_tail[-800:]
    return ""


def gate1(cfg: Config, repo: str, B: str, diff: str, test_code: str, G: str | None = None,
          test_name: str = "test_fixassist_agent.py", retries: int = 3) -> Gate1Result:
    """Cổng 1 ổn định: chạy B/S/G, phân vai bằng chứng. Nếu kết quả có dấu hiệu flaky/timeout
    (lỗi transient), chạy lại tối đa `retries` lần cho tới khi ra kết quả dứt khoát; ghi số lần chạy."""
    attempts = max(1, retries)
    runs: dict[str, TestRun] = {}
    used = 0
    for used in range(1, attempts + 1):
        runs = _evaluate(cfg, repo, B, diff, test_code, G, test_name)
        if not _is_transient(runs):     # kết quả dứt khoát (kể cả patch không apply) → dừng
            break
        # còn transient và chưa hết lượt → chạy lại
    role = classify(runs["B"], runs["S"], runs.get("G"))
    ok = role == "bug_discriminating"
    return Gate1Result(runs=list(runs.values()), role=role, ok=ok,
                       feedback=_feedback(role, runs, cfg), attempts=used)
