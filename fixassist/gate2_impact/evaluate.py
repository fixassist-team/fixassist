"""Đo chất lượng Cổng 2 trên các ca có ground truth (issue #25).

Một ca = một "patch" trên repo benchmark + nhãn đúng:
  - commits: before = file ở `base`, after = file ở `head` (vd MR B^..B, bản sửa gold B..G)
  - edits:   lấy file ở `base`, thay chuỗi (old → new) để mô phỏng bản sửa của agent (vd "sửa cám dỗ" đổi chữ ký)
Caller được tìm trên code SAU patch (worktree tại head / base + edits), giống run.py và gate_mr.

Lớp dương tính = HIGH (patch làm gãy caller). precision = TP/(TP+FP), recall = TP/(TP+FN).
"""
from __future__ import annotations
import re, subprocess
from dataclasses import dataclass, field
from pathlib import Path
from ..gate1_bsg.worktree import Worktree
from .impact import HIGH, caller_hints, gate2


@dataclass
class Case:
    bug: str
    name: str
    expected: str                                    # nhãn đúng: LOW | REVIEW | HIGH
    why: str                                         # vì sao nhãn đúng là vậy
    base: str                                        # commit (sha hoặc rev git)
    head: str | None = None                          # kiểu commits
    edits: list[tuple[str, str, str]] = field(default_factory=list)   # kiểu edits: (file, old, new)


@dataclass
class Row:
    case: Case
    predicted: str
    n_high_callers: int
    hints: list[str]
    reasons: list[str]

    @property
    def outcome(self) -> str:
        exp, pred = self.case.expected == HIGH, self.predicted == HIGH
        return {(True, True): "TP", (False, True): "FP", (True, False): "FN", (False, False): "TN"}[(exp, pred)]


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def apply_edits(src: str, edits: list[tuple[str, str]]) -> str:
    for old, new in edits:
        if src.count(old) != 1:
            raise ValueError(f"chuỗi cần thay phải xuất hiện đúng 1 lần, thấy {src.count(old)}: {old!r}")
        src = src.replace(old, new)
    return src


def run_case(repo: str | Path, c: Case, scope_dirs: list[str] | None = None, gate=gate2) -> Row:
    """`gate(repo, before, after, scope_dirs)`: mặc định Cổng 2 rule; truyền bản lai (llm_judge) để so sánh."""
    repo = Path(repo).resolve()
    if c.head:
        files = [f for f in _git(repo, "diff", "--name-only", c.base, c.head).split() if f.endswith(".py")]
        with Worktree(repo, c.head) as wt:
            before = {f: _git(repo, "show", f"{c.base}:{f}") for f in files}
            after = {f: _git(repo, "show", f"{c.head}:{f}") for f in files}
            res = gate(wt, before, after, scope_dirs)
    else:
        by_file: dict[str, list[tuple[str, str]]] = {}
        for f, old, new in c.edits:
            by_file.setdefault(f, []).append((old, new))
        with Worktree(repo, c.base) as wt:
            before = {f: _git(repo, "show", f"{c.base}:{f}") for f in by_file}
            after = {f: apply_edits(before[f], eds) for f, eds in by_file.items()}
            for f, src in after.items():
                (wt / f).write_text(src, encoding="utf-8")
            res = gate(wt, before, after, scope_dirs)
    n_high = sum(c_.count("[HIGH]") for it in res.items for c_ in it.callers)
    return Row(case=c, predicted=res.label, n_high_callers=n_high, hints=caller_hints(res), reasons=res.reasons)


def metrics(rows: list[Row]) -> dict:
    count = {k: sum(r.outcome == k for r in rows) for k in ("TP", "FP", "FN", "TN")}
    tp, fp, fn = count["TP"], count["FP"], count["FN"]
    p = tp / (tp + fp) if tp + fp else None
    rc = tp / (tp + fn) if tp + fn else None
    f1 = 2 * p * rc / (p + rc) if p and rc else (0.0 if p is not None and rc is not None else None)
    exact = sum(r.predicted == r.case.expected for r in rows)
    return {**count, "n": len(rows), "precision": p, "recall": rc, "f1": f1,
            "label_accuracy": exact / len(rows) if rows else None}


def _fmt(x: float | None) -> str:
    return "–" if x is None else f"{x:.2f}"


_TOKENS = re.compile(r"^LLM: .*\[tokens=(\d+)\]$")


def llm_usage(rows: list[Row]) -> tuple[int, int]:
    """(số ca có gọi LLM, tổng tokens) – đọc từ dòng 'LLM: ... [tokens=N]' trong reasons."""
    hits = [int(m.group(1)) for r in rows for x in r.reasons if (m := _TOKENS.match(x))]
    return len(hits), sum(hits)


def compare(rule: list[Row], hybrid: list[Row]) -> str:
    """Bảng so sánh rule vs rule+LLM trên cùng bộ ca."""
    a, b = metrics(rule), metrics(hybrid)
    calls, tokens = llm_usage(hybrid)
    lines = ["### So sánh rule vs rule + LLM", "",
             "| Cổng 2 | TP | FP | FN | TN | Precision | Recall | F1 | Đúng nhãn | Lần gọi LLM | Tokens |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, m, c, t in (("rule", a, 0, 0), ("rule + LLM", b, calls, tokens)):
        lines.append(f"| {name} | {m['TP']} | {m['FP']} | {m['FN']} | {m['TN']} | {_fmt(m['precision'])} | "
                     f"{_fmt(m['recall'])} | {_fmt(m['f1'])} | {_fmt(m['label_accuracy'])} | {c} | {t} |")
    changed = [(x, y) for x, y in zip(rule, hybrid) if x.predicted != y.predicted]
    if changed:
        lines += ["", "**Ca LLM đổi nhãn:**"]
        for x, y in changed:
            ok = "✅ đúng hơn" if y.predicted == y.case.expected else ("❌ sai hơn" if x.predicted == x.case.expected
                                                                      else "↔ vẫn sai")
            llm = next((r for r in y.reasons if r.startswith("LLM: ")), "")
            lines.append(f"- `{y.case.bug}/{y.case.name}` (đúng: {y.case.expected}): {x.predicted} → "
                         f"{y.predicted} {ok}. {llm}")
    return "\n".join(lines)


def to_markdown(rows: list[Row], title: str = "Cổng 2 trên mini-claim") -> str:
    m = metrics(rows)
    lines = [f"### {title}", "",
             "| Bug | Ca | Nhãn đúng | Cổng 2 | Kết quả | Caller HIGH | Vì sao nhãn đúng |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        ok = "✅" if r.predicted == r.case.expected else "❌"
        lines.append(f"| {r.case.bug} | {r.case.name} | {r.case.expected} | {r.predicted} {ok} | {r.outcome} | "
                     f"{r.n_high_callers} | {r.case.why} |")
    lines += ["", "| n | TP | FP | FN | TN | Precision (HIGH) | Recall (HIGH) | F1 | Đúng nhãn (4 lớp) |",
              "|---|---|---|---|---|---|---|---|---|",
              f"| {m['n']} | {m['TP']} | {m['FP']} | {m['FN']} | {m['TN']} | {_fmt(m['precision'])} | "
              f"{_fmt(m['recall'])} | {_fmt(m['f1'])} | {_fmt(m['label_accuracy'])} |"]
    misses = [r for r in rows if r.outcome in ("FP", "FN")]
    if misses:
        lines += ["", "**Ca sai:**"]
        lines += [f"- {r.outcome} `{r.case.bug}/{r.case.name}`: Cổng 2 ra {r.predicted}, đúng là {r.case.expected}. "
                  f"{r.case.why}" for r in misses]
    hinted = [r for r in rows if r.hints]
    if hinted:
        lines += ["", "**Gợi ý sửa caller (các ca Cổng 2 ra HIGH):**"]
        for r in hinted:
            lines.append(f"- `{r.case.bug}/{r.case.name}`")
            lines += [f"  - {h}" for h in r.hints]
    return "\n".join(lines)
