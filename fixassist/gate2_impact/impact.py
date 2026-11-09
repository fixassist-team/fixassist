"""Cổng 2 v1: so sánh signature hàm/method trước/sau patch, tìm caller bằng AST và gán nhãn rủi ro.

Caller được nhận diện qua:
  1. import tên:     from money import parse_money     → parse_money(x)
  2. import module:  import money / import a.money as m → money.parse_money(x), m.parse_money(x)
  3. method:         self.compute(...) trong class, obj = Calc(); obj.compute(...), Calc.compute(obj, ...)
  4. alias:          from money import parse_money as pm → pm(x)
Mỗi lời gọi được "bind" thử vào signature mới (như Python làm lúc chạy) để biết có gãy không.

Nhãn:
  LOW          không đổi signature public
  REVIEW       đổi signature nhưng mọi caller vẫn tương thích (vd thêm tham số có default) / không có caller
  HIGH         có caller sẽ gãy (thiếu/đổi tên tham số bắt buộc, bị xoá...)
  INCONCLUSIVE không phân tích được (getattr động, *args/**kwargs ở caller, receiver không rõ kiểu, lỗi cú pháp)
"""
from __future__ import annotations
import ast
from dataclasses import dataclass
from pathlib import Path
from ..schema import Gate2Result, ImpactItem

LOW, REVIEW, HIGH, INCONCLUSIVE = "LOW", "REVIEW", "HIGH", "INCONCLUSIVE"
_SEVERITY = {LOW: 0, REVIEW: 1, INCONCLUSIVE: 2, HIGH: 3}


# ---------------------------------------------------------------- signature

def _defs(src: str) -> dict[str, ast.arguments]:
    """Các hàm cấp module và method public của class cấp module → ast.arguments."""
    out: dict[str, ast.arguments] = {}
    for node in ast.parse(src).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[node.name] = node.args
        elif isinstance(node, ast.ClassDef):
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and not sub.name.startswith("_"):
                    out[f"{node.name}.{sub.name}"] = sub.args
    return out


def signatures(src: str) -> dict[str, str]:
    out: dict[str, str] = {}
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            out[node.name] = "class(" + ", ".join(ast.unparse(b) for b in node.bases) + ")"
    out.update({k: ast.unparse(v) for k, v in _defs(src).items()})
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


# ---------------------------------------------------------------- binding

def _is_method(args: ast.arguments) -> bool:
    first = (args.posonlyargs + args.args)[:1]
    return bool(first) and first[0].arg in ("self", "cls")


def check_call(sig: ast.arguments, call: ast.Call, bound: bool) -> tuple[str, str]:
    """Bind thử lời gọi vào signature. bound=True: receiver tự truyền self (obj.m(), self.m()).
    Trả (REVIEW|HIGH|INCONCLUSIVE, lý do)."""
    if any(isinstance(a, ast.Starred) for a in call.args) or any(k.arg is None for k in call.keywords):
        return INCONCLUSIVE, "caller dùng *args/**kwargs, không xác định được đối số"
    posonly = [a.arg for a in sig.posonlyargs]
    pos = posonly + [a.arg for a in sig.args]
    n_def = len(sig.defaults)
    pos_default = set(pos[len(pos) - n_def:]) if n_def else set()
    if bound and pos:
        pos = pos[1:]
        posonly = posonly[1:] if posonly else []
    kwonly = [a.arg for a in sig.kwonlyargs]
    kwonly_default = {a.arg for a, d in zip(sig.kwonlyargs, sig.kw_defaults) if d is not None}

    n = len(call.args)
    if n > len(pos) and sig.vararg is None:
        return HIGH, f"truyền {n} đối số vị trí, signature mới chỉ nhận {len(pos)}"
    assigned = set(pos[:n])
    for k in call.keywords:
        if k.arg in pos and k.arg not in posonly:
            if k.arg in assigned:
                return HIGH, f"tham số '{k.arg}' bị truyền hai lần"
            assigned.add(k.arg)
        elif k.arg in kwonly:
            assigned.add(k.arg)
        elif sig.kwarg is None:
            return HIGH, f"tham số '{k.arg}' không còn trong signature mới"
    missing = [p for p in pos if p not in assigned and p not in pos_default]
    missing += [p for p in kwonly if p not in assigned and p not in kwonly_default]
    if missing:
        return HIGH, "thiếu tham số bắt buộc " + ", ".join(f"'{m}'" for m in missing)
    return REVIEW, "lời gọi vẫn tương thích với signature mới"


# ---------------------------------------------------------------- caller search

@dataclass
class Target:
    module: str                 # vd "toy_claim.money"
    cls: str | None             # "Calc" nếu là method
    name: str                   # tên hàm/method
    sig: ast.arguments | None   # None nếu bị xoá
    symbol: str


def _module_name(path: str) -> str:
    parts = list(Path(path).with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _same_module(imported: str, target: str) -> bool:
    """'money' khớp 'toy_claim.money' (repo có thể chạy với sys.path khác nhau)."""
    return bool(imported) and (imported == target or target.endswith("." + imported)
                               or imported.endswith("." + target))


def _resolve_from(node: ast.ImportFrom, caller_mod: str, is_pkg: bool) -> str:
    if not node.level:
        return node.module or ""
    base = caller_mod.split(".") if caller_mod else []
    if not is_pkg:
        base = base[:-1]
    base = base[: len(base) - (node.level - 1)] if node.level > 1 else base
    return ".".join(base + ([node.module] if node.module else []))


def _dotted(e: ast.expr) -> str | None:
    if isinstance(e, ast.Name):
        return e.id
    if isinstance(e, ast.Attribute):
        head = _dotted(e.value)
        return f"{head}.{e.attr}" if head else None
    return None


class _CallerVisitor(ast.NodeVisitor):
    def __init__(self, t: Target, rel: str, in_target: bool):
        self.t, self.rel = t, rel
        self.hits: list[tuple[str, str, str]] = []   # (vị trí, nhãn, lý do)
        self.funcs: set[str] = set()     # tên local trỏ tới hàm đích (gồm alias)
        self.classes: set[str] = set()   # tên local trỏ tới class đích
        self.modules: set[str] = set()   # tên dotted local trỏ tới module đích
        self.instances: set[str] = set() # biến được gán = Class(...)
        self.class_stack: list[str] = []
        self.touches = in_target         # file có tham chiếu tới module/symbol đích không
        if in_target:
            (self.classes if t.cls else self.funcs).add(t.cls or t.name)

    # --- binding tên
    def visit_Import(self, node: ast.Import):
        for a in node.names:
            if _same_module(a.name, self.t.module):
                self.modules.add(a.asname or a.name)
                self.touches = True

    def visit_ImportFrom(self, node: ast.ImportFrom):
        mod = _resolve_from(node, _module_name(self.rel), self.rel.endswith("__init__.py"))
        for a in node.names:
            local = a.asname or a.name
            if _same_module(mod, self.t.module):
                self.touches = True
                if a.name == "*":
                    (self.classes if self.t.cls else self.funcs).add(self.t.cls or self.t.name)
                elif a.name == (self.t.cls or self.t.name):
                    (self.classes if self.t.cls else self.funcs).add(local)
            elif _same_module(f"{mod}.{a.name}" if mod else a.name, self.t.module):
                self.modules.add(local)          # from pkg import money
                self.touches = True

    def _is_class_ref(self, e: ast.expr) -> bool:
        d = _dotted(e)
        if d is None:
            return False
        if d in self.classes:
            return True
        head, _, last = d.rpartition(".")
        return last == self.t.cls and head in self.modules

    def visit_Assign(self, node: ast.Assign):
        if self.t.cls and isinstance(node.value, ast.Call) and self._is_class_ref(node.value.func):
            for tg in node.targets:
                if isinstance(tg, ast.Name):
                    self.instances.add(tg.id)
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef):
        self.class_stack.append(node.name)
        self.generic_visit(node)
        self.class_stack.pop()

    # --- lời gọi
    def _hit(self, node: ast.AST, label: str, why: str):
        self.hits.append((f"{self.rel}:{node.lineno}", label, why))

    def _judge(self, call: ast.Call, bound: bool):
        if self.t.sig is None:
            self._hit(call, HIGH, f"'{self.t.symbol}' bị xoá nhưng vẫn được gọi")
        else:
            self._hit(call, *check_call(self.t.sig, call, bound))

    def visit_Call(self, node: ast.Call):
        f, t = node.func, self.t
        if isinstance(f, ast.Name) and f.id == "getattr" and node.args:
            self._check_getattr(node)
        elif t.cls is None:
            d = _dotted(f)
            head, _, last = (d or "").rpartition(".")
            if (isinstance(f, ast.Name) and f.id in self.funcs) or (last == t.name and head in self.modules):
                self._judge(node, bound=False)
        elif isinstance(f, ast.Attribute) and f.attr == t.name:
            recv = f.value
            static = t.sig is not None and not _is_method(t.sig)
            if isinstance(recv, ast.Name) and recv.id in ("self", "cls") and self.class_stack[-1:] == [t.cls]:
                self._judge(node, bound=not static)
            elif isinstance(recv, ast.Name) and recv.id in self.instances:
                self._judge(node, bound=not static)
            elif self._is_class_ref(recv):                  # Calc.compute(obj, ...), classmethod, staticmethod
                first = (t.sig.posonlyargs + t.sig.args)[:1] if t.sig else []
                self._judge(node, bound=bool(first) and first[0].arg == "cls")
            elif isinstance(recv, ast.Call) and self._is_class_ref(recv.func):
                self._judge(node, bound=not static)         # Calc().compute(...)
            elif self.touches:
                self._hit(node, INCONCLUSIVE, f"gọi .{t.name}() trên đối tượng không rõ kiểu")
        self.generic_visit(node)

    def _check_getattr(self, node: ast.Call):
        obj, t = node.args[0], self.t
        d = _dotted(obj)
        refers = (d in self.modules) or (t.cls and (self._is_class_ref(obj) or d in self.instances))
        name = node.args[1] if len(node.args) > 1 else None
        const = name.value if isinstance(name, ast.Constant) and isinstance(name.value, str) else None
        if (refers and const in (None, t.name)) or (const == t.name and self.touches):
            self._hit(node, INCONCLUSIVE, "truy cập động qua getattr, không phân tích được")


def find_callers(repo: Path, symbol: str, scope_dirs: list[str] | None = None,
                 module: str = "", before: ast.arguments | None = None,
                 after: ast.arguments | None = None, removed: bool = False) -> list[tuple[str, str, str]]:
    """Trả [(file:line, nhãn, lý do)]. `module` là file chứa symbol (vd 'toy_claim/money.py')."""
    cls, _, name = symbol.rpartition(".")
    t = Target(module=_module_name(module) if module else "", cls=cls or None, name=name,
               sig=None if removed else (after or before), symbol=symbol)
    roots = [repo / d for d in scope_dirs] if scope_dirs else [repo]
    hits: list[tuple[str, str, str]] = []
    for root in roots:
        for py in sorted(root.rglob("*.py")):
            rel = py.relative_to(repo).as_posix()
            try:
                tree = ast.parse(py.read_text(encoding="utf-8", errors="ignore"))
            except SyntaxError:
                continue
            v = _CallerVisitor(t, rel, in_target=bool(module) and rel == Path(module).as_posix())
            v.visit(tree)
            hits += v.hits
    return hits


# ---------------------------------------------------------------- gate

def gate2(repo: Path, files_before: dict[str, str], files_after: dict[str, str],
          scope_dirs: list[str] | None = None) -> Gate2Result:
    repo = Path(repo)
    items: list[ImpactItem] = []
    reasons: list[str] = []
    label = LOW

    def bump(lbl: str):
        nonlocal label
        if _SEVERITY[lbl] > _SEVERITY[label]:
            label = lbl

    for f, before in files_before.items():
        after = files_after.get(f)
        if after is None:
            reasons.append(f"REVIEW: file bị xoá: {f}")
            bump(REVIEW)
            continue
        try:
            changed = diff_signatures(before, after)
            defs_b, defs_a = _defs(before), _defs(after)
        except SyntaxError:
            return Gate2Result(label=INCONCLUSIVE, items=[], reasons=[f"INCONCLUSIVE: lỗi cú pháp trong {f}"])
        for it in changed:
            if it.symbol not in defs_b:          # đổi base class: chưa phân tích caller
                reasons.append(f"REVIEW: {it.symbol} đổi khai báo class")
                bump(REVIEW)
                continue
            hits = find_callers(repo, it.symbol, scope_dirs, module=f, before=defs_b.get(it.symbol),
                                after=defs_a.get(it.symbol), removed=it.change == "removed")
            it.callers = [f"{loc} [{lbl}] {why}" for loc, lbl, why in hits]
            if not hits:
                reasons.append(f"REVIEW: {it.symbol} đổi signature, không tìm thấy caller")
                bump(REVIEW)
            for loc, lbl, why in hits:
                reasons.append(f"{lbl}: {it.symbol} @ {loc}: {why}")
                bump(lbl)
        items += changed
    if label == LOW:
        reasons.append("LOW: không đổi signature public")
    return Gate2Result(label=label, items=items, reasons=reasons)
