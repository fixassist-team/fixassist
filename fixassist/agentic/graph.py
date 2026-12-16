"""Engine agentic (LangGraph): 2 agent tách biệt sinh patch + test, vòng phản hồi qua Cổng 1 dùng chung.

  fixer ─► precheck ─► validator ─► run_checks ─► gate1 ─► decide ─► [gate2] ─► END
    ▲      [cố định]   (sinh check)  [chạy B/S]   [chung]       │          │
    └──── feedback (lỗi patch / repro FAIL / preserve bị phá / Cổng 2 HIGH|INCONCLUSIVE) ◄┘

LLM chỉ sinh diff (fixer) và check (validator); harness chạy, chấm và quyết định.
`gated=False` (mode no-gate): dừng sau validator, không chấm.
Node `gate2` chỉ có khi `gated` + `cfg.gate2_feedback`: nhãn HIGH/INCONCLUSIVE → quay lại fixer (bơm feedback vào
hội thoại) sinh patch ít xâm lấn hơn. Tắt cờ → Cổng 2 chạy ngoài (run.py) như cũ. test_g luôn chấm trong run.py.
"""
from __future__ import annotations
import logging
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Callable, TypedDict
from langgraph.graph import END, START, StateGraph
from ..config import Config
from ..gate2_impact.impact import HIGH, INCONCLUSIVE
from ..schema import BugSpec, Gate1Result, Gate2Result, GeneratedCheck, Patch
from ..validate.fixed import gate1_for_checks, precheck
from ..validate.generated import (generalize_blocks, generalize_feedback, judge_base, judge_patch,
                                   regression_feedback, run_at)

log = logging.getLogger(__name__)


def _build_gate2(cfg: Config):
    """Trả hàm `(B, diff) -> Gate2Result`: Cổng 2 lai rule+LLM nếu dựng được judge, không thì rule.
    Tái dùng `ci.gate_mr.analyze` (tự dựng worktree tại B, áp diff, so file trước/sau)."""
    from ..ci.gate_mr import analyze
    from ..gate2_impact.impact import gate2 as rule_gate2
    gate = rule_gate2
    try:
        from ..gate2_impact.llm_judge import gate2_hybrid, judge_from_config
        judge = judge_from_config(cfg)

        def gate(repo, before, after, scope):
            return gate2_hybrid(repo, before, after, scope, judge=judge)
    except Exception as e:                      # noqa: BLE001 – thiếu langchain/key → dùng rule
        log.info("gate2 feedback: dùng rule (không dựng được LLM judge: %s)", e)
    return lambda B, diff: analyze(cfg.repo, B, diff, cfg.scope_dirs, gate=gate).result


def _gate2_feedback(g2: Gate2Result) -> str:
    """Soạn feedback cho fixer từ kết quả Cổng 2: nudge sinh patch KHÔNG đổi chữ ký, không tự sửa caller."""
    from ..gate2_impact.impact import HINT_PREFIX, caller_hints
    lines = [f"Gate 2 (repo impact) flagged your patch as {g2.label} — it may break code that calls what you changed."]
    why = [r for r in g2.reasons if not r.startswith(HINT_PREFIX)]
    if why:
        lines += ["Reasons:"] + [f"- {r}" for r in why]
    hints = caller_hints(g2)
    if hints:
        lines += ["Affected callers:"] + [f"- {h}" for h in hints]
    lines.append("Prefer a fix that does NOT change the public signature: change only the function body, or add a new "
                 "OPTIONAL parameter with a default so existing callers keep working. Do not edit the callers yourself. "
                 "If changing the signature is truly unavoidable, keep the change as small as possible.")
    return "\n".join(lines)


class AgentState(TypedDict, total=False):
    bug: BugSpec
    workdir: str                    # worktree sạch tại B, 2 agent chỉ đọc
    attempt: int
    feedback: str
    patch: Patch
    precheck_error: str
    changed: list[str]              # hàm bị patch sửa
    floor_patch: Patch              # bản vá lượt ĐẦU đã qua precheck (diff chuẩn, áp được); feedback không đạt → revert về đây
    checks: list[GeneratedCheck]
    gate1: Gate1Result | None
    gate2: Gate2Result | None       # chỉ khi bật vòng feedback Cổng 2 (cfg.gate2_feedback)
    proposed: bool


def build_graph(cfg: Config, fixer: Callable | None = None, validator: Callable | None = None, gated: bool = True,
                gate2_fn: Callable | None = None):
    """`fixer(cfg, bug, workdir, feedback, attempt) -> Patch`,
    `validator(cfg, bug, workdir, diff, changed) -> (checks, tokens, tool_calls)`; mặc định là 2 agent LangChain.
    `gate2_fn(B, diff) -> Gate2Result`: Cổng 2 trong vòng (chỉ khi gated + cfg.gate2_feedback); mặc định lai rule+LLM."""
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
        return {"attempt": k, "patch": p}                        # sàn lưu SAU precheck (xem n_precheck)

    def n_precheck(s: AgentState):
        pc = precheck(cfg, s["bug"].B, s["patch"].diff)
        if pc.error:
            log.info("%s attempt=%d precheck: %s", s["bug"].id, s["attempt"], pc.error)
            return {"precheck_error": pc.error, "proposed": False, "gate1": None,   # bỏ kết quả vòng cũ
                    "feedback": f"Patch not usable ({pc.error}). Return a correctly formatted diff that applies cleanly."}
        patch = replace(s["patch"], diff=pc.diff)                # diff CHUẨN HOÁ (--recount/rebuild), áp được bằng git apply
        out = {"precheck_error": "", "patch": patch, "changed": pc.changed}
        if "floor_patch" not in s:      # sàn = lượt ĐẦU đã qua precheck (diff chuẩn), KHÔNG phải diff thô của LLM
            out["floor_patch"] = patch  # (trước đây lưu diff thô ở n_fixer → revert về nó khiến git apply fail → tính "không sửa")
        return out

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
        genfail = generalize_feedback(s["checks"])
        proposed = s["gate1"].ok and not regress and not generalize_blocks(s["checks"], cfg.generalize_block)
        log.info("%s attempt=%d: gate1=%s regress=%s generalize_fail=%s → proposed=%s", s["bug"].id, s["attempt"],
                 s["gate1"].role, bool(regress), bool(genfail), proposed)
        return {"proposed": proposed,
                "feedback": "\n\n".join(x for x in (s["gate1"].feedback, regress, genfail) if x)}

    use_g2 = gated and cfg.gate2_feedback          # Cổng 2 vào vòng chỉ khi có chấm + bật cờ
    if use_g2 and gate2_fn is None:
        gate2_fn = _build_gate2(cfg)

    def n_gate2(s: AgentState):
        g2 = gate2_fn(s["bug"].B, s["patch"].diff)
        loop = g2 is not None and g2.label in (HIGH, INCONCLUSIVE) and can_retry(s)
        log.info("%s attempt=%d: gate2=%s → %s", s["bug"].id, s["attempt"],
                 getattr(g2, "label", None), "sinh lại" if loop else "dừng")
        return {"gate2": g2, "feedback": _gate2_feedback(g2)} if loop else {"gate2": g2}

    nodes = [("fixer", n_fixer), ("precheck", n_precheck), ("validator", n_validator),
             ("run_checks", n_run_checks), ("gate1", n_gate1), ("decide", n_decide)]
    if use_g2:
        nodes.append(("gate2", n_gate2))
    g = StateGraph(AgentState)
    for name, fn in nodes:
        g.add_node(name, fn)
    g.add_edge(START, "fixer")
    g.add_edge("fixer", "precheck")
    g.add_conditional_edges("precheck", lambda s: "validator" if not s["precheck_error"]
                            else ("fixer" if can_retry(s) else END), ["validator", "fixer", END])
    g.add_edge("validator", "run_checks" if gated else END)
    g.add_edge("run_checks", "gate1")
    g.add_edge("gate1", "decide")
    if use_g2:
        # qua Cổng 1 (proposed) → chấm Cổng 2; chưa qua → vòng phản hồi Cổng 1 như cũ
        g.add_conditional_edges("decide", lambda s: ("gate2" if s["proposed"] else "fixer") if can_retry(s)
                                else ("gate2" if s["proposed"] else END), ["gate2", "fixer", END])
        g.add_conditional_edges("gate2", lambda s: "fixer" if (s["gate2"] is not None
                                and s["gate2"].label in (HIGH, INCONCLUSIVE) and can_retry(s)) else END, ["fixer", END])
    else:
        g.add_conditional_edges("decide", lambda s: END if s["proposed"] or not can_retry(s) else "fixer",
                                ["fixer", END])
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
    # Fallback về sàn: nếu không lượt nào qua cổng (proposed=False) thì giữ bản vá LƯỢT ĐẦU của chính lần chạy này
    # (feedback có thể đã làm hỏng bản vá vốn đúng) thay vì lượt cuối. KHÔNG bảo đảm ≥ gate: sàn là lượt đầu của
    # chính feedback, một mẫu độc lập với lần chạy gate. Giữ token/tool cộng dồn để chi phí phản ánh mọi vòng.
    if state and not state.get("proposed") and "floor_patch" in state and state.get("patch"):
        cur = state["patch"]
        if cur.diff != state["floor_patch"].diff:
            log.info("[%s] feedback không đạt → revert về bản vá lượt đầu của chính lần chạy này", bug.id)
            state["patch"] = replace(state["floor_patch"], tokens=cur.tokens, tool_calls=cur.tool_calls)
    return state
