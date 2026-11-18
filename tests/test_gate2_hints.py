"""Issue #25: với caller HIGH, Cổng 2 liệt kê file:line + gợi ý cần sửa gì."""
from pathlib import Path
from fixassist.ci.report import gate2_markdown
from fixassist.gate2_impact import caller_hints, gate2

MONEY_B = "def parse_money(s):\n    return int(s)\n"


def run_gate(tmp_path: Path, before: str, after: str, callers: dict[str, str], target: str = "money.py"):
    for rel, src in {target: after, **callers}.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(src, encoding="utf-8")
    return gate2(tmp_path, {target: before}, {target: after})


def test_missing_required_param_hint(tmp_path: Path):
    r = run_gate(tmp_path, MONEY_B, "def parse_money(s, sep):\n    return int(s)\n",
                 {"a.py": "from money import parse_money\n\nparse_money('1')\n",
                  "b.py": "from money import parse_money\nparse_money('1', ',')\n"})       # b.py không gãy
    assert r.label == "HIGH"
    assert caller_hints(r) == [
        "a.py:3 `parse_money('1')` → truyền thêm 'sep' vào lời gọi (signature mới: `parse_money(s, sep)`); "
        "hoặc cho 'sep' giá trị mặc định trong signature để giữ tương thích"]


def test_renamed_keyword_hint(tmp_path: Path):
    r = run_gate(tmp_path, MONEY_B, "def parse_money(text):\n    return int(text)\n",
                 {"a.py": "from money import parse_money\nparse_money(s='1')\n"})
    assert caller_hints(r) == ["a.py:2 `parse_money(s='1')` → đổi `s=` thành `text=` (tham số có vẻ được đổi tên)"]


def test_too_many_positional_hint(tmp_path: Path):
    r = run_gate(tmp_path, "def f(a, b):\n    pass\n", "def f(a):\n    pass\n",
                 {"a.py": "from money import f\nf(1, 2)\n"})
    assert caller_hints(r) == ["a.py:2 `f(1, 2)` → bớt đối số vị trí, chỉ còn 1 (signature mới: `f(a)`); "
                               "tham số đã bị bỏ: 'b'"]


def test_removed_function_renamed_hint(tmp_path: Path):
    """Mẫu S9 (mc_014): đổi tên hàm, caller qua alias vẫn dùng tên cũ."""
    r = run_gate(tmp_path, "def is_excluded_facility(fid):\n    return False\n",
                 "def is_facility_excluded(fid):\n    return False\n",
                 {"report.py": "from elig import is_excluded_facility as excluded\nexcluded('BV')\n"},
                 target="elig.py")
    assert r.label == "HIGH"
    (hint,) = caller_hints(r)
    assert hint.startswith("report.py:2 `excluded('BV')` → có vẻ 'is_excluded_facility' được đổi tên thành "
                           "'is_facility_excluded'")
    assert "`is_excluded_facility = is_facility_excluded`" in hint


def test_method_caller_hint(tmp_path: Path):
    r = run_gate(tmp_path, "class Calc:\n    def compute(self, a):\n        return a\n",
                 "class Calc:\n    def compute(self, a, b):\n        return a\n",
                 {"use.py": "from calc import Calc\nobj = Calc()\nobj.compute(1)\n"}, target="calc.py")
    assert caller_hints(r) == ["use.py:3 `obj.compute(1)` → truyền thêm 'b' vào lời gọi "
                               "(signature mới: `compute(self, a, b)`); hoặc cho 'b' giá trị mặc định trong "
                               "signature để giữ tương thích"]


def test_no_hint_unless_high(tmp_path: Path):
    compat = run_gate(tmp_path, MONEY_B, "def parse_money(s, sep='.'):\n    return int(s)\n",
                      {"a.py": "from money import parse_money\nparse_money('1')\n"})
    assert compat.label == "REVIEW" and caller_hints(compat) == []
    low = run_gate(tmp_path, MONEY_B, MONEY_B, {})
    assert caller_hints(low) == []


def test_markdown_lists_callers_to_fix(tmp_path: Path):
    r = run_gate(tmp_path, MONEY_B, "def parse_money(s, sep):\n    return int(s)\n",
                 {"a.py": "from money import parse_money\nparse_money('1')\n"})
    md = gate2_markdown(r, "MR !1")
    assert "**Caller cần rà/sửa (1):**" in md
    assert "  - [ ] a.py:2 `parse_money('1')` → truyền thêm 'sep'" in md
    assert md.count("GỢI Ý") == 0                          # không lặp lại trong mục "Lý do"
