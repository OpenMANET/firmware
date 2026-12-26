#!/usr/bin/python3 -I
# usage: agg.py <out-dir> [list-file]  -> every distinct differing line (file-kind, side, line) with the number of cases and examples
import sys, os, re, collections
out = sys.argv[1]
cases = [l.split()[0] for l in open(sys.argv[2])] if len(sys.argv) > 2 else sorted(os.listdir(out))
agg = collections.OrderedDict(); rc = collections.Counter(); only = collections.Counter()
for c in cases:
    p = os.path.join(out, c, 'cmp.txt')
    if not os.path.exists(p): continue
    kind = None
    for l in open(p).read().split('\n'):
        if l.startswith('## handler rc'): rc[l] += 1; continue
        if l.startswith('## '):
            f = l[3:].split(':')[0]
            kind = 'hostapd' if f.startswith('hostapd-phy0.conf') else ('supp' if f.startswith('wpa_supplicant') else re.sub(r'^.*\.', '.', f))
            if 'only in' in l: only[kind + l.split(':')[1]] += 1; agg.setdefault((kind, l.split(':',1)[1].strip(), f), []).append(c)
            continue
        if l[:1] and l[:1] in '<>':
            agg.setdefault((kind, l[0], l[2:]), []).append(c)
for (kind, side, line), cs in sorted(agg.items(), key=lambda x: (x[0][0], x[0][2].split('=')[0], x[0][1])):
    print("%-7s %s %-60s  %3d  %s" % (kind, {'<': '1.9 ', '>': '1.10'}.get(side, side), line[:60], len(cs), ','.join(cs[:3])))
print(dict(rc)); 
