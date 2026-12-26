#!/usr/bin/env python3
"""usage: prefix.py <old img.gz> <new img.gz>
Compare everything before the squashfs root partition of two MBR disk images, byte for byte."""
import gzip, hashlib, struct, sys


def prefix(path):
    with gzip.open(path, "rb") as f:
        mbr = f.read(512)
        offs = []
        for i in range(4):
            e = mbr[446 + 16 * i:462 + 16 * i]
            s, n = struct.unpack("<II", e[8:16])
            if n:
                offs.append(s)
        # the root partition is the last one in these images
        root = max(offs)
        rest = f.read(root * 512 - 512)
        f.seek(root * 512)
        magic = f.read(4)
    return root, magic, hashlib.sha256(mbr + rest).hexdigest(), mbr[440:446].hex(), mbr[446:510].hex()


o = prefix(sys.argv[1]); n = prefix(sys.argv[2])
print("root partition at sector old %d new %d, magic %r %r" % (o[0], n[0], o[1], n[1]))
print("partition table entries:", "same" if o[4] == n[4] else "DIFFER", "| disk id old", o[3], "new", n[3])
print("bytes before the root partition:", "identical" if o[2] == n[2] else "DIFFER (%s vs %s)" % (o[2][:12], n[2][:12]))
