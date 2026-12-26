#!/usr/bin/python3 -I
# Parse opkg (1.9) and apk (1.10) package DBs from unpacked image roots.
# usage: pkgdb.py <root> <out-prefix>
import sys, os, re
root, out = sys.argv[1], sys.argv[2]
pk = {}   # name -> version
files = {}  # name -> [paths]
st = os.path.join(root, 'usr/lib/opkg/status')
apk = os.path.join(root, 'lib/apk/db/installed')
if os.path.exists(st):
    cur = None
    for l in open(st, errors='replace'):
        l = l.rstrip('\n')
        if l.startswith('Package: '): cur = l[9:]
        elif l.startswith('Version: ') and cur: pk[cur] = l[9:]
    for n in pk:
        p = os.path.join(root, 'usr/lib/opkg/info', n + '.list')
        files[n] = [x.rstrip('\n') for x in open(p)] if os.path.exists(p) else []
elif os.path.exists(apk):
    cur = None; d = None
    for l in open(apk, errors='replace'):
        l = l.rstrip('\n')
        if not l: cur = None; continue
        k, v = l[0], l[2:]
        if k == 'P': cur = v; files[cur] = []
        elif k == 'V': pk[cur] = v
        elif k == 'F': d = v
        elif k == 'R': files[cur].append('/' + (d + '/' if d else '') + v)
else:
    sys.exit('no package db in ' + root)
with open(out + '.pkgs.tsv', 'w') as f:
    for n in sorted(pk): f.write('%s\t%s\n' % (n, pk[n]))
with open(out + '.files.tsv', 'w') as f:
    for n in sorted(files):
        for p in sorted(files[n]): f.write('%s\t%s\n' % (n, p))
