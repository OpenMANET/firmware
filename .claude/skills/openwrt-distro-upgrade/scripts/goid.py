#!/usr/bin/env python3
"""usage: goid.py <old root> <new root> [name ...]

For every Go program (ELF with a .note.go.buildid section) under usr/bin and
usr/sbin that differs between two unpacked images, report whether all differing
bytes lie inside the two build-ID notes (.note.gnu.build-id, .note.go.buildid).
Two builds of the same Go source differ only there; anything else is a real
change. Names given after the roots are programs expected to differ (a new
upstream version, for example) and are reported but not failed.
Exit 1 if any other Go program differs outside the notes.
"""
import os, struct, sys


def notes(path):
    with open(path, "rb") as f:
        d = f.read(64)
        if d[:4] != b"\x7fELF":
            return None
        c64 = d[4] == 2; e = "<" if d[5] == 1 else ">"
        if c64:
            shoff, = struct.unpack(e + "Q", d[0x28:0x30]); shentsize, shnum, shstrndx = struct.unpack(e + "HHH", d[0x3a:0x40])
        else:
            shoff, = struct.unpack(e + "I", d[0x20:0x24]); shentsize, shnum, shstrndx = struct.unpack(e + "HHH", d[0x2e:0x34])
        f.seek(shoff); sh = f.read(shentsize * shnum)
        secs = []
        for i in range(shnum):
            s = sh[i * shentsize:(i + 1) * shentsize]
            if c64:
                name, typ, flags, addr, off, size = struct.unpack(e + "IIQQQQ", s[:40])
            else:
                name, typ, flags, addr, off, size = struct.unpack(e + "IIIIII", s[:24])
            secs.append((name, off, size))
        if shstrndx >= len(secs):
            return {}  # no section headers (sstrip)
        so = secs[shstrndx]; f.seek(so[1]); strtab = f.read(so[2])
        out = {}
        for name, off, size in secs:
            n = strtab[name:strtab.index(b"\0", name)].decode()
            if n in (".note.gnu.build-id", ".note.go.buildid"):
                out[n] = (off, off + size)
        return out


old, new = sys.argv[1], sys.argv[2]
expected = set(sys.argv[3:])
bad = 0
for d in ("usr/bin", "usr/sbin"):
    nd = os.path.join(new, d)
    if not os.path.isdir(nd):
        continue
    for fn in sorted(os.listdir(nd)):
        p = os.path.join(new, d, fn); q = os.path.join(old, d, fn)
        if os.path.islink(p) or not os.path.isfile(p) or not os.path.isfile(q):
            continue
        n = notes(p)
        if not n or ".note.go.buildid" not in n:
            continue
        A = open(q, "rb").read(); B = open(p, "rb").read()
        if A == B:
            print("ok   go %s/%s: identical" % (d, fn)); continue
        if fn in expected:
            print("ok   go %s/%s: differs, expected" % (d, fn)); continue
        if len(A) != len(B):
            print("FAIL go %s/%s: size %d -> %d" % (d, fn, len(A), len(B))); bad = 1; continue
        rng = list(n.values())
        diff = [i for i in range(len(A)) if A[i] != B[i]]
        out = [i for i in diff if not any(s <= i < t for s, t in rng)]
        if out:
            print("FAIL go %s/%s: %d of %d differing bytes outside the build-ID notes" % (d, fn, len(out), len(diff))); bad = 1
        else:
            print("ok   go %s/%s: only the build-ID notes differ (%d bytes)" % (d, fn, len(diff)))
sys.exit(bad)
