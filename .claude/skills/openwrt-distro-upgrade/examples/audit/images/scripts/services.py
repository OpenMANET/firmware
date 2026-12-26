#!/usr/bin/env python3
# Task 7: /etc/init.d and /etc/rc.d, 1.9 vs 1.10, all images.
import os, re, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = os.path.join(W, 'out', 'svc'); os.makedirs(OUT, exist_ok=True)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def initd(v, img):
    d = os.path.join(root(v, img), 'etc/init.d'); res = {}
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if os.path.islink(p):
            res[n] = dict(start=None, stop=None, link=os.readlink(p), sha='', procd=None, mode=''); continue
        t = open(p, 'r', errors='replace').read()
        st = re.findall(r'^\s*START=(\S+)', t, re.M); sp = re.findall(r'^\s*STOP=(\S+)', t, re.M)
        res[n] = dict(start=st[-1] if st else None, stop=sp[-1] if sp else None, link=None, sha=sha(p),
                      procd=('USE_PROCD=1' in t), mode=oct(os.lstat(p).st_mode & 0o7777), first=t.split('\n', 1)[0])
    return res

def rcd(v, img):
    d = os.path.join(root(v, img), 'etc/rc.d'); res = {}
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        tgt = os.readlink(p) if os.path.islink(p) else '(not a link)'
        res[n] = tgt
    return res

summary = []
for img in IMAGES:
    a = initd('19', img); b = initd('110', img); ra = rcd('19', img); rb = rcd('110', img)
    lines = []
    for v, I, R in (('19', a, ra), ('110', b, rb)):
        with open(os.path.join(OUT, f'{v}--{img}.tsv'), 'w') as f:
            f.write('name\tSTART\tSTOP\tprocd\tmode\tS-link\tK-link\tsha256\n')
            for n, d in I.items():
                sl = [k for k, t in R.items() if k.startswith('S') and os.path.basename(t) == n]
                kl = [k for k, t in R.items() if k.startswith('K') and os.path.basename(t) == n]
                f.write(f"{n}\t{d['start']}\t{d['stop']}\t{d['procd']}\t{d['mode']}\t{','.join(sl)}\t{','.join(kl)}\t{d['sha']}\n")
        # consistency checks
        for k, t in R.items():
            n = os.path.basename(t)
            if n not in I: lines.append(f'{v}\tRC-LINK-DANGLING\t{k} -> {t}')
            else:
                d = I[n]
                m = re.match(r'([SK])(\d+)(.*)$', k)
                if not m: lines.append(f'{v}\tRC-LINK-ODD-NAME\t{k}'); continue
                want = d['start'] if m.group(1) == 'S' else d['stop']
                if want is None or str(int(m.group(2))) != str(int(want)) or m.group(3) != n:
                    lines.append(f'{v}\tRC-LINK-ORDER-MISMATCH\t{k} -> {t} (script START={d["start"]} STOP={d["stop"]})')
        for n, d in I.items():
            if d['link']: continue
            if d['mode'] not in ('0o755',): lines.append(f'{v}\tINITD-MODE\t{n} {d["mode"]}')
            if d['start'] is not None and not any(k.startswith('S') and os.path.basename(t) == n for k, t in R.items()):
                lines.append(f'{v}\tNOT-ENABLED\t{n} (START={d["start"]})')
            if d['stop'] is not None and not any(k.startswith('K') and os.path.basename(t) == n for k, t in R.items()):
                lines.append(f'{v}\tNO-K-LINK\t{n} (STOP={d["stop"]})')
    for n in sorted(set(a) - set(b)): lines.append(f'diff\tINITD-ONLY-1.9\t{n}')
    for n in sorted(set(b) - set(a)): lines.append(f'diff\tINITD-ONLY-1.10\t{n} START={b[n]["start"]} STOP={b[n]["stop"]}')
    for n in sorted(set(a) & set(b)):
        if a[n]['start'] != b[n]['start'] or a[n]['stop'] != b[n]['stop']:
            lines.append(f'diff\tSTART-STOP-CHANGED\t{n} START {a[n]["start"]}->{b[n]["start"]} STOP {a[n]["stop"]}->{b[n]["stop"]}')
        if a[n]['sha'] != b[n]['sha']: lines.append(f'diff\tINITD-CONTENT-CHANGED\t{n}')
        if a[n]['procd'] != b[n]['procd']: lines.append(f'diff\tPROCD-FLAG-CHANGED\t{n} {a[n]["procd"]}->{b[n]["procd"]}')
    for k in sorted(set(ra) - set(rb)): lines.append(f'diff\tRC-ONLY-1.9\t{k} -> {ra[k]}')
    for k in sorted(set(rb) - set(ra)): lines.append(f'diff\tRC-ONLY-1.10\t{k} -> {rb[k]}')
    open(os.path.join(OUT, f'{img}.diff.txt'), 'w').write('\n'.join(lines) + '\n')
    summary.append((img, len(a), len(b), len(ra), len(rb), lines))
# cross-image merge
from collections import defaultdict
m = defaultdict(list)
for img, na, nb, nra, nrb, lines in summary:
    for l in lines: m[l].append(img)
with open(os.path.join(OUT, 'DIFF.txt'), 'w') as f:
    for img, na, nb, nra, nrb, lines in summary:
        f.write(f'{img}: init.d {na}->{nb}, rc.d links {nra}->{nrb}\n')
    f.write('\n')
    for l in sorted(m):
        who = 'ALL' if len(m[l]) == len(IMAGES) else ','.join(m[l])
        f.write(f'{l}\t[{who}]\n')
print(open(os.path.join(OUT, 'DIFF.txt')).read())
