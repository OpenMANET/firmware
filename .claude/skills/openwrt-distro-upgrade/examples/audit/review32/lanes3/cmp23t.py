# usage: cmp23t.py <review32> [<side A> <side B>]   (default v2 v3)
# For every timed scenario that has a result on both sides: same handler runs and state changes per radio,
# with every time within 0.8 s?  (Times come from handler time stamps and from 0.5 s polling.)
import sys, os, re, subprocess
W = sys.argv[1]; A = sys.argv[2] if len(sys.argv) > 2 else 'v2'; B = sys.argv[3] if len(sys.argv) > 3 else 'v3'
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
same = []; diff = []
for sc in sorted(os.listdir(os.path.join(W, 'lanes/res', B))):
    a = lines(A, sc); b = lines(B, sc)
    if a is None or b is None: print('%s: not run on both sides' % sc); continue
    ok = set(a) == set(b) and all(close(a[r][0], b[r][0]) and close(a[r][1], b[r][1]) for r in a)
    (same if ok else diff).append(sc)
print('runs and state changes the same within %.1f s (%d): %s' % (TOL, len(same), ' '.join(same)))
print('different (%d): %s' % (len(diff), ' '.join(diff)))
