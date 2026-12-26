#!/usr/bin/env python3
"""Semantic diff of two flattened device trees (old, new).
Prints nodes/properties present on one side only and properties whose value differs.
phandle numbers differ between builds. To hide that noise, when two values differ,
every 32-bit cell that equals a phandle of its own tree is replaced by the path of
the node it points to; if the two values are then equal the difference is counted as
"phandle-only" and not printed (-v prints them). When a value still differs it is
printed raw, and for phandle-typed properties (clocks, *-gpios, *-supply, pinctrl-N,
interrupt-parent, ...) the node the FIRST cell points to is added in [brackets].
For phandle-typed properties with an identical raw value, the first cell's target is
compared too (TARGET-DIFF). This is a heuristic: read the decompiled source
(tools/dtc.sh dtc -I dtb -O dts -s) for anything that matters.
'phandle'/'linux,phandle' props and /__symbols__, /__fixups__, /__local_fixups__ are
skipped unless --all is given.
usage: python3 -I dtdiff.py [-v] [--all] old.dtb new.dtb"""
import sys, os, re, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fdtdump import parse, fmt

META = ('__symbols__', '__fixups__', '__local_fixups__')
PH = re.compile(r'^(interrupt-parent|clocks|assigned-clocks|assigned-clock-parents|gpios|.*-gpios?|pinctrl-\d+|.*-supply|resets|phys|dmas|'
                r'power-domains|phy-handle|memory-region|nvmem-cells|remote-endpoint|i2c-parent|mboxes|pwms|interrupts-extended|'
                r'iommus|thermal-sensors|cooling-device|trip|cpu|cpus|next-level-cache|syscon|regmap|sound-dai|led-sources|backlight|'
                r'firmware|brcm,firmware|mux-controls|io-channels|mmc-pwrseq|mac-address-nvmem|nvmem-cell)$')

def meta(path):
    p = path.split('/')
    return len(p) > 1 and p[1] in META

def load(fn, allp):
    rows = parse(open(fn, 'rb').read())
    nodes = set(); props = {}; ph = {}
    for path, name, val in rows:
        if not allp and meta(path):
            continue
        if name is None:
            nodes.add(path); continue
        if name in ('phandle', 'linux,phandle'):
            if len(val) == 4:
                ph[struct.unpack('>I', val)[0]] = path
            if not allp:
                continue
        props[(path, name)] = val
    return nodes, props, ph

def sub(val, ph):
    if len(val) % 4 or not val:
        return None
    out = []
    for i in range(0, len(val), 4):
        c = struct.unpack('>I', val[i:i + 4])[0]
        out.append('&' + ph[c] if c in ph else '%08x' % c)
    return out

def first(val, ph):
    if len(val) >= 4:
        return ph.get(struct.unpack('>I', val[:4])[0])
    return None

def main():
    a = sys.argv[1:]; v = '-v' in a; allp = '--all' in a
    a = [x for x in a if not x.startswith('-')]
    n1, p1, h1 = load(a[0], allp); n2, p2, h2 = load(a[1], allp)
    for n in sorted(n1 - n2): print('NODE-ONLY-OLD', n)
    for n in sorted(n2 - n1): print('NODE-ONLY-NEW', n)
    same = phonly = diff = 0
    for k in sorted(set(p1) | set(p2)):
        if k not in p2:
            if k[0] in n2: print('PROP-ONLY-OLD', k[0], k[1], '=', fmt(p1[k]))
            continue
        if k not in p1:
            if k[0] in n1: print('PROP-ONLY-NEW', k[0], k[1], '=', fmt(p2[k]))
            continue
        typed = bool(PH.match(k[1]))
        if p1[k] == p2[k]:
            if typed and first(p1[k], h1) != first(p2[k], h2):
                diff += 1; print('TARGET-DIFF', k[0], k[1], ':', first(p1[k], h1), '->', first(p2[k], h2))
            else:
                same += 1
            continue
        s1, s2 = sub(p1[k], h1), sub(p2[k], h2)
        if s1 is not None and s1 == s2:
            phonly += 1
            if v: print('PHANDLE-ONLY', k[0], k[1])
            continue
        diff += 1
        extra = ''
        if typed:
            extra = '   [first cell: %s -> %s]' % (first(p1[k], h1), first(p2[k], h2))
        print('PROP-DIFF', k[0], k[1], ':', fmt(p1[k]), '->', fmt(p2[k]) + extra)
    print('# summary: nodes old=%d new=%d only-old=%d only-new=%d; props same=%d phandle-only=%d differ=%d' %
          (len(n1), len(n2), len(n1 - n2), len(n2 - n1), same, phonly, diff))

if __name__ == '__main__':
    main()
