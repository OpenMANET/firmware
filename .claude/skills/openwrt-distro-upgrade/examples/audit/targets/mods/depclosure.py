#!/usr/bin/env python3
"""For one image root: (1) every 'depends=' of every .ko must be another .ko in lib/modules/<ver>/ ;
(2) every module named in etc/modules.d/* and etc/modules-boot.d/* must exist as .ko or be listed in modules.builtin.
usage: python3 -I depclosure.py <root>"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from modinfo import modinfo
root = sys.argv[1]
md = glob.glob(os.path.join(root, 'lib/modules/*'))[0]
norm = lambda s: s.replace('-', '_')
kos = {norm(f[:-3]) for f in os.listdir(md) if f.endswith('.ko')}
builtin = set()
bf = os.path.join(md, 'modules.builtin')
if os.path.exists(bf):
    builtin = {norm(os.path.basename(l.strip())[:-3]) for l in open(bf) if l.strip()}
bad = 0
for f in sorted(os.listdir(md)):
    if not f.endswith('.ko'): continue
    for l in modinfo(os.path.join(md, f)):
        if l.startswith('depends=') and l[8:]:
            for d in l[8:].split(','):
                if norm(d) not in kos:
                    bad += 1; print('MISSING-DEP %s needs %s (builtin: %s)' % (f, d, norm(d) in builtin))
n = 0
for d in ('etc/modules.d', 'etc/modules-boot.d'):
    for fn in sorted(glob.glob(os.path.join(root, d, '*'))):
        for l in open(fn):
            w = l.split()
            if not w or w[0].startswith('#'): continue
            n += 1
            if norm(w[0]) not in kos:
                st = 'builtin' if norm(w[0]) in builtin else 'NOT-FOUND'
                if st != 'builtin': bad += 1
                print('AUTOLOAD %s: %s -> %s' % (os.path.relpath(fn, root), w[0], st))
print('# %s: %d .ko, %d builtin names, %d autoload entries, problems=%d' % (os.path.basename(os.path.dirname(root)), len(kos), len(builtin), n, bad))
