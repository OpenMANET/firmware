#!/usr/bin/env python3
# drv-vs-regdb.py <driver s1g_channels_rules.c> <channels.csv 1.9> <channels.csv 1.10>
# Compare the kernel driver's per-country S1G channel table with both regdb CSVs.
import sys, re, csv
drv = {}
cc = None
bwmap = {'1MHZ':1,'2MHZ':2,'4MHZ':4,'8MHZ':8,'16MHZ':16}
for line in open(sys.argv[1]):
    m = re.match(r'/\* (\S+) map \*/', line)
    if m: cc = m.group(1); drv[cc] = set(); continue
    m = re.match(r'\s*CHANS1GHZ\((\d+),\s*(\d+),\s*(\d+),\s*IEEE80211_CHAN_(\w+?),', line)
    if m and cc:
        ch, f, off, bw = int(m.group(1)), int(m.group(2)), int(m.group(3)), bwmap[m.group(4)]
        drv[cc].add((ch, bw, f*1000+off))
def load(p):
    d = {}
    for r in csv.DictReader(open(p)):
        d.setdefault(r['country_code'], set()).add((int(r['s1g_chan']), int(r['bw']), int(round(float(r['centre_freq_mhz'])*1000))))
    return d
r19, r110 = load(sys.argv[2]), load(sys.argv[3])
allcc = sorted(set(drv)|set(r19)|set(r110))
print("cc      drv==1.9  drv==1.10  (drv-only-vs-1.9 / 1.9-only) (drv-only-vs-1.10 / 1.10-only)")
n19 = n110 = 0
for c in allcc:
    d = drv.get(c)
    a, b = r19.get(c), r110.get(c)
    e19 = (d == a) if d is not None and a is not None else None
    e110 = (d == b) if d is not None and b is not None else None
    n19 += e19 is True; n110 += e110 is True
    def dd(x, y):
        if x is None or y is None: return "n/a"
        return "%d/%d" % (len(x-y), len(y-x))
    if e19 is not True or e110 is not True:
        print("%-7s %-9s %-10s %-12s %-12s" % (c, e19, e110, dd(d,a), dd(d,b)))
print("driver tables: %d; equal to 1.9 regdb: %d; equal to 1.10 regdb: %d" % (len(drv), n19, n110))
