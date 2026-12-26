#!/usr/bin/python3 -I
# usage: t1_venice_p1.py <venice sysupgrade.img.gz> [p1 start sector, default 32768]
# Prints the ext4 superblock magic and feature flags of partition 1 (where the 1.9 system stores the kept settings).
import sys,zlib,struct
p1=int(sys.argv[2]) if len(sys.argv)>2 else 32768
need=p1*512+2048; d=zlib.decompressobj(31); data=bytearray()
with open(sys.argv[1],'rb') as fh:
    while len(data)<need:
        c=fh.read(1<<20)
        if not c: break
        data+=d.decompress(c)
sb=data[p1*512+1024:p1*512+2048]
magic=struct.unpack('<H',sb[0x38:0x3a])[0]; c,i,r=struct.unpack('<III',sb[0x5c:0x68])
print(f"magic=0x{magic:04x} feature_compat=0x{c:x} feature_incompat=0x{i:x} feature_ro_compat=0x{r:x} rev={struct.unpack('<I',sb[0x4c:0x50])[0]} inode_size={struct.unpack('<H',sb[0x58:0x5a])[0]}")
