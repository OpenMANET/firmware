# For each pair of boards that share a package architecture, list the
# openmanet-feed packages one board builds (=y or =m) that the other doesn't.
# Usage: python3 -I arch-feed-gap.py <openmanet.index> <cfg dir>
import sys, re, os
idx, cfgdir = sys.argv[1], sys.argv[2]
pkgs = {}  # name -> (is_kmod, arch_all)
cur = None
for line in open(idx, encoding='utf-8', errors='replace'):
    line = line.rstrip('\n')
    if line.startswith('Package: '):
        cur = line.split(': ', 1)[1]
        pkgs[cur] = {'kmod': cur.startswith('kmod-'), 'all': False}
    elif cur and line.startswith('Architecture: '):
        pkgs[cur]['all'] = line.split(': ', 1)[1].strip() == 'all'
boards = ['ekh-bcm2710', 'ekh-bcm2711', 'halowlink2', 'ht-hd01-v2', 'raven', 'venice']
sel, arch = {}, {}
for b in boards:
    s = set()
    for line in open(os.path.join(cfgdir, f'cfg-{b}.config')):
        m = re.match(r'^CONFIG_PACKAGE_(.+)=(y|m)$', line.strip())
        if m and m.group(1) in pkgs:
            s.add(m.group(1))
        m = re.match(r'^CONFIG_TARGET_ARCH_PACKAGES="(.+)"$', line.strip())
        if m:
            arch[b] = m.group(1)
    sel[b] = s
print(f'openmanet feed packages in index: {len(pkgs)}')
for b in boards:
    nk = [p for p in sel[b] if not pkgs[p]['kmod']]
    print(f'{b:12s} arch={arch[b]:20s} selected={len(sel[b])} (non-kmod {len(nk)})')
# published today: bcm2711 (a72), halowlink2 (mipsel), venice (a53)
pairs = [('ekh-bcm2710', 'venice'), ('ht-hd01-v2', 'halowlink2'), ('raven', 'ekh-bcm2711')]
for unpub, pub in pairs:
    assert arch[unpub] == arch[pub], (unpub, pub)
    missing = sorted(p for p in sel[unpub] - sel[pub] if not pkgs[p]['kmod'])
    print(f'\n{unpub} (not uploaded) vs {pub} (uploaded), arch {arch[pub]}:')
    print(f'  non-kmod openmanet packages {unpub} builds that {pub} does not: {len(missing)}')
    for p in missing:
        print(f'    {p}{"  (all)" if pkgs[p]["all"] else ""}')
