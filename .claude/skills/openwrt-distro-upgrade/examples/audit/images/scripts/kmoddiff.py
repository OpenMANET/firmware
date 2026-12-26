#!/usr/bin/env python3
"""Task 8b: module set 1.9 vs 1.10 per image (+ modules.builtin of both), modules.d / modules-boot.d content diff.
-> out/kmod/DIFF.txt"""
import os, sys, collections, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
norm = lambda s: s.replace('-', '_')
out = []
allrows = collections.defaultdict(dict)
for img in IMAGES:
    d = {}
    for v in VERS:
        r = root(v, img); kv = os.listdir(r + '/lib/modules')[0]; md = r + '/lib/modules/' + kv
        mods = {norm(f[:-3]): os.path.getsize(md + '/' + f) for f in os.listdir(md) if f.endswith('.ko')}
        bi = set(norm(os.path.basename(l.strip())[:-3]) for l in open(md + '/modules.builtin'))
        deps = {}
        for l in open('%s/out/kmod/%s--%s.mods.tsv' % (W, v, img)).read().splitlines()[1:]:
            f = l.split('\t'); deps[norm(f[0])] = f[3]
        d[v] = (mods, bi, deps, r)
    a, b = d['19'], d['110']
    out.append('===== %s: modules 1.9 %d, 1.10 %d; builtin 1.9 %d, 1.10 %d' % (img, len(a[0]), len(b[0]), len(a[1]), len(b[1])))
    for m in sorted(set(a[0]) - set(b[0])):
        st = 'BUILT-IN in 1.10' if m in b[1] else 'ABSENT in 1.10 (not a module, not in modules.builtin)'
        out.append('  only-1.9  %-28s %s' % (m, st)); allrows[('only-1.9', m, st)][img] = 1
    for m in sorted(set(b[0]) - set(a[0])):
        st = 'was BUILT-IN in 1.9' if m in a[1] else 'new (not in 1.9 at all)'
        out.append('  only-1.10 %-28s %s' % (m, st)); allrows[('only-1.10', m, st)][img] = 1
    for m in sorted(set(a[1]) - set(b[1]) - set(b[0])):
        out.append('  builtin-only-1.9  %s' % m); allrows[('builtin-only-1.9', m, '')][img] = 1
    for m in sorted(set(b[1]) - set(a[1]) - set(a[0])):
        out.append('  builtin-only-1.10 %s' % m); allrows[('builtin-only-1.10', m, '')][img] = 1
    for m in sorted(set(a[0]) & set(b[0])):
        if set(norm(x) for x in a[2][m].split(',')) != set(norm(x) for x in b[2][m].split(',')):
            out.append('  depends-changed %-24s %s  ->  %s' % (m, a[2][m], b[2][m])); allrows[('depends-changed', m, a[2][m] + ' -> ' + b[2][m])][img] = 1
    # autoload lists
    for sub in ('etc/modules.d', 'etc/modules-boot.d'):
        fa = set(os.listdir(a[3] + '/' + sub)) if os.path.isdir(a[3] + '/' + sub) else set()
        fb = set(os.listdir(b[3] + '/' + sub)) if os.path.isdir(b[3] + '/' + sub) else set()
        for f in sorted(fa - fb): out.append('  %s only-1.9: %s : %s' % (sub, f, open(a[3] + '/' + sub + '/' + f).read().split()))
        for f in sorted(fb - fa): out.append('  %s only-1.10: %s : %s' % (sub, f, open(b[3] + '/' + sub + '/' + f).read().split()))
        for f in sorted(fa & fb):
            pa, pb = a[3] + '/' + sub + '/' + f, b[3] + '/' + sub + '/' + f
            ta = os.readlink(pa) if os.path.islink(pa) else None; tb = os.readlink(pb) if os.path.islink(pb) else None
            if ta or tb:
                if ta != tb: out.append('  %s link changed %s: %s -> %s' % (sub, f, ta, tb))
                continue
            ca, cb = open(pa).read(), open(pb).read()
            if ca != cb:
                out.append('  %s changed %s: %r -> %r' % (sub, f, ca, cb))
    # load order: sequence of (file, module) in glob order
out.append('\n===== cross-image union')
for (k, m, st), imgs in sorted(allrows.items()):
    out.append('%-18s %-28s %-60s [%s]' % (k, m, st, 'ALL' if len(imgs) == len(IMAGES) else ','.join(imgs)))
open(W + '/out/kmod/DIFF.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[out.index('\n===== cross-image union'):]))
