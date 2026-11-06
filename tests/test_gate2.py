from pathlib import Path
from fixassist.gate2_impact import diff_signatures, gate2

BEFORE = "def parse(x):\n    return x\n\nclass A:\n    def run(self, a):\n        pass\n"
AFTER = "def parse(x, strict=False):\n    return x\n\nclass A:\n    def run(self, a):\n        pass\n"


def test_signature_change_detected():
    items = diff_signatures(BEFORE, AFTER)
    assert [i.symbol for i in items] == ["parse"]


def test_gate2_labels(tmp_path: Path):
    (tmp_path / "m.py").write_text(AFTER)
    (tmp_path / "use.py").write_text("from m import parse\nparse(1)\n")
    assert gate2(tmp_path, {"m.py": BEFORE}, {"m.py": AFTER}).label == "HIGH"
    assert gate2(tmp_path, {"m.py": BEFORE}, {"m.py": BEFORE}).label == "LOW"
