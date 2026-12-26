#!/usr/bin/env python3
# usage: python3 -I vercmp.py <pkgsets dir>
# For packages present in both versions of an image: report same/newer/older/incomparable.
import os, sys, re, collections
d = sys.argv[1]
def load(p):
    r = {}
    for line in open(p):
        f = line.rstrip('\n').split('\t')
        r[f[0]] = f[1:]
    return r
def chunks(v):
    # split into runs of digits / non-digits; '~' sorts before everything
    return [int(x) if x.isdigit() else x for x in re.findall(r'\d+|[^\d]+', v)]
def cmp(a, b):
    ca, cb = chunks(a), chunks(b)
    for x, y in zip(ca, cb):
        if x == y: continue
        if isinstance(x, int) and isinstance(y, int):
            return -1 if x < y else 1
        if isinstance(x, int) != isinstance(y, int):
            return None
        return None if not (x.startswith(('.', '-', '~', '_')) and y.startswith(('.', '-', '~', '_'))) else (-1 if x < y else 1)
    if len(ca) == len(cb): return 0
    return -1 if len(ca) < len(cb) else 1
imgs = sorted(f[3:-4] for f in os.listdir(d) if f.startswith('19-') and f.endswith('.tsv'))
res = collections.defaultdict(lambda: collections.defaultdict(list))
for img in imgs:
    a, b = load(f'{d}/19-{img}.tsv'), load(f'{d}/110-{img}.tsv')
    for k in sorted(set(a) & set(b)):
        va, vb = a[k][0], b[k][0]
        c = cmp(va, vb)
        cls = {0: 'same', -1: 'newer', 1: 'OLDER', None: 'INCOMPARABLE'}[c]
        res[cls][(k, va, vb)].append(img)
for cls in ('OLDER', 'INCOMPARABLE', 'same', 'newer'):
    print(f'=== {cls}: {len(res[cls])} (name,1.9,1.10) tuples')
    if cls in ('OLDER', 'INCOMPARABLE'):
        for (k, va, vb), im in sorted(res[cls].items()):
            print(f'{k}\t{va}\t{vb}\t{len(im)} images' + ('' if len(im) == len(imgs) else ': ' + ' '.join(im)))
with open(f'{d}/versions-all.tsv', 'w') as fh:
    for cls in res:
        for (k, va, vb), im in sorted(res[cls].items()):
            fh.write(f'{cls}\t{k}\t{va}\t{vb}\t{len(im)}\t{" ".join(im)}\n')
