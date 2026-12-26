#!/usr/bin/env python3
# Task 9: passwd/group/shadow STRUCTURE only (password fields are classified, never printed).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import defaultdict
OUT = os.path.join(W, 'out', 'etc'); os.makedirs(OUT, exist_ok=True)
def cls(pw):
    if pw == '': return 'EMPTY'
    if pw in ('*', '!', 'x', '!!', '*NP*'): return 'LOCKED(%s)' % pw
    if pw.startswith('$'): return 'HASH(type $%s$, len %d)' % (pw.split('$')[1], len(pw))
    return 'OTHER(len %d)' % len(pw)
def load(v, img):
    r = root(v, img); res = []
    for l in open(r + '/etc/passwd'):
        c = l.rstrip('\n').split(':'); res.append('passwd\t' + ':'.join([c[0], cls(c[1]) if c[1] != 'x' else 'x'] + c[2:]))
    for l in open(r + '/etc/group'):
        c = l.rstrip('\n').split(':'); res.append('group\t' + ':'.join([c[0], c[1] if c[1] in ('x', '', '*', '!') else 'PW'] + c[2:]))
    for l in open(r + '/etc/shadow'):
        c = l.rstrip('\n').split(':'); res.append('shadow\t' + ':'.join([c[0], cls(c[1])] + c[2:]))
    for f in ('passwd', 'group', 'shadow'):
        st = os.lstat(r + '/etc/' + f)
    return res
m = defaultdict(lambda: [set(), set()])
for img in IMAGES:
    a = load('19', img); b = load('110', img)
    open(f'{OUT}/accounts-19--{img}.txt', 'w').write('\n'.join(a) + '\n')
    open(f'{OUT}/accounts-110--{img}.txt', 'w').write('\n'.join(b) + '\n')
    for l in a: m[l][0].add(img)
    for l in b: m[l][1].add(img)
def who(s): return 'ALL' if len(s) == len(IMAGES) else ('-' if not s else ','.join(sorted(s)))
with open(OUT + '/ACCOUNTS.txt', 'w') as f:
    for l in sorted(m):
        a, b = m[l]
        tag = 'same' if a == b else ('only-1.9' if not b else ('only-1.10' if not a else 'differs-by-image'))
        f.write(f'{tag}\t{l}\t1.9[{who(a)}]\t1.10[{who(b)}]\n')
print(open(OUT + '/ACCOUNTS.txt').read())
