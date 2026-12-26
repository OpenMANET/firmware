#!/usr/bin/env python3
"""Unpack an OpenWrt MBR disk image (.img.gz): every partition is written to
<out>/p<N>.img and identified by its magic (squashfs / FAT / ext4).
usage: python3 -I unpack-disk.py <img.gz> <outdir>   (prints one line per partition)"""
import zlib, struct, sys, os
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
raw = open(src, 'rb').read()
d = zlib.decompressobj(31)          # first gzip member only
data = d.decompress(raw)
print('gzip member ends at', len(raw) - len(d.unused_data), 'of', len(raw), 'bytes; trailing', len(d.unused_data), 'bytes (sysupgrade metadata)')
mbr = data[:512]
assert mbr[510:512] == b'\x55\xaa', 'no MBR signature'
print('disk bytes', len(data), 'disk signature %08x' % struct.unpack('<I', mbr[440:444])[0])
for i in range(4):
    e = mbr[446 + 16 * i:462 + 16 * i]
    typ = e[4]; start, n = struct.unpack('<II', e[8:16])
    if not n:
        continue
    p = data[start * 512:(start + n) * 512]
    kind = 'unknown'
    if p[:4] == b'hsqs': kind = 'squashfs'
    elif p[0x438:0x43a] == b'\x53\xef': kind = 'ext'
    elif p[510:512] == b'\x55\xaa' and (p[54:57] == b'FAT' or p[82:85] == b'FAT'): kind = 'fat'
    open(os.path.join(out, 'p%d.img' % (i + 1)), 'wb').write(p)
    print('p%d type 0x%02x start %d sectors %d kind %s' % (i + 1, typ, start, n, kind))
