#!/usr/bin/env python3
# usage: python3 -I pkgsets.py <img root 1.9 base> <img root 1.10 base> <outdir>
# Writes per-image package tables: name<TAB>version<TAB>source/origin<TAB>provides
import os, sys, re
b19, b110, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)

def opkg(root):
    d = {}
    info = os.path.join(root, 'usr/lib/opkg/info')
    for fn in sorted(os.listdir(info)):
        if not fn.endswith('.control'):
            continue
        f = {}
        with open(os.path.join(info, fn), errors='replace') as fh:
            for line in fh:
                m = re.match(r'^([A-Za-z-]+): (.*)$', line.rstrip('\n'))
                if m and m.group(1) not in f:
                    f[m.group(1)] = m.group(2)
        d[f['Package']] = (f.get('Version', ''), f.get('Source', ''), f.get('Provides', ''), f.get('ABIVersion', ''))
    # cross-check with status
    st = set()
    with open(os.path.join(root, 'usr/lib/opkg/status'), errors='replace') as fh:
        for line in fh:
            if line.startswith('Package: '):
                st.add(line[9:].strip())
    assert st == set(d), (sorted(st - set(d))[:5], sorted(set(d) - st)[:5])
    return d

def apk(root):
    d = {}
    cur = {}
    with open(os.path.join(root, 'lib/apk/db/installed'), errors='replace') as fh:
        for line in fh:
            line = line.rstrip('\n')
            if not line:
                if 'P' in cur:
                    d[cur['P']] = (cur.get('V', ''), cur.get('o', ''), cur.get('p', ''), '')
                cur = {}
                continue
            if len(line) > 1 and line[1] == ':' and line[0] in 'PVop' and line[0] not in cur:
                cur[line[0]] = line[2:]
    if 'P' in cur:
        d[cur['P']] = (cur.get('V', ''), cur.get('o', ''), cur.get('p', ''), '')
    return d

for img in sorted(os.listdir(b19)):
    a = opkg(os.path.join(b19, img, 'root'))
    b = apk(os.path.join(b110, img, 'root'))
    for tag, d in (('19', a), ('110', b)):
        with open(os.path.join(out, f'{tag}-{img}.tsv'), 'w') as fh:
            for k in sorted(d):
                fh.write('\t'.join((k,) + d[k]) + '\n')
    print(img, len(a), len(b))
