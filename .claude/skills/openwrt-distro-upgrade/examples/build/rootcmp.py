#!/usr/bin/env python3
"""Compare a 1.9 (opkg, 24.10) image root with a 1.10 (apk, 25.12) image root.
usage: rootcmp.py <1.9 root> <1.10 root> <out dir>
Writes:
  packages.txt      every package: name, 1.9 version, 1.10 version (or -)
  files-only19.txt  paths only in 1.9 (kernel version in /lib/modules normalised)
  files-only110.txt paths only in 1.10
  modules.txt       kernel module names only in one image
  text-diff.txt     unified diff of every text file present in both and different
  binary-diff.txt   non-text files present in both and different
  summary.txt       counts
"""
import difflib, os, re, stat, sys

old, new, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)

def opkg_pkgs(root):
    p = {}
    f = os.path.join(root, 'usr/lib/opkg/status')
    if not os.path.exists(f):
        return p
    name = None
    for line in open(f, errors='replace'):
        if line.startswith('Package: '):
            name = line[9:].strip()
        elif line.startswith('Version: ') and name:
            p[name] = line[9:].strip()
    return p

def apk_pkgs(root):
    p = {}
    f = os.path.join(root, 'lib/apk/db/installed')
    if not os.path.exists(f):
        return p
    name = None
    for line in open(f, errors='replace'):
        if line.startswith('P:'):
            name = line[2:].strip()
        elif line.startswith('V:') and name:
            p[name] = line[2:].strip()
    return p

po = opkg_pkgs(old) or apk_pkgs(old)
pn = apk_pkgs(new) or opkg_pkgs(new)
with open(os.path.join(out, 'packages.txt'), 'w') as f:
    for n in sorted(set(po) | set(pn)):
        f.write(f"{n}\t{po.get(n, '-')}\t{pn.get(n, '-')}\n")

KV = re.compile(r'^(lib/modules/)[^/]+')
SKIP = re.compile(r'^(usr/lib/opkg/|lib/apk/)')

def walk(root):
    r = {}
    for d, dirs, files in os.walk(root):
        for n in dirs + files:
            full = os.path.join(d, n)
            rel = os.path.relpath(full, root)
            r[KV.sub(r'\1<kver>', rel)] = full
    return r

a, b = walk(old), walk(new)
oa = sorted(k for k in a if k not in b)
ob = sorted(k for k in b if k not in a)
open(os.path.join(out, 'files-only19.txt'), 'w').write('\n'.join(oa) + '\n')
open(os.path.join(out, 'files-only110.txt'), 'w').write('\n'.join(ob) + '\n')

def mods(paths):
    return {os.path.basename(k) for k in paths if k.endswith('.ko')}
ma, mb = mods(a), mods(b)
with open(os.path.join(out, 'modules.txt'), 'w') as f:
    f.write(f"modules 1.9: {len(ma)}, 1.10: {len(mb)}\n")
    f.write('only 1.9: ' + ' '.join(sorted(ma - mb)) + '\n')
    f.write('only 1.10: ' + ' '.join(sorted(mb - ma)) + '\n')

def is_text(data):
    return b'\0' not in data[:8192]

ntext = nbin = nlink = 0
counts = []
with open(os.path.join(out, 'text-diff.txt'), 'w') as td, open(os.path.join(out, 'binary-diff.txt'), 'w') as bd:
    for k in sorted(set(a) & set(b)):
        if SKIP.match(k):
            continue
        pa, pb = a[k], b[k]
        sa, sb = os.lstat(pa), os.lstat(pb)
        if stat.S_ISLNK(sa.st_mode) or stat.S_ISLNK(sb.st_mode):
            ta = os.readlink(pa) if stat.S_ISLNK(sa.st_mode) else '<not a link>'
            tb = os.readlink(pb) if stat.S_ISLNK(sb.st_mode) else '<not a link>'
            if KV.sub(r'\1<kver>', ta) != KV.sub(r'\1<kver>', tb):
                bd.write(f"LINK {k}: {ta} -> {tb}\n"); nlink += 1
            continue
        if not (stat.S_ISREG(sa.st_mode) and stat.S_ISREG(sb.st_mode)):
            continue
        if (sa.st_mode & 0o7777) != (sb.st_mode & 0o7777):
            bd.write(f"MODE {k}: {oct(sa.st_mode & 0o7777)} -> {oct(sb.st_mode & 0o7777)}\n")
        da, db = open(pa, 'rb').read(), open(pb, 'rb').read()
        if da == db:
            continue
        if is_text(da) and is_text(db):
            ntext += 1
            la = da.decode('utf-8', 'replace').splitlines(True)
            lb = db.decode('utf-8', 'replace').splitlines(True)
            dl = [l if l.endswith('\n') else l + '\n' for l in difflib.unified_diff(la, lb, 'a/' + k, 'b/' + k, n=2)]
            td.writelines(dl)
            counts.append((sum(1 for l in dl[2:] if l.startswith('-')), sum(1 for l in dl[2:] if l.startswith('+')), k))
        else:
            nbin += 1
            bd.write(f"BIN {k}: {len(da)} -> {len(db)} bytes\n")

with open(os.path.join(out, 'text-diff-counts.txt'), 'w') as f:
    for m, pl, k in counts:
        f.write(f"{m:5d} {pl:5d} {k}\n")
with open(os.path.join(out, 'summary.txt'), 'w') as f:
    f.write(f"packages 1.9 {len(po)}, 1.10 {len(pn)}, only 1.9 {len(set(po) - set(pn))}, only 1.10 {len(set(pn) - set(po))}\n")
    f.write(f"paths 1.9 {len(a)}, 1.10 {len(b)}, only 1.9 {len(oa)}, only 1.10 {len(ob)}\n")
    f.write(f"common files differing: text {ntext}, binary {nbin}, links {nlink}\n")
print(open(os.path.join(out, 'summary.txt')).read(), end='')
