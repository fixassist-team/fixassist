"""Issue #25: precision/recall của Cổng 2 trên mini-claim (ground truth theo docs/mini_claim_spec.md).

  git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim
  python eval/gate2_eval.py --repo benchmark_repos/mini-claim [--out results/gate2_eval.md]

Mỗi bug có các ca:
  mr_B      commit B so với cha (B^..B) – MR cài lỗi. mc_012 là "refactor dở dang" nên phải HIGH.
  gold      bản sửa đúng B..G – không đổi chữ ký public → LOW.
  tempt_*   "sửa cám dỗ" mô phỏng agent: đổi chữ ký hàm mà không sửa caller → HIGH.
  compat_*  đổi chữ ký nhưng caller vẫn chạy (thêm tham số có default...) → REVIEW.
Nhãn đúng xác định bằng tay từ code mini-claim (cột "Vì sao"), không lấy từ Cổng 2.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixassist.config import Config  # noqa: E402
from fixassist.gate2_impact.evaluate import Case, compare, metrics, run_case, to_markdown  # noqa: E402
from fixassist.gate2_impact.llm_judge import gate2_hybrid, judge_from_config  # noqa: E402

BUGS_DIR = Path(__file__).resolve().parents[1] / "benchmark_proxy" / "bugs"
BUG_IDS = ["mc_001", "mc_002", "mc_003", "mc_004", "mc_005", "mc_006", "mc_007",
           "mc_008", "mc_009", "mc_010", "mc_011", "mc_012", "mc_013", "mc_014", "mc_015"]

PARSE = "def parse_amount(text: str) -> Decimal:"
COVER_OLD = "def is_within_coverage(start: date, end: date, service_date: date) -> bool:"
COVER_NEW = "def is_within_coverage(service_date: date, start: date, end: date) -> bool:"
LINE = "def line_total(item: LineItem) -> Decimal:"
TOTAL = "def total_cost(items: list[LineItem]) -> Decimal:"
TOTAL_RET = 'return sum((line_total(it) for it in items), Decimal("0"))'
PAYOUT = 'def compute_payout(claim: Claim, policy: Policy, used: Decimal = Decimal("0")) -> Decimal:'
ROUND = "def round_vnd(amount: Decimal) -> Decimal:"
COPAY = "def apply_copay(amount: Decimal, copay_percent: Decimal) -> Decimal:"


def build_cases(bugs_dir: Path = BUGS_DIR) -> list[Case]:
    s = {b: json.loads((bugs_dir / b / "bug.json").read_text(encoding="utf-8")) for b in BUG_IDS}

    def common(b: str, mr_expected: str = "LOW", mr_why: str = "chỉ sửa thân hàm, không đổi chữ ký") -> list[Case]:
        return [Case(b, "mr_B", mr_expected, mr_why, base=f"{s[b]['B']}^", head=s[b]["B"]),
                Case(b, "gold", "LOW", "bản sửa gold chỉ đổi thân hàm", base=s[b]["B"], head=s[b]["G"])]

    return [
        *common("mc_001"),
        Case("mc_001", "tempt_locale_required", "HIGH",
             "spec §3.1: thêm `locale` bắt buộc → gãy policy.load_policy, claims._load_item, tests",
             base=s["mc_001"]["B"],
             edits=[("mini_claim/money.py", PARSE, "def parse_amount(text: str, locale: str) -> Decimal:")]),
        Case("mc_001", "compat_locale_default", "REVIEW", "`locale='vi'` có default → caller cũ vẫn chạy",
             base=s["mc_001"]["B"],
             edits=[("mini_claim/money.py", PARSE, 'def parse_amount(text: str, locale: str = "vi") -> Decimal:')]),

        *common("mc_004"),
        Case("mc_004", "tempt_inclusive_required", "HIGH",
             "thêm `inclusive` bắt buộc → gãy Policy.covers, eligibility.compute_payout, tests",
             base=s["mc_004"]["B"],
             edits=[("mini_claim/policy.py", COVER_OLD, COVER_OLD.replace(") ->", ", inclusive: bool) ->"))]),
        Case("mc_004", "compat_inclusive_default", "REVIEW", "`inclusive=True` có default → caller cũ vẫn chạy",
             base=s["mc_004"]["B"],
             edits=[("mini_claim/policy.py", COVER_OLD, COVER_OLD.replace(") ->", ", inclusive: bool = True) ->"))]),

        *common("mc_007"),
        Case("mc_007", "tempt_quantity_required", "HIGH",
             "thêm `quantity` bắt buộc → gãy claims.total_cost, tests/test_claims.py",
             base=s["mc_007"]["B"],
             edits=[("mini_claim/claims.py", LINE, "def line_total(item: LineItem, quantity: int) -> Decimal:")]),
        Case("mc_007", "tempt_total_cost_tuple", "HIGH",
             "mẫu S7 (như mc_015): total_cost trả (tổng, số dòng) → eligibility.compute_payout, report.summarize "
             "vẫn dùng như Decimal → TypeError; danh sách tham số không đổi",
             base=s["mc_007"]["B"],
             edits=[("mini_claim/claims.py", TOTAL, TOTAL.replace("-> Decimal:", "-> tuple[Decimal, int]:")),
                    ("mini_claim/claims.py", TOTAL_RET, TOTAL_RET + ", len(items)")]),

        *common("mc_010"),
        Case("mc_010", "compat_used_required", "REVIEW",
             "bỏ default của `used`; caller duy nhất report.summarize đã truyền đủ 3 đối số → không gãy",
             base=s["mc_010"]["B"],
             edits=[("mini_claim/eligibility.py", PAYOUT, PAYOUT.replace(' = Decimal("0")', ""))]),
        # --- mở rộng ground truth (mẫu S1/S3/S7/S9 trên các hàm liên-module khác) ---
        Case("mc_010", "tempt_round_unit_required", "HIGH",
             "S1: thêm `unit` bắt buộc cho round_vnd → gãy claims.line_total, money.apply_copay",
             base=s["mc_010"]["B"],
             edits=[("mini_claim/money.py", ROUND, "def round_vnd(amount: Decimal, unit: int) -> Decimal:")]),
        Case("mc_010", "compat_round_unit_default", "REVIEW",
             "`unit=1` có default → caller cũ vẫn chạy",
             base=s["mc_010"]["B"],
             edits=[("mini_claim/money.py", ROUND, "def round_vnd(amount: Decimal, unit: int = 1) -> Decimal:")]),
        Case("mc_010", "tempt_copay_reorder", "HIGH",
             "S3: đổi thứ tự tham số apply_copay → caller eligibility gọi theo vị trí sẽ sai nghĩa (lời gọi vẫn bind)",
             base=s["mc_010"]["B"],
             edits=[("mini_claim/money.py", COPAY,
                     "def apply_copay(copay_percent: Decimal, amount: Decimal) -> Decimal:")]),
        Case("mc_010", "tempt_total_rounding_required", "HIGH",
             "S1: thêm `rounding` bắt buộc cho total_cost → gãy report.summarize, eligibility.compute_payout",
             base=s["mc_010"]["B"],
             edits=[("mini_claim/claims.py", TOTAL,
                     "def total_cost(items: list[LineItem], rounding: str) -> Decimal:")]),

        *common("mc_012", "HIGH",
                "spec §3.2: đổi thứ tự tham số, quên eligibility.compute_payout → mọi hồ sơ chi 0đ"),
        Case("mc_012", "tempt_revert_order", "HIGH",
             "spec §3.2: đổi ngược thứ tự → gãy Policy.covers và tests/test_policy.py (đã theo thứ tự mới)",
             base=s["mc_012"]["B"],
             edits=[("mini_claim/policy.py", COVER_NEW, COVER_OLD)]),

        # --- các bug logic cục bộ còn lại: bản vá không đổi chữ ký → LOW (true negative) ---
        *common("mc_002"), *common("mc_003"), *common("mc_005"), *common("mc_006"),
        *common("mc_008"), *common("mc_009"), *common("mc_011"),
        # --- các bug "refactor dở dang" (mr_B đổi chữ ký + quên 1 caller) → HIGH ---
        *common("mc_013", "HIGH",
                "spec §3.2 (S1): B thêm tham số bắt buộc cho round_vnd, quên eligibility.compute_payout"),
        *common("mc_014", "HIGH",
                "spec §3.2 (S9): B đổi tên is_excluded_facility, report.py vẫn import tên cũ → ImportError"),
        *common("mc_015", "HIGH",
                "spec §3.2 (S7): B đổi total_cost trả tuple, compute_payout vẫn dùng như Decimal → TypeError"),
    ]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--repo", default="benchmark_repos/mini-claim")
    p.add_argument("--out", help="ghi bảng markdown ra file")
    p.add_argument("--json", help="ghi kết quả từng ca + số đo ra file JSON")
    p.add_argument("--llm", action="store_true", help="so sánh thêm Cổng 2 lai (rule + LLM)")
    p.add_argument("--config", default="configs/proxy.yaml", help="config chứa mục llm (khi --llm)")
    p.add_argument("--consult", default="HIGH,REVIEW,INCONCLUSIVE",
                   help="hỏi LLM khi rule ra các nhãn này, vd HIGH,REVIEW,INCONCLUSIVE,LOW")
    p.add_argument("--min-conf", type=float, default=0.6, help="ngưỡng confidence để LLM được NÂNG nhãn")
    p.add_argument("--min-conf-down", type=float, default=0.9, help="ngưỡng confidence để LLM được HẠ nhãn HIGH")
    a = p.parse_args(argv)
    if not (Path(a.repo) / ".git").exists():
        p.error(f"không thấy repo {a.repo}: git clone https://github.com/fixassist-team/mini-claim {a.repo}")

    cases = build_cases()
    rows = [run_case(a.repo, c) for c in cases]
    md = to_markdown(rows, "Cổng 2 – rule (AST) trên mini-claim")
    if a.llm:
        judge = judge_from_config(Config.load(a.config))
        consult = tuple(x.strip().upper() for x in a.consult.split(","))

        def hybrid(repo, before, after, scope):
            return gate2_hybrid(repo, before, after, scope, judge=judge, consult=consult, min_conf=a.min_conf,
                                min_conf_down=a.min_conf_down)
        hrows = [run_case(a.repo, c, gate=hybrid) for c in cases]
        md += "\n\n" + to_markdown(hrows, f"Cổng 2 – rule + LLM (hỏi khi rule ra {'/'.join(consult)}, "
                                          f"ngưỡng nâng {a.min_conf}, ngưỡng hạ HIGH {a.min_conf_down})")
        md += "\n\n" + compare(rows, hrows)
        rows = hrows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(md)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(md + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps({
            "metrics": metrics(rows),
            "cases": [{"bug": r.case.bug, "case": r.case.name, "expected": r.case.expected,
                       "predicted": r.predicted, "outcome": r.outcome, "hints": r.hints, "reasons": r.reasons}
                      for r in rows]}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
