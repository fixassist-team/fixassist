"""Tool CHỈ-ĐỌC cho agent, giới hạn trong worktree. Agent không sửa file: fixer trả diff, validator trả check."""
from __future__ import annotations
import functools, re
from pathlib import Path
from langchain_core.tools import tool
from ..gate2_impact import find_callers as _find_callers

MAX_CHARS = 12000
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules", ".pytest_cache"}


def guarded(fn):
    """Lỗi trong tool → trả chuỗi cho LLM đọc thay vì làm vỡ vòng agent."""
    @functools.wraps(fn)
    def wrapper(*a, **kw):
        try:
            return fn(*a, **kw)
        except Exception as e:      # noqa: BLE001
            return f"ERROR: {type(e).__name__}: {e}"
    return wrapper


def make_read_tools(workdir: str | Path, scope_dirs: list[str] | None = None) -> list:
    root = Path(workdir).resolve()
    seen: set = set()

    def once(fn):
        """Gọi lại y hệt (cùng tool, cùng tham số) → nhắc dùng kết quả cũ thay vì trả lại cả khối nội dung."""
        @functools.wraps(fn)
        def wrapper(*a, **kw):
            key = (fn.__name__, a, tuple(sorted(kw.items())))
            if key in seen:
                return f"ALREADY CALLED {fn.__name__} with the same arguments: the result is above, use it."
            out = fn(*a, **kw)
            seen.add(key)                                        # chỉ ghi khi thành công: lỗi thì được gọi lại
            return out
        return wrapper

    def safe(rel: str) -> Path:
        p = (root / rel).resolve()
        if not p.is_relative_to(root):
            raise ValueError(f"path is outside the repository: {rel}")
        return p

    def files(base: Path, pattern: str):
        for p in sorted(base.rglob(pattern)):
            if p.is_file() and not SKIP_DIRS & set(p.relative_to(root).parts):
                yield p

    @tool
    @guarded
    @once
    def list_files(subdir: str = ".", pattern: str = "*.py") -> str:
        """List files in the repository (relative paths), filtered by a glob, e.g. pattern='*.py'."""
        out = [p.relative_to(root).as_posix() for p in files(safe(subdir), pattern)]
        return "\n".join(out[:300]) or "(no files)"

    @tool
    @guarded
    @once
    def read_file(path: str, start: int = 1, end: int = 300) -> str:
        """Read a file in the repository; returns lines [start, end] with line numbers."""
        lines = safe(path).read_text(encoding="utf-8", errors="replace").splitlines()
        body = "\n".join(f"{i}: {s}" for i, s in enumerate(lines[start - 1:end], start))[:MAX_CHARS]
        return body + (f"\n... (file has {len(lines)} lines)" if end < len(lines) else "")

    @tool
    @guarded
    @once
    def grep(pattern: str, glob: str = "*.py") -> str:
        """Search repository files for a regex; returns 'file:line: content' (at most 100 results)."""
        rx, hits = re.compile(pattern), []
        for p in files(root, glob):
            for i, s in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if rx.search(s):
                    hits.append(f"{p.relative_to(root).as_posix()}:{i}: {s.strip()[:200]}")
                    if len(hits) >= 100:
                        return "\n".join(hits) + "\n... (truncated)"
        return "\n".join(hits) or "(no matches)"

    @tool
    @guarded
    @once
    def find_callers(symbol: str, module: str = "") -> str:
        """Find call sites of a function/method via AST (e.g. 'parse_money' or 'Claim.total').
        `module` is the file defining the symbol (e.g. 'toy_claim/money.py'), if known, for more precise import resolution."""
        hits = _find_callers(root, symbol, scope_dirs, module=module)
        out = []
        for loc, _, _ in hits:
            f, _, line = loc.rpartition(":")
            src = (root / f).read_text(encoding="utf-8", errors="replace").splitlines()
            out.append(f"{loc}: {src[int(line) - 1].strip()[:200]}")
        return "\n".join(out) or "(no callers found)"

    return [list_files, read_file, grep, find_callers]
