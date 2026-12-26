#!/usr/bin/env python3
# bcfcmp.py <bcf old> <bcf new> : compare the sections of two Morse BCF files (ELF32 containers)
import sys, struct, hashlib
def sections(p):
    d = open(p, 'rb').read()
    assert d[:4] == b'\x7fELF' and d[4] == 1, 'not ELF32'
    e_shoff, = struct.unpack_from('<I', d, 0x20)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<HHH', d, 0x2e)
    sh = [struct.unpack_from('<IIIIIIIIII', d, e_shoff + i*e_shentsize) for i in range(e_shnum)]
    stro = sh[e_shstrndx][4]
    out = {}
    for s in sh:
        name = d[stro + s[0]: d.index(b'\0', stro + s[0])].decode()
        if name: out[name] = d[s[4]: s[4] + s[5]]
    return out
a, b = sections(sys.argv[1]), sections(sys.argv[2])
for n in sorted(set(a) | set(b)):
    if n in ('.shstrtab',): continue
    x, y = a.get(n), b.get(n)
    if x is None: st = 'only in new (%d bytes)' % len(y)
    elif y is None: st = 'only in old (%d bytes)' % len(x)
    elif x == y: st = 'same (%d bytes)' % len(x)
    else:
        nd = sum(1 for i in range(min(len(x), len(y))) if x[i] != y[i])
        st = 'DIFF old %d bytes, new %d bytes, %d differing byte positions' % (len(x), len(y), nd)
        if n in ('.board_desc', '.build_ver', '.chips'): st += ' old=%r new=%r' % (x[:200], y[:200])
    print('%-16s %s' % (n, st))
