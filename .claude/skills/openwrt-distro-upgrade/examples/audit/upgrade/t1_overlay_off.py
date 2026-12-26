#!/usr/bin/python3 -I
# usage: t1_overlay_off.py <sysupgrade.img.gz> <p2 start sector>
# Prints: squashfs bytes_used, the 64 KiB-aligned overlay offset fstools uses (rootdisk.c), the bytes the
# image holds at that offset, and how much image data follows.
import gzip,struct,sys,zlib
f=sys.argv[1]; p2=int(sys.argv[2])*512
# read with tolerance for trailing non-gzip data (fwtool metadata)
d=zlib.decompressobj(31); data=bytearray()
with open(f,'rb') as fh:
    while True:
        c=fh.read(1<<20)
        if not c: break
        data+=d.decompress(c)
        if d.eof: break
        if len(data)>p2+200*1024*1024: break
sb=data[p2:p2+96]
magic=sb[:4]; used=struct.unpack('<Q',sb[40:48])[0]
off=(used+65535)&~65535
print(f"image bytes read={len(data)} eof={d.eof} squashfs magic={magic} bytes_used={used} overlay offset in p2={off} (abs {p2+off})")
print(" image bytes after p2 start:",len(data)-p2," bytes at overlay offset:",bytes(data[p2+off:p2+off+16]).hex() or "(image ends before)", " image data beyond overlay offset:",len(data)-(p2+off))
tail=bytes(data[p2+used:p2+off]); print(" between squashfs end and overlay offset: len",len(tail),"all zero" if not any(tail) else "nonzero")
