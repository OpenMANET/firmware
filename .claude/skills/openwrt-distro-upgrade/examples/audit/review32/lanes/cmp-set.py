# usage: cmp-set.py <result dir A> <result dir B> [label A] [label B]
# Compares every file of every scenario result, after replacing process ids and sandbox names.
import sys, os, re
A, B = sys.argv[1], sys.argv[2]
la = sys.argv[3] if len(sys.argv) > 3 else 'A'; lb = sys.argv[4] if len(sys.argv) > 4 else 'B'
def norm(p):
    try: s = open(p, errors='replace').read()
    except Exception as e: return 'ERR %s' % e
    s = re.sub(r'\((\d{3,})\)', '(PID)', s)           # "radio1 (12345): ..." in netifd.log
    s = re.sub(r'sbx/[A-Za-z0-9_]+', 'sbx/X', s)       # sandbox name
    s = re.sub(r'\b\d{10}\.\d{6,9}\b', 'TS', s)        # time stamps
    s = re.sub(r'(pid|PID)[ =:]+\d+', r'\1 N', s)
    s = re.sub(r'"uptime": \d+', '"uptime": N', s)     # seconds since the interface came up
    s = re.sub(r"@[0-9a-f]{8}", '@ID', s)              # ubus object id
    return s
def files(d):
    out = []
    for r, ds, fs in os.walk(d):
        for f in fs: out.append(os.path.relpath(os.path.join(r, f), d))
    return sorted(out)
tot = 0; same = 0; nfiles = 0; order = []
for sc in sorted(os.listdir(A)):
    da, db = os.path.join(A, sc), os.path.join(B, sc)
    if not os.path.isdir(da): continue
    tot += 1
    if not os.path.isdir(db): print('%-32s MISSING in %s' % (sc, lb)); continue
    fa, fb = files(da), files(db)
    diffs = []
    if fa != fb: diffs.append('file list: only %s %s / only %s %s' % (la, sorted(set(fa) - set(fb)), lb, sorted(set(fb) - set(fa))))
    for f in sorted(set(fa) & set(fb)):
        nfiles += 1
        na, nb = norm(os.path.join(da, f)), norm(os.path.join(db, f))
        if na == nb: continue
        # two processes started in the same millisecond write their log lines in either order
        if os.path.basename(f) in ('cmds.log', 'handler-args.log') and sorted(na.splitlines()) == sorted(nb.splitlines()):
            order.append('%s/%s' % (sc, f)); continue
        diffs.append(f)
    if diffs: print('%-32s DIFF: %s' % (sc, '; '.join(diffs)))
    else: same += 1
print('scenarios: %d, identical in every file: %d, files compared: %d' % (tot, same, nfiles))
if order: print('same lines in a different order (counted as identical): ' + ', '.join(order))
