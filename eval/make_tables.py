"""Owner #6.  python eval/make_tables.py results/ [--engine agentic] > tables.md

Sinh MỌI bảng kết quả từ file JSON thô, không gõ tay số (theo góp ý đánh giá):
  (1) Bảng tóm tắt mỗi engine/mode: fix%, độ chính xác đề xuất P(đúng|đề xuất),
      chấp nhận sai P(đề xuất|sai) = tỉ lệ bản vá sai lọt qua, từ chối sai P(không đề xuất|đúng) (+ Wilson 95%).
      Lưu ý: "chấp nhận sai" KHÔNG phải 1 − độ chính xác; mẫu số là số lượt sai, không phải số lượt đề xuất.
  (2) So sánh GHÉP CẶP giữa các mode theo (bug, seed) bằng kiểm định McNemar — thay cho việc
      lấy hiệu hai tỉ lệ tổng (vốn chỉ là nhiễu lấy mẫu khi cổng không đổi bản vá).

Dùng chung công thức Wilson với eval/metrics.py.
"""
import argparse, json, math, statistics
from collections import defaultdict
from pathlib import Path


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{100*k/n:.0f}% [{100*lo:.0f};{100*hi:.0f}] ({k}/{n})" if n else "-"


def mcnemar(pairs):
    """pairs: list[(a_fixed, b_fixed)] đã ghép cặp theo (bug,seed). Trả (b, c, p_value).
    b = a đúng & b sai; c = a sai & b đúng. p: nhị thức chính xác hai phía trên b+c lần thử."""
    b = sum(1 for a, x in pairs if a and not x)
    c = sum(1 for a, x in pairs if x and not a)
    nd = b + c
    if nd == 0:
        return b, c, 1.0
    k = min(b, c)
    # p hai phía = 2 * sum_{i=0}^{k} C(nd,i) 0.5^nd, kẹp ở 1
    tail = sum(math.comb(nd, i) for i in range(k + 1)) * (0.5 ** nd)
    return b, c, min(1.0, 2 * tail)


def bench_of(bug_id):
    if bug_id.startswith(("toy_",)): return "toy"
    if bug_id.startswith("mc_"): return "mini-claim"
    if bug_id.startswith(("bip_", "ydl_")): return "BugsInPy"
    if bug_id.startswith("qb_"): return "QuixBugs"
    if bug_id.startswith("gn_"): return "GreenNode"
    return "khác"


def load(root, engine):
    rows = [json.loads(p.read_text()) for p in Path(root).rglob("*.json")]
    n_failed = 0
    for r in rows:                      # lượt LỖI (thiếu 'fixed') = không-fix, không-đề-xuất (không bỏ)
        if "fixed" not in r:
            n_failed += 1
            r.setdefault("fixed", False)
            r.setdefault("proposed", False)
    if n_failed:
        import sys
        print(f"# {n_failed} lượt LỖI toàn bộ (timeout/parse) tính là không-fix", file=sys.stderr)
    return [r for r in rows if r.get("engine", "procedural") == engine]


def summary_table(rows):
    g = defaultdict(list)
    for r in rows:
        g[(bench_of(r["bug_id"]), r["mode"])].append(r)
    out = ["| benchmark | mode | fix% [CI] | độ chính xác đề xuất P(đúng∣đề xuất) | chấp nhận sai P(đề xuất∣sai) | từ chối sai P(không đề xuất∣đúng) |",
           "|---|---|---|---|---|---|"]
    for (bench, mode), rs in sorted(g.items()):
        n = len(rs); nf = sum(1 for r in rs if r["fixed"]); nw = n - nf
        prop = [r for r in rs if r["proposed"]]
        pf = sum(1 for r in prop if r["fixed"]); pw = len(prop) - pf
        npf = sum(1 for r in rs if not r["proposed"] and r["fixed"])
        out.append(f"| {bench} | {mode} | {pct(nf,n)} | {pct(pf,len(prop))} | {pct(pw,nw)} | {pct(npf,nf)} |")
    return "\n".join(out)


def pooled_table(rows):
    """Gộp bốn benchmark theo lượt (không phải trung bình bốn tỉ lệ) + chi phí: token và giây, trung bình và trung vị mỗi lượt."""
    g = defaultdict(list)
    for r in rows:
        g[r["mode"]].append(r)
    out = ["| mode | fix% [CI] | độ chính xác đề xuất | chấp nhận sai | từ chối sai | token TB / trung vị | giây TB / trung vị |",
           "|---|---|---|---|---|---|---|"]
    for mode, rs in sorted(g.items()):
        n = len(rs); nf = sum(1 for r in rs if r["fixed"]); nw = n - nf
        prop = [r for r in rs if r["proposed"]]
        pf = sum(1 for r in prop if r["fixed"]); pw = len(prop) - pf
        npf = sum(1 for r in rs if not r["proposed"] and r["fixed"])
        tok = [((r.get("patch") or {}).get("tokens") or 0) for r in rs]
        sec = [r.get("seconds") or 0 for r in rs]
        out.append(f"| {mode} | {pct(nf, n)} | {pct(pf, len(prop))} | {pct(pw, nw)} | {pct(npf, nf)} | "
                   f"{statistics.mean(tok)/1000:.0f}k / {statistics.median(tok)/1000:.1f}k | {statistics.mean(sec):.0f} / {statistics.median(sec):.0f} |")
    return "\n".join(out)


def paired_table(rows, comparisons, group=bench_of):
    out = ["| benchmark | so sánh (A vs B) | A đúng/B sai | B đúng/A sai | p (McNemar) |",
           "|---|---|---|---|---|"]
    bykey = {}
    for r in rows:
        bykey[(r["bug_id"], r.get("seed", 0), r["mode"])] = bool(r["fixed"])
    benches = sorted({group(r["bug_id"]) for r in rows})
    seeds = sorted({r.get("seed", 0) for r in rows})
    bugs = sorted({r["bug_id"] for r in rows})
    for bench in benches:
        for a, b in comparisons:
            pairs = []
            for bug in bugs:
                if group(bug) != bench:
                    continue
                for s in seeds:
                    ka, kb = (bug, s, a), (bug, s, b)
                    if ka in bykey and kb in bykey:
                        pairs.append((bykey[ka], bykey[kb]))
            if not pairs:
                continue
            bb, cc, p = mcnemar(pairs)
            star = " *" if p < 0.05 else ""
            out.append(f"| {bench} | {a} vs {b} | {bb} | {cc} | {p:.3f}{star} |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--engine", default="agentic")
    a = ap.parse_args()
    rows = load(a.root, a.engine)
    print(f"# Bảng kết quả — engine {a.engine} ({len(rows)} lượt)\n")
    print("## 1. Tóm tắt theo benchmark × mode (Wilson 95%)\n")
    print(summary_table(rows))
    print("\n## 2. So sánh ghép cặp fix% theo (bug, seed) — McNemar\n")
    print("Cột B/C là số cặp lệch; `*` = p < 0,05. Nếu B≈C và p lớn: chênh lệch chỉ là nhiễu lấy mẫu.\n")
    comparisons = [("no-gate", "gate"),
                   ("gate", "gate+feedback"),
                   ("gate+resample", "gate+feedback")]
    print(paired_table(rows, comparisons))
    print("\n## 3. Gộp bốn benchmark theo lượt + chi phí mỗi lượt\n")
    print(pooled_table(rows))
    print("\n## 4. McNemar gộp mọi benchmark (ghép cặp theo (bug, seed) trên toàn bộ lỗi; = cộng số cặp lệch của bảng 2)\n")
    print(paired_table(rows, comparisons, group=lambda _bug: "gộp"))


if __name__ == "__main__":
    main()
