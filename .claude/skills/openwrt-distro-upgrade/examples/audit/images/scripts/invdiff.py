#!/usr/bin/env python3
"""Task 1b: per image pair: only-in-1.9, only-in-1.10, changed  -> out/invdiff/<image>.{only19,only110,changed}.tsv
and a summary on stdout."""
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
os.makedirs(W + '/out/invdiff', exist_ok=True)
def load(v, img):
    d = {}
    for line in open('%s/out/inv/%s--%s.tsv' % (W, v, img), encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t')
        d[f[0]] = f[1:]
    return d
def grp(p):
    parts = p.split('/')
    if p.startswith('/lib/modules/'): return '/lib/modules'
    if p.startswith('/usr/lib/opkg/') or p.startswith('/lib/apk/'): return 'pkgdb'
    if p.startswith('/usr/lib/python'): return '/usr/lib/python*'
    if p.startswith('/usr/lib/lua') or p.startswith('/usr/share/lua'): return 'lua'
    if p.startswith('/www/'): return '/www'
    if p.startswith('/lib/firmware'): return '/lib/firmware'
    return '/'.join(parts[:3]) if len(parts) > 3 else '/'.join(parts[:2])
for img in IMAGES:
    a = load('19', img); b = load('110', img)
    o19 = sorted(set(a) - set(b)); o110 = sorted(set(b) - set(a))
    ch = []
    for p in sorted(set(a) & set(b)):
        x, y = a[p], b[p]
        diffs = []
        if x[0] != y[0]: diffs.append('type %s->%s' % (x[0], y[0]))
        if x[1] != y[1]: diffs.append('mode %s->%s' % (x[1], y[1]))
        if x[2] != y[2]: diffs.append('owner %s->%s' % (x[2], y[2]))
        if x[0] == y[0] == 'l' and x[5] != y[5]: diffs.append('target %s -> %s' % (x[5], y[5]))
        if x[0] == y[0] == 'f' and x[5] != y[5]: diffs.append('content size %s->%s' % (x[3], y[3]))
        if x[0] == y[0] and x[0] in 'cb' and x[3] != y[3]: diffs.append('dev %s->%s' % (x[3], y[3]))
        if diffs:
            ch.append((p, x[4], y[4], '; '.join(diffs)))
    with open('%s/out/invdiff/%s.only19.tsv' % (W, img), 'w', encoding='utf-8', errors='surrogateescape') as f:
        for p in o19: f.write('\t'.join([p] + a[p][:5]) + '\n')
    with open('%s/out/invdiff/%s.only110.tsv' % (W, img), 'w', encoding='utf-8', errors='surrogateescape') as f:
        for p in o110: f.write('\t'.join([p] + b[p][:5]) + '\n')
    with open('%s/out/invdiff/%s.changed.tsv' % (W, img), 'w', encoding='utf-8', errors='surrogateescape') as f:
        for c in ch: f.write('\t'.join(c) + '\n')
    c19 = collections.Counter(grp(p) for p in o19); c110 = collections.Counter(grp(p) for p in o110)
    print('== %s: 1.9 %d entries, 1.10 %d; only19 %d, only110 %d, common %d, changed %d' % (img, len(a), len(b), len(o19), len(o110), len(set(a) & set(b)), len(ch)))
    if '-v' in sys.argv:
        for g in sorted(set(c19) | set(c110)):
            print('   %-28s only19 %5d  only110 %5d' % (g, c19[g], c110[g]))
