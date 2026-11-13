"""Bộ validate CỐ ĐỊNH (code thường, luôn chạy, LLM không bỏ qua được): precheck → Cổng 1 → Cổng 2."""
from __future__ import annotations
import ast, subprocess
from dataclasses import dataclass, field
from pathlib import Path
from ..ci.gate_mr import analyze
from ..config import Config
from ..gate1_bsg.gate import gate1
from ..gate1_bsg.worktree import Worktree
from ..schema import Gate1Result, Gate2Result, GeneratedCheck, TestRun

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


def precheck(cfg: Config, B: str, diff: str) -> Precheck:
    """Patch áp được tại B (thử thêm --recount vì LLM hay đếm sai số dòng hunk) và file .py sau patch compile được."""
    if not diff.strip():
        return Precheck(error="no ```diff block in the answer")
    with Worktree(cfg.repo, B) as wt:
        err = apply_diff(wt, diff)
        if err and not apply_diff(wt, diff, "--recount"):
            err = ""
        if err:
            return Precheck(error="git apply failed: " + err[-600:])
        canon = _git(wt, "diff", "--cached", "--binary").stdout.decode("utf-8", errors="replace")
        files = _git(wt, "diff", "--cached", "--name-only", "--diff-filter=AMR").stdout.decode("utf-8").split()
        changed: list[str] = []
        for f in (f for f in files if f.endswith(".py")):
            after = _git(wt, "show", f":{f}").stdout.decode("utf-8", errors="replace")
            try:
                compile(after, f, "exec")
            except SyntaxError as e:
                return Precheck(error=f"syntax error after the patch: {f}:{e.lineno}: {e.msg}")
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


def gate2_for_patch(cfg: Config, B: str, diff: str) -> Gate2Result | None:
    return analyze(cfg.repo, B, diff, cfg.scope_dirs).result
