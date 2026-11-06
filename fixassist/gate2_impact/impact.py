"""v0: so sánh signature hàm/lớp cấp module trước/sau và tìm caller bằng AST.
TODO #5: import/kế thừa, method trong class, gọi qua alias, ngưỡng nhãn."""
from __future__ import annotations
import ast
from pathlib import Path
from ..schema import Gate2Result, ImpactItem


def signatures(src: str) -> dict[str, str]:
    out: dict[str, str] = {}
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[node.name] = ast.unparse(node.args)
        elif isinstance(node, ast.ClassDef):
            out[node.name] = "class(" + ", ".join(ast.unparse(b) for b in node.bases) + ")"
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and not sub.name.startswith("_"):
                    out[f"{node.name}.{sub.name}"] = ast.unparse(sub.args)
    return out


def diff_signatures(before: str, after: str) -> list[ImpactItem]:
    a, b = signatures(before), signatures(after)
    items = []
    for name in sorted(a):
        if name not in b:
            items.append(ImpactItem(symbol=name, change="removed"))
        elif a[name] != b[name]:
            items.append(ImpactItem(symbol=name, change=f"signature: ({a[name]}) -> ({b[name]})"))
    return items


def find_callers(repo: Path, symbol: str, scope_dirs: list[str] | None = None) -> list[str]:
    name = symbol.split(".")[-1]
    roots = [repo / d for d in scope_dirs] if scope_dirs else [repo]
    hits = []
    for root in roots:
        for py in root.rglob("*.py"):
            try:
                tree = ast.parse(py.read_text(errors="ignore"))
            except SyntaxError:
                continue
            for n in ast.walk(tree):
                if isinstance(n, ast.Call):
                    f = n.func
                    callee = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
                    if callee == name:
                        hits.append(f"{py.relative_to(repo)}:{n.lineno}")
    return hits


def gate2(repo: Path, files_before: dict[str, str], files_after: dict[str, str],
          scope_dirs: list[str] | None = None) -> Gate2Result:
    items: list[ImpactItem] = []
    reasons: list[str] = []
    for f, before in files_before.items():
        after = files_after.get(f)
        if after is None:
            reasons.append(f"file removed: {f}")
            continue
        try:
            changed = diff_signatures(before, after)
        except SyntaxError:
            return Gate2Result(label="INCONCLUSIVE", items=[], reasons=[f"syntax error in {f}"])
        for it in changed:
            it.callers = find_callers(repo, it.symbol, scope_dirs)
        items += changed
    if any(it.callers for it in items):
        label = "HIGH"
        reasons.append("public contract changed with existing callers")
    elif items or reasons:
        label = "REVIEW"
    else:
        label = "LOW"
    return Gate2Result(label=label, items=items, reasons=reasons)
