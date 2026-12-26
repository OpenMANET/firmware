#!/usr/bin/env python3
"""Compare .modinfo of every module present in both images.
usage: python3 -I cmpmods.py <moddir 1.9> <moddir 1.10> <label>
prints per module: depends change, parm names lost/added, parmtype changes, alias lost/added (count + first few), firmware lost/added"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from modinfo import modinfo
a, b, label = sys.argv[1:4]
def kv(lines):
    d = {}
    for l in lines:
        k, _, v = l.partition('=')
        d.setdefault(k, []).append(v)
    return d
common = sorted(m for m in set(os.listdir(a)) & set(os.listdir(b)) if m.endswith('.ko'))
for m in common:
    x, y = kv(modinfo(os.path.join(a, m))), kv(modinfo(os.path.join(b, m)))
    out = []
    dx, dy = sorted(filter(None, ','.join(x.get('depends', [])).split(','))), sorted(filter(None, ','.join(y.get('depends', [])).split(',')))
    if dx != dy: out.append('depends: %s -> %s' % (','.join(dx) or '-', ','.join(dy) or '-'))
    px = {p.split(':')[0] for p in x.get('parm', [])} | {p.split(':')[0] for p in x.get('parmtype', [])}
    py = {p.split(':')[0] for p in y.get('parm', [])} | {p.split(':')[0] for p in y.get('parmtype', [])}
    if px - py: out.append('parm LOST: ' + ','.join(sorted(px - py)))
    if py - px: out.append('parm added: ' + ','.join(sorted(py - px)))
    tx, ty = dict(p.split(':', 1) for p in x.get('parmtype', [])), dict(p.split(':', 1) for p in y.get('parmtype', []))
    ch = ['%s %s->%s' % (k, tx[k], ty[k]) for k in sorted(set(tx) & set(ty)) if tx[k] != ty[k]]
    if ch: out.append('parmtype changed: ' + '; '.join(ch))
    ax, ay = set(x.get('alias', [])), set(y.get('alias', []))
    if ax - ay: out.append('alias LOST(%d): %s' % (len(ax - ay), ' '.join(sorted(ax - ay)[:6])))
    if ay - ax: out.append('alias added(%d): %s' % (len(ay - ax), ' '.join(sorted(ay - ax)[:6])))
    fx, fy = set(x.get('firmware', [])), set(y.get('firmware', []))
    if fx - fy: out.append('firmware LOST(%d): %s' % (len(fx - fy), ' '.join(sorted(fx - fy)[:8])))
    if fy - fx: out.append('firmware added(%d): %s' % (len(fy - fx), ' '.join(sorted(fy - fx)[:8])))
    for o in out: print('%s\t%s\t%s' % (label, m, o))
print('%s\tcompared %d common modules' % (label, len(common)), file=sys.stderr)
