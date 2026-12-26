import sys, os, re
res = sys.argv[1]; sc = sys.argv[2]; sides = sys.argv[3:]
for x in sides:
    d = '%s/%s/%s' % (res, x, sc)
    print('== %s %s' % (x, sc))
    ev = []
    for fn in ('handler-times.log', 'poll.log'):
        p = d + '/' + fn
        if not os.path.exists(p): continue
        for l in open(p, errors='replace'):
            m = re.match(r'(\d+\.\d+) (.*)', l)
            if m: ev.append((float(m.group(1)), fn[:4], m.group(2).strip()))
    if not ev: print('  (no events)'); continue
    ev.sort()
    t0 = [t for t, k, s in ev if s == 'START']
    t0 = t0[0] if t0 else ev[0][0]
    for t, k, s in ev:
        print('  %7.1f %s %s' % (t - t0, 'H' if k == 'hand' else 'S', s[:170]))
    nl = d + '/netifd.log'
    if os.path.exists(nl):
        for l in open(nl, errors='replace'):
            if re.search(r'setup failed|retry|is now up|is now down|Interrupted|timed out|killed', l): print('  netifd.log:', l.strip()[:160])
