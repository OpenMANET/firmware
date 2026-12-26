#!/usr/bin/env python3
"""For a base DTB pair (1.9, 1.10) and a list of overlays: every label named in the overlay's
/__fixups__ must exist in /__symbols__ of both base DTBs and point to the same node path.
Also compares /__overrides__ of the base DTBs after replacing phandle cells by node paths.
usage: python3 -I symcheck.py base19.dtb base110.dtb ovl.dtbo [ovl.dtbo ...]"""
import sys, os, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), '..', '..', 'tools'))
from fdtdump import parse
def load(fn):
    rows = parse(open(fn, 'rb').read())
    sym = {}; fix = {}; ph = {}; ovr = {}
    for path, name, val in rows:
        if name is None: continue
        if path == '/__symbols__': sym[name] = val.rstrip(b'\0').decode()
        if path == '/__fixups__': fix[name] = val
        if path == '/__overrides__': ovr[name] = val
        if name == 'phandle' and len(val) == 4: ph[struct.unpack('>I', val)[0]] = path
    return sym, fix, ph, ovr
b19, b110 = load(sys.argv[1]), load(sys.argv[2])
bad = 0
for o in sys.argv[3:]:
    _, fix, _, _ = load(o)
    for label in sorted(fix):
        p19, p110 = b19[0].get(label), b110[0].get(label)
        st = 'OK' if p19 == p110 and p19 else 'MISMATCH'
        if st != 'OK': bad += 1
        print('%-8s %-22s label %-12s 1.9=%s 1.10=%s' % (st, os.path.basename(o), label, p19, p110))
# __overrides__ of the base: decode phandle cell + string entries
def dec(val, ph):
    # sequence of entries: 4-byte phandle (or 0) then NUL-terminated string
    out = []; i = 0
    while i + 4 <= len(val):
        c = struct.unpack('>I', val[i:i+4])[0]; i += 4
        e = val.find(b'\0', i)
        if e < 0: out.append(('RAW', val[i-4:].hex())); break
        s = val[i:e].decode('latin1'); i = e + 1
        out.append((ph.get(c, '#%x' % c), s))
    return out
k19, k110 = set(b19[3]), set(b110[3])
print('overrides only in 1.9:', sorted(k19 - k110)); print('overrides only in 1.10:', sorted(k110 - k19))
nd = 0
for k in sorted(k19 & k110):
    a, b = dec(b19[3][k], b19[2]), dec(b110[3][k], b110[2])
    if a != b:
        nd += 1; print('OVERRIDE-DIFF', k, a, '->', b)
print('# overrides compared: %d, different after phandle->path: %d; fixup mismatches: %d' % (len(k19 & k110), nd, bad))
