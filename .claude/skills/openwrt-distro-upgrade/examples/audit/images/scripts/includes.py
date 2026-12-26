#!/usr/bin/env python3
# Task 4b: every ". /abs/path" / "source /abs/path" in shell files -> target exists in the image? 1.9 vs 1.10
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shcmds_lib import shell_files
from collections import defaultdict
RX = re.compile(r'(?:^|[;&|({!]|\bthen\b|\bdo\b|\belse\b)\s*(?:\.|source)\s+"?(\$\{?IPKG_INSTROOT\}?)?(/[A-Za-z0-9_./+-]+)"?')
RUNTIME = ('/tmp', '/var', '/proc', '/sys', '/dev')
res = {'19': defaultdict(set), '110': defaultdict(set)}; total = {'19': 0, '110': 0}
for v in ('19', '110'):
    for img in IMAGES:
        r = root(v, img)
        for rel in shell_files(v, img):
            try: lines = open(r + rel, errors='replace').read().split('\n')
            except OSError: continue
            for ln, line in enumerate(lines, 1):
                if line.lstrip().startswith('#'): continue
                for m in RX.finditer(line):
                    p = m.group(2)
                    if p.startswith(RUNTIME): continue
                    total[v] += 1
                    q = r + p
                    if not os.path.exists(q) and not os.path.islink(q):
                        res[v][(rel, ln, p)].add(img)
def who(s): return 'ALL' if len(s) == len(IMAGES) else ','.join(sorted(s))
out = [f'# include statements checked: 1.9={total["19"]} 1.10={total["110"]}']
k19 = {(rel, p): (ln, s) for (rel, ln, p), s in res['19'].items()}
k110 = {(rel, p): (ln, s) for (rel, ln, p), s in res['110'].items()}
for k in sorted(set(k19) | set(k110)):
    tag = 'BOTH' if k in k19 and k in k110 else ('ONLY-1.10' if k in k110 else 'ONLY-1.9')
    ln, s = (k110.get(k) or k19.get(k))
    out.append(f'{tag}\t{k[0]}:{ln}\t. {k[1]}\t1.9[{who(k19[k][1]) if k in k19 else "-"}]\t1.10[{who(k110[k][1]) if k in k110 else "-"}]')
open(f'{W}/out/sh/INCLUDES.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
