"""Bộ validate CỐ ĐỊNH (code thường, luôn chạy, LLM không bỏ qua được): precheck → Cổng 1.
Cổng 1 gọi đúng `gate1_bsg.gate1` như engine procedural; Cổng 2 + test_g chạy chung trong run.py."""
from __future__ import annotations
import ast, re, subprocess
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


_HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@|^@@")
_LINENO = re.compile(r"^\d+: ")


def _parse_diff(diff: str) -> list[tuple[str, list[tuple[int, list[str]]]]]:
    """[(path, [(dòng bắt đầu cũ hoặc 0, thân hunk)])]. Không tin số dòng trong header: chỉ dùng nội dung."""
    files: list = []
    hunk = None
    for line in diff.split("\n"):
        if line.startswith("--- "):
            hunk = None
        elif line.startswith("+++ "):
            path = line[4:].strip().split("\t")[0]
            files.append((path[2:] if path.startswith("b/") else path, []))
            hunk = None
        elif _HUNK.match(line) and files:
            m = _HUNK.match(line)
            hunk = (int(m.group(1)) if m.group(1) else 0, [])
            files[-1][1].append(hunk)
        elif hunk is not None and not line.startswith(("diff --git", "index ", "\\")):
            hunk[1].append(line)
    for _, hunks in files:                                       # bỏ dòng trống thừa cuối mỗi hunk (cuối khối diff)
        for _, body in hunks:
            while body and body[-1] == "":
                body.pop()
    return files


def _find(lines: list[str], block: list[str], near: int) -> int:
    """Vị trí của `block` trong `lines` gần dòng `near` nhất (so khớp chính xác, rồi bỏ khoảng trắng cuối dòng); -1 nếu không có."""
    for norm in (lambda s: s, str.rstrip):
        b = [norm(x) for x in block]
        hits = [i for i in range(len(lines) - len(b) + 1) if [norm(x) for x in lines[i:i + len(b)]] == b]
        if hits:
            return min(hits, key=lambda i: abs(i - near))
    return -1


def rebuild_apply(wt: Path, diff: str) -> str:
    """Áp diff theo NỘI DUNG từng hunk (khối dòng ngữ cảnh + '-' thay bằng ngữ cảnh + '+'), không theo số dòng:
    chịu được header đếm sai, thiếu ngữ cảnh sau, `@@` trống, dòng trống mất dấu cách. Trả lỗi cụ thể ("" nếu ok)."""
    files = _parse_diff(diff)
    if not files:
        return "no file header (--- a/<path> / +++ b/<path>) found"
    root = Path(wt).resolve()
    for path, hunks in files:
        p = (root / path).resolve()
        if path == "/dev/null" or not p.is_relative_to(root):
            return f"{path}: unsupported path (file deletion or outside the repository)"
        lines = p.read_text(encoding="utf-8").split("\n") if p.exists() else []
        for k, (start, body) in enumerate(hunks, 1):
            body = [x if x[:1] in (" ", "-", "+") else " " + x for x in body]    # dòng trống/thiếu dấu cách = ngữ cảnh
            old = [x[1:] for x in body if x[0] in " -"]
            new = [x[1:] for x in body if x[0] in " +"]
            if old and all(_LINENO.match(x) for x in old if x.strip()):          # chép cả tiền tố "N: " của read_file
                old, new = [_LINENO.sub("", x) for x in old], [_LINENO.sub("", x) for x in new]
            if not old:
                if not start and lines:
                    return f"{path} hunk {k}: no context lines, cannot locate where to insert"
                at = max(start - 1, 0)
            else:
                at = _find(lines, old, start - 1)
                if at < 0:
                    first = next((x for x in old if x.strip()), old[0])
                    return (f"{path} hunk {k}: the context/removed lines were not found in the file "
                            f"(first one: {first.strip()[:80]!r}). Copy them verbatim with read_file.")
            lines[at:at + len(old)] = new
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(lines), encoding="utf-8")
        _git(wt, "add", "--", str(p.relative_to(root)))
    return ""


def precheck(cfg: Config, B: str, diff: str) -> Precheck:
    """Patch áp được tại B và file .py sau patch compile được. LLM hay đếm sai số dòng hunk hoặc thiếu ngữ cảnh:
    thử `git apply`, rồi --recount, rồi áp theo nội dung từng hunk (`rebuild_apply`); diff trả về luôn là diff chuẩn."""
    if not diff.strip():
        return Precheck(error="no ```diff block in the answer")
    with Worktree(cfg.repo, B) as wt:
        err = apply_diff(wt, diff) or _syntax_error(wt)
        for retry in (lambda: apply_diff(wt, diff, "--recount"), lambda: rebuild_apply(wt, diff)):
            if not err:
                break
            _git(wt, "reset", "-q", "--hard")
            err = retry() or _syntax_error(wt)                    # lỗi của lần thử cuối là cụ thể nhất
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
    r = gate1(cfg, cfg.repo, B, diff, c.code)
    s = next((x for x in r.runs if x.state == "S"), None)
    if r.role == "failing" and s:                                # fixer cần thấy test nào còn FAIL, không chỉ log
        r.feedback = (f"The reproduction test below still FAILS after your patch, so the bug is not (fully) fixed.\n"
                      f"```python\n{c.code}\n```\nTest log after applying your patch:\n{s.log_tail[-1500:]}")
    return r
