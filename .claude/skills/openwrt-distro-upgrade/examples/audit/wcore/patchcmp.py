#!/usr/bin/python3 -I
# usage: patchcmp.py <patchA> <patchB>
# Compares the +/- lines (not the context, not line numbers) of two unified diffs, per target file.
import sys, collections
def parse(p):
    files = collections.OrderedDict(); cur = None; inhunk = False
    for l in open(p, errors='replace').read().split('\n'):
        if l.startswith('--- '):
            inhunk = False; continue
        if l.startswith('+++ '):
            f = l[4:].split('\t')[0]
            f = f.split('/',1)[1] if '/' in f else f
            cur = files.setdefault(f, {'+':[], '-':[], 'h':0}); inhunk = False; continue
        if l.startswith('@@') and cur is not None:
            cur['h'] += 1; inhunk = True; continue
        if l.startswith('diff ') or l.startswith('index '):
            inhunk = False; continue
        if inhunk and cur is not None:
            if l.startswith('+'): cur['+'].append(l[1:].strip())
            elif l.startswith('-'): cur['-'].append(l[1:].strip())
    return files
a = parse(sys.argv[1]); b = parse(sys.argv[2])
tot = 0
for f in list(a.keys()) + [k for k in b if k not in a]:
    if f not in a: print("FILE only in B:", f, "hunks", b[f]['h']); tot += 1; continue
    if f not in b: print("FILE only in A:", f, "hunks", a[f]['h']); tot += 1; continue
    for sign in '+-':
        ca = collections.Counter(x for x in a[f][sign] if x); cb = collections.Counter(x for x in b[f][sign] if x)
        oa = ca - cb; ob = cb - ca
        for x, n in oa.items(): print("%s  A-only %s%s  x%d" % (f, sign, x[:150], n)); tot += 1
        for x, n in ob.items(): print("%s  B-only %s%s  x%d" % (f, sign, x[:150], n)); tot += 1
    if a[f]['h'] != b[f]['h']: print("%s  hunk count %d -> %d" % (f, a[f]['h'], b[f]['h']))
print("files A=%d B=%d, differing +/- lines: %d" % (len(a), len(b), tot))
