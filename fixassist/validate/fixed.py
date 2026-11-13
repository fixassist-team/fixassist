"""Bộ validate CỐ ĐỊNH (code thường, luôn chạy, LLM không bỏ qua được): precheck → Cổng 1.
Cổng 1 gọi đúng `gate1_bsg.gate1` như engine procedural; Cổng 2 + test_g chạy chung trong run.py."""
from __future__ import annotations
import ast, subprocess
from dataclasses import dataclass, field
from pathlib import Path
from ..config import Config
from ..gate1_bsg.gate import gate1
from ..gate1_bsg.worktree import Worktree
from ..schema import Gate1Result, GeneratedCheck, TestRun

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _git(wt: Path, *args: str, data: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(wt), *args], input=data, capture_output=True)


def apply_diff(wt: Path, diff: str, *flags: str) -> str:
    """Áp diff vào index rồi đồng bộ working tree; trả lỗi ("" nếu ok).
    Áp vào index (blob LF) thay vì working tree → không vỡ khi core.autocrlf=true (cùng cách ci/gate_mr.py)."""
    r = _git(wt, "apply", "--cached", "--whitespace=nowarn", *flags, "-", data=diff.encode("utf-8"))
    if r.returncode != 0:
        return r.stderr.decode("utf-8", errors="replace").strip()
    _git(wt, "checkout-index", "-f", "-a")
    return ""


def changed_functions(before: str, after: str) -> list[str]:
    """Hàm/method (tên `f` hoặc `Cls.m`) có thân thay đổi hoặc mới thêm giữa 2 phiên bản."""
    def defs(src: str) -> dict[str, str]:
        out: dict[str, str] = {}
        try:
            tree = ast.parse(src)
        except SyntaxError:
            return out
        for node in tree.body:
            if isinstance(node, _FUNCS):
                out[node.name] = ast.dump(node)
            elif isinstance(node, ast.ClassDef):
                out.update({f"{node.name}.{m.name}": ast.dump(m) for m in node.body if isinstance(m, _FUNCS)})
        return out
    b, a = defs(before), defs(after)
    return [k for k in a if b.get(k) != a[k]]


@dataclass
class Precheck:
    diff: str = ""                                      # diff chuẩn (git diff --cached), `git apply` thường áp được
    error: str = ""
    changed: list[str] = field(default_factory=list)    # hàm bị patch sửa → check sinh ra không được mock


def _syntax_error(wt: Path) -> str:
    """Lỗi cú pháp đầu tiên trong các file .py đã sửa ở index ("" nếu không có)."""
    files = _git(wt, "diff", "--cached", "--name-only", "--diff-filter=AMR").stdout.decode("utf-8").split()
    for f in (f for f in files if f.endswith(".py")):
        try:
            compile(_git(wt, "show", f":{f}").stdout.decode("utf-8", errors="replace"), f, "exec")
        except SyntaxError as e:
            return f"syntax error after the patch: {f}:{e.lineno}: {e.msg}"
    return ""


def precheck(cfg: Config, B: str, diff: str) -> Precheck:
    """Patch áp được tại B và file .py sau patch compile được. Thử lại với --recount vì LLM hay đếm sai số dòng hunk:
    sai số dòng có thể làm `git apply` báo lỗi, hoặc báo thành công nhưng cắt cụt hunk → lỗi cú pháp."""
    if not diff.strip():
        return Precheck(error="no ```diff block in the answer")
    with Worktree(cfg.repo, B) as wt:
        err = apply_diff(wt, diff) or _syntax_error(wt)
        if err:
            _git(wt, "reset", "-q", "--hard")
            if not apply_diff(wt, diff, "--recount") and not _syntax_error(wt):
                err = ""
        if err:
            return Precheck(error=err[-600:] if err.startswith("syntax error") else "git apply failed: " + err[-600:])
        canon = _git(wt, "diff", "--cached", "--binary").stdout.decode("utf-8", errors="replace")
        files = _git(wt, "diff", "--cached", "--name-only", "--diff-filter=AMR").stdout.decode("utf-8").split()
        changed: list[str] = []
        for f in (f for f in files if f.endswith(".py")):
            after = _git(wt, "show", f":{f}").stdout.decode("utf-8", errors="replace")
            before = _git(wt, "show", f"HEAD:{f}")
            changed += changed_functions(before.stdout.decode("utf-8", errors="replace") if before.returncode == 0
                                         else "", after)
        return Precheck(diff=canon, changed=sorted(set(changed)))


def check_run(c: GeneratedCheck, state: str) -> TestRun | None:
    return next((r for r in c.runs if r.state == state), None)


def best_repro(checks: list[GeneratedCheck]) -> GeneratedCheck | None:
    """Test repro làm bằng chứng: ưu tiên check đã FAIL@B và PASS@S, không có thì check repro hợp lệ đầu tiên."""
    repro = [c for c in checks if c.kind == "repro" and c.valid]
    return next((c for c in repro if c.role == "bug_discriminating"), repro[0] if repro else None)


def gate1_for_checks(cfg: Config, B: str, diff: str, checks: list[GeneratedCheck]) -> Gate1Result:
    """Cổng 1 dùng chung với engine procedural (`gate1_bsg.gate1`), chạy trên test repro tốt nhất."""
    c = best_repro(checks)
    if c is None:
        return Gate1Result(runs=[], role="error", ok=False,
                           feedback="No valid reproduction test yet (it must FAIL on the buggy code), so there is no evidence.")
    return gate1(cfg, cfg.repo, B, diff, c.code)
