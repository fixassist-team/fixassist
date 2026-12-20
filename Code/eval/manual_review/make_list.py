# Danh sách bản vá ĐÃ vượt test ẩn (fixed=true) để hai người đọc tay độc lập (đánh giá lần 2, P2: báo Cohen κ).
# Dùng: python eval/manual_review/make_list.py results_v2_rescored results_v2 --sample 60 --seed 0 > eval/manual_review/manual_review.csv
# Mỗi người điền cột của mình: correct (sửa đúng tổng quát) / overfit (chỉ đúng ca test) / unsure. Không xem cột của người kia.
import argparse, csv, json, random, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("roots", nargs="+")
ap.add_argument("--sample", type=int, default=60)
ap.add_argument("--seed", type=int, default=0)
a = ap.parse_args()
rows = []
for root in a.roots:
    for p in sorted(Path(root).glob("*/*/*/s*.json")):
        eng, mode, bug = p.parts[-4:-1]
        if eng == "agentic" and "rescored" not in root:
            continue                                   # agentic lấy từ bản đã chấm lại
        r = json.loads(p.read_text())
        if r.get("fixed") and r.get("proposed"):
            rows.append({"id": "", "bug": bug, "engine": eng, "mode": mode, "seed": p.stem, "json": str(p),
                         "reviewer1": "", "reviewer2": "", "note": ""})
random.Random(a.seed).shuffle(rows)
rows = rows[:a.sample]
for i, r in enumerate(rows, 1):
    r["id"] = f"V{i:03d}"
w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
w.writeheader(); w.writerows(rows)
