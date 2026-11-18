"""Cổng 2 lai (rule + LLM) với LLM giả: không gọi mạng."""
import json
from pathlib import Path
import pytest
from fixassist.gate2_impact import caller_hints
from fixassist.gate2_impact.evaluate import Case, Row, compare
from fixassist.gate2_impact.llm_judge import gate2_hybrid, langchain_judge, parse_verdict

COVER_B = "def covers(start, end, d):\n    return start <= d <= end\n"
COVER_REORDER = "def covers(d, start, end):\n    return start <= d <= end\n"
USE = "from cover import covers\n\n\ndef ok(p, d):\n    return covers(p.start, p.end, d)\n"


def repo_with(tmp_path: Path, files: dict[str, str]) -> Path:
    for rel, src in files.items():
        (tmp_path / rel).write_text(src, encoding="utf-8")
    return tmp_path


class FakeJudge:
    def __init__(self, answer: dict | str | Exception):
        self.answer, self.prompts = answer, []

    def __call__(self, prompt: str):
        self.prompts.append(prompt)
        if isinstance(self.answer, Exception):
            raise self.answer
        return (self.answer if isinstance(self.answer, str) else json.dumps(self.answer)), 123


def high(locs, conf=0.9):
    return {"label": "HIGH", "confidence": conf, "broken_callers": locs, "reason": "tham số bị đảo thứ tự"}


def run(tmp_path, judge, before=COVER_B, after=COVER_REORDER, use=USE, **kw):
    repo = repo_with(tmp_path, {"cover.py": after, "use.py": use})
    return gate2_hybrid(repo, {"cover.py": before}, {"cover.py": after}, judge=judge, **kw)


def test_reorder_escalated_to_high_with_hint(tmp_path):
    j = FakeJudge(high(["use.py:5"]))
    r = run(tmp_path, j)
    assert r.label == "HIGH"
    assert ">> 5:     return covers(p.start, p.end, d)" in j.prompts[0]          # LLM thấy đúng dòng gọi
    assert "Rule-based label: REVIEW" in j.prompts[0]
    assert any(x.startswith("LLM: LLM nâng REVIEW → HIGH") and "[tokens=123]" in x for x in r.reasons)
    assert caller_hints(r) == ["use.py:5 `return covers(p.start, p.end, d)` → rà lại theo nhận định của LLM: "
                               "tham số bị đảo thứ tự"]


# ---- rule HIGH: LLM kiểm chứng

BREAK = "def covers(start, end, d, inclusive):\n    return True\n"          # thiếu tham số bắt buộc → rule HIGH
USE2 = USE + "\n\ndef ok2(p, d):\n    return covers(p.start, p.end, d)\n"   # 2 caller: use.py:5, use.py:9


def safe(locs, label="REVIEW", conf=0.95):
    return {"label": label, "confidence": conf, "broken_callers": [], "safe_callers": locs, "reason": "không gãy"}


def test_rule_high_is_verified_by_llm(tmp_path):
    j = FakeJudge(high(["use.py:5"]))
    r = run(tmp_path, j, after=BREAK)
    assert r.label == "HIGH" and len(j.prompts) == 1 and "Rule-based label: HIGH" in j.prompts[0]
    assert any(x.startswith("LLM: LLM xác nhận HIGH") for x in r.reasons)
    assert len(caller_hints(r)) == 1                          # gợi ý của rule giữ nguyên, không lặp


def test_high_downgraded_only_when_every_caller_explained(tmp_path):
    r = run(tmp_path, FakeJudge(safe(["use.py:5", "use.py:9"])), after=BREAK, use=USE2)
    assert r.label == "REVIEW"
    assert any("LLM hạ HIGH → REVIEW" in x for x in r.reasons)
    assert caller_hints(r) == []                              # đã hạ → bỏ checklist "cần sửa"


def test_high_kept_when_a_caller_is_unexplained(tmp_path):
    r = run(tmp_path, FakeJudge(safe(["use.py:5"])), after=BREAK, use=USE2)
    assert r.label == "HIGH" and any("chưa giải thích được caller use.py:9" in x for x in r.reasons)


def test_high_kept_when_confidence_below_downgrade_threshold(tmp_path):
    r = run(tmp_path, FakeJudge(safe(["use.py:5"], conf=0.85)), after=BREAK)
    assert r.label == "HIGH" and any("0.85 < 0.9" in x for x in r.reasons)


def test_high_never_downgraded_below_review(tmp_path):
    r = run(tmp_path, FakeJudge(safe(["use.py:5"], label="LOW", conf=1.0)), after=BREAK)
    assert r.label == "REVIEW"


def test_high_plus_semantic_caller_found_by_llm(tmp_path):
    after = "def covers(d, start, end, inclusive):\n    return True\n"   # vừa thiếu tham số vừa đảo thứ tự
    use = USE + "\n\ndef ok2(p, d):\n    return covers(p.start, p.end, d, True)\n"   # use.py:9 bind được, sai thứ tự
    r = run(tmp_path, FakeJudge(high(["use.py:5", "use.py:9"])), after=after, use=use)
    assert r.label == "HIGH"
    hints = caller_hints(r)
    assert len(hints) == 2 and hints[1].startswith("use.py:9 ") and "nhận định của LLM" in hints[1]


def test_high_not_consulted_when_excluded(tmp_path):
    j = FakeJudge(safe(["use.py:5"]))
    r = run(tmp_path, j, after=BREAK, consult=("REVIEW", "INCONCLUSIVE"))
    assert r.label == "HIGH" and j.prompts == []


def test_hallucinated_caller_is_rejected(tmp_path):
    r = run(tmp_path, FakeJudge(high(["nowhere.py:9"])))
    assert r.label == "REVIEW"
    assert any("không chỉ được caller có thật" in x and "nowhere.py:9" in x for x in r.reasons)


def test_low_confidence_keeps_rule(tmp_path):
    r = run(tmp_path, FakeJudge(high(["use.py:5"], conf=0.3)))
    assert r.label == "REVIEW" and any("chưa đủ tự tin" in x for x in r.reasons)


def test_llm_cannot_downgrade(tmp_path):
    r = run(tmp_path, FakeJudge({"label": "LOW", "confidence": 1.0, "broken_callers": [], "reason": "ổn"}))
    assert r.label == "REVIEW" and any("không cao hơn rule" in x for x in r.reasons)


@pytest.mark.parametrize("answer", [RuntimeError("timeout"), "xin lỗi, tôi không chắc", '{"label": "MAYBE"}'])
def test_llm_failure_keeps_rule(tmp_path, answer):
    r = run(tmp_path, FakeJudge(answer))
    assert r.label == "REVIEW" and any(x.startswith("LLM: ") for x in r.reasons)


def test_inconclusive_resolved_by_llm(tmp_path):
    use = "import cover\n\nf = getattr(cover, 'covers')\n"
    j = FakeJudge({"label": "REVIEW", "confidence": 0.8, "broken_callers": [], "reason": "chỉ lấy tham chiếu"})
    r = run(tmp_path, j, after="def covers(start, end, d, x=1):\n    return True\n", use=use)
    assert r.label == "REVIEW" and any("theo LLM" in x for x in r.reasons)


def test_return_shape_change_needs_low_consult(tmp_path):
    before = "def total(xs):\n    return sum(xs)\n"
    after = "def total(xs):\n    return sum(xs), len(xs)\n"
    use = "from cover import total\n\nprint(total([1]) * 2)\n"
    off = FakeJudge(high(["use.py:3"]))
    assert run(tmp_path, off, before, after, use).label == "LOW" and off.prompts == []     # mặc định không hỏi LOW
    on = FakeJudge(high(["use.py:3"]))
    r = run(tmp_path, on, before, after, use, consult=("LOW", "REVIEW", "INCONCLUSIVE"))
    assert r.label == "HIGH" and ">> 3: print(total([1]) * 2)" in on.prompts[0]
    assert not any(x.startswith("LOW:") for x in r.reasons)                  # bỏ lý do LOW cũ đã sai


def test_no_judge_is_plain_rule(tmp_path):
    assert run(tmp_path, None).label == "REVIEW"


def test_parse_verdict_fenced_json():
    v = parse_verdict('Kết luận:\n```json\n{"label": "high", "confidence": 1.7, "broken_callers": ["a.py:1"], '
                      '"reason": "x"}\n```')
    assert (v.label, v.confidence, v.broken_callers) == ("HIGH", 1.0, ["a.py:1"])


def test_langchain_judge_wrapper():
    class Msg:
        text = '{"label": "LOW"}'
        usage_metadata = {"total_tokens": 42}

    class Llm:
        def invoke(self, messages):
            assert messages[0]["role"] == "user"
            return Msg()
    assert langchain_judge(Llm())("p") == ('{"label": "LOW"}', 42)


def test_compare_table():
    def row(exp, pred, reasons=()):
        return Row(Case("b", "c", exp, "", base="x"), pred, 0, [], list(reasons))
    md = compare([row("HIGH", "REVIEW"), row("LOW", "LOW")],
                 [row("HIGH", "HIGH", ["LLM: LLM nâng REVIEW → HIGH [tokens=50]"]), row("LOW", "LOW")])
    assert "| rule | 0 | 0 | 1 | 1 |" in md and "| rule + LLM | 1 | 0 | 0 | 1 |" in md
    assert "| 1 | 50 |" in md and "REVIEW → HIGH ✅ đúng hơn" in md
