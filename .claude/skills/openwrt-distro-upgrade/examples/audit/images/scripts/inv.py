#!/usr/bin/env python3
"""Task 1a: inventory of every image root: out/inv/<ver>--<image>.tsv
columns: path, type, mode(octal), owner, size, kind, sha256-or-symlink-target"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
os.makedirs(W + '/out/inv', exist_ok=True)
for v in VERS:
    for img in IMAGES:
        L = read_lls(v, img)
        r = root(v, img)
        rows = []
        missing = 0
        for p, e in sorted(L.items()):
            fp = r + p
            kind = ''; h = ''
            if e['type'] == 'f':
                if os.path.isfile(fp) and not os.path.islink(fp):
                    assert os.path.getsize(fp) == int(e['size']), (fp, e)
                    kind = kind_of(fp); h = sha(fp)
                else:
                    missing += 1; kind = 'NOT-EXTRACTED'
            elif e['type'] == 'l':
                h = e['target']
                assert os.readlink(fp) == e['target'], fp
            elif e['type'] == 'd':
                assert os.path.isdir(fp), fp
            rows.append('\t'.join([p, e['type'], '%04o' % e['mode'], e['owner'], e['size'], kind, h]))
        # also: anything in the extracted tree that is not in the listing?
        extra = 0
        for d, dn, fn in os.walk(r):
            for n in dn + fn:
                rel = os.path.join(d, n)[len(r):]
                if rel not in L: extra += 1
        open('%s/out/inv/%s--%s.tsv' % (W, v, img), 'w', encoding='utf-8', errors='surrogateescape').write('\n'.join(rows) + '\n')
        print(v, img, 'entries', len(rows), 'regular files not extracted', missing, 'extracted but not listed', extra)
