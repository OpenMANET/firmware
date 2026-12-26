#!/usr/bin/env python3
# classify.py IMAGE : classify non-ELF text files of the 1.10 image against upstream/OpenMANET source hashes and the 1.9 image
import os, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.dirname(W)
img = sys.argv[1]
def load_hash(fn):
    d = {}
    for l in open(fn):
        h, p = l.rstrip('\n').split('\t', 1)
        d.setdefault(h, p)
    return d
up = load_hash(W + '/man/hash-up110.tsv')
om = load_hash(W + '/man/hash-om110.tsv')
def load_man(fn):
    d = {}
    for l in open(fn):
        t, mode, size, h, p = l.rstrip('\n').split('\t', 4)
        d[p] = (t, mode, size, h)
    return d
m110 = load_man(W + '/man/110-%s.tsv' % img)
m19 = load_man(W + '/man/19-%s.tsv' % img)
root = A + '/img/110-build31/%s/root' % img
skip = ('/lib/modules/', '/lib/apk/', '/usr/lib/opkg/', '/lib/firmware/', '/www/luci-static/', '/usr/share/zoneinfo', '/usr/lib/lua/luci/i18n', '/etc/ssl/certs')
for p in sorted(m110):
    t, mode, size, h = m110[p]
    if t != 'f' or p.startswith(skip):
        continue
    try:
        head = open(root + p, 'rb').read(4096)
    except OSError:
        continue
    if head[:4] == b'\x7fELF' or b'\0' in head:
        continue
    shebang = head.split(b'\n', 1)[0].decode('latin1') if head.startswith(b'#!') else ''
    src = 'UP:' + up[h] if h in up else ('OM:' + om[h] if h in om else 'NOSRC')
    if p in m19:
        v19 = 'same19' if m19[p][3] == h else 'diff19'
    else:
        v19 = 'new110'
    print('\t'.join([p, mode, src, v19, shebang]))
