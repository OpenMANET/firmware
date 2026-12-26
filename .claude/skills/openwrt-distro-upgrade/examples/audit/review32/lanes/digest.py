# usage: [SIDES=19,v2,v3] digest.py <review32> <scenario>...   -- one line per side and radio: handler runs and state changes, seconds after start
import sys, os, re
W = sys.argv[1]
def where(side, sc):
    c = {'19': ['lanes/res/19', 'c5/res-t/19', 'c5/res-t/p19'], 'wd': ['lanes/res/wd', 'c5/res-t/110wd', 'c5/res-t/p110wd'], 'v2': ['lanes/res/v2'], 'v3': ['lanes/res/v3'], 'v4': ['lanes/res/v4'], 'v4r': ['lanes/res/v4r'], 'v5': ['lanes/res/v5'], 'v5dbg': ['lanes/res/v5dbg'], 'v4dbg': ['lanes/res/v4dbg']}[side]
    for b in c:
        d = os.path.join(W, b, sc)
        if os.path.isdir(d): return d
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
    radios = {}; state = {}; gone = None; acts = []
    for t, k, s in ev:
        t -= t0
        if k == 'h':
            m = re.match(r'\./(\S+)\.sh \S+ (setup|teardown) (\S+)', s)
            if m: radios.setdefault(m.group(3), {'run': [], 'st': []})['run'].append('%s@%.1f' % (m.group(2)[0].upper(), t))
            elif s.startswith('ACTION'): acts.append('%.0f: %s' % (t, s[7:]))
        else:
            if s == 'nostatus':
                if t > 1: gone = 'no answer from netifd from %.1f' % t
                continue
            seen = set()
            for part in s.split():
                m = re.match(r'(\S+?):up=(\w+),pending=(\w+),failed=(\w+)', part)
                if not m: continue
                r, up, pend, fail = m.groups(); seen.add(r)
                cur = 'failed' if fail == 'True' else 'up' if up == 'True' else 'pending' if pend == 'True' else 'down'
                if state.get(r) != cur:
                    state[r] = cur; radios.setdefault(r, {'run': [], 'st': []})['st'].append('%s@%.1f' % (cur, t))
            for r in list(state):
                if r not in seen and state[r] != 'removed':
                    state[r] = 'removed'; radios.setdefault(r, {'run': [], 'st': []})['st'].append('removed@%.1f' % t)
    return radios, gone, acts
for sc in sys.argv[2:]:
    print('## ' + sc)
    first = True
    for side in os.environ.get('SIDES', '19,wd,v2').split(','):
        d = where(side, sc)
        if not d: print('  %-3s (not run)' % side); continue
        radios, gone, acts = digest(d)
        if first and acts: print('  actions: ' + ' | '.join(acts)); first = False
        for r in sorted(radios):
            print('  %-3s %-7s runs: %-46s state: %s' % (side, r, ' '.join(radios[r]['run']) or '-', ' '.join(radios[r]['st'])))
        if gone: print('  %-3s %s' % (side, gone))
