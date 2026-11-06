"""Demo Cổng 1 (không cần LLM): cùng 1 patch đúng, 2 test khác nhau.
python benchmark_proxy/toy/make_toy.py && python demo_gate1.py
"""
import json, subprocess
from pathlib import Path
from fixassist.config import Config
from fixassist.gate1_bsg import gate1

cfg = Config.load("configs/proxy.yaml")
bug = json.loads(Path("benchmark_proxy/bugs/toy_001/bug.json").read_text())
diff = subprocess.run(["git", "-C", cfg.repo, "diff", bug["B"], bug["G"]], capture_output=True, text=True).stdout
TESTS = {
    "Test TỐT  (kiểm tra đúng bug)": "from toy_claim.money import parse_money\n"
                                     "def test_x():\n    assert parse_money('1.234.567') == 1234567\n",
    "Test YẾU  (chỉ kiểm tra kiểu)": "from toy_claim.money import parse_money\n"
                                     "def test_x():\n    assert isinstance(parse_money('12'), int)\n",
}
print(f"Bug: {bug['issue_text']}\nPatch: đúng (bản sửa thật)\n")
for name, code in TESTS.items():
    r = gate1(cfg, cfg.repo, bug["B"], diff, code, G=bug["G"])
    runs = "  ".join(f"{t.state}={'PASS' if t.passed else 'FAIL'}" for t in r.runs)
    print(f"{name}: {runs}  →  {r.role:20s} {'✅ đủ bằng chứng' if r.ok else '❌ KHÔNG chứng minh được gì về bug'}")
    if r.feedback:
        print(f"    feedback cho agent: {r.feedback}")
