# usage: [SIDES=19,v4,v5] gsum.py <review32> <scenario>...  -- per side and radio: setup runs grouped by start time (runs that
# start within 1.5 s of the previous one are one group: "4x@10.5" = four setup runs, the first at 10.5 s), then the states
import sys, os, re
W = sys.argv[1]
def digest(d):
    ev = []
    for fn in ('handler-times.log', 'poll.log'):
        p = os.path.join(d, fn)
        if not os.path.exists(p): continue
        for l in open(p, errors='replace'):
            m = re.match(r'(\d+\.\d+) (.*)', l)
            if m: ev.append((float(m.group(1)), fn[0], m.group(2).strip()))
    ev.sort()
    t0 = [t for t, k, s in ev if s == 'START'][0]
    runs = {}; tds = {}; state = {}; st = {}; acts = []
    for t, k, s in ev:
        t -= t0
        if k == 'h':
            m = re.match(r'\./(\S+)\.sh \S+ (setup|teardown) (\S+)', s)
            if m:
                (runs if m.group(2) == 'setup' else tds).setdefault(m.group(3), []).append(t)
            elif s.startswith('ACTION'): acts.append('%.0f: %s' % (t, s[7:].replace('ubus call network.', '').replace('interface.', '')))
        elif s != 'nostatus':
            for part in s.split():
                m = re.match(r'(\S+?):up=(\w+),pending=(\w+),failed=(\w+)', part)
                if not m: continue
                r, up, pend, fail = m.groups()
                cur = 'failed' if fail == 'True' else 'up' if up == 'True' else 'pending' if pend == 'True' else 'down'
                if state.get(r) != cur:
                    state[r] = cur; st.setdefault(r, []).append('%s@%.1f' % (cur, t))
    return runs, tds, st, acts
def groups(ts, gap=1.5):
    out = []; 
    for t in ts:
        if out and t - out[-1][-1] <= gap: out[-1].append(t)
        else: out.append([t])
    return ' '.join('%dx@%.1f' % (len(g), g[0]) for g in out) or '-'
for sc in sys.argv[2:]:
    print('## ' + sc); first = True
    for side in os.environ.get('SIDES', '19,v4,v5').split(','):
        d = os.path.join(W, 'lanes/res', side, sc)
        if not os.path.isdir(d): print('  %-5s (not run)' % side); continue
        runs, tds, st, acts = digest(d)
        if first: print('  actions: ' + ' | '.join(acts)); first = False
        for r in sorted(set(runs) | set(st)):
            print('  %-5s %-7s setup runs %2d: %-58s teardown runs %2d   state: %s' % (side, r, len(runs.get(r, [])), groups(runs.get(r, [])), len(tds.get(r, [])), ' '.join(st.get(r, []))))
