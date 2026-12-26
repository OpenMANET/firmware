#!/usr/bin/env python3
"""usage: python3 -I kdiff.py old.config new.config outprefix
writes <prefix>.lost (y/m in old, not y/m in new), .gained, .ym (y<->m), .val (other value changes)"""
import sys, re
def load(fn):
    d = {}
    for l in open(fn, errors='replace'):
        m = re.match(r'^(CONFIG_[A-Za-z0-9_]+)=(.*)$', l.rstrip('\n'))
        if m: d[m.group(1)] = m.group(2)
        m = re.match(r'^# (CONFIG_[A-Za-z0-9_]+) is not set', l)
        if m: d[m.group(1)] = 'n'
    return d
a, b = load(sys.argv[1]), load(sys.argv[2]); p = sys.argv[3]
on = lambda v: v in ('y', 'm')
lost = sorted(k for k in a if on(a[k]) and not on(b.get(k, 'ABSENT')))
gained = sorted(k for k in b if on(b[k]) and not on(a.get(k, 'ABSENT')))
ym = sorted(k for k in a if on(a[k]) and on(b.get(k, '')) and a[k] != b[k])
val = sorted(k for k in a if k in b and not on(a[k]) and not on(b[k]) and a[k] != b[k])
open(p + '.lost', 'w').write(''.join('%s=%s -> %s\n' % (k, a[k], b.get(k, 'ABSENT')) for k in lost))
open(p + '.gained', 'w').write(''.join('%s=%s -> %s\n' % (k, a.get(k, 'ABSENT'), b[k]) for k in gained))
open(p + '.ym', 'w').write(''.join('%s=%s -> %s\n' % (k, a[k], b[k]) for k in ym))
open(p + '.val', 'w').write(''.join('%s=%s -> %s\n' % (k, a[k], b[k]) for k in val))
print('%s: on old=%d new=%d lost=%d gained=%d ym=%d val=%d' % (p, sum(on(v) for v in a.values()), sum(on(v) for v in b.values()), len(lost), len(gained), len(ym), len(val)))
