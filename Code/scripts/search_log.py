#!/usr/bin/env python3
"""Reproducible literature-search log for Chapter 1 (Bảng tab:keywords / tab:searchlog).

Runs one query per search area on three public APIs that need no login and
records the raw hit count each one reports:

  * Semantic Scholar Graph API, /paper/search/bulk  (boolean syntax: + AND, | OR,
    "..." phrase; year filter 2015-2026)          -> JSON field "total"
  * arXiv API, export.arxiv.org/api/query           (abs: field, AND/OR, phrase;
    submittedDate 2015-01-01..2026-12-31)           -> <opensearch:totalResults>
  * Crossref REST API, /works?rows=0                (free-text relevance query,
    no boolean/phrase support; from/until-pub-date 2015..2026)
                                                    -> message.total-results

Usage:
    python scripts/search_log.py [--out docs/search_log]

Writes <out>/raw/<db>_<area>.(json|xml) with the untouched responses and
<out>/search_log_<YYYY-MM-DD>.json with queries, URLs, timestamps and counts.
Only the standard library is used. A generic User-Agent is sent; no personal
information or API key is included in any request.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "lit-search-log/1.0 (python-urllib)"
YEAR_FROM, YEAR_TO = 2015, 2026

# Canonical boolean query per area. Each area = list of OR-groups joined by AND;
# each OR-group = list of terms (multi-word terms are phrases).
AREAS = {
    "A1_llm_agent_repair": {
        "name": "Sửa lỗi bằng LLM/agent",
        "groups": [["automated program repair", "program repair", "SWE-bench"],
                   ["large language model", "LLM", "agent"]],
    },
    "A2_patch_correctness": {
        "name": "Tính đúng & overfitting",
        "groups": [["patch correctness", "patch overfitting", "plausible patch", "test adequacy"],
                   ["program repair"]],
    },
    "A3_reproduction_test": {
        "name": "Sinh kiểm thử tái hiện lỗi",
        "groups": [["bug reproduction", "reproduction test", "fail-to-pass"],
                   ["large language model", "LLM", "test generation"]],
    },
    "A4_impact_analysis": {
        "name": "Phân tích tác động",
        "groups": [["change impact analysis", "breaking change", "API evolution"]],
    },
    "A5_review_industrial": {
        "name": "Review & triển khai",
        "groups": [["program repair"],
                   ["code review", "merge request", "industrial", "industry"]],
    },
}


# Papers kept (= cited in the matching paragraph of Ch.1 "Công trình liên quan").
KEPT = {
    "A1_llm_agent_repair": ["swebench2024", "yang2024sweagent", "xia2025agentless",
                            "zhang2024autocoderover", "bouzenia2025repairagent", "xia2024chatrepair"],
    "A2_patch_correctness": ["smith2015cure", "qi2015analysis", "xiong2018identifying", "wang2020automated"],
    "A3_reproduction_test": ["kang2023libro", "mundler2024swtbench"],
    "A4_impact_analysis": ["ren2004chianti", "dig2006apis", "brito2018apidiff"],
    "A5_review_industrial": ["marginean2019sapfix", "bader2019getafix", "kirbas2021bloomberg",
                             "noller2022trust", "bacchelli2013review", "sadowski2018review"],
}
MAIN_TEX = Path(__file__).resolve().parents[1] / "Report" / "src" / "main.tex"


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())[:40]


def kept_titles() -> dict:
    tex = MAIN_TEX.read_text(encoding="utf-8") if MAIN_TEX.exists() else ""
    return {m.group(1): m.group(2) for m in re.finditer(r"\\bibitem\{(\w+)\}.*?``(.+?),?''", tex)}


def _q(term: str) -> str:
    return f'"{term}"' if (" " in term or "-" in term) else term


def canonical(groups) -> str:
    parts = ["(" + " OR ".join(_q(t) for t in g) + ")" if len(g) > 1 else _q(g[0]) for g in groups]
    return " AND ".join(parts)


def s2_query(groups) -> str:
    parts = ["(" + " | ".join(_q(t) for t in g) + ")" if len(g) > 1 else _q(g[0]) for g in groups]
    return " + ".join(parts)


def arxiv_query(groups) -> str:
    def term(t):
        return f'abs:"{t}"' if (" " in t or "-" in t) else f"abs:{t}"
    parts = ["(" + " OR ".join(term(t) for t in g) + ")" if len(g) > 1 else term(g[0]) for g in groups]
    parts.append(f"submittedDate:[{YEAR_FROM}01010000 TO {YEAR_TO}12312359]")
    return " AND ".join(parts)


def crossref_query(groups) -> str:
    # Crossref has no boolean/phrase operators: send the distinct terms as free text.
    seen, words = set(), []
    for g in groups:
        for t in g:
            if t not in seen:
                seen.add(t)
                words.append(t)
    return " ".join(words)


def fetch(url: str, tries: int, wait: float) -> tuple[int, bytes]:
    last = (0, b"")
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            last = (e.code, e.read())
        except Exception as e:  # network error / timeout
            last = (0, repr(e).encode())
        if i < tries - 1:
            time.sleep(wait * (i + 1))
    return last


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def run_s2(groups, raw: Path):
    q = s2_query(groups)
    url = "https://api.semanticscholar.org/graph/v1/paper/search/bulk?" + urllib.parse.urlencode(
        {"query": q, "year": f"{YEAR_FROM}-{YEAR_TO}", "fields": "title,year"})
    ts = now()
    status, body = fetch(url, tries=8, wait=15)  # unauthenticated pool is often 429
    raw.write_bytes(body)
    total, note, titles = None, "", []
    if status == 200:
        d = json.loads(body)
        total = d.get("total")
        titles = [p.get("title") or "" for p in d.get("data", [])]
        # follow continuation tokens (1000 records/page) so the coverage check sees every hit
        page, token = 2, d.get("token")
        while token and page <= 10:
            time.sleep(3)
            st2, b2 = fetch(url + "&" + urllib.parse.urlencode({"token": token}), tries=8, wait=15)
            if st2 != 200:
                note = f"trang {page}: HTTP {st2}"
                break
            raw.with_name(f"{raw.stem}_p{page}{raw.suffix}").write_bytes(b2)
            d2 = json.loads(b2)
            titles += [p.get("title") or "" for p in d2.get("data", [])]
            token, page = d2.get("token"), page + 1
    else:
        note = f"HTTP {status}; không lấy được số"
    return {"query": q, "url": url, "time_utc": ts, "http": status, "total": total,
            "records_downloaded": len(titles), "note": note, "_titles": titles}


def run_arxiv(groups, raw: Path):
    q = arxiv_query(groups)
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": 0, "max_results": 1})
    rec = None
    for attempt in (1, 2):  # flaky API: retry once
        ts = now()
        status, body = fetch(url, tries=3, wait=5)
        m = re.search(rb"<opensearch:totalResults[^>]*>(\d+)<", body or b"")
        total = int(m.group(1)) if (status == 200 and m) else None
        rec = {"query": q, "url": url, "time_utc": ts, "http": status, "total": total,
               "attempts": attempt, "note": ""}
        raw.write_bytes(body)
        if total is not None and total > 1:
            break
        time.sleep(5)
    if rec["total"] is None:
        rec["note"] = f"HTTP {rec['http']}; không đọc được totalResults"
    elif rec["total"] <= 1:
        rec["note"] = "không tin cậy (0/1 kết quả cho truy vấn rộng)"
        rec["unreliable"] = True
    return rec


def run_crossref(groups, raw: Path):
    q = crossref_query(groups)
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(
        {"query": q, "rows": 0,
         "filter": f"from-pub-date:{YEAR_FROM}-01-01,until-pub-date:{YEAR_TO}-12-31"})
    ts = now()
    status, body = fetch(url, tries=3, wait=10)
    raw.write_bytes(body)
    total, note = None, ""
    if status == 200:
        total = json.loads(body)["message"].get("total-results")
        note = "truy vấn văn bản tự do (không hỗ trợ AND/OR/cụm từ): đếm mọi bản ghi khớp ít nhất một từ"
    else:
        note = f"HTTP {status}; không lấy được số"
    return {"query": q, "url": url, "time_utc": ts, "http": status, "total": total, "note": note}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "docs" / "search_log"))
    args = ap.parse_args()
    out = Path(args.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)

    log = {"run_date": dt.date.today().isoformat(), "user_agent": UA,
           "year_range": [YEAR_FROM, YEAR_TO], "areas": {}}
    for key, area in AREAS.items():
        g = area["groups"]
        print(f"[{key}] {canonical(g)}", flush=True)
        res = {"name": area["name"], "canonical_query": canonical(g)}
        res["semantic_scholar"] = run_s2(g, out / "raw" / f"semanticscholar_{key}.json")
        time.sleep(3)
        res["arxiv"] = run_arxiv(g, out / "raw" / f"arxiv_{key}.xml")
        time.sleep(4)  # arXiv asks for >=3 s between calls
        res["crossref"] = run_crossref(g, out / "raw" / f"crossref_{key}.json")
        bib = kept_titles()
        hits = {_norm(t) for t in res["semantic_scholar"].pop("_titles")}
        res["kept"] = [{"key": k, "title": bib.get(k, ""),
                        "in_semantic_scholar_hits": bool(bib.get(k)) and _norm(bib[k]) in hits}
                       for k in KEPT[key]]
        res["kept_count"] = len(KEPT[key])
        for db in ("semantic_scholar", "arxiv", "crossref"):
            print(f"   {db:17s} http={res[db]['http']} total={res[db]['total']} {res[db]['note']}", flush=True)
        cov = sum(x["in_semantic_scholar_hits"] for x in res["kept"])
        print(f"   kept={res['kept_count']} (of which {cov} found in the Semantic Scholar hit list)", flush=True)
        log["areas"][key] = res
        time.sleep(3)

    p = out / f"search_log_{log['run_date']}.json"
    p.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", p)


if __name__ == "__main__":
    main()
