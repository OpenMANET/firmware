#!/usr/bin/python3 -I
# Compare the 1.10 image manifest of a board with upstream 25.12.7 index.json files.
# usage: vercmp110.py <manifest> <apk-binary> <index.json>...
import json, subprocess, sys
mf, apk, idx = sys.argv[1], sys.argv[2], sys.argv[3:]
up = {}
for f in idx:
    feed = f.split('/')[-2] if '/packages/index.json' not in f or '/targets/' not in f else 'target'
    for n, v in json.load(open(f))['packages'].items():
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
