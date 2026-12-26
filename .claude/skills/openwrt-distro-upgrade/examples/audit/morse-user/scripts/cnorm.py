#!/usr/bin/python3 -I
# Compare two C source trees ignoring formatting: comments removed, adjacent string literals joined,
# all whitespace and braces removed, statements split on ';'.
import sys, os, re, difflib
def norm(p):
    s = open(p, errors='replace').read()
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'//[^\n]*', '', s)
    s = re.sub(r'"\s*\n\s*"', '', s)          # join adjacent string literals
    s = re.sub(r'"\s+"', '', s)
    s = re.sub(r'\s+', '', s)
    s = s.replace('{', '').replace('}', '')
    return [x for x in s.split(';') if x]
a, b = sys.argv[1], sys.argv[2]
only = sys.argv[3:]
names = sorted(set(os.listdir(a)) | set(os.listdir(b)))
for n in names:
    if not n.endswith(('.c', '.h')): continue
    if only and n not in only: continue
    pa, pb = os.path.join(a, n), os.path.join(b, n)
    if not os.path.exists(pa): print("ONLY-NEW", n); continue
    if not os.path.exists(pb): print("ONLY-OLD", n); continue
    A, B = norm(pa), norm(pb)
    if A == B: print("SAME-CODE", n); continue
    d = [l for l in difflib.unified_diff(A, B, n=0, lineterm='') if not l.startswith(('---', '+++', '@@'))]
    print("CHANGED  ", n, "(-%d +%d statements)" % (sum(1 for l in d if l[0] == '-'), sum(1 for l in d if l[0] == '+')))
    if only:
        for l in d: print("    " + l[:260])
