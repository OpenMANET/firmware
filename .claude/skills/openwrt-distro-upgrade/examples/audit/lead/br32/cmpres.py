import os, re, sys, filecmp
a, b = sys.argv[1:3]
same = upt = other = empty = 0; odd = []
norm = lambda t: re.sub(r'"uptime":\s*\d+', '"uptime": N', t)
for s in sorted(os.listdir(a)):
    da, db = os.path.join(a, s), os.path.join(b, s)
    if not os.path.isdir(da): continue
    if not os.path.isdir(db): odd.append((s, "missing")); continue
    fa = sorted(os.path.relpath(os.path.join(r, f), da) for r, _, fs in os.walk(da) for f in fs if f != "netifd.log")
    fb = sorted(os.path.relpath(os.path.join(r, f), db) for r, _, fs in os.walk(db) for f in fs if f != "netifd.log")
    if not fa and not fb: empty += 1; continue
    if fa != fb: odd.append((s, "file list: -%s +%s" % (sorted(set(fa) - set(fb))[:3], sorted(set(fb) - set(fa))[:3]))); continue
    raw = [f for f in fa if not filecmp.cmp(os.path.join(da, f), os.path.join(db, f), shallow=False)]
    if not raw: same += 1; continue
    real = [f for f in raw if norm(open(os.path.join(da, f), errors="replace").read()) != norm(open(os.path.join(db, f), errors="replace").read())]
    if not real: upt += 1
    else: other += 1; odd.append((s, "differs in " + ",".join(real)[:150]))
print("identical=%d uptime-only=%d empty-both=%d other=%d" % (same, upt, empty, other))
for s, w in odd[:40]: print("  ", s, ":", w)
