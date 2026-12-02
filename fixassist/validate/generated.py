"""Bộ validate DO LLM SINH: lint chống gian lận, chạy từng check tại B và S, chấm theo hợp đồng của kind.
Hợp đồng tại B không phụ thuộc patch → check hợp lệ được dùng lại qua các vòng sửa."""
from __future__ import annotations
import ast, uuid
from pathlib import Path
from ..config import Config
from ..gate1_bsg.gate import classify, run_tests
from ..gate1_bsg.worktree import Worktree
from ..schema import GeneratedCheck, TestRun
from .fixed import apply_diff, check_run

KINDS = ("repro", "preserve", "caller", "generalize")
DISCRIMINATING = ("repro", "generalize")   # check phải FAIL@B và PASS@S; chấm chung bằng classify (B/S)
BANNED_IMPORTS = {"subprocess", "socket", "requests", "httpx", "urllib", "shutil", "multiprocessing", "ctypes"}
BANNED_CALLS = {"os.system", "os.popen", "os.remove", "os.unlink", "os.rmdir", "eval", "exec", "__import__"}
SKIP_ATTRS = {"skip", "skipif", "xfail", "importorskip"}
MOCK_CALLS = {"patch", "object", "setattr"}         # mock.patch, mock.patch.object, monkeypatch.setattr, setattr


def _dotted(e: ast.expr) -> str:
    parts = []
    while isinstance(e, ast.Attribute):
        parts.append(e.attr)
        e = e.value
    return ".".join(reversed(parts + [e.id])) if isinstance(e, ast.Name) else ""


def _mentions(call: ast.Call, names: set[str]) -> str:
    for a in list(call.args) + [k.value for k in call.keywords]:
        if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.rsplit(".", 1)[-1] in names:
            return a.value
        if isinstance(a, ast.Attribute) and a.attr in names:
            return a.attr
        if isinstance(a, ast.Name) and a.id in names:
            return a.id
    return ""


def _writes(call: ast.Call) -> bool:
    mode = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "mode"), None)
    return isinstance(mode, ast.Constant) and isinstance(mode.value, str) and any(m in mode.value for m in "wax+")


def lint_check(code: str, protected: list[str] | tuple[str, ...] = ()) -> str:
    """Trả lý do từ chối ("" nếu ok). `protected`: hàm patch đang sửa — check không được mock chúng."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"syntax error at line {e.lineno}: {e.msg}"
    if not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")
               for n in ast.walk(tree)):
        return "no test_* function"
    names = {p.rsplit(".", 1)[-1] for p in protected}
    has_assert = False
    for n in ast.walk(tree):
        if isinstance(n, ast.Assert):
            has_assert = True
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""]
            bad = [m for m in mods if m.split(".")[0] in BANNED_IMPORTS]
            if bad:
                return f"banned import: {bad[0]}"
        elif isinstance(n, ast.Attribute) and n.attr in SKIP_ATTRS:
            return f"{n.attr} is not allowed (the test must actually run)"
        elif isinstance(n, ast.Call):
            f = _dotted(n.func)
            last = f.rsplit(".", 1)[-1]
            if last == "raises":
                has_assert = True
            if f in BANNED_CALLS:
                return f"calling {f} is not allowed"
            if f in ("open", "io.open") and _writes(n):
                return "writing files is not allowed"
            hit = _mentions(n, names) if last in MOCK_CALLS and names else ""
            if hit:
                return f"must not mock/replace '{hit}': it is a function changed by the patch"
    return "" if has_assert else "no assert or pytest.raises"


def run_at(cfg: Config, B: str, checks: list[GeneratedCheck], diff: str | None = None) -> None:
    """Chạy mỗi check (một file riêng) tại B (diff=None) hoặc S = B + diff; ghi TestRun vào check."""
    if not checks:
        return
    state = "B" if diff is None else "S"
    with Worktree(cfg.repo, B) as wt:
        err = apply_diff(wt, diff) if diff is not None else ""
        for i, c in enumerate(checks):
            if err:
                run = TestRun(state=state, passed=False, returncode=-1, seconds=0, log_tail="PATCH_APPLY_FAILED")
            else:
                name = f"test_fa_check_{i}.py"
                (wt / name).write_text(c.code, encoding="utf-8")
                run = run_tests(cfg, wt, [name], state)
            c.runs = [r for r in c.runs if r.state != state] + [run]


def judge_base(c: GeneratedCheck) -> None:
    """Hợp đồng tại B: repro phải FAIL do test fail (pytest rc=1, không phải lỗi import/collect); còn lại phải PASS."""
    b = check_run(c, "B")
    if c.kind in DISCRIMINATING:
        c.valid = b.returncode == 1
        why = "PASSES on the buggy code, so it does not reproduce the bug" if b.passed else f"could not run (rc={b.returncode})"
    else:
        c.valid = b.passed
        why = f"FAILS on the original code (rc={b.returncode}), so it is not behavior to preserve"
    if not c.valid:
        c.reject_reason = f"B contract: {why}\n{b.log_tail[-300:]}"


def judge_patch(c: GeneratedCheck) -> None:
    b, s = check_run(c, "B"), check_run(c, "S")
    if c.kind in DISCRIMINATING:
        c.role = classify(b, s)
    else:
        c.role = "preserved" if s.passed else ("regressed" if s.returncode == 1 else "error")


def regression_feedback(checks: list[GeneratedCheck]) -> str:
    """Feedback cho fixer từ các check preserve/caller hợp lệ bị FAIL sau patch."""
    out = []
    for c in checks:
        if c.valid and c.kind not in DISCRIMINATING and c.role == "regressed":
            s = check_run(c, "S")
            out.append(f"The patch breaks existing behavior ({c.kind}{' ' + c.target if c.target else ''}: {c.rationale}):\n"
                       f"{s.log_tail[-600:]}")
    return "\n\n".join(out)


BLOCKING_METHODS = ("property", "differential")   # tự kiểm (bất biến/oracle), không chứa giá trị kỳ vọng bịa → được chặn


def _gen_failing(checks: list[GeneratedCheck]) -> list[GeneratedCheck]:
    """Các check generalize hợp lệ mà patch VẪN FAIL sau khi vá (role='failing')."""
    return [c for c in checks if c.valid and c.kind == "generalize" and c.role == "failing"]


def generalize_blocks(checks: list[GeneratedCheck], block: bool = True) -> bool:
    """Có chặn `proposed` vì overfit không. CHỈ các check generalize kiểu property/differential (tự kiểm, không
    chứa giá trị kỳ vọng do model bịa) mới được quyền chặn — kiểu 'literal' chỉ advisory, tránh loại nhầm patch đúng.
    Khi lấy ensemble (nhiều mẫu): chặn theo ĐA SỐ các check đủ tư cách, để một check bịa lẻ không lật được kết quả."""
    if not block:
        return False
    eligible = [c for c in checks if c.valid and c.kind == "generalize" and c.method in BLOCKING_METHODS]
    if not eligible:
        return False
    failing = [c for c in eligible if c.role == "failing"]
    return len(failing) * 2 > len(eligible)        # đa số tuyệt đối


def generalize_advisory(checks: list[GeneratedCheck]) -> str:
    """Cảnh báo advisory cho comment MR: mọi check generalize (kể cả 'literal') còn FAIL sau patch.
    Luôn hiện để người review thấy bằng chứng overfit, kể cả khi không chặn cứng."""
    fails = _gen_failing(checks)
    if not fails:
        return ""
    lines = [f"⚠️ Bản vá vẫn trượt {len(fails)} test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):"]
    for c in fails:
        tag = c.method or "?"
        lines.append(f"- `generalize/{tag}` {c.target or c.rationale[:80]}")
    return "\n".join(lines)


def generalize_feedback(checks: list[GeneratedCheck]) -> str:
    """Feedback cho fixer từ các check `generalize` hợp lệ còn FAIL sau patch (bản vá chưa tổng quát)."""
    out = []
    for c in _gen_failing(checks):
        s = check_run(c, "S")
        out.append("The patch still FAILS a generalization test "
                   f"({c.target or c.rationale[:80]}): it handles the described example but not all inputs of the "
                   "same kind. Make the fix correct for the GENERAL case, not just the example.\n"
                   f"{s.log_tail[-600:] if s else ''}")
    return "\n\n".join(out)


def probe_on_base(cfg: Config, workdir: Path, code: str) -> TestRun:
    """Chạy thử một file test trên worktree sạch tại B (cho tool run_on_base), xoá file sau khi chạy.
    Tên file riêng mỗi lần: ToolNode chạy song song các tool call trong cùng một lượt LLM."""
    p = Path(workdir) / f"test_fa_probe_{uuid.uuid4().hex[:8]}.py"
    p.write_text(code, encoding="utf-8")
    try:
        return run_tests(cfg, Path(workdir), [p.name], "B")
    finally:
        p.unlink(missing_ok=True)
