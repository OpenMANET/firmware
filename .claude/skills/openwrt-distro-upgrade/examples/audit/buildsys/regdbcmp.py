# Usage: python3 -I regdbcmp.py <1.9 channels.csv> <1.10 channels.csv>
import sys, csv, collections
def load(fn):
    d = collections.defaultdict(list)
    for r in csv.DictReader(open(fn, newline='')):
        d[r['country_code']].append(tuple(r.values()))
    return d
a, b = load(sys.argv[1]), load(sys.argv[2])
print('country codes: 1.9 =', len(a), ' 1.10 =', len(b))
print('only in 1.9 :', sorted(set(a) - set(b)))
print('only in 1.10:', sorted(set(b) - set(a)))
same = [c for c in a if c in b and sorted(a[c]) == sorted(b[c])]
chg = [c for c in a if c in b and sorted(a[c]) != sorted(b[c])]
print('1.9 codes with identical rows in 1.10:', len(same), sorted(same))
print('1.9 codes whose rows changed:', len(chg))
for c in sorted(chg):
    print(f'   {c}: rows {len(a[c])} -> {len(b[c])}')
