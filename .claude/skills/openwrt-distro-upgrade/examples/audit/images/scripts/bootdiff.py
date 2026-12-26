#!/usr/bin/env python3
# Boot partition: file list / content diff 1.9 vs 1.10 per image; merged across images.
import os, sys, hashlib, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import defaultdict
OUT = W + '/out/boot'; os.makedirs(OUT, exist_ok=True)
def walk(d):
    r = {}
    for dp, _, fs in os.walk(d):
        for f in fs:
            p = os.path.join(dp, f); r[p[len(d):]] = (os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest())
    return r
m = defaultdict(list); textdiffs = {}
for img in IMAGES:
    a = walk(boot('19', img)); b = walk(boot('110', img))
    for p in sorted(set(a) - set(b)): m[f'only-1.9\t{p}\t{a[p][0]}'].append(img)
    for p in sorted(set(b) - set(a)): m[f'only-1.10\t{p}\t{b[p][0]}'].append(img)
    same = 0
    for p in sorted(set(a) & set(b)):
        if a[p][1] == b[p][1]: same += 1; continue
        m[f'changed\t{p}\t{a[p][0]}->{b[p][0]}'].append(img)
        if p.endswith(('.txt', '.json', '.cfg', '.conf', '.scr', '.cmd')) or p in ('/cmdline.txt', '/config.txt'):
            ta = open(boot('19', img) + p, errors='replace').read().split('\n'); tb = open(boot('110', img) + p, errors='replace').read().split('\n')
            d = '\n'.join(l for l in difflib.unified_diff(ta, tb, lineterm='', n=1) if not l.startswith(('---', '+++')))
            textdiffs.setdefault((p, d), []).append(img)
    m[f'summary\tfiles 1.9={len(a)} 1.10={len(b)} identical={same}\t'].append(img)
def who(l): return 'ALL' if len(l) == len(IMAGES) else ','.join(l)
with open(OUT + '/BOOTDIFF.txt', 'w') as f:
    for k in sorted(m): f.write(f'{k}\t[{who(m[k])}]\n')
    for (p, d), l in textdiffs.items():
        f.write(f'\n##### text diff {p} [{who(l)}]\n{d}\n')
