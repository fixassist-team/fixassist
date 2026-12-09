"""Owner #6.  python eval/metrics.py results/ > metrics.csv

Chỉ số đánh giá cổng theo đúng phương pháp (thay cho 'overfit = proposed - fix' đã bị rút):
hai tập {proposed} và {fixed} KHÔNG lồng nhau, nên hiệu của hai tỉ lệ không có nghĩa.
Thay bằng MA TRẬN NHẦM LẪN của cổng (proposed × fixed):

  - precision_proposed = P(fixed | proposed)          -- bản vá được đề xuất thì đúng bao nhiêu
  - accept_wrong       = P(proposed | not fixed)       -- bản vá SAI vẫn bị cổng cho qua (chấp nhận sai)
  - reject_wrong       = P(not proposed | fixed)       -- bản vá ĐÚNG bị cổng loại (từ chối sai) = chi phí của cổng

Mọi tỉ lệ kèm khoảng tin cậy Wilson 95%. Lưu ý: so sánh GIỮA các mode phải ghép cặp
theo (bug, seed) rồi kiểm định McNemar (xem eval/make_tables.py), KHÔNG lấy hiệu hai tỉ lệ tổng.
"""
import csv, json, math, sys
from collections import defaultdict
from pathlib import Path


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson cho tỉ lệ k/n."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def fmt(k: int, n: int) -> tuple[str, str]:
    lo, hi = wilson(k, n)
    return (f"{(k / n if n else 0):.3f}", f"[{lo:.2f};{hi:.2f}]")


def load_norm(root: str):
    """Đọc mọi JSON; lượt LỖI (timeout/parse, thiếu 'fixed') tính là fixed=False, proposed=False
    (bản vá không dùng được = KHÔNG fix), không bỏ đi để khỏi thổi phồng fix%. Trả (rows, n_failed)."""
    rows = [json.loads(p.read_text()) for p in Path(root).rglob("*.json")]
    n_failed = 0
    for r in rows:
        if "fixed" not in r:
            n_failed += 1
            r.setdefault("fixed", False)
            r.setdefault("proposed", False)
            r.setdefault("gate1", None)
            r.setdefault("gate2", None)
            r.setdefault("patch", None)
            r.setdefault("seconds", r.get("seconds", 0))
    return rows, n_failed


def main(root: str) -> None:
    rows, n_failed = load_norm(root)
    if n_failed:
        print(f"# {n_failed} lượt LỖI (timeout/parse) tính là không-fix, không-đề-xuất", file=sys.stderr)
    g = defaultdict(list)
    for r in rows:
        g[f'{r.get("engine", "procedural")}/{r["mode"]}'].append(r)

    w = csv.writer(sys.stdout)
    w.writerow(["engine/mode", "n",
                "fix_rate", "fix_ci",
                "proposed_rate",
                "precision_proposed", "prec_ci",   # P(fixed | proposed)
                "accept_wrong",                      # P(proposed | not fixed)  -- chấp nhận sai
                "reject_wrong",                      # P(not proposed | fixed)  -- từ chối sai
                "bug_discriminating_rate", "evidence_inadequate_closure",
                "high_risk_rate",
                "avg_tokens", "avg_tool_calls", "avg_seconds"])

    for m, rs in sorted(g.items()):
        n = len(rs)
        n_fixed = sum(1 for r in rs if r["fixed"])
        n_wrong = n - n_fixed
        prop = [r for r in rs if r["proposed"]]
        n_prop = len(prop)
        prop_fixed = sum(1 for r in prop if r["fixed"])
        prop_wrong = sum(1 for r in prop if not r["fixed"])
        notprop_fixed = sum(1 for r in rs if not r["proposed"] and r["fixed"])

        inad = sum(1 for r in prop if not (r["gate1"] and r["gate1"]["ok"]))
        disc = sum(1 for r in rs if r["gate1"] and r["gate1"]["role"] == "bug_discriminating")
        high = sum(1 for r in rs if r["gate2"] and r["gate2"]["label"] == "HIGH")
        tok = sum((r["patch"] or {}).get("tokens", 0) for r in rs)
        calls = sum((r["patch"] or {}).get("tool_calls", 0) for r in rs)

        fix_r, fix_ci = fmt(n_fixed, n)
        prec_r, prec_ci = fmt(prop_fixed, n_prop)
        w.writerow([m, n,
                    fix_r, fix_ci,
                    f"{n_prop / n:.3f}",
                    prec_r, prec_ci,
                    f"{(prop_wrong / n_wrong) if n_wrong else 0:.3f}",
                    f"{(notprop_fixed / n_fixed) if n_fixed else 0:.3f}",
                    f"{disc / n:.3f}", f"{inad / max(n_prop, 1):.3f}",
                    f"{high / n:.3f}",
                    tok // n, f"{calls / n:.1f}", f"{sum(r['seconds'] for r in rs) / n:.1f}"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results")
