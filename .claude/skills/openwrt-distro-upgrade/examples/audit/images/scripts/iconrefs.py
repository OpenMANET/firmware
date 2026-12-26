#!/usr/bin/env python3
# Every "icons/<name>.<ext>" reference in LuCI text files (www, ucode templates, lua views, menu json) -> icon file exists? 1.9 vs 1.10
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from collections import defaultdict
RX = re.compile(r'''icons/([A-Za-z0-9_.+-]+\.(?:png|gif|svg|jpg))''')
res = {'19': defaultdict(set), '110': defaultdict(set)}; n = {'19': 0, '110': 0}
for v in ('19', '110'):
    for img in IMAGES:
        r = root(v, img); idir = r + '/www/luci-static/resources/icons'
        have = set(os.listdir(idir)) if os.path.isdir(idir) else set()
        for base in ('/www', '/usr/share/ucode/luci', '/usr/lib/lua/luci', '/usr/share/luci', '/usr/share/rpcd'):
            for d, _, fs in os.walk(r + base):
                for f in fs:
                    p = os.path.join(d, f)
                    if os.path.islink(p) or not f.endswith(('.js', '.ut', '.uc', '.htm', '.lua', '.json', '.css', '.html')): continue
                    try: t = open(p, errors='replace').read()
                    except OSError: continue
                    for m in RX.finditer(t):
                        n[v] += 1
                        if m.group(1) not in have:
                            res[v][(p[len(r):], m.group(1))].add(img)
def who(s): return 'ALL' if len(s) == len(IMAGES) else ','.join(sorted(s))
out = [f'# icon references checked: 1.9={n["19"]} 1.10={n["110"]}']
for k in sorted(set(res['19']) | set(res['110'])):
    tag = 'BOTH' if k in res['19'] and k in res['110'] else ('ONLY-1.10' if k in res['110'] else 'ONLY-1.9')
    out.append(f'{tag}\t{k[0]}\ticons/{k[1]}\t1.9[{who(res["19"].get(k, set())) or "-"}]\t1.10[{who(res["110"].get(k, set())) or "-"}]')
os.makedirs(W + '/out/luci', exist_ok=True)
open(W + '/out/luci/ICONREFS.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
