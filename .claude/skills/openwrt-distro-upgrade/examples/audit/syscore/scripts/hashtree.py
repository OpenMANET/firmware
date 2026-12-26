#!/usr/bin/env python3
# hashtree.py OUT DIR... : sha256<TAB>dirlabel/relpath for every regular file
import os, sys, hashlib
out = sys.argv[1]
with open(out, 'w') as f:
    for top in sys.argv[2:]:
        label = os.path.basename(top.rstrip('/'))
        for d, dirs, files in os.walk(top):
            dirs[:] = [x for x in dirs if x != '.git']
            for n in files:
                p = os.path.join(d, n)
                if os.path.islink(p) or not os.path.isfile(p):
                    continue
                try:
                    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
                except OSError:
                    continue
                f.write(h + '\t' + label + '/' + os.path.relpath(p, top) + '\n')
