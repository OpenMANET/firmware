#!/usr/bin/env python3
"""usage: modchk.py <old libcamera.so> <new libcamera.so>

libcamera is built with a new RSA-2048 signing key in every build, and the
public key is embedded in the library. This finds that key (DER 30 82 01 0a
02 82 01 01 00 <256-byte modulus> 02 03 01 00 01) in both files and reports
whether every differing byte lies inside the modulus.

Prints one line that ends "outside the modulus: N". N is 0 only when the two
files are the same build apart from the key. Files of different size, a key
at a different offset, or a key that is not found exactly once are reported
as a real difference (exit status 1).
"""
import sys

a = open(sys.argv[1], "rb").read(); b = open(sys.argv[2], "rb").read()
hdr = bytes.fromhex("3082010a0282010100")


def mod(x):
    i = x.find(hdr)
    if i < 0 or x.find(hdr, i + 1) >= 0:
        return None
    s = i + len(hdr)
    return s if x[s + 256:s + 261] == bytes.fromhex("0203010001") else None


sa, sb = mod(a), mod(b)
if sa is None or sb is None:
    print("libcamera: the embedded public key was not found exactly once: not the same build apart from the key")
    sys.exit(1)
if len(a) != len(b) or sa != sb:
    print("libcamera: sizes %d -> %d, key offset 0x%x -> 0x%x: a real difference, not only the per-build key"
          % (len(a), len(b), sa, sb))
    sys.exit(1)
d = [i for i in range(len(a)) if a[i] != b[i]]
out = [i for i in d if not (sa <= i < sa + 256)]
print("libcamera: modulus at 0x%x-0x%x (DER header and exponent found, same offset in both); "
      "%d differing bytes, outside the modulus: %d" % (sa, sa + 255, len(d), len(out)))
sys.exit(0 if not out else 1)
