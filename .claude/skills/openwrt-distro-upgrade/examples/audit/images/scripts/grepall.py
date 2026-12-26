#!/usr/bin/env python3
"""Task 4c: grep every text/script file of every image for a regex; merge identical hits over images.
usage: grepall.py <ver 19|110> <regex> [--path-re RE] [--excl-path-re RE]
prints: images | path:line | text"""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
v = sys.argv[1]; rx = re.compile(sys.argv[2])
pre = None; xre = re.compile(r'^/(usr/lib/opkg/|lib/apk/db/|usr/share/terminfo/|usr/lib/python|usr/share/zoneinfo|www/luci-static/.*\.(css|svg)$|usr/lib/lua/luci/i18n|usr/share/ucode/luci/i18n|usr/share/nano/|usr/share/arp-scan/|usr/share/hwdata|usr/share/libiwinfo|usr/share/usb\.ids|usr/share/pci)')
if '--path-re' in sys.argv: pre = re.compile(sys.argv[sys.argv.index('--path-re') + 1])
if '--excl-path-re' in sys.argv: xre = re.compile(sys.argv[sys.argv.index('--excl-path-re') + 1])
hits = collections.OrderedDict()
for img in IMAGES:
    r = root(v, img)
    for line in open('%s/out/inv/%s--%s.tsv' % (W, v, img), encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t')
        if f[1] != 'f' or not (f[5] == 'text' or f[5].startswith('script:')): continue
        p = f[0]
        if xre.search(p): continue
        if pre and not pre.search(p): continue
        try:
            txt = open(r + p, encoding='utf-8', errors='replace').read()
        except Exception as ex:
            continue
        if not rx.search(txt): continue
        for n, l in enumerate(txt.split('\n'), 1):
            if rx.search(l):
                hits.setdefault((p, n, l.strip()[:220]), []).append(img)
for (p, n, l), imgs in hits.items():
    print('%s | %s:%d | %s' % ('ALL' if len(imgs) == len(IMAGES) else ','.join(i.split('-')[0] + '-' + i.split('-')[-1] if 0 else i for i in imgs), p, n, l))
