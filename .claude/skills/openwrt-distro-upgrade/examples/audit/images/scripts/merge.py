#!/usr/bin/env python3
# merge per-image invdiff lists across images: merge.py <only19|only110|changed> [path-regex] [--excl regex]
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import defaultdict
kind = sys.argv[1]; rx = re.compile(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else None
ex = re.compile(sys.argv[sys.argv.index('--excl') + 1]) if '--excl' in sys.argv else None
m = defaultdict(list); info = {}
for img in IMAGES:
    for i, line in enumerate(open(f'{W}/out/invdiff/{img}.{kind}.tsv')):
        if i == 0 and line.startswith('path'): continue
        c = line.rstrip('\n').split('\t'); p = c[0]
        if rx and not rx.search(p): continue
        if ex and ex.search(p): continue
        m[p].append(img); info.setdefault(p, c[1:])
for p in sorted(m):
    who = 'ALL' if len(m[p]) == len(IMAGES) else ','.join(x.split('-')[0] + ('-' + x.split('-')[1] if x.startswith('rpi') else '') + ('-' + x.split('-')[2] if x.startswith('rpi') else '') for x in m[p])
    print(p + '\t' + ' '.join(info[p][:8]) + '\t[' + who + ']')
