#!/usr/bin/env python3
# manifest.py ROOT OUT : one line per entry: type<TAB>mode<TAB>size<TAB>sha256-or-linktarget<TAB>path
import os, sys, hashlib, stat
root, out = sys.argv[1], sys.argv[2]
rows = []
for d, dirs, files in os.walk(root):
    for n in dirs + files:
        p = os.path.join(d, n)
        rel = '/' + os.path.relpath(p, root)
        try:
            st = os.lstat(p)
        except OSError as e:
            rows.append(('?', '', '', str(e), rel)); continue
        m = st.st_mode
        if stat.S_ISLNK(m):
            rows.append(('l', '%o' % stat.S_IMODE(m), '0', os.readlink(p), rel))
        elif stat.S_ISDIR(m):
            rows.append(('d', '%o' % stat.S_IMODE(m), '0', '-', rel))
        elif stat.S_ISREG(m):
            try:
                h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
            except OSError as e:
                h = 'UNREADABLE'
            rows.append(('f', '%o' % stat.S_IMODE(m), str(st.st_size), h, rel))
        else:
            rows.append(('o', '%o' % stat.S_IMODE(m), '0', '-', rel))
rows.sort(key=lambda r: r[4])
with open(out, 'w') as f:
    for r in rows:
        f.write('\t'.join(r) + '\n')
