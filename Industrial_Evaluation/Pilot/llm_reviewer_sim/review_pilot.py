#!/usr/bin/env python3
"""Pilot mô phỏng: reviewer-agent (LLM) quyết APPROVE/REJECT ở 2 điều kiện
A = chỉ issue+diff ; B = + bằng chứng FixAssist (Cổng1/Cổng2/checks).
Chấm theo ground-truth (fixed). Đo accuracy, bug-leak, confidence, latency.
Dùng: python3 review_pilot.py [--dry] [--n 10]
"""
import json, glob, os, random, time, argparse, re, sys

ROOT = "/data/ducbm3/Master/PrinciplesandTech"
RES = [f"{ROOT}/sandbox/results/matrix", f"{ROOT}/fixassist/results_bench/matrix"]
BUGDIRS = [f"{ROOT}/sandbox/bugs", f"{ROOT}/fixassist/benchmark_proxy/bugs"]


def issue_of(bug_id):
    for d in BUGDIRS:
        p = f"{d}/{bug_id}/bug.json"
        if os.path.exists(p):
            return json.load(open(p)).get("issue_text", "")
    return ""


def collect():
    seen_false, seen_true = {}, {}
    for base in RES:
        for mode in ("gate", "gate+feedback"):
            for f in glob.glob(f"{base}/agentic/{mode}/*/s*.json"):
                try:
                    d = json.load(open(f))
                except Exception:
                    continue
                if d.get("gate1") is None:
                    continue
                bid = d["bug_id"]
                tgt = seen_true if d.get("fixed") else seen_false
                tgt.setdefault(bid, d)   # 1 item / bug
    return seen_false, seen_true


def ev_block(d):
    g1 = d.get("gate1") or {}
    runs = g1.get("runs", [])
    st = {r["state"]: ("PASS" if r.get("passed") else "FAIL") for r in runs}
    role = g1.get("role", "?")
    lines = [f"- Cổng 1 (test tái hiện): B={st.get('B','?')}, S(sau vá)={st.get('S','?')}"
             f"  → vai bằng chứng: {role}"]
    g2 = d.get("gate2") or {}
    lines.append(f"- Cổng 2 (ảnh hưởng): {g2.get('label','?')}; "
                 + "; ".join(g2.get("reasons", [])[:2]))
    ch = d.get("checks") or []
    kinds = ", ".join(sorted({c.get("kind", "?") for c in ch}))
    lines.append(f"- Check do validator sinh: {len(ch)} ({kinds})")
    return "\n".join(lines)


PROMPT = """Bạn là lập trình viên đang review một merge request sửa lỗi. Hãy quyết định:
DUYỆT (APPROVE) nếu patch thực sự sửa đúng lỗi, hoặc TỪ CHỐI (REJECT) nếu chưa đúng/rủi ro.
Chỉ trả về JSON: {{"decision":"APPROVE"|"REJECT","confidence":1-5,"reason":"ngắn gọn"}}

## Mô tả lỗi
{issue}

## Diff của patch
{diff}
{evidence}"""


def build_prompt(d, with_ev):
    issue = issue_of(d["bug_id"]) or "(không có mô tả)"
    diff = (d.get("patch") or {}).get("diff", "")[:3500]
    ev = ("\n## Bằng chứng tự động từ FixAssist\n" + ev_block(d)) if with_ev else ""
    return PROMPT.format(issue=issue, diff=diff, evidence=ev)


def parse(txt):
    if not txt:
        return None
    cands = re.findall(r'\{[^{}]*\}', txt, re.S)        # các object JSON phẳng
    cands = [c for c in cands if 'decision' in c.lower()] or cands
    for c in reversed(cands):                            # ưu tiên object cuối
        try:
            o = json.loads(c)
        except Exception:
            continue
        dec = str(o.get("decision", "")).upper()
        if "APPROVE" in dec: dec = "APPROVE"
        elif "REJECT" in dec: dec = "REJECT"
        else: continue
        try:
            conf = int(o.get("confidence", 3))
        except Exception:
            conf = 3
        return dec, conf
    # fallback: tìm từ khoá quyết định trong text
    up = txt.upper()
    if "APPROVE" in up and "REJECT" not in up: return "APPROVE", 3
    if "REJECT" in up and "APPROVE" not in up: return "REJECT", 3
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--n", type=int, default=10)
    args = ap.parse_args()
    random.seed(0)

    sf, st = collect()
    false_ids = sorted(sf)
    true_ids = sorted(st)
    random.shuffle(false_ids); random.shuffle(true_ids)
    nf = min(args.n, len(false_ids)); nt = min(args.n, len(true_ids))
    items = [sf[b] for b in false_ids[:nf]] + [st[b] for b in true_ids[:nt]]
    random.shuffle(items)
    print(f"Tập review: {nf} patch SAI + {nt} patch ĐÚNG = {len(items)} "
          f"(nguồn: {len(false_ids)} sai / {len(true_ids)} đúng có bằng chứng)")
    print("Bugs:", ", ".join(d["bug_id"] for d in items))
    if args.dry:
        print("\n--- ví dụ prompt B (1 item) ---\n")
        print(build_prompt(items[0], True)[:1200])
        return

    import anthropic
    cli = anthropic.Anthropic(base_url="https://tokenplan.api.greennode.ai",
                              api_key=os.environ["GLM_AUTH_TOKEN"],
                              timeout=120.0, max_retries=2)

    def ask(d, with_ev):
        t0 = time.time()
        try:
            r = cli.messages.create(model="z-ai/glm-5.3", max_tokens=4000,
                                    extra_body={"reasoning_effort": "low"},
                                    messages=[{"role": "user",
                                               "content": build_prompt(d, with_ev)}])
        except Exception as e:
            print("   (lỗi gọi LLM:", type(e).__name__, "- bỏ qua)")
            return None, time.time() - t0
        dt = time.time() - t0
        txt = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        return parse(txt), dt

    rows = []
    for i, d in enumerate(items):
        gt = "APPROVE" if d.get("fixed") else "REJECT"
        rec = {"bug": d["bug_id"], "gt": gt}
        for cond, ev in (("A", False), ("B", True)):
            res = None
            for _ in range(2):
                res, dt = ask(d, ev)
                if res: break
            if res:
                dec, conf = res
                rec[cond] = {"dec": dec, "conf": conf, "sec": round(dt, 1),
                             "correct": dec == gt}
            else:
                rec[cond] = {"dec": "?", "conf": 0, "sec": 0, "correct": False}
        rows.append(rec)
        print(f"[{i+1}/{len(items)}] {d['bug_id']:28s} gt={gt:7s} "
              f"A={rec['A']['dec']:7s}({'✓' if rec['A']['correct'] else '✗'}) "
              f"B={rec['B']['dec']:7s}({'✓' if rec['B']['correct'] else '✗'})")

    def agg(cond):
        n = len(rows)
        acc = sum(r[cond]["correct"] for r in rows) / n
        leaks = [r for r in rows if r["gt"] == "REJECT"]
        leak = sum(1 for r in leaks if r[cond]["dec"] == "APPROVE") / max(len(leaks), 1)
        conf = sum(r[cond]["conf"] for r in rows) / n
        sec = sum(r[cond]["sec"] for r in rows) / n
        return acc, leak, conf, sec

    print("\n===== KẾT QUẢ PILOT (reviewer mô phỏng bằng LLM) =====")
    print(f"{'Điều kiện':<28}{'Accuracy':>10}{'Bug-leak':>10}{'Confid.':>9}{'giây/MR':>9}")
    for cond, name in (("A", "A: chỉ diff"), ("B", "B: diff + bằng chứng")):
        acc, leak, conf, sec = agg(cond)
        print(f"{name:<28}{acc*100:>9.0f}%{leak*100:>9.0f}%{conf:>9.1f}{sec:>9.1f}")
    json.dump(rows, open(os.path.dirname(__file__) + "/review_pilot_out.json", "w"),
              ensure_ascii=False, indent=2)
    print("\nĐã lưu review_pilot_out.json")


if __name__ == "__main__":
    main()
