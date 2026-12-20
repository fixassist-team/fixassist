# Cohen κ giữa hai người đọc tay trên manual_review.csv (cột reviewer1, reviewer2; bỏ dòng thiếu nhãn).
# Dùng: python eval/manual_review/kappa.py eval/manual_review/manual_review.csv
import csv, sys
from collections import Counter

rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")) if r["reviewer1"].strip() and r["reviewer2"].strip()]
n = len(rows)
if n == 0:
    sys.exit("chưa có dòng nào đủ hai nhãn")
po = sum(r["reviewer1"].strip() == r["reviewer2"].strip() for r in rows) / n
c1 = Counter(r["reviewer1"].strip() for r in rows); c2 = Counter(r["reviewer2"].strip() for r in rows)
pe = sum(c1[k] * c2[k] for k in set(c1) | set(c2)) / (n * n)
kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
over = sum(r["reviewer1"].strip() == r["reviewer2"].strip() == "overfit" for r in rows)
print(f"n={n} đồng thuận={po:.2f} κ={kappa:.2f} · cả hai cùng chấm overfit: {over} ({over / n:.0%})")
