import pytest

pytest.importorskip("langchain_core")
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel  # noqa: E402
from langchain_core.messages import AIMessage  # noqa: E402
from fixassist.agentic.fixer import propose_patch_agentic  # noqa: E402
from fixassist.agentic.tools import make_read_tools  # noqa: E402
from fixassist.agentic.validator import generate_checks, make_check_tools  # noqa: E402
from test_validate import FIX, REPRO, cfg  # noqa: E402


def tools(toy):
    return {t.name: t for t in make_read_tools(toy.path)}


def test_read_tools(toy):
    t = tools(toy)
    assert set(t["read_file"].args) == {"path", "start", "end"}
    assert "1: def parse_money" in t["read_file"].invoke({"path": "m/calc.py"})
    assert "m/calc.py" in t["list_files"].invoke({})
    assert "m/use.py:5:" in t["grep"].invoke({"pattern": r"parse_money\(x\)"})
    assert "m/use.py:5: return sum(parse_money(x)" in t["find_callers"].invoke(
        {"symbol": "parse_money", "module": "m/calc.py"})


def test_read_tools_stay_inside_repo(toy):
    read = tools(toy)["read_file"]
    assert read.invoke({"path": "../outside.txt"}).startswith("ERROR")
    assert read.invoke({"path": "m/missing.py"}).startswith("ERROR")


def test_check_tools(toy):
    checks = []
    t = {x.name: x for x in make_check_tools(cfg(toy), toy.path, ["parse_money"], checks)}
    assert t["run_on_base"].invoke({"code": REPRO}).startswith("FAIL (rc=1)")
    assert not list(toy.path.glob("test_fa_probe*.py"))                      # worktree của agent vẫn sạch
    assert "Accepted" in t["propose_check"].invoke({"kind": "repro", "code": REPRO, "rationale": "r"})
    assert "REJECTED" in t["propose_check"].invoke({"kind": "repro", "code": "def test_x():\n    pass\n",
                                                   "rationale": "r"})
    assert "REJECTED" in t["propose_check"].invoke({"kind": "magic", "code": REPRO, "rationale": "r"})
    assert [(c.kind, c.valid) for c in checks] == [("repro", None), ("repro", False)]


# --- vòng agent thật (create_agent) với model giả theo kịch bản, không gọi API
class Scripted(GenericFakeChatModel):
    def bind_tools(self, tools, **kw):
        return self


def call(name, i, **args):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": str(i)}])


def test_fixer_agent_loop(toy):
    diff = toy.diff(*FIX)
    llm = Scripted(messages=iter([call("read_file", 1, path="m/calc.py"),
                                  AIMessage(content=f"Nháp:\n```diff\nbỏ\n```\nBản cuối:\n```diff\n{diff}```",
                                            usage_metadata={"input_tokens": 5, "output_tokens": 5, "total_tokens": 10})]))
    p = propose_patch_agentic(cfg(toy), toy.bug(), toy.path, llm=llm)
    assert p.diff == diff and p.tokens == 10 and p.tool_calls == 1 and p.test_code == ""


def test_fixer_empty_answer_is_nudged_once(toy):
    diff = toy.diff(*FIX)
    tok = {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}
    llm = Scripted(messages=iter([call("read_file", 1, path="m/calc.py"),
                                  AIMessage(content="", usage_metadata=tok),            # dừng lượt, không viết gì
                                  AIMessage(content=f"```diff\n{diff}```", usage_metadata=tok)]))
    p = propose_patch_agentic(cfg(toy), toy.bug(), toy.path, llm=llm)
    assert p.diff == diff and p.tokens == 4 and p.tool_calls == 1                       # token gồm cả lượt nhắc


def test_validator_agent_loop(toy):
    llm = Scripted(messages=iter([call("run_on_base", 1, code=REPRO),
                                  call("propose_check", 2, kind="repro", code=REPRO, rationale="tái hiện"),
                                  AIMessage(content="Đã đề xuất 1 check")]))
    checks, _, calls = generate_checks(cfg(toy), toy.bug(), toy.path, "diff", ["parse_money"], llm=llm)
    assert [(c.kind, c.rationale, c.valid) for c in checks] == [("repro", "tái hiện", None)] and calls == 2
