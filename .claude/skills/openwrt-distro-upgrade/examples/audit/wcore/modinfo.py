#!/usr/bin/env python3
# print .modinfo strings of an ELF kernel module (no execution)
import sys,struct
def modinfo(path):
    d=open(path,'rb').read()
    if d[:4]!=b'\x7fELF': return []
    is64=d[4]==2; le=d[5]==1; E='<' if le else '>'
    if is64:
        shoff,=struct.unpack_from(E+'Q',d,0x28); shentsize,shnum,shstrndx=struct.unpack_from(E+'HHH',d,0x3A)
    else:
        shoff,=struct.unpack_from(E+'I',d,0x20); shentsize,shnum,shstrndx=struct.unpack_from(E+'HHH',d,0x2E)
    secs=[]
    for i in range(shnum):
        o=shoff+i*shentsize
        if is64:
            name,typ,flags,addr,off,size=struct.unpack_from(E+'IIQQQQ',d,o)
        else:
            name,typ,flags,addr,off,size=struct.unpack_from(E+'IIIIII',d,o)
        secs.append((name,off,size))
    so=secs[shstrndx][1]
    for name,off,size in secs:
        n=d[so+name:d.index(b'\0',so+name)].decode()
        if n=='.modinfo':
            return sorted(x.decode(errors='replace') for x in d[off:off+size].split(b'\0') if x)
    return []
for p in sys.argv[1:]:
    for s in modinfo(p):
        print(s)
