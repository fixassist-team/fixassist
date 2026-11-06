#!/usr/bin/env python3
"""Lọc bug-fix commit ứng viên từ git history (repo-agnostic).
Usage: python mine_bugs.py <repo> <out_dir> [--max-files 2] [--max-lines 80] [--scope methods/ClaimAgent utils]
"""
import argparse, csv, json, re, subprocess
from pathlib import Path

FIX_RE = re.compile(r'^(fix|bugfix|hotfix)\b|\bfix(es|ed)?\b|\bbug\b|\bcrash\b|\blỗi\b|\bsửa\b', re.I)
EXCLUDE_RE = re.compile(r'\b(vul|cve|deps?|dependenc|requirement|bump|upgrade|doc|readme|typo|lint|format|merge|revert|chore|langfuse)\b', re.I)
PROMPT_HINT = re.compile(r'prompt|system_message|SYSTEM_PROMPT|\.jinja|\.txt', re.I)
MODEL_HINT = re.compile(r'triton|model_name|base_url|endpoint|gemini|gpt|qwen|gemma|vllm', re.I)

def sh(repo, *a):
    return subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True, check=True).stdout

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('repo'); ap.add_argument('out')
    ap.add_argument('--max-files', type=int, default=2)
    ap.add_argument('--max-lines', type=int, default=80)
    ap.add_argument('--scope', nargs='*', default=[])
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for line in sh(a.repo, 'log', '--no-merges', '--format=%h\x1f%ad\x1f%an\x1f%s', '--date=short').splitlines():
        h, date, author, subj = line.split('\x1f')
        if not FIX_RE.search(subj):
            continue
        num = sh(a.repo, 'show', '--numstat', '--format=', h).splitlines()
        files = []
        for n in num:
            ad, de, f = n.split('\t', 2)
            if ad == '-': continue
            files.append((f, int(ad), int(de)))
        py = [f for f in files if f[0].endswith('.py') and '/test' not in f[0] and not Path(f[0]).name.startswith('test_')]
        other = [f for f in files if not f[0].endswith('.py')]
        if not (1 <= len(py) <= a.max_files):
            continue
        lines = sum(x[1] + x[2] for x in py)
        diff = sh(a.repo, 'show', '--format=', '-U0', h, '--', *[f[0] for f in py])
        changed = '\n'.join(l for l in diff.splitlines() if l[:1] in '+-' and not l.startswith(('+++', '---')))
        in_scope = (not a.scope) or all(any(f[0].startswith(s) for s in a.scope) for f in py)
        flags = []
        if EXCLUDE_RE.search(subj): flags.append('excluded_kw')
        if lines > a.max_lines: flags.append('too_big')
        if PROMPT_HINT.search(changed): flags.append('prompt')
        if MODEL_HINT.search(changed): flags.append('model_call')
        if not in_scope: flags.append('out_of_scope')
        if other: flags.append('non_py_files')
        tier = 'A' if not flags else ('B' if set(flags) <= {'non_py_files', 'out_of_scope'} else 'C')
        rows.append(dict(commit=h, parent=sh(a.repo, 'rev-parse', '--short', h + '^').strip(), date=date, author=author,
                         subject=subj, py_files=' '.join(f[0] for f in py), py_lines=lines, other_files=len(other),
                         flags=','.join(flags), tier=tier))
    rows.sort(key=lambda r: (r['tier'], r['py_lines']))
    with open(out / 'candidates.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    summ = {t: sum(r['tier'] == t for r in rows) for t in 'ABC'}
    json.dump(dict(total=len(rows), tiers=summ, args=vars(a)), open(out / 'summary.json', 'w'), indent=2)
    print(json.dumps(summ), 'total', len(rows))

if __name__ == '__main__':
    main()
