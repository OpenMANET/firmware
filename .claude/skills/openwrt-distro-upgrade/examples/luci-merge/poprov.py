#!/usr/bin/env python3
"""poprov.py REPO PATH BASE UP MM OUTJSON

For one .po file, find every entry where Morse (MM) has a translated msgstr
that differs from BASE and from UP while UP translates it, and record which
Morse non-merge commit(s) introduced Morse's exact msgstr (content-based:
the value at commit C equals Morse's final value and differs from C^).
Writes {key: {"mm":..., "up":..., "base":..., "intro":[commits]}} as JSON.
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pomerge  # noqa: E402

repo, path, base, up, mm, outp = sys.argv[1:7]


def git(*a):
    return subprocess.run(['git', '-C', repo] + list(a), check=True,
                          capture_output=True).stdout


def parse_at(rev):
    try:
        data = git('show', f'{rev}:{path}')
    except subprocess.CalledProcessError:
        return {}
    with tempfile.NamedTemporaryFile('wb', suffix='.po', delete=False) as f:
        f.write(data)
        name = f.name
    try:
        return pomerge.parse(name)[1]
    finally:
        os.unlink(name)


B, U, M = parse_at(base), parse_at(up), parse_at(mm)
cand = {}
for k, m in M.items():
    if not pomerge.translated(m):
        continue
    u = U.get(k)
    if u is None or not pomerge.translated(u):
        continue
    ms, us, bs = pomerge.strs(m), pomerge.strs(u), pomerge.strs(B.get(k))
    if ms == us or ms == bs:
        continue
    cand[k] = {'mm': ms, 'up': us, 'base': bs, 'intro': []}

commits = git('rev-list', '--no-merges', f'{base}..{mm}', '--', path).decode().split()
for c in commits:
    cur = parse_at(c)
    par = parse_at(c + '^')
    for k, v in cand.items():
        e = cur.get(k)
        if e is None or pomerge.strs(e) != v['mm']:
            continue
        p = par.get(k)
        if p is None or pomerge.strs(p) != v['mm']:
            v['intro'].append(c[:10])

json.dump({repr(k): v for k, v in cand.items()}, open(outp, 'w'), ensure_ascii=False, indent=0)
from collections import Counter
cnt = Counter(tuple(v['intro']) for v in cand.values())
print(path, len(cand), dict(cnt))
