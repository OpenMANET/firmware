#!/usr/bin/env python3
# usage: python3 -I origins.py <pkgsets dir>
# For packages in both versions: where the source path (opkg Source / apk o:) differs.
import os, sys, collections
d = sys.argv[1]
def load(p):
    r = {}
    for line in open(p):
        f = line.rstrip('\n').split('\t')
        r[f[0]] = f[1:]
    return r
imgs = sorted(f[3:-4] for f in os.listdir(d) if f.startswith('19-') and f.endswith('.tsv'))
diff = collections.defaultdict(list)
feedcount = {'19': collections.Counter(), '110': collections.Counter()}
def feed(src):
    p = src.split('/')
    return p[1] if p[0] == 'feeds' else 'base(' + p[0] + ')'
allrows = {}
for img in imgs:
    a, b = load(f'{d}/19-{img}.tsv'), load(f'{d}/110-{img}.tsv')
    for k, v in a.items(): allrows[('19', k)] = v[1]
    for k, v in b.items(): allrows[('110', k)] = v[1]
    for k in sorted(set(a) & set(b)):
        if a[k][1] != b[k][1]:
            diff[(k, a[k][1], b[k][1])].append(img)
for (ver, k), src in allrows.items():
    feedcount[ver][feed(src)] += 1
print('packages per feed (union over images):')
for ver in ('19', '110'):
    print(' ', ver, dict(sorted(feedcount[ver].items())))
print('=== same name, different source path: %d' % len(diff))
for (k, sa, sb), im in sorted(diff.items()):
    print(f'{k}\t{sa}\t->\t{sb}\t{len(im)} img')
