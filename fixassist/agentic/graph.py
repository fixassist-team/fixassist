"""Engine agentic (LangGraph): 2 agent tách biệt sinh patch + test, vòng phản hồi qua Cổng 1 dùng chung.

  fixer ─► precheck ─► validator ─► run_checks ─► gate1 ─► decide ─► END
    ▲      [cố định]   (sinh check)  [chạy B/S]   [chung]       │
    └──── feedback (lỗi patch / test repro FAIL / check preserve bị phá) ◄┘

LLM chỉ sinh diff (fixer) và check (validator); harness chạy, chấm và quyết định.
`gated=False` (mode no-gate): dừng sau validator, không chấm. Cổng 2 + test_g chạy chung cho mọi engine trong run.py.
"""
from __future__ import annotations
import logging
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Callable, TypedDict
from langgraph.graph import END, START, StateGraph
from ..config import Config
from ..schema import BugSpec, Gate1Result, GeneratedCheck, Patch
from ..validate.fixed import gate1_for_checks, precheck
from ..validate.generated import judge_base, judge_patch, regression_feedback, run_at

log = logging.getLogger(__name__)


class AgentState(TypedDict, total=False):
    bug: BugSpec
    workdir: str                    # worktree sạch tại B, 2 agent chỉ đọc
    attempt: int
    feedback: str
    patch: Patch
    precheck_error: str
    changed: list[str]              # hàm bị patch sửa
    checks: list[GeneratedCheck]
    gate1: Gate1Result | None
    proposed: bool


def build_graph(cfg: Config, fixer: Callable | None = None, validator: Callable | None = None, gated: bool = True):
    """`fixer(cfg, bug, workdir, feedback, attempt) -> Patch`,
    `validator(cfg, bug, workdir, diff, changed) -> (checks, tokens, tool_calls)`; mặc định là 2 agent LangChain."""
    if fixer is None:
        from .fixer import propose_patch_agentic
        fixer = partial(propose_patch_agentic, history=[])      # hội thoại fixer giữ qua các lượt của graph này
    if validator is None:
        from .validator import stateful_validator
        validator = stateful_validator()

    def can_retry(s: AgentState) -> bool:
        return s["attempt"] < cfg.max_attempts

    def n_fixer(s: AgentState):
        k = s.get("attempt", 0) + 1
        p = fixer(cfg, s["bug"], Path(s["workdir"]), s.get("feedback", ""), attempt=k)
        if "patch" in s:                                         # token / tool call cộng dồn qua mọi vòng
            p = replace(p, tokens=p.tokens + s["patch"].tokens, tool_calls=p.tool_calls + s["patch"].tool_calls)
        return {"attempt": k, "patch": p}

    def n_precheck(s: AgentState):
        pc = precheck(cfg, s["bug"].B, s["patch"].diff)
        if pc.error:
            log.info("%s attempt=%d precheck: %s", s["bug"].id, s["attempt"], pc.error)
            return {"precheck_error": pc.error, "proposed": False, "gate1": None,   # bỏ kết quả vòng cũ
                    "feedback": f"Patch not usable ({pc.error}). Return a correctly formatted diff that applies cleanly."}
        return {"precheck_error": "", "patch": replace(s["patch"], diff=pc.diff), "changed": pc.changed}

    def n_validator(s: AgentState):
        old = s.get("checks", [])
        if any(c.valid and c.kind == "repro" for c in old):     # hợp đồng B không phụ thuộc patch → dùng lại
            return {}
        new, tokens, calls = validator(cfg, s["bug"], Path(s["workdir"]), s["patch"].diff, s.get("changed", []))
        todo = [c for c in new if c.valid is None]               # check bị lint từ chối không chạy
        run_at(cfg, s["bug"].B, todo)
        for c in todo:
            judge_base(c)
        return {"checks": old + new, "patch": replace(s["patch"], tokens=s["patch"].tokens + tokens,
                                                      tool_calls=s["patch"].tool_calls + calls)}

    def n_run_checks(s: AgentState):
        valid = [c for c in s["checks"] if c.valid]
        run_at(cfg, s["bug"].B, valid, s["patch"].diff)
        for c in valid:
            judge_patch(c)                                       # ghi kết quả S vào check tại chỗ
        return {}

    def n_gate1(s: AgentState):
        return {"gate1": gate1_for_checks(cfg, s["bug"].B, s["patch"].diff, s["checks"])}

    def n_decide(s: AgentState):
        regress = regression_feedback(s["checks"])
        proposed = s["gate1"].ok and not regress
        log.info("%s attempt=%d: gate1=%s regress=%s → proposed=%s", s["bug"].id, s["attempt"],
                 s["gate1"].role, bool(regress), proposed)
        return {"proposed": proposed, "feedback": "\n\n".join(x for x in (s["gate1"].feedback, regress) if x)}

    g = StateGraph(AgentState)
    for name, fn in [("fixer", n_fixer), ("precheck", n_precheck), ("validator", n_validator),
                     ("run_checks", n_run_checks), ("gate1", n_gate1), ("decide", n_decide)]:
        g.add_node(name, fn)
    g.add_edge(START, "fixer")
    g.add_edge("fixer", "precheck")
    g.add_conditional_edges("precheck", lambda s: "validator" if not s["precheck_error"]
                            else ("fixer" if can_retry(s) else END), ["validator", "fixer", END])
    g.add_edge("validator", "run_checks" if gated else END)
    g.add_edge("run_checks", "gate1")
    g.add_edge("gate1", "decide")
    g.add_conditional_edges("decide", lambda s: END if s["proposed"] or not can_retry(s) else "fixer", ["fixer", END])
    return g.compile()


def run_agentic(cfg: Config, bug: BugSpec, workdir: Path, **kw) -> AgentState:
    state: AgentState = {}
    # mỗi vòng ≤ 6 node; dư để không chạm recursion_limit
    for mode, chunk in build_graph(cfg, **kw).stream({"bug": bug, "workdir": str(workdir)},
                                                      {"recursion_limit": 8 * cfg.max_attempts + 5},
                                                      stream_mode=["updates", "values"]):
        if mode == "updates":
            log.info("[%s] ✔ %s", bug.id, ", ".join(chunk))   # node vừa chạy xong
        else:
            state = chunk
    return state
