#!/usr/bin/env python3
# Task 7b: absolute paths named in /etc/init.d/* that do not exist in the image (static), 1.9 vs 1.10.
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import defaultdict
OUT = os.path.join(W, 'out', 'svc')
RUNTIME = ('/tmp', '/var', '/proc', '/sys', '/dev', '/overlay', '/rom', '/mnt', '/run', '/boot', '/sysupgrade.tgz')
TOK = re.compile(r'(?<![A-Za-z0-9_$}.*-])(/(?:etc|usr|bin|sbin|lib|www|morse|root)(?:/[A-Za-z0-9_.+@-]+)+)')
def exists(r, p):
    q = r + p
    if os.path.lexists(q): return True
    # follow image-internal absolute symlinks component by component
    cur = r; parts = p.strip('/').split('/')
    for i, c in enumerate(parts):
        nxt = cur + '/' + c
        if os.path.islink(nxt):
            t = os.readlink(nxt)
            if t.startswith('/'):
                if t.startswith(RUNTIME): return True   # points to runtime dir
                nxt = r + t
            else: nxt = os.path.normpath(os.path.join(cur, t))
        if not os.path.lexists(nxt): return False
        cur = nxt
    return True
res = {}
for v in ('19', '110'):
    for img in IMAGES:
        r = root(v, img); d = r + '/etc/init.d'
        for n in sorted(os.listdir(d)):
            p = d + '/' + n
            if os.path.islink(p): continue
            for ln, line in enumerate(open(p, errors='replace'), 1):
                s = line.strip()
                if s.startswith('#'): continue
                for m in TOK.finditer(line):
                    t = m.group(1).rstrip('.')
                    if t.startswith(RUNTIME): continue
                    if '$' in line[m.end():m.end()+1]: continue  # path prefix followed by a variable
                    if not exists(r, t):
                        res.setdefault((v, n, t), []).append((img, ln))
m19 = defaultdict(set); m110 = defaultdict(set)
for (v, n, t), l in res.items():
    (m19 if v == '19' else m110)[(n, t)].update(i for i, _ in l)
def who(s): return 'ALL' if len(s) == len(IMAGES) else ','.join(sorted(s))
with open(OUT + '/PATHS.txt', 'w') as f:
    f.write('# absolute paths named in /etc/init.d/<name> that are not in the image\n')
    for k in sorted(set(m19) | set(m110)):
        a = m19.get(k, set()); b = m110.get(k, set())
        tag = 'BOTH' if a and b else ('ONLY-1.10' if b else 'ONLY-1.9')
        lines = sorted({ln for img, ln in res.get(('110', k[0], k[1]), [])} or {ln for img, ln in res.get(('19', k[0], k[1]), [])})
        f.write(f'{tag}\t{k[0]}\t{k[1]}\tlines {lines}\t1.9[{who(a)}]\t1.10[{who(b)}]\n')
print(open(OUT + '/PATHS.txt').read())
