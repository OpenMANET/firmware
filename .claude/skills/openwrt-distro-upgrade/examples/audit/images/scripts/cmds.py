#!/usr/bin/env python3
"""Task 4a: command inventory per image: every name reachable through PATH (/usr/sbin:/usr/bin:/sbin:/bin), with the
file it resolves to; busybox applets compiled into the binary (applet_names table) vs applets that have a symlink.
-> out/cmds/<ver>--<image>.tsv ; out/cmds/DIFF.txt (commands lost / gained per image)"""
import os, sys, re, collections, posixpath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
os.makedirs(W + '/out/cmds', exist_ok=True)
PATH = ['/usr/sbin', '/usr/bin', '/sbin', '/bin']
def load_inv(v, img):
    d = {}
    for line in open('%s/out/inv/%s--%s.tsv' % (W, v, img), encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t')
        d[f[0]] = f[1:]
    return d
def resolve(inv, p, depth=0):
    if depth > 20: return None
    parts = [x for x in p.split('/') if x]
    cur = ''
    for i, part in enumerate(parts):
        if part == '.': continue
        if part == '..':
            cur = posixpath.dirname(cur); continue
        nxt = cur + '/' + part
        e = inv.get(nxt)
        if e is None: return None
        if e[0] == 'l':
            tgt = e[5]
            if not tgt.startswith('/'): tgt = posixpath.normpath(cur + '/' + tgt)
            rest = '/'.join(parts[i + 1:])
            return resolve(inv, tgt + ('/' + rest if rest else ''), depth + 1)
        cur = nxt
    return cur or '/'
def busybox_applets(path):
    d = open(path, 'rb').read()
    # applet_names[]: sorted NUL-separated names, table starts with "[" "[[" when the test applets are on
    best = []
    for m in re.finditer(rb'(?:(?<=\0)|^)\[\0\[\[\0', d):
        i = m.start(); names = []
        while True:
            j = d.find(b'\0', i)
            s = d[i:j]
            if not s or not re.match(rb'^[\[\]A-Za-z0-9_.+-]+$', s): break
            names.append(s.decode()); i = j + 1
        if len(names) > len(best): best = names
    return best
def commands(v, img):
    inv = load_inv(v, img)
    out = {}
    for d in PATH:
        for p, e in inv.items():
            if posixpath.dirname(p) == d and e[0] in 'fl':
                n = posixpath.basename(p)
                if n in out: continue          # earlier PATH dir wins
                t = resolve(inv, p)
                if t is None: out[n] = (p, 'DANGLING', ''); continue
                te = inv[t]
                x = int(te[1], 8) & 0o111
                out[n] = (p, t, 'x' if x else 'NOEXEC')
    bb = resolve(inv, '/bin/busybox')
    applets = busybox_applets(root(v, img) + bb) if bb else []
    return inv, out, applets
allc = {}
with open(W + '/out/cmds/DIFF.txt', 'w') as df:
    union_lost = collections.defaultdict(list); union_new = collections.defaultdict(list); union_nolink = collections.defaultdict(list)
    for img in IMAGES:
        res = {}
        for v in VERS:
            inv, cmds, applets = commands(v, img)
            res[v] = (cmds, applets)
            with open('%s/out/cmds/%s--%s.tsv' % (W, v, img), 'w') as f:
                for n in sorted(cmds): f.write('%s\t%s\t%s\t%s\n' % ((n,) + cmds[n]))
                for a in applets:
                    if a not in cmds: f.write('%s\t(busybox applet without link)\t\t\n' % a)
        a, b = res['19'], res['110']
        lost = sorted(set(a[0]) - set(b[0])); new = sorted(set(b[0]) - set(a[0]))
        df.write('===== %s: commands in PATH 1.9 %d, 1.10 %d; busybox applets compiled in 1.9 %d, 1.10 %d\n' % (img, len(a[0]), len(b[0]), len(a[1]), len(b[1])))
        df.write('  lost (in 1.9 PATH, not in 1.10 PATH): %s\n' % ' '.join(lost))
        df.write('  new: %s\n' % ' '.join(new))
        df.write('  applets compiled in only 1.9: %s\n' % ' '.join(sorted(set(a[1]) - set(b[1]))))
        df.write('  applets compiled in only 1.10: %s\n' % ' '.join(sorted(set(b[1]) - set(a[1]))))
        nolink = sorted(x for x in b[1] if x not in b[0])
        df.write('  1.10 applets compiled in but no link in PATH: %s\n' % ' '.join(nolink))
        nolink19 = sorted(x for x in a[1] if x not in a[0])
        df.write('  1.9  applets compiled in but no link in PATH: %s\n' % ' '.join(nolink19))
        # which provider changed (busybox applet <-> full binary)
        chg = []
        for n in sorted(set(a[0]) & set(b[0])):
            ta, tb = a[0][n][1], b[0][n][1]
            ka = 'busybox' if ta.endswith('/busybox') else ta; kb = 'busybox' if tb.endswith('/busybox') else tb
            if ka != kb: chg.append('%s: %s -> %s' % (n, ka, kb))
        df.write('  provider changed: %s\n' % '; '.join(chg))
        bad = [n for n in b[0] if b[0][n][1] == 'DANGLING' or b[0][n][2] == 'NOEXEC']
        df.write('  1.10 dangling/non-exec in PATH: %s\n' % ' '.join(bad))
        for n in lost: union_lost[n].append(img)
        for n in new: union_new[n].append(img)
    df.write('\n===== union lost\n')
    for n, im in sorted(union_lost.items()): df.write('%-28s [%s]\n' % (n, 'ALL' if len(im) == len(IMAGES) else ','.join(im)))
    df.write('\n===== union new\n')
    for n, im in sorted(union_new.items()): df.write('%-28s [%s]\n' % (n, 'ALL' if len(im) == len(IMAGES) else ','.join(im)))
print(open(W + '/out/cmds/DIFF.txt').read())
