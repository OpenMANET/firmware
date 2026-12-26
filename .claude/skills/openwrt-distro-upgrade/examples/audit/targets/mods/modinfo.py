#!/usr/bin/env python3
"""Print the .modinfo section of an ELF kernel module (any endianness / class), one key=value per line, sorted.
usage: python3 -I modinfo.py file.ko"""
import sys, struct
def modinfo(fn):
    b = open(fn, 'rb').read()
    assert b[:4] == b'\x7fELF'
    is64 = b[4] == 2; le = b[5] == 1; E = '<' if le else '>'
    if is64:
        shoff, = struct.unpack(E + 'Q', b[0x28:0x30]); shentsize, shnum, shstrndx = struct.unpack(E + 'HHH', b[0x3a:0x40])
    else:
        shoff, = struct.unpack(E + 'I', b[0x20:0x24]); shentsize, shnum, shstrndx = struct.unpack(E + 'HHH', b[0x2e:0x34])
    secs = []
    for i in range(shnum):
        s = b[shoff + i * shentsize: shoff + (i + 1) * shentsize]
        if is64:
            name, typ, flags, addr, off, size = struct.unpack(E + 'IIQQQQ', s[:40])
        else:
            name, typ, flags, addr, off, size = struct.unpack(E + 'IIIIII', s[:24])
        secs.append((name, off, size))
    stro, strs = secs[shstrndx][1], secs[shstrndx][2]
    strtab = b[stro:stro + strs]
    out = []
    for name, off, size in secs:
        n = strtab[name:strtab.index(b'\0', name)].decode()
        if n == '.modinfo':
            out += [x.decode('latin1') for x in b[off:off + size].split(b'\0') if x]
    return sorted(out)
if __name__ == '__main__':
    for l in modinfo(sys.argv[1]): print(l)
