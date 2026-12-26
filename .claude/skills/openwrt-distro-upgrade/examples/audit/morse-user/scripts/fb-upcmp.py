#!/usr/bin/env python3
# fb-upcmp.py : for each image and input config, what did the keep-settings upgrade change (1.9 reference vs 1.10)
import os, collections
W = os.environ['W']
imgs = os.environ['IMGS'].split()
def lines(p):
    return sorted(l.strip() for l in open(p) if l.strip()) if os.path.exists(p) else None
def delta(a, b):
    if b is None: return ['<no result>']
    return ['-' + l for l in a if l not in b] + ['+' + l for l in b if l not in a]
groups = collections.defaultdict(list)
for cfg in ('default', 'mesh', 'de2', 'kr8', 'euauto2', 'us42bw2', 'disabled'):
    for im in imgs:
        inp = lines('%s/fb/up/%s.%s' % (W, im, cfg))
        d19 = delta(inp, lines('%s/fb/upres/19.%s.%s/wireless.final' % (W, im, cfg)))
        d110 = delta(inp, lines('%s/fb/upres/110.%s.%s/wireless.final' % (W, im, cfg)))
        m19 = os.path.exists('%s/fb/upres/19.%s.%s/marker' % (W, im, cfg)); m110 = os.path.exists('%s/fb/upres/110.%s.%s/marker' % (W, im, cfg))
        groups[(cfg, 'marker19=%s' % m19, tuple(d19), 'marker110=%s' % m110, tuple(d110))].append(im)
for (cfg, m19, d19, m110, d110), ims in sorted(groups.items()):
    print('## %s  [%s]' % (cfg, ' '.join(ims)))
    print('   1.9  %s changes: %s' % (m19, ' | '.join(d19) or 'none'))
    print('   1.10 %s changes: %s' % (m110, ' | '.join(d110) or 'none'))
