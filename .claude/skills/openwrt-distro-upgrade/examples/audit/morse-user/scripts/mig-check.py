#!/usr/bin/env python3
# mig-check.py : property check of the 1.10 regdb migration over every setting that the 1.9 handler lookup accepts
import re, collections, os
W = os.environ['W']
def ev(p):
    d = {}
    for l in open(p):
        f = l.split()
        # section cc ch bw op -> rc channel bw op freq
        d[f[0]] = (int(f[6]), f[7], f[8], f[9], f[10])
    return d
def cfg(p):
    d = {}; cur = None
    for l in open(p):
        m = re.match(r"config wifi-device '(\w+)'", l)
        if m: cur = m.group(1); d[cur] = {}; continue
        m = re.match(r"\s+option (\w+) '(.*)'", l)
        if m and cur: d[cur][m.group(1)] = m.group(2)
    return d
lst = {l.split()[0]: l.split()[1:] for l in open(W + '/mig/list.txt')}
b19 = ev(W + '/mig/eval19.before'); a110 = ev(W + '/mig/eval110.after'); n110 = ev(W + '/mig/eval110.nomig') if os.path.exists(W + '/mig/eval110.nomig') else {}
c0 = cfg(W + '/mig/wireless.19'); c1 = cfg(W + '/mig/wireless.migrated')
valid19 = [s for s in lst if b19[s][0] == 0]
print('settings generated: %d; accepted by the 1.9 handler lookup with the 1.9 regdb: %d' % (len(lst), len(valid19)))
bad_after = [s for s in valid19 if a110.get(s, (9,))[0] != 0]
print('of those, rejected by the 1.10 handler lookup AFTER migration: %d' % len(bad_after))
for s in bad_after[:20]: print('   ', s, lst[s], c0[s], '->', c1[s], a110.get(s))
if n110:
    bad_nomig = [s for s in valid19 if n110[s][0] != 0]
    print('rejected by the 1.10 handler lookup WITHOUT migration: %d' % len(bad_nomig))
    silent = [s for s in valid19 if n110[s][0] == 0 and (b19[s][2], b19[s][4]) != (n110[s][2], n110[s][4]) and lst[s][2] != 'auto']
    print('accepted WITHOUT migration but on another width or centre frequency (numeric channel): %d' % len(silent))
    for s in silent[:6]: print('   ', lst[s], '1.9:', b19[s][1:], '1.10 unmigrated:', n110[s][1:])
changed = [s for s in valid19 if c0[s] != c1[s]]
print('settings changed by the migration: %d' % len(changed))
cc_changed = collections.Counter(lst[s][1] for s in changed)
print('countries with changed settings (%d): %s' % (len(cc_changed), ' '.join('%s:%d' % kv for kv in sorted(cc_changed.items()))))
same_res = sum(1 for s in valid19 if c0[s] == c1[s] and b19[s][1:] == a110[s][1:])
diff_res = [s for s in valid19 if c0[s] == c1[s] and b19[s][1:] != a110[s][1:]]
print('unchanged settings: %d; of those resolving to the same channel/width/op class/frequency on both sides: %d' % (len(valid19) - len(changed), same_res))
g = collections.Counter()
for s in diff_res: g[(lst[s][0], lst[s][1], 'auto' if lst[s][2] == 'auto' else 'numeric')] += 1
print('unchanged settings that resolve differently (%d): %s' % (len(diff_res), dict(g)))
for s in diff_res[:12]: print('   ', lst[s], '1.9:', b19[s][1:], '1.10:', a110[s][1:])
# what moved where (numeric channels, kind A)
print('numeric channel moves (kind A = country+channel only):')
mv = collections.defaultdict(list)
for s in changed:
    if lst[s][0] == 'A': mv[lst[s][1]].append('%s(%sMHz@%s)->%s(%sMHz@%s)' % (c0[s]['channel'], b19[s][2], b19[s][4], c1[s]['channel'], a110[s][2], a110[s][4]))
for cc in ('DE', 'EU', 'GB', 'KR', 'SG', 'AR', 'CO', 'FL'):
    if cc in mv: print('  %s: %s' % (cc, ' '.join(mv[cc])))
