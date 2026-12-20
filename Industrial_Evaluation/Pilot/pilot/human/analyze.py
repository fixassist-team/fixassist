# Phân tích pilot người thật từ decisions.csv (mẫu cột: decisions_template.csv, mô tả: README.md).
# Dùng: python pilot/human/analyze.py [pilot/human/decisions.csv]
import csv, math, statistics, sys
from collections import defaultdict
from pathlib import Path


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def fisher_two_sided(a, b, c, d):
    def p_of(x):
        r1, c1, n = a + b, a + c, a + b + c + d
        return math.comb(c1, x) * math.comb(n - c1, r1 - x) / math.comb(n, r1)
    r1, c1, n = a + b, a + c, a + b + c + d
    p0 = p_of(a)
    return min(1.0, sum(p_of(x) for x in range(max(0, r1 + c1 - n), min(r1, c1) + 1) if p_of(x) <= p0 + 1e-12))


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("decisions.csv"))
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    by = defaultdict(list)
    for r in rows:
        by[r["condition"]].append(r)
    print(f"{len(rows)} quyết định, {len({r['reviewer'] for r in rows})} người, {len({r['mr'] for r in rows})} MR")
    stat = {}
    for cond in sorted(by):
        rs = by[cond]
        ok = sum((r["decision"] == "approve") == (r["truth"] == "correct") for r in rs)
        wrong = [r for r in rs if r["truth"] == "wrong"]
        leak = sum(r["decision"] == "approve" for r in wrong)
        mins = [float(r["minutes"]) for r in rs if r["minutes"].strip()]
        lo, hi = wilson(ok, len(rs))
        stat[cond] = (ok, len(rs), leak, len(wrong))
        print(f"{cond}: đúng {ok}/{len(rs)} [{lo:.0%};{hi:.0%}] · duyệt nhầm {leak}/{len(wrong)} · "
              f"phút trung vị {statistics.median(mins) if mins else '-'} (n={len(mins)})")
    if {"A", "B"} <= stat.keys():
        (ka, na, la, wa), (kb, nb, lb, wb) = stat["A"], stat["B"]
        print(f"Fisher (coi quyết định độc lập — chỉ minh hoạ cỡ mẫu): đúng p={fisher_two_sided(ka, na - ka, kb, nb - kb):.3f}, "
              f"duyệt nhầm p={fisher_two_sided(la, wa - la, lb, wb - lb):.3f}")
    for q in ("likert_g1", "likert_g2", "likert_caller", "likert_nodebug"):
        v = [float(r[q]) for r in by.get("B", []) if r.get(q, "").strip()]
        if v:
            print(f"{q}: trung vị {statistics.median(v)} (n={len(v)})")


if __name__ == "__main__":
    main()
