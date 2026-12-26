#!/usr/bin/python3 -I
# cmp-same-side.py <dir-old> <dir-new> [out-dir] : compare two result sets of the SAME side, scenario by scenario, file by file.
# Only masked: handler pids "(12345)" in netifd.log, the sandbox name (sbx/110, sbx/110p ...), "uptime" seconds in ifdump.json.
# Prints one line per scenario that differs: name <tab> files that differ; writes <out-dir>/<name>.diff when out-dir is given.
import sys, os, re, difflib
A, B = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else None
if OUT: os.makedirs(OUT, exist_ok=True)
def files(d):
    r = {}
    for root, _, fs in os.walk(d):
        for f in fs:
            p = os.path.join(root, f); r[os.path.relpath(p, d)] = p
    return r
def norm(p):
    try: t = open(p, errors='replace').read()
    except OSError: return None
    t = re.sub(r'\((\d{3,8})\)', '(PID)', t)
    t = re.sub(r'sbx/110[a-z]*', 'sbx/110', t)
    t = re.sub(r'"uptime": \d+', '"uptime": N', t)
    return t
names = sorted(set(os.listdir(A)) & set(os.listdir(B)))
onlyA = sorted(set(os.listdir(A)) - set(os.listdir(B))); onlyB = sorted(set(os.listdir(B)) - set(os.listdir(A)))
same = 0; diff = []
for n in names:
    fa, fb = files(os.path.join(A, n)), files(os.path.join(B, n))
    bad = []; txt = []
    for f in sorted(set(fa) | set(fb)):
        a = norm(fa[f]) if f in fa else None; b = norm(fb[f]) if f in fb else None
        if a != b:
            bad.append(f)
            txt += list(difflib.unified_diff((a or '').splitlines(), (b or '').splitlines(), 'old/' + f, 'new/' + f, lineterm='', n=1))
    if bad:
        diff.append((n, bad))
        if OUT: open(os.path.join(OUT, n + '.diff'), 'w').write('\n'.join(txt) + '\n')
    else: same += 1
for n, bad in diff: print('%s\t%s' % (n, ','.join(bad)))
print('compared %d scenarios: same %d, different %d; only in old %d, only in new %d' % (len(names), same, len(diff), len(onlyA), len(onlyB)))
