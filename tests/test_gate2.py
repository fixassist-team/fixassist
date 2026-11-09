from pathlib import Path
import pytest
from fixassist.gate2_impact import diff_signatures, gate2

BEFORE = "def parse(x):\n    return x\n\nclass A:\n    def run(self, a):\n        pass\n"
AFTER = "def parse(x, strict=False):\n    return x\n\nclass A:\n    def run(self, a):\n        pass\n"

MONEY_B = "def parse_money(s):\n    return int(s)\n"
MONEY_BREAK = "def parse_money(s, sep):\n    return int(s.replace(sep, ''))\n"        # thêm tham số bắt buộc
MONEY_COMPAT = "def parse_money(s, sep='.'):\n    return int(s.replace(sep, ''))\n"    # thêm tham số có default

CALC_B = "class Calc:\n    def compute(self, a):\n        return a\n"
CALC_BREAK = "class Calc:\n    def compute(self, a, b):\n        return a + b\n"
CALC_COMPAT = "class Calc:\n    def compute(self, a, b=0):\n        return a + b\n"


def make_repo(tmp_path: Path, files: dict[str, str]) -> Path:
    for rel, src in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(src, encoding="utf-8")
    return tmp_path


def run_gate(tmp_path: Path, target: str, before: str, after: str, callers: dict[str, str]):
    repo = make_repo(tmp_path, {target: after, **callers})
    return gate2(repo, {target: before}, {target: after})


def test_signature_change_detected():
    items = diff_signatures(BEFORE, AFTER)
    assert [i.symbol for i in items] == ["parse"]


def test_gate2_labels(tmp_path: Path):
    (tmp_path / "m.py").write_text(AFTER)
    (tmp_path / "use.py").write_text("from m import parse\nparse(1)\n")
    assert gate2(tmp_path, {"m.py": BEFORE}, {"m.py": AFTER}).label == "REVIEW"   # thêm param có default
    assert gate2(tmp_path, {"m.py": BEFORE}, {"m.py": BEFORE}).label == "LOW"


# ---- 1. gọi qua import tên

def test_from_import_breaking(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, MONEY_BREAK,
                 {"use.py": "from money import parse_money\n\nparse_money('1')\n"})
    assert r.label == "HIGH"
    assert r.items[0].callers == ["use.py:3 [HIGH] thiếu tham số bắt buộc 'sep'"]
    assert any(x.startswith("HIGH: parse_money @ use.py:3") for x in r.reasons)


def test_from_import_compatible(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, MONEY_COMPAT,
                 {"use.py": "from money import parse_money\nparse_money('1')\nparse_money('1', sep=',')\n"})
    assert r.label == "REVIEW"
    assert len(r.items[0].callers) == 2


def test_relative_import_in_package(tmp_path: Path):
    r = run_gate(tmp_path, "toy/money.py", MONEY_B, MONEY_BREAK,
                 {"toy/__init__.py": "", "toy/claims.py": "from .money import parse_money\nparse_money('1')\n"})
    assert r.label == "HIGH"
    assert r.items[0].callers[0].startswith("toy/claims.py:2 [HIGH]")


# ---- 2. gọi qua module

@pytest.mark.parametrize("src", [
    "import money\nmoney.parse_money('1')\n",
    "import toy.money\ntoy.money.parse_money('1')\n",
    "import toy.money as m\nm.parse_money('1')\n",
    "from toy import money\nmoney.parse_money('1')\n",
])
def test_module_attribute_call(tmp_path: Path, src: str):
    target = "money.py" if src.startswith("import money") else "toy/money.py"
    r = run_gate(tmp_path, target, MONEY_B, MONEY_BREAK, {"toy/__init__.py": "", "use.py": src})
    assert r.label == "HIGH"
    assert r.items[0].callers[0].startswith("use.py:2 [HIGH]")


# ---- 3. method trong class

def test_method_callers(tmp_path: Path):
    calc_after = CALC_BREAK + "\n    def twice(self, a):\n        return self.compute(a) * 2\n"
    calc_before = CALC_B + "\n    def twice(self, a):\n        return self.compute(a) * 2\n"
    use = ("from calc import Calc\n"
           "obj = Calc()\n"
           "obj.compute(1)\n"
           "Calc.compute(obj, 1)\n"
           "Calc().compute(1, 2)\n")
    r = run_gate(tmp_path, "calc.py", calc_before, calc_after, {"use.py": use})
    assert [i.symbol for i in r.items] == ["Calc.compute"]
    assert r.label == "HIGH"
    callers = r.items[0].callers
    assert "calc.py:6 [HIGH] thiếu tham số bắt buộc 'b'" in callers           # self.compute(a)
    assert "use.py:3 [HIGH] thiếu tham số bắt buộc 'b'" in callers            # obj.compute(1)
    assert "use.py:4 [HIGH] thiếu tham số bắt buộc 'b'" in callers            # Calc.compute(obj, 1)
    assert "use.py:5 [REVIEW] lời gọi vẫn tương thích với signature mới" in callers   # Calc().compute(1, 2)


def test_method_compatible(tmp_path: Path):
    r = run_gate(tmp_path, "calc.py", CALC_B, CALC_COMPAT,
                 {"use.py": "import calc\nc = calc.Calc()\nc.compute(1)\n"})
    assert r.label == "REVIEW"
    assert r.items[0].callers == ["use.py:3 [REVIEW] lời gọi vẫn tương thích với signature mới"]


def test_method_unknown_receiver_inconclusive(tmp_path: Path):
    r = run_gate(tmp_path, "calc.py", CALC_B, CALC_COMPAT,
                 {"use.py": "import calc\n\ndef f(x):\n    return x.compute(1)\n"})
    assert r.label == "INCONCLUSIVE"


# ---- 4. alias

def test_alias_import(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, MONEY_BREAK,
                 {"use.py": "from money import parse_money as pm\npm('1')\nparse_money = len\nparse_money('x')\n"})
    assert r.label == "HIGH"
    assert r.items[0].callers == ["use.py:2 [HIGH] thiếu tham số bắt buộc 'sep'"]   # parse_money('x') là hàm khác


# ---- nhãn & trường hợp biên

def test_unrelated_same_name_not_counted(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, MONEY_BREAK,
                 {"other.py": "def parse_money(s):\n    return s\nparse_money('1')\n"})
    assert r.items[0].callers == []
    assert r.label == "REVIEW"
    assert any("không tìm thấy caller" in x for x in r.reasons)


def test_renamed_keyword_is_high(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, "def parse_money(text):\n    return int(text)\n",
                 {"use.py": "from money import parse_money\nparse_money(s='1')\n"})
    assert r.label == "HIGH"
    assert "'s' không còn" in r.items[0].callers[0]


def test_removed_function_is_high(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B + "def other():\n    pass\n", "def other():\n    pass\n",
                 {"use.py": "import money\nmoney.parse_money('1')\n"})
    assert r.label == "HIGH"
    assert "bị xoá" in r.items[0].callers[0]


@pytest.mark.parametrize("src", [
    "import money\ngetattr(money, 'parse_money')('1')\n",
    "import money\nname = 'parse_money'\ngetattr(money, name)('1')\n",
    "from money import parse_money\nargs = ['1']\nparse_money(*args)\n",
])
def test_dynamic_inconclusive(tmp_path: Path, src: str):
    r = run_gate(tmp_path, "money.py", MONEY_B, MONEY_COMPAT, {"use.py": src})
    assert r.label == "INCONCLUSIVE"


def test_high_wins_over_inconclusive(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, MONEY_BREAK,
                 {"a.py": "import money\ngetattr(money, 'parse_money')\n",
                  "b.py": "from money import parse_money\nparse_money('1')\n"})
    assert r.label == "HIGH"


def test_low_has_reason(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, MONEY_B.replace("int(s)", "int(s.strip())"),
                 {"use.py": "from money import parse_money\nparse_money('1')\n"})
    assert r.label == "LOW"
    assert r.reasons == ["LOW: không đổi signature public"]


def test_syntax_error_inconclusive(tmp_path: Path):
    r = run_gate(tmp_path, "money.py", MONEY_B, "def parse_money(:\n", {})
    assert r.label == "INCONCLUSIVE"
