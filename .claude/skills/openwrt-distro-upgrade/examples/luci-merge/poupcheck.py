#!/usr/bin/env python3
# For entries added in NEW vs HEAD, check msgstr equals upstream's (UP) value.
import sys, importlib.util
spec = importlib.util.spec_from_file_location('podiff_mod', sys.argv[4])
src = open(sys.argv[4]).read().split('\na = parse(')[0]
ns = {}; exec(src, ns); parse = ns['parse']
head, new, up = (parse(open(p, encoding='utf-8').read()) for p in sys.argv[1:4])
added = [k for k in new if k not in head]
same = diff = tr = 0
for k in added:
    nv = new[k]; uv = up.get(k)
    if uv is None:
        diff += 1; print('NOUP', k[1][:60]); continue
    if nv[0] == uv[0]: same += 1
    else: diff += 1; print('DIFF', k[1][:60], nv, uv)
    if any(v for n, v in nv[0] if n.startswith('msgstr')): tr += 1
print('same=%d diff=%d translated=%d' % (same, diff, tr))
