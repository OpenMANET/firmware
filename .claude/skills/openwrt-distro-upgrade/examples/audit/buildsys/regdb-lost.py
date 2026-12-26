# usage: python3 -I regdb-lost.py <1.9 channels.csv> <1.10 channels.csv>
# Per country code: channels (bw, s1g_chan, centre MHz) present in 1.9 and absent in 1.10, and the reverse.
import csv, sys, collections
def load(p):
    d = collections.defaultdict(set)
    with open(p, newline='') as f:
        for r in csv.DictReader(f):
            d[r['country_code']].add((r['bw'], r['s1g_chan'], r['centre_freq_mhz']))
    return d
a, b = load(sys.argv[1]), load(sys.argv[2])
lost_any = []; gained_only = []; same_set = []
for cc in sorted(a):
    if cc not in b: continue
    lost = sorted(a[cc] - b[cc]); gained = sorted(b[cc] - a[cc])
    if lost: lost_any.append(cc); print(cc, 'lost', lost, 'gained', gained)
    elif gained: gained_only.append(cc); print(cc, 'gained', gained)
    else: same_set.append(cc)
print('codes that lose at least one channel:', len(lost_any), lost_any)
print('codes that only gain channels:', len(gained_only), gained_only)
print('codes with the same channel set:', len(same_set), same_set)
pat = [('2','2','864.0'), ('2','6','866.0')]
exact = [cc for cc in lost_any if sorted(a[cc]-b[cc]) == pat]
print('codes whose only lost channels are 2 MHz ch 2 (864.0) and ch 6 (866.0):', len(exact), exact)
