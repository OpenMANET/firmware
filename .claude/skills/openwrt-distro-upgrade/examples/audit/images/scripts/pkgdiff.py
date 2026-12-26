#!/usr/bin/env python3
"""Task 2: opkg status (1.9) vs apk installed DB (1.10) per image -> out/pkg/<image>.tsv + cross-image summary
out/pkg/SUMMARY.txt"""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from pkgdb import *
os.makedirs(W + '/out/pkg', exist_ok=True)
def base(n):
    # strip ABI suffix: trailing digits / dotted versions, e.g. libubox20240329 -> libubox, libgps30 -> libgps
    return re.sub(r'[-.]?\d[\d.]*$', '', n)
union = collections.defaultdict(dict)
for img in IMAGES:
    o = read_opkg(root('19', img)); a = read_apk(root('110', img))
    rows = []
    onames = set(o); anames = set(a)
    # provides in apk: p: field tokens (name or name=ver)
    aprov = collections.defaultdict(set)
    for n, d in a.items():
        for t in d.get('p', '').split():
            aprov[t.split('=')[0]].add(n)
    oprov = collections.defaultdict(set)
    for n, d in o.items():
        for t in d.get('Provides', '').replace(',', ' ').split():
            oprov[t].add(n)
    abase = collections.defaultdict(set)
    for n in anames: abase[base(n)].add(n)
    for n in sorted(onames | anames):
        if n in o and n in a:
            v1, v2 = o[n]['Version'], a[n]['V']
            c = vcmp(v2, v1)
            st = 'same-name ' + ('SAME-VER' if v1 == v2 else 'newer' if c > 0 else 'OLDER' if c < 0 else 'equal?')
            rows.append((n, n, v1, v2, st))
        elif n in o:
            # try mapping
            cands = set()
            if base(n) != n or True:
                cands |= {x for x in abase.get(base(n), ()) if x not in o}
            cands |= {x for x in aprov.get(n, ()) }
            for pv in o[n].get('Provides', '').replace(',', ' ').split():
                if pv in a: cands.add(pv)
                cands |= aprov.get(pv, set())
            cands = sorted(cands)
            if cands:
                m = cands[0]
                v1, v2 = o[n]['Version'], a[m]['V']
                c = vcmp(v2, v1)
                rows.append((n, '|'.join(cands), v1, v2, 'renamed ' + ('SAME-VER' if v1 == v2 else 'newer' if c > 0 else 'OLDER' if c < 0 else 'equal?')))
            else:
                rows.append((n, '', o[n]['Version'], '', 'ONLY-1.9'))
        else:
            # is it a rename target already reported?
            rows.append(('', n, '', a[n]['V'], 'only-1.10'))
    # drop only-1.10 rows that were used as rename targets
    used = set()
    for r in rows:
        if r[4].startswith('renamed'): used.update(r[1].split('|'))
    rows = [r for r in rows if not (r[4] == 'only-1.10' and r[1] in used)]
    with open('%s/out/pkg/%s.tsv' % (W, img), 'w') as f:
        f.write('pkg19\tpkg110\tver19\tver110\tstatus\n')
        for r in rows: f.write('\t'.join(r) + '\n')
    cnt = collections.Counter(r[4] for r in rows)
    print('== %s: opkg %d pkgs, apk %d pkgs; %s' % (img, len(o), len(a), dict(cnt)))
    for r in rows:
        union[(r[0], r[1], r[4].split()[0] if r[4] not in ('ONLY-1.9', 'only-1.10') else r[4], r[4])][img] = (r[2], r[3])
with open(W + '/out/pkg/SUMMARY.txt', 'w') as f:
    for cls in ('ONLY-1.9', 'only-1.10', 'OLDER', 'SAME-VER', 'equal?', 'renamed'):
        f.write('\n##### %s\n' % cls)
        for (n1, n2, c0, st), imgs in sorted(union.items()):
            hit = (cls == st) or (cls in ('OLDER', 'SAME-VER', 'equal?') and st.endswith(cls)) or (cls == 'renamed' and st.startswith('renamed') and not st.endswith('OLDER') and not st.endswith('SAME-VER'))
            if not hit: continue
            vs = sorted(set(imgs.values()))
            f.write('%-34s %-34s %-22s %s  [%s]\n' % (n1, n2, st, ' / '.join('%s -> %s' % v for v in vs), 'ALL' if len(imgs) == len(IMAGES) else ','.join(imgs)))
