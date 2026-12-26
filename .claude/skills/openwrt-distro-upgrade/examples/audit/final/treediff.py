#!/usr/bin/env python3
"""treediff.py <old dir> <new dir>: list paths only in one tree and paths that differ.
Does not follow symlinks. ELF files that differ are reported as 'elf-changed' (size old->new)."""
import os, sys, stat, hashlib
def scan(root):
    out = {}
    for dp, dn, fn in os.walk(root):
        for name in dn + fn:
            p = os.path.join(dp, name); rel = os.path.relpath(p, root); st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode): out[rel] = ('link', os.readlink(p))
            elif stat.S_ISDIR(st.st_mode): out[rel] = ('dir', stat.S_IMODE(st.st_mode))
            elif stat.S_ISREG(st.st_mode):
                with open(p, 'rb') as f: b = f.read()
                out[rel] = ('file', stat.S_IMODE(st.st_mode), hashlib.sha256(b).hexdigest(), len(b), b[:4] == b'\x7fELF')
            else: out[rel] = ('other', stat.S_IFMT(st.st_mode))
    return out
a, b = scan(sys.argv[1]), scan(sys.argv[2]); c = {'only-old': 0, 'only-new': 0, 'changed': 0, 'elf-changed': 0, 'mode': 0}
for k in sorted(set(a) | set(b)):
    if k not in b: print('only-old', k); c['only-old'] += 1
    elif k not in a: print('only-new', k); c['only-new'] += 1
    elif a[k] != b[k]:
        x, y = a[k], b[k]
        if x[0] == y[0] == 'file' and x[2] == y[2]: print('mode', k, oct(x[1]), '->', oct(y[1])); c['mode'] += 1
        elif x[0] == y[0] == 'file' and x[4] and y[4]: print('elf-changed', k, x[3], '->', y[3]); c['elf-changed'] += 1
        else: print('changed', k, x[0], '->', y[0], (x[3], y[3]) if x[0] == y[0] == 'file' else (x[1:], y[1:])); c['changed'] += 1
print('# total old=%d new=%d %s' % (len(a), len(b), ' '.join('%s=%d' % i for i in c.items())))
