"""Tạo repo đồ chơi `benchmark_repos/toy-claim` + 3 bug mẫu để ai cũng chạy được pipeline từ ngày 1.
python benchmark_proxy/toy/make_toy.py   → in ra đường dẫn repo, ghi bug vào benchmark_proxy/bugs/toy_00x
"""
import json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / "benchmark_repos" / "toy-claim"
BUGS = ROOT / "benchmark_proxy" / "bugs"

BUGGY = {
    "toy_claim/money.py": '''def parse_money(s: str) -> int:
    """'1.234.567' -> 1234567 (dấu chấm phân cách hàng nghìn kiểu VN)."""
    s = s.strip().replace(" ", "")
    return int(float(s))
''',
    "toy_claim/claims.py": '''def total_cost(items: list[dict]) -> int:
    return sum(it["amount"] for it in items)


def dedupe_diagnoses(codes: list[str]) -> list[str]:
    return list(set(codes))
''',
}
FIXES = [
    ("toy_001", "toy_claim/money.py", "Số tiền '1.234.567' bị đọc thành 1 (hoặc lỗi) thay vì 1234567.",
     '''def parse_money(s: str) -> int:
    """'1.234.567' -> 1234567 (dấu chấm phân cách hàng nghìn kiểu VN)."""
    s = s.strip().replace(" ", "").replace(".", "")
    return int(s)
''',
     "from toy_claim.money import parse_money\n\ndef test_thousands():\n    assert parse_money('1.234.567') == 1234567\n"),
    ("toy_002", "toy_claim/claims.py", "total_cost bị crash (KeyError) khi một dòng chi phí không có trường amount.",
     '''def total_cost(items: list[dict]) -> int:
    return sum(it.get("amount", 0) or 0 for it in items)


def dedupe_diagnoses(codes: list[str]) -> list[str]:
    return list(set(codes))
''',
     "from toy_claim.claims import total_cost\n\ndef test_missing_amount():\n    assert total_cost([{'amount': 5}, {}]) == 5\n"),
    ("toy_003", "toy_claim/claims.py", "dedupe_diagnoses làm mất thứ tự xuất hiện của các mã chẩn đoán.",
     '''def total_cost(items: list[dict]) -> int:
    return sum(it.get("amount", 0) or 0 for it in items)


def dedupe_diagnoses(codes: list[str]) -> list[str]:
    return list(dict.fromkeys(codes))
''',
     "from toy_claim.claims import dedupe_diagnoses\n\ndef test_order_kept():\n    assert dedupe_diagnoses(['J01', 'A00', 'J01', 'B20']) == ['J01', 'A00', 'B20']\n"),
]


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], check=True, capture_output=True, text=True).stdout.strip()


def main():
    if REPO.exists():
        print("đã có", REPO); return
    REPO.mkdir(parents=True)
    git("init", "-q"); git("config", "user.email", "toy@local"); git("config", "user.name", "toy")
    (REPO / "toy_claim").mkdir(); (REPO / "toy_claim/__init__.py").write_text("", encoding="utf-8")
    (REPO / "conftest.py").write_text("", encoding="utf-8")   # để pytest thêm root repo vào sys.path
    for f, c in BUGGY.items():
        (REPO / f).write_text(c, encoding="utf-8")
    git("add", "-A"); git("commit", "-qm", "init (buggy)")
    for bid, f, issue, fixed, test in FIXES:
        B = git("rev-parse", "HEAD")
        (REPO / f).write_text(fixed, encoding="utf-8"); git("commit", "-qam", f"fix {bid}")
        G = git("rev-parse", "HEAD")
        d = BUGS / bid; d.mkdir(parents=True, exist_ok=True)
        (d / "bug.json").write_text(json.dumps(dict(id=bid, repo="toy-claim", B=B, G=G, files=[f], issue_text=issue),
                                               ensure_ascii=False, indent=2), encoding="utf-8")
        (d / "test_g.py").write_text(test, encoding="utf-8")
    print(REPO)


if __name__ == "__main__":
    main()
