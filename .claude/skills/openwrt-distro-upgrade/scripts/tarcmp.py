#!/usr/bin/env python3
"""usage: tarcmp.py <old lib/apk/db/scripts.tar.gz> <new lib/apk/db/scripts.tar.gz>

Compares the package install/removal scripts held in two apk script archives.
The archive's bytes differ between builds even when no script changed (member
order, time stamps, and member names that carry a package checksum), so the
members are compared by name, with that checksum removed, and by content.

Prints the scripts that exist on one side only and the scripts whose content
differs, then one line:
  scripts: old N new N; only old A; only new B; content differs C
Exit status 0 only when A, B and C are all 0.
"""
import hashlib
import re
import sys
import tarfile


def load(path):
    out = {}
    with tarfile.open(path) as t:
        for m in t:
            if not m.isfile():
                continue
            # <package>-<version>.<X1 or Q1 + checksum>.<script kind>
            name = re.sub(r"\.[XQ]1[0-9A-Za-z+/=]+\.", ".", m.name)
            out[name] = hashlib.sha256(t.extractfile(m).read()).hexdigest()
    return out


a = load(sys.argv[1]); b = load(sys.argv[2])
oa = sorted(set(a) - set(b)); ob = sorted(set(b) - set(a))
ch = sorted(n for n in set(a) & set(b) if a[n] != b[n])
for n in oa:
    print("only old:", n)
for n in ob:
    print("only new:", n)
for n in ch:
    print("content differs:", n)
print("scripts: old %d new %d; only old %d; only new %d; content differs %d"
      % (len(a), len(b), len(oa), len(ob), len(ch)))
sys.exit(0 if not (oa or ob or ch) else 1)
