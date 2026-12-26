#!/usr/bin/python3 -I
# Compare two patch series hunk by hunk: for each patch present on both sides, compare the
# changed lines (+/-) per target file, ignoring context lines, line numbers and index lines.
import sys, os, re, difflib
a, b = sys.argv[1], sys.argv[2]
def load(p):
    cur = None; out = {}
    for l in open(p, errors='replace').read().split('\n'):
        if l.startswith('+++ '):
            cur = re.sub(r'^[ab]/', '', l[4:].split('\t')[0]); out.setdefault(cur, []); continue
        if l.startswith('--- ') or l.startswith('diff ') or l.startswith('index ') or l.startswith('@@'):
            continue
        if cur is not None and (l.startswith('+') or l.startswith('-')):
            out[cur].append(l)
    return out
na = set(os.listdir(a)); nb = set(os.listdir(b))
print("only in old:", sorted(na - nb)); print("only in new:", sorted(nb - na))
for n in sorted(na & nb):
    A = load(os.path.join(a, n)); B = load(os.path.join(b, n))
    if A == B:
        print("SAME-CHANGES", n, "(files: %d, changed lines: %d)" % (len(A), sum(len(v) for v in A.values()))); continue
    print("DIFFERENT   ", n)
    for f in sorted(set(A) | set(B)):
        x = A.get(f); y = B.get(f)
        if x == y: continue
        if x is None: print("   file only in new patch:", f, len(y), "changed lines"); continue
        if y is None: print("   file only in old patch:", f, len(x), "changed lines"); continue
        print("   file", f)
        for l in difflib.unified_diff(x, y, 'old', 'new', n=0, lineterm=''):
            if l.startswith('---') or l.startswith('+++'): continue
            print("      " + l[:200])
