#!/usr/bin/env python3
"""Task 1c: union of only-in-1.9 paths (not kernel modules, not opkg metadata) over all images, with
the owning 1.9 package (usr/lib/opkg/info/*.list), whether that package is in the 1.10 apk DB, and
candidates for 'moved' (same basename elsewhere in the 1.10 image, same content hash elsewhere).
-> out/only19-union.tsv"""
import os, sys, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def load(v, img):
    d = {}
    for line in open('%s/out/inv/%s--%s.tsv' % (W, v, img), encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t')
        d[f[0]] = f[1:]
    return d
def opkg_owner(img):
    own = collections.defaultdict(list)
    d = root('19', img) + '/usr/lib/opkg/info'
    for n in os.listdir(d):
        if n.endswith('.list'):
            for l in open(d + '/' + n, errors='replace'):
                own[l.rstrip('\n')].append(n[:-5])
    return own
def apk_pkgs(img):
    pk = {}
    f = root('110', img) + '/lib/apk/db/installed'
    cur = None
    for l in open(f, errors='replace'):
        l = l.rstrip('\n')
        if l.startswith('P:'): cur = l[2:]
        elif l.startswith('V:'): pk[cur] = l[2:]
    return pk
skip = re.compile(r'^/(lib/modules/|usr/lib/opkg/|lib/apk/)')
rows = collections.OrderedDict()
for img in IMAGES:
    a = load('19', img); b = load('110', img)
    own = opkg_owner(img); pk = apk_pkgs(img)
    byname = collections.defaultdict(list); byhash = collections.defaultdict(list)
    for p, e in b.items():
        byname[os.path.basename(p)].append(p)
        if e[0] == 'f' and e[3] != '0': byhash[e[5]].append(p)
    for p in sorted(set(a) - set(b)):
        if skip.match(p): continue
        e = a[p]
        o = own.get(p, [])
        st = []
        for q in o:
            st.append('%s:%s' % (q, 'in-apk-db(%s)' % pk[q] if q in pk else 'NOT-in-apk-db'))
        same_name = [x for x in byname.get(os.path.basename(p), [])][:4]
        same_hash = byhash.get(e[5], [])[:3] if e[0] == 'f' else []
        key = p
        r = rows.setdefault(key, dict(imgs=[], type=e[0], mode=e[1], size=e[3], kind=e[4], owner=set(), status=set(), same_name=set(), same_hash=set()))
        r['imgs'].append(img)
        r['owner'].update(o or ['(no owner in *.list)']); r['status'].update(st); r['same_name'].update(same_name); r['same_hash'].update(same_hash)
with open(W + '/out/only19-union.tsv', 'w') as f:
    f.write('path\ttype\tmode\tsize\tkind\tn_images\timages\towner19\towner_in_110\tsame_basename_in_110\tsame_content_in_110\n')
    for p, r in rows.items():
        imgs = 'ALL' if len(r['imgs']) == len(IMAGES) else ','.join(r['imgs'])
        f.write('\t'.join([p, r['type'], r['mode'], r['size'], r['kind'], str(len(r['imgs'])), imgs, ','.join(sorted(r['owner'])), ','.join(sorted(r['status'])), ','.join(sorted(r['same_name'])), ','.join(sorted(r['same_hash']))]) + '\n')
print(len(rows), 'distinct only-in-1.9 paths (excluding kmods and package db)')
