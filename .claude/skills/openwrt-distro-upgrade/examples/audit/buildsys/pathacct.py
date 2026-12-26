# Usage: python3 -I pathacct.py <paths.tsv> <fw19> <fw110> <up2410> <up2512>  -> TSV on stdout
import sys, os, hashlib
lst, f19, f110, u24, u25 = sys.argv[1:6]
def st(root, p):
    q = os.path.join(root, p)
    if os.path.islink(q): return 'L:' + os.readlink(q)
    if os.path.isfile(q): return 'F:' + hashlib.sha1(open(q, 'rb').read()).hexdigest()[:10]
    if os.path.isdir(q): return 'D'
    return '-'
def content(root, p):
    q = os.path.join(root, p)
    if os.path.exists(q) and os.path.isfile(q): return hashlib.sha1(open(q, 'rb').read()).hexdigest()[:10]
    return '-'
for line in open(lst):
    s, status, kind, p = line.rstrip('\n').split('\t')
    print('\t'.join([s, status, kind, p, st(f19, p), st(f110, p), content(f19, p), content(f110, p), content(u24, p), content(u25, p)]))
