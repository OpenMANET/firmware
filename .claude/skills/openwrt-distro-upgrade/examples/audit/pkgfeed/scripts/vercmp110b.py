#!/usr/bin/python3 -I
# usage: vercmp110b.py <manifest> <apk-binary> <packages.nv>...   (nv = "name<TAB>version" from apk adbdump)
import subprocess, sys
mf, apk, idx = sys.argv[1], sys.argv[2], sys.argv[3:]
up = {}
for f in idx:
    parts = f.split('/')
    feed = 'target' if 'targets' in parts else parts[-2]
    for line in open(f):
        n, v = line.rstrip('\n').split('\t')
        up.setdefault(n, []).append((v, feed))
rows = []
for line in open(mf):
    n, _, v = line.strip().partition(' - ')
    if n not in up:
        rows.append(('NOT-UPSTREAM', n, v, '', ''))
        continue
    for uv, feed in up[n]:
        r = subprocess.run([apk, 'version', '-t', v, uv], capture_output=True, text=True).stdout.strip()
        cls = {'<': 'UPSTREAM-NEWER', '>': 'UPSTREAM-OLDER', '=': 'SAME-VERSION'}.get(r, 'CMP-' + r)
        rows.append((cls, n, v, uv, feed))
for r in sorted(rows):
    print('\t'.join(r))
