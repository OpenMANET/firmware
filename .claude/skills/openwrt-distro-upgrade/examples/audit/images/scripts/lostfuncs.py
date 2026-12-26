#!/usr/bin/env python3
"""Task 4d: shell functions defined in a 1.9 image but in no shell file of the 1.10 image; for each, every use (as a whole
word, outside comments) in the 1.10 image's shell files.  -> out/sh/LOSTFUNCS.txt"""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shparse import parse
import shcmds_lib as L
out = collections.OrderedDict(); lost_all = collections.defaultdict(list)
for img in IMAGES:
    fn = {}
    txts = {}
    for v in VERS:
        files = L.shell_files(v, img)
        d = collections.defaultdict(list)
        for p, txt in files.items():
            c, f, s = parse(txt)
            for x in f: d[x].append(p)
        fn[v] = d; txts[v] = files
    lost = sorted(set(fn['19']) - set(fn['110']))
    for f in lost:
        lost_all[f].append(img)
        rx = re.compile(r'(?<![A-Za-z0-9_.-])' + re.escape(f) + r'(?![A-Za-z0-9_-])')
        for p, txt in txts['110'].items():
            for n, l in enumerate(txt.split('\n'), 1):
                code = l.split('#', 1)[0] if not re.search(r'["\'].*#', l) else l
                if rx.search(code):
                    out.setdefault((f, ','.join(fn['19'][f]), p, n, l.strip()[:160]), []).append(img)
with open(W + '/out/sh/LOSTFUNCS.txt', 'w') as fo:
    fo.write('##### functions defined in 1.9 shell files, not defined in any 1.10 shell file: %d\n' % len(lost_all))
    for f, im in sorted(lost_all.items()): fo.write('%s [%s]\n' % (f, 'ALL' if len(im) == len(IMAGES) else ','.join(im)))
    fo.write('\n##### uses in 1.10 shell files (function | defined in 1.9 by | used in 1.10 file:line | text | images)\n')
    for (f, d, p, n, l), im in out.items():
        fo.write('%s | %s | %s:%d | %s | [%s]\n' % (f, d, p, n, l, 'ALL' if len(im) == len(IMAGES) else ','.join(im)))
print(open(W + '/out/sh/LOSTFUNCS.txt').read())
