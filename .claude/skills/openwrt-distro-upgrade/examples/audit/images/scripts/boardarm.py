#!/usr/bin/env python3
# Extract the case arm(s) for a board name from a shell file: boardarm.py <file> <board>
import sys, re
t = open(sys.argv[1], errors='replace').read().split('\n'); b = sys.argv[2]
out = []; i = 0
while i < len(t):
    if b in t[i] and re.search(r'[)|\\]\s*$', t[i].strip()):
        # walk back to the start of the pattern list
        s = i
        while s > 0 and t[s - 1].rstrip().endswith('|\\'): s -= 1
        e = i
        while e < len(t) and not t[e].strip().endswith(';;'): e += 1
        # keep only the body (drop other board names in the pattern list)
        pat_end = i
        while not t[pat_end].rstrip().endswith(')'): pat_end += 1
        out.append('\n'.join(['<%s>' % b] + t[pat_end + 1:e + 1]))
        i = e
    i += 1
print('\n'.join(out) if out else '(no arm for %s)' % b)
