#!/usr/bin/python3 -I
# Compare the results of every scenario between the 1.9 side and the 1.10 side.
# usage: cmp-all.py <res-dir> [name-prefix ...]  -> writes <res-dir>/cmp/<scenario>.diff and prints a summary
# Normalisation (and nothing else):
#   * interface index in "notify" payloads and handler messages: 24.10 "K" == 25.12 "%02d" % (K+1)
#   * handler JSON argument: keys that 25.12 netifd adds are listed separately, not counted as differences
#   * handler pid in netifd.log lines
import sys, os, json, re, difflib, glob, collections
RES = sys.argv[1]
pref = sys.argv[2:]
A = os.path.join(RES, '19'); B = os.path.join(RES, '110')
OUT = os.path.join(RES, 'cmp'); os.makedirs(OUT, exist_ok=True)

def rd(p):
    try:
        return open(p, errors='replace').read()
    except OSError:
        return None

def idx19(m):
    return '"interface": "%02d"' % (int(m.group(1)) + 1)

def norm_cmds(t, side):
    if t is None: return None
    if side == 19:
        t = re.sub(r'"interface": "(\d+)"', idx19, t)
    return t

def handler_msgs(t, side):
    if t is None: return None
    out = []
    for l in t.split('\n'):
        m = re.match(r'^(\S+) \(\d+\): (.*)$', l)
        if m:
            s = m.group(2)
            if side == 19:
                s = re.sub(r'^(wifi-iface )(\d+)( )', lambda k: '%s%02d%s' % (k.group(1), int(k.group(2)) + 1, k.group(3)), s)
                s = re.sub(r'^(Interface )(\d+)( setup failed)', lambda k: '%s%02d%s' % (k.group(1), int(k.group(2)) + 1, k.group(3)), s)
            out.append(m.group(1) + ': ' + s)
    return '\n'.join(out) + '\n'

ADDED_DEV = {'type'}
ADDED_IF = {'name', 'device', 'radios'}

def norm_handler_args(t, side):
    """one line per handler call: script op radio json"""
    if t is None: return None, []
    lines = []; notes = []
    for l in t.strip('\n').split('\n'):
        if not l: continue
        parts = l.split(' ', 3)
        if len(parts) < 4:
            lines.append(l); continue
        try:
            j = json.loads(parts[3])
        except Exception:
            lines.append(l); continue
        if side == 110:
            for k in list(j.get('config', {})):
                if k in ADDED_DEV:
                    notes.append('110 adds device config key %s=%r' % (k, j['config'].pop(k)))
            if j.get('data') == {}:
                j.pop('data'); notes.append('110 adds empty data object')
        ifs = j.get('interfaces', {})
        new = {}
        for k, v in ifs.items():
            if side == 19:
                k2 = '%02d' % (int(k) + 1)
            else:
                k2 = k
                for kk in list(v.get('config', {})):
                    if kk in ADDED_IF:
                        notes.append('110 adds iface config key %s' % kk); v['config'].pop(kk)
                if 'name' in v:
                    notes.append('110 adds interface key name (section name)'); v.pop('name')
            new[k2] = v
        if ifs: j['interfaces'] = new
        lines.append(' '.join(parts[:3]) + ' ' + json.dumps(j, sort_keys=True, indent=1))
    return '\n'.join(lines) + '\n', sorted(set(notes))

def norm_status(t, side):
    if t is None: return None
    try:
        j = json.loads(t)
    except Exception:
        return t
    return json.dumps(j, sort_keys=True, indent=1) + '\n'

def udiff(a, b, name):
    if a == b: return ''
    a = (a or '<MISSING>\n'); b = (b or '<MISSING>\n')
    return ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), '19/' + name, '110/' + name, n=1))

def files(d, sub):
    r = {}
    base = os.path.join(d, sub)
    for root, _, fs in os.walk(base):
        for f in fs:
            p = os.path.join(root, f)
            r[os.path.relpath(p, d)] = rd(p)
    return r

names = sorted(set(os.listdir(A)) | set(os.listdir(B)))
names = [n for n in names if os.path.isdir(os.path.join(A, n)) or os.path.isdir(os.path.join(B, n))]
if pref:
    names = [n for n in names if any(n.startswith(p) for p in pref)]
summary = collections.OrderedDict()
cats = collections.Counter()
for n in names:
    a = os.path.join(A, n); b = os.path.join(B, n)
    d = []
    kinds = []
    def chk(kind, x, y, name):
        u = udiff(x, y, name)
        if u:
            d.append(u); kinds.append(kind)
    chk('cmds', norm_cmds(rd(a + '/cmds.log'), 19), norm_cmds(rd(b + '/cmds.log'), 110), 'cmds.log')
    ha, _ = norm_handler_args(rd(a + '/handler-args.log'), 19)
    hb, notes = norm_handler_args(rd(b + '/handler-args.log'), 110)
    chk('args', ha, hb, 'handler-args.log')
    chk('msgs', handler_msgs(rd(a + '/netifd.log'), 19), handler_msgs(rd(b + '/netifd.log'), 110), 'netifd.log(handler messages)')
    fa = {}; fb = {}
    for sub in ('out', 'varrun'):
        fa.update(files(a, sub)); fb.update(files(b, sub))
    for f in sorted(set(fa) | set(fb)):
        chk('conf', fa.get(f), fb.get(f), f)
    for f in sorted(set(glob.glob(a + '/modules.d-*')) | set(x.replace(B, A) for x in glob.glob(b + '/modules.d-*'))):
        chk('modparams', rd(f), rd(f.replace(A, B)), os.path.basename(f))
    chk('ucistate', rd(a + '/uci-state.txt'), rd(b + '/uci-state.txt'), 'uci-state.txt')
    chk('mesh11sd', rd(a + '/mesh11sd-setup.txt'), rd(b + '/mesh11sd-setup.txt'), 'mesh11sd-setup.txt')
    for f in sorted(set(os.path.basename(x) for x in glob.glob(a + '/action.*.out') + glob.glob(b + '/action.*.out'))):
        chk('action', rd(a + '/' + f), rd(b + '/' + f), f)
    # status: compared separately (known additive keys) -> own category
    sd = []
    for f in sorted(set(os.path.basename(x) for x in glob.glob(a + '/status.*.json') + glob.glob(b + '/status.*.json'))):
        u = udiff(norm_status(rd(a + '/' + f), 19), norm_status(rd(b + '/' + f), 110), f)
        if u: sd.append(u)
    open(os.path.join(OUT, n + '.diff'), 'w').write(''.join(d))
    open(os.path.join(OUT, n + '.status.diff'), 'w').write(''.join(sd))
    open(os.path.join(OUT, n + '.notes'), 'w').write('\n'.join(notes) + '\n')
    summary[n] = kinds
    for k in set(kinds): cats[k] += 1
same = [n for n, k in summary.items() if not k]
print('scenarios compared: %d   identical (after normalisation): %d   different: %d' % (len(summary), len(same), len(summary) - len(same)))
print('by kind:', dict(cats))
with open(os.path.join(OUT, 'SUMMARY.txt'), 'w') as f:
    for n, k in summary.items():
        f.write('%s\t%s\n' % (n, ','.join(sorted(set(k))) if k else 'SAME'))
for n, k in summary.items():
    if k: print('DIFF', n, ','.join(sorted(set(k))))
