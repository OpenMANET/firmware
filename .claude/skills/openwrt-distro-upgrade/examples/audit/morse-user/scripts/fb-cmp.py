#!/usr/bin/env python3
# fb-cmp.py <fb/res dir> [variant-prefix] : compare the first-boot results 1.9 vs 1.10 per image and variant
import sys, os, re, collections
res = sys.argv[1]
names = sorted(set(d.split('.',1)[1] for d in os.listdir(res) if os.path.isdir(os.path.join(res,d))))
def load(p, normkey):
    out = []
    if not os.path.exists(p): return ['<missing %s>' % os.path.basename(p)]
    for l in open(p):
        l = l.rstrip('\n')
        if normkey: l = re.sub(r"(\.key=)'[A-Za-z0-9]{8}'$", r"\1'<RANDOM8>'", l); l = re.sub(r"(default_wifi_key=)'[A-Za-z0-9]{8}'$", r"\1'<RANDOM8>'", l)
        out.append(l)
    return out
groups = collections.defaultdict(list); same = 0; known = set()
for n in names:
    a, b = os.path.join(res, '19.'+n), os.path.join(res, '110.'+n)
    if not (os.path.isdir(a) and os.path.isdir(b)): print('MISSING side for', n); continue
    normkey = True
    d = []
    for f in ('wireless.show', 'system.show', 'mesh11sd.show', 'smart_manager.show', 'uci-defaults.log', 'marker'):
        x, y = load(os.path.join(a, f), normkey), load(os.path.join(b, f), normkey)
        if f == 'marker' and not os.path.exists(os.path.join(a,f)) and not os.path.exists(os.path.join(b,f)): continue
        for l in x:
            if l not in y: d.append('%s: -%s' % (f, l))
        for l in y:
            if l in x: continue
            if "morse_regdb_migrated='2.15.0'" in l or l == '99-migrate-eu-channels rc=0': known.add(n); continue
            d.append('%s: +%s' % (f, l))
    if not d: same += 1
    groups['\n'.join(d)].append(n)
print('image x variant pairs: %d, identical (random 8-char key normalised; 1.10-only 99-migrate-eu-channels + system mark ignored, seen in %d pairs): %d' % (len(names), len(known), same))
for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    if not k: continue
    print('---- %d pair(s): %s' % (len(v), ' '.join(v)))
    print('   ' + k.replace('\n', '\n   '))
