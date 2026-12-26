#!/usr/bin/env python3
# dtb-compat.py <dtb...> : print the first string of the root node's "compatible" property (what 02_sysinfo writes to board_name)
import struct, sys
for p in sys.argv[1:]:
    b = open(p, 'rb').read()
    magic, total, off_struct, off_strings = struct.unpack('>4I', b[:16])
    if magic != 0xd00dfeed: print(p.split('/')[-1], 'not a dtb'); continue
    o = off_struct; depth = 0; res = None
    while True:
        tok = struct.unpack('>I', b[o:o+4])[0]; o += 4
        if tok == 1:
            e = b.index(b'\0', o); o = (e + 4) & ~3; depth += 1
        elif tok == 2:
            depth -= 1
            if depth <= 0: break
        elif tok == 3:
            ln, noff = struct.unpack('>2I', b[o:o+8]); o += 8
            name = b[off_strings+noff:b.index(b'\0', off_strings+noff)].decode()
            if depth == 1 and name == 'compatible': res = b[o:o+ln].split(b'\0')[0].decode(); break
            o = (o + ln + 3) & ~3
        elif tok == 4: pass
        else: break
    print(p.split('/')[-1], res)
