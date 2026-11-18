"""Owner #6. python eval/metrics.py results/ > metrics.csv"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path

rows = [json.loads(p.read_text()) for p in Path(sys.argv[1]).rglob("*.json")]
g = defaultdict(list)
for r in rows:
    g[f'{r.get("engine", "procedural")}/{r["mode"]}'].append(r)    # so sánh engine × mode
w = csv.writer(sys.stdout)
w.writerow(["engine/mode", "n", "fix_rate", "proposed_rate", "evidence_inadequate_closure", "bug_discriminating_rate",
            "high_risk_rate", "avg_tokens", "avg_tool_calls", "avg_seconds"])
for m, rs in sorted(g.items()):
    n = len(rs)
    prop = [r for r in rs if r["proposed"]]
    inad = sum(1 for r in prop if not (r["gate1"] and r["gate1"]["ok"]))
    disc = sum(1 for r in rs if r["gate1"] and r["gate1"]["role"] == "bug_discriminating")
    high = sum(1 for r in rs if r["gate2"] and r["gate2"]["label"] == "HIGH")
    tok = sum((r["patch"] or {}).get("tokens", 0) for r in rs)
    calls = sum((r["patch"] or {}).get("tool_calls", 0) for r in rs)
    w.writerow([m, n, f"{sum(bool(r['fixed']) for r in rs)/n:.3f}", f"{len(prop)/n:.3f}",
                f"{inad/max(len(prop),1):.3f}", f"{disc/n:.3f}", f"{high/n:.3f}", tok // n, f"{calls/n:.1f}",
                f"{sum(r['seconds'] for r in rs)/n:.1f}"])
