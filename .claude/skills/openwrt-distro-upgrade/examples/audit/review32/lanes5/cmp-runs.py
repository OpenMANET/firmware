# usage: cmp-runs.py <review32> <side A> <side B>
# For every timed scenario with a result on both sides, three classes:
#   same       handler runs and polled state changes per radio the same, every time within 0.8 s (as lanes3/cmp23t.py)
#   poll only  handler runs the same within 0.8 s; the polled states differ only by a "pending" (or a "failed" -> "pending" ->
#              "failed" round) shorter than 0.8 s, which the 0.5 s poll catches in one run and misses in the other
#   different  the handler runs differ
import sys, os, re, subprocess
W, A, B = sys.argv[1:4]
TOL = 0.8
def lines(side, sc):
    env = dict(os.environ, SIDES=side)
    out = subprocess.run([sys.executable, '-I', os.path.join(W, 'lanes/digest.py'), W, sc], capture_output=True, text=True, env=env).stdout
    res = {}
    for l in out.splitlines():
        m = re.match(r'\s+%s\s+(radio\d+)\s+runs: (.*?)\s+state: (.*)$' % re.escape(side), l)
        if m: res[m.group(1)] = (m.group(2).split(), m.group(3).split())
        elif re.match(r'\s+%s\s+no answer' % re.escape(side), l): res['_gone'] = ([l.strip()], [])
        elif '(not run)' in l and re.match(r'\s+%s\s' % re.escape(side), l): return None
    return res
def close(x, y):
    if len(x) != len(y): return False
    for a, b in zip(x, y):
        if a == '-' or b == '-':
            if a != b: return False
            continue
        na, ta = a.split('@'); nb, tb = b.split('@')
        if na != nb or abs(float(ta) - float(tb)) > TOL: return False
    return True
def norm(states):
    s = [(x.split('@')[0], float(x.split('@')[1])) for x in states]
    out = []
    for i, (n, t) in enumerate(s):
        if n == 'pending' and i + 1 < len(s) and s[i + 1][1] - t < TOL: continue   # short pending
        if out and out[-1][0] == n: continue                                           # same state again
        out.append((n, t))
    return [n for n, t in out]
same = []; poll = []; diff = []
for sc in sorted(os.listdir(os.path.join(W, 'lanes/res', B))):
    a = lines(A, sc); b = lines(B, sc)
    if a is None or b is None: continue
    if set(a) != set(b) or not all(close(a[r][0], b[r][0]) for r in a): diff.append(sc)
    elif all(close(a[r][1], b[r][1]) for r in a): same.append(sc)
    elif all(norm(a[r][1]) == norm(b[r][1]) for r in a): poll.append(sc)
    else: diff.append(sc + '(states)')
print('%s vs %s' % (A, B))
print('same (%d): %s' % (len(same), ' '.join(same)))
print('poll only (%d): %s' % (len(poll), ' '.join(poll)))
print('different (%d): %s' % (len(diff), ' '.join(diff)))
