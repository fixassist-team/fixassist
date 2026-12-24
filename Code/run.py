"""Orchestrator (owner #1). Ví dụ:
python run.py --config configs/proxy.yaml --bug mc_001 --mode gate+feedback
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback -v
python run.py --config configs/proxy.yaml --all --engines procedural,agentic --modes no-gate,gate,gate+feedback --seeds 3
"""
from __future__ import annotations
import argparse, logging, subprocess, time
from dataclasses import replace
from pathlib import Path
from fixassist.config import Config
from fixassist.schema import BugSpec, BugResult
from fixassist.agent import propose_patch
from fixassist.gate1_bsg import Worktree, gate1, run_tests
from fixassist.gate2_impact import gate2
from fixassist.ci.report import to_markdown
from fixassist.validate.fixed import precheck
from fixassist.validate.generated import generalize_blocks, regression_feedback

ENGINES = ("procedural", "agentic")
# gate+resample: nhánh ĐỐI CHỨNG cho gate+feedback — thử lại tối đa max_attempts lần nhưng
# KHÔNG bơm feedback (sinh lại từ đầu). Tách tác động của "số lần thử" khỏi "nội dung feedback".
MODES = ("no-gate", "gate", "gate+feedback", "gate+resample")


def git_show(repo: str, commit: str, f: str) -> str:
    return subprocess.run(["git", "-C", repo, "show", f"{commit}:{f}"], capture_output=True, text=True).stdout


def generate_procedural(cfg: Config, bug: BugSpec, wt: Path, mode: str):
    """agent/repair.py: 1 lần gọi LLM mỗi vòng → diff + test; vòng phản hồi qua Cổng 1."""
    patch = g1 = floor_patch = floor_g1 = None
    feedback = ""
    tokens = 0
    attempts = cfg.max_attempts if mode in ("gate+feedback", "gate+resample") else 1
    for k in range(1, attempts + 1):
        patch = propose_patch(cfg, bug, wt, feedback, attempt=k)
        tokens += patch.tokens
        pc = precheck(cfg, bug.B, patch.diff)       # chuẩn hoá diff (--recount) như engine agentic, cùng cách áp
        if not pc.error:
            patch = replace(patch, diff=pc.diff)
        if mode == "no-gate":
            break
        g1 = gate1(cfg, cfg.repo, bug.B, patch.diff, patch.test_code)
        if k == 1:
            floor_patch, floor_g1 = patch, g1       # sàn = lượt đầu (= kết quả chế độ gate)
        if g1.ok or mode == "gate":
            break
        feedback = g1.feedback if mode == "gate+feedback" else ""   # resample: sinh lại, không bơm lý do
    else:
        if floor_patch is not None:                 # hết vòng, không lượt nào qua cổng → revert về lượt đầu
            patch, g1 = floor_patch, floor_g1        # (không tệ hơn LƯỢT ĐẦU của chính lần chạy này, KHÔNG phải ≥ gate)
    return replace(patch, tokens=tokens), g1, [], None


def generate_agentic(cfg: Config, bug: BugSpec, wt: Path, mode: str):
    """agentic/graph.py: fixer + validator agent; vòng phản hồi qua Cổng 1, và Cổng 2 nếu bật cfg.gate2_feedback."""
    from fixassist.agentic.graph import run_agentic                 # cần `pip install -e ".[agentic]"`
    from fixassist.validate.fixed import best_repro
    if mode == "gate+resample":
        # đối chứng: sinh lại tối đa max_attempts lần, mỗi lần độc lập (max_attempts=1, không feedback),
        # dừng khi Cổng 1 đạt; wt vẫn ở B giữa các lần (run_bug mới áp patch sau), nên các lần độc lập.
        s = s0 = None
        for _ in range(cfg.max_attempts):
            s = run_agentic(replace(cfg, max_attempts=1), bug, wt, gated=True)
            if s0 is None:
                s0 = s                                          # lượt đầu = sàn (đối xứng gate+feedback & procedural)
            if s.get("gate1") and s["gate1"].ok:
                break
        else:
            s = s0                                              # không lượt nào qua cổng → về lượt đầu, không giữ lượt cuối
    else:
        attempts = cfg.max_attempts if mode == "gate+feedback" else 1
        s = run_agentic(replace(cfg, max_attempts=attempts), bug, wt, gated=mode != "no-gate")
    checks = s.get("checks", [])
    repro = best_repro(checks)                                      # test sinh ra = test repro làm bằng chứng Cổng 1
    # s["gate2"] có khi vòng Cổng 2 đã chạy (lai rule+LLM); None thì run_bug tự tính rule
    return replace(s["patch"], test_code=repro.code if repro else ""), s.get("gate1"), checks, s.get("gate2")


def run_bug(cfg: Config, bug_dir: Path, engine: str, mode: str, seed: int) -> BugResult:
    """Một harness cho mọi engine: sinh patch (+ Cổng 1 trong vòng phản hồi) → Cổng 2 → chấm ẩn test_g."""
    bug = BugSpec.load(bug_dir)
    t0 = time.time()
    generate = generate_agentic if engine == "agentic" else generate_procedural
    with Worktree(cfg.repo, bug.B) as wt:
        patch, g1, checks, g2 = generate(cfg, bug, wt, mode)   # g2: có khi agentic đã chạy vòng Cổng 2 (lai)
        before = {f: (wt / f).read_text() for f in bug.files}
        if Worktree.apply(wt, patch.diff):
            after = {f: (wt / f).read_text() for f in bug.files if (wt / f).exists()}
            if g2 is None:                                      # chưa có → Cổng 2 rule như cũ
                g2 = gate2(wt, before, after, cfg.scope_dirs)
            # chấm ẩn bằng test_g
            (wt / "test_fixassist_gold.py").write_text((bug_dir / bug.test_g).read_text())
            fixed = run_tests(cfg, wt, ["test_fixassist_gold.py"], "S").passed
        else:
            fixed = False
    # agentic: check preserve/caller hợp lệ bị phá cũng chặn đề xuất (procedural không có check này)
    # generalize: chỉ property/differential (ensemble theo đa số) mới chặn — xem cfg.generalize_block
    proposed = (mode == "no-gate") or bool(g1 and g1.ok and not regression_feedback(checks)
                                            and not generalize_blocks(checks, cfg.generalize_block))
    return BugResult(bug_id=bug.id, mode=mode, seed=seed, patch=patch, gate1=g1, gate2=g2, fixed=fixed,
                     proposed=proposed, seconds=round(time.time() - t0, 1), checks=checks, engine=engine)


def replay_result(path: str) -> None:
    """Phát lại một lượt sửa lỗi đã lưu từ tệp JSON kết quả — KHÔNG gọi LLM, dùng để trình diễn khi thiếu khóa."""
    import json
    d = json.loads(Path(path).read_text())
    g1 = d.get("gate1") or {}
    g2 = d.get("gate2") or {}
    patch = d.get("patch") or {}
    print(f"# Phát lại lượt đã lưu: {path}")
    print(f"bug={d.get('bug_id')} engine={d.get('engine')} mode={d.get('mode')} seed={d.get('seed')}")
    print(f"Cổng 1: role={g1.get('role')} ok={g1.get('ok')}")
    print(f"Cổng 2: label={g2.get('label')}")
    print(f"ĐỀ XUẤT (proposed)={d.get('proposed')}  |  fixed (nhãn ẩn)={d.get('fixed')}")
    print(f"tokens={patch.get('tokens')} seconds={d.get('seconds')}")
    diff = patch.get("diff") or ""
    if diff:
        print("\n--- diff bản vá ---")
        print(diff if len(diff) <= 4000 else diff[:4000] + "\n... (cắt bớt)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config")
    ap.add_argument("--replay", help="phát lại một lượt đã lưu từ tệp JSON kết quả (không gọi LLM) để trình diễn")
    ap.add_argument("--bug")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--engine", default="agentic", choices=ENGINES)
    ap.add_argument("--engines", help="nhiều engine, vd procedural,agentic")
    ap.add_argument("--mode", default="gate+feedback", choices=MODES)
    ap.add_argument("--modes")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--seed-offset", type=int, default=0, help="chạy lượt seed-offset..seed-offset+seeds-1 (chạy song song từng lượt)")
    ap.add_argument("-v", "--verbose", action="count", default=0, help="-v: tiến độ từng bước; -vv: thêm kết quả tool")
    a = ap.parse_args()
    if a.replay:                       # trình diễn không cần khóa LLM
        replay_result(a.replay)
        return
    if not a.config:
        ap.error("cần --config (hoặc dùng --replay <tệp JSON> để phát lại một lượt đã lưu)")
    if a.verbose:
        logging.basicConfig(level=logging.DEBUG if a.verbose > 1 else logging.INFO,
                            format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")
        for n in ("httpx", "httpx2", "httpcore", "openai", "anthropic", "langsmith"):   # log HTTP thô, rất ồn
            logging.getLogger(n).setLevel(logging.WARNING)
    cfg = Config.load(a.config)
    bugs = sorted(Path(cfg.bugs_dir).iterdir()) if a.all else [Path(cfg.bugs_dir) / a.bug]
    modes = a.modes.split(",") if a.modes else [a.mode]
    engines = a.engines.split(",") if a.engines else [a.engine]
    try:
        for b in bugs:
            for e in engines:
                for m in modes:
                    for s in range(a.seed_offset, a.seed_offset + a.seeds):
                        r = run_bug(cfg, b, e, m, s)
                        out = Path(cfg.results_dir) / b.name / f"{e}_{m}_s{s}.json"
                        r.save(out)
                        out.with_suffix(".md").write_text(to_markdown(r))
                        print(f"{b.name} {e} {m} s{s}: proposed={r.proposed} fixed={r.fixed} "
                              f"role={r.gate1 and r.gate1.role} risk={r.gate2 and r.gate2.label} "
                              f"tokens={r.patch.tokens} tool_calls={r.patch.tool_calls} seconds={r.seconds}")
    except RuntimeError as ex:          # thiếu khóa LLM hoặc lỗi cấu hình → báo một dòng, không đổ traceback
        print(f"[lỗi] {ex}")
        print("Gợi ý: cấu hình khóa theo INSTALL.md mục 5, hoặc chạy demo không cần khóa: "
              "python run.py --replay <tệp JSON kết quả đã lưu>")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
