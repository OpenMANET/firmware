#!/usr/bin/env python3
# Parse-only checks, both versions: (1) "bash -n" on every shell file (no execution), (2) json.load on every *.json,
# (3) package file lists vs image content (apk: /lib/apk/packages/*.list; opkg: /usr/lib/opkg/info/*.list).
import os, re, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shcmds_lib import shell_files
from collections import defaultdict
OUT = W + '/out/syntax'; os.makedirs(OUT, exist_ok=True)
def who(s): return 'ALL' if len(s) == len(IMAGES) else ','.join(sorted(s))
sh = {'19': defaultdict(set), '110': defaultdict(set)}; js = {'19': defaultdict(set), '110': defaultdict(set)}
pk = {'19': defaultdict(set), '110': defaultdict(set)}; cnt = defaultdict(int)
for v in ('19', '110'):
    for img in IMAGES:
        r = root(v, img)
        for rel in shell_files(v, img):
            p = r + rel
            if os.path.islink(p) or not os.path.isfile(p): continue
            cnt[v + ' sh'] += 1
            pr = subprocess.run(['bash', '-n', p], capture_output=True, text=True, env={'PATH': '/usr/bin:/bin'})
            if pr.returncode != 0:
                msg = pr.stderr.strip().split('\n')[0].replace(p, rel)
                sh[v][(rel, msg)].add(img)
        for d, _, fs in os.walk(r):
            for f in fs:
                if not f.endswith('.json'): continue
                p = os.path.join(d, f)
                if os.path.islink(p): continue
                cnt[v + ' json'] += 1
                try: json.load(open(p, encoding='utf-8'))
                except Exception as e: js[v][(p[len(r):], str(e)[:80])].add(img)
        ld = r + ('/usr/lib/opkg/info' if v == '19' else '/lib/apk/packages')
        owned = set()
        for f in sorted(os.listdir(ld)):
            if not f.endswith('.list'): continue
            for line in open(os.path.join(ld, f), errors='replace'):
                p = line.rstrip('\n')
                if not p: continue
                owned.add(p); cnt[v + ' listed'] += 1
                if not os.path.lexists(r + p):
                    pk[v][(f[:-5], p)].add(img)
with open(OUT + '/SYNTAX.txt', 'w') as f:
    f.write('# counts: ' + ', '.join(f'{k}={n}' for k, n in sorted(cnt.items())) + '\n')
    for name, d in (('SH-SYNTAX', sh), ('JSON-INVALID', js), ('PKG-FILE-MISSING', pk)):
        for k in sorted(set(d['19']) | set(d['110'])):
            tag = 'BOTH' if k in d['19'] and k in d['110'] else ('ONLY-1.10' if k in d['110'] else 'ONLY-1.9')
            f.write(f'{name}\t{tag}\t{k[0]}\t{k[1]}\t1.9[{who(d["19"].get(k, set())) or "-"}]\t1.10[{who(d["110"].get(k, set())) or "-"}]\n')
print(open(OUT + '/SYNTAX.txt').read()[:6000])
