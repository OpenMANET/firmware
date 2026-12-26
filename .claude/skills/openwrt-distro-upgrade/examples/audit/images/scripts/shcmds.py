#!/usr/bin/env python3
"""Task 4b: for every shell script of every image (both versions) extract the words in command position and check
that each resolves: shell keyword / ash builtin / function defined in an image shell file / file reachable through
PATH (incl. busybox applet links) / existing absolute path.
-> out/sh/<ver>--<image>.unresolved.tsv, out/sh/<ver>--<image>.files.txt, out/sh/UNION-<ver>.tsv, out/sh/DIFF.txt"""
import os, sys, re, collections, posixpath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from shparse import parse, KEYWORDS
os.makedirs(W + '/out/sh', exist_ok=True)
BUILTINS = set('. : [ [[ alias bg break cd chdir command continue echo eval exec exit export false fg getopts hash history jobs kill let local printf pwd read readonly return set shift source test times trap true type ulimit umask unalias unset wait'.split())
PATH = ['/usr/sbin', '/usr/bin', '/sbin', '/bin']
SH_DIRS = re.compile(r'^/(lib/functions/|lib/preinit/|lib/upgrade/|etc/hotplug\.d/|etc/hotplug-preinit\.d/|lib/netifd/|lib/network/|lib/wifi/|etc/profile\.d/|etc/rc\.button/|etc/uci-defaults/|etc/board\.d/|etc/init\.d/|usr/share/libubox/|lib/config/|etc/ppp/|usr/libexec/|etc/rc\.d/|lib/functions\.sh$|etc/profile$|etc/shinit$|etc/rc\.local$|etc/rc\.common$|etc/diag\.sh$|etc/preinit$|etc/sysupgrade\.conf$|lib/[^/]+\.sh$|sbin/|usr/sbin/|usr/bin/|bin/|etc/udhcpc|usr/share/udhcpc/|usr/lib/[^/]+/[^/]+\.sh$|etc/dnsmasq)')
NOT_SH = re.compile(r'\.(uc|ut|json|js|lua|conf|txt|htm|html|css|py|pem|yml|yaml|md|list|control|db|ids|awk|sed|hex|bcf|cfg|ini|xml|svg)$')
SKIP = re.compile(r'^/(usr/lib/opkg/|lib/apk/)')
def load_inv(v, img):
    d = {}
    for line in open('%s/out/inv/%s--%s.tsv' % (W, v, img), encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t')
        d[f[0]] = f[1:]
    return d
def resolve(inv, p, depth=0):
    if depth > 20: return None
    parts = [x for x in p.split('/') if x]
    cur = ''
    for i, part in enumerate(parts):
        if part == '.': continue
        if part == '..':
            cur = posixpath.dirname(cur); continue
        nxt = cur + '/' + part
        e = inv.get(nxt)
        if e is None: return None
        if e[0] == 'l':
            tgt = e[5]
            if not tgt.startswith('/'): tgt = posixpath.normpath(cur + '/' + tgt)
            rest = '/'.join(parts[i + 1:])
            return resolve(inv, tgt + ('/' + rest if rest else ''), depth + 1)
        cur = nxt
    return cur or '/'
def is_shell(p, e, head):
    if e[0] != 'f': return False
    k = e[4]
    if SKIP.match(p): return False
    if k.startswith('script:'):
        it = k[7:].split()
        if not it: return False
        b = posixpath.basename(it[0])
        if b in ('sh', 'ash', 'bash', 'dash'): return True
        if b == 'env' and len(it) > 1 and it[1] in ('sh', 'ash', 'bash'): return True
        return False
    if k != 'text': return False
    if NOT_SH.search(p): return False
    if p.endswith('.sh'): return True
    if SH_DIRS.match(p):
        # heuristic: looks like shell
        return bool(re.search(r'(^|\n)\s*(\.|\[|if|case|for|local|export|[A-Za-z_][A-Za-z0-9_]*\(\)|[A-Za-z_][A-Za-z0-9_]*=)', head))
    return False
def run(v, img):
    inv = load_inv(v, img); r = root(v, img)
    pathcmds = set()
    for d in PATH:
        for p, e in inv.items():
            if posixpath.dirname(p) == d and e[0] in 'fl' and resolve(inv, p): pathcmds.add(posixpath.basename(p))
    files = {}
    for p, e in inv.items():
        if e[0] != 'f' or not (e[4] == 'text' or e[4].startswith('script:')): continue
        try: txt = open(r + p, encoding='utf-8', errors='replace').read()
        except Exception: continue
        if is_shell(p, e, txt[:4000]): files[p] = txt
    parsed = {}; allfuncs = collections.defaultdict(list)
    for p, txt in files.items():
        c, f, s = parse(txt)
        parsed[p] = (c, f, s)
        for fn in f: allfuncs[fn].append(p)
    unres = []
    for p in sorted(parsed):
        c, f, s = parsed[p]
        for line, w, via in c:
            if w in KEYWORDS or w in BUILTINS: continue
            if not w or w[0] in '-=' : continue
            if re.search(r'[$`*?\[\]{}"\'\\]', w): continue          # dynamic
            if w.startswith('/'):
                if re.match(r'^/(tmp|var|proc|sys|dev|mnt|overlay|rom)(/|$)', w): continue
                if resolve(inv, w): continue
                unres.append((p, line, w, via or '', 'ABS-PATH-MISSING')); continue
            if w.startswith('./') or w.startswith('../') or '/' in w: continue
            if w in f: continue
            if w in pathcmds: continue
            if w in allfuncs:
                continue
            if re.match(r'^[0-9]+$', w): continue
            unres.append((p, line, w, via or '', 'NOT-FOUND'))
    with open('%s/out/sh/%s--%s.unresolved.tsv' % (W, v, img), 'w') as fo:
        for u in unres: fo.write('\t'.join(str(x) for x in u) + '\n')
    with open('%s/out/sh/%s--%s.files.txt' % (W, v, img), 'w') as fo:
        for p in sorted(files): fo.write('%s\t%d cmds\t%d funcs\n' % (p, len(parsed[p][0]), len(parsed[p][1])))
    ncmd = sum(len(parsed[p][0]) for p in parsed)
    print('%s %s: shell files %d, command words %d, functions %d, PATH commands %d, unresolved %d (distinct words %d)' % (v, img, len(files), ncmd, len(allfuncs), len(pathcmds), len(unres), len(set(u[2] for u in unres))))
    return unres, files
res = {}
for v in VERS:
    union = collections.OrderedDict()
    for img in IMAGES:
        u, files = run(v, img)
        res[(v, img)] = (u, files)
        for (p, line, w, via, why) in u:
            union.setdefault((p, w, why), {'imgs': [], 'lines': set()})
            if img not in union[(p, w, why)]['imgs']: union[(p, w, why)]['imgs'].append(img)
            union[(p, w, why)]['lines'].add(line)
    with open('%s/out/sh/UNION-%s.tsv' % (W, v), 'w') as fo:
        for (p, w, why), d in sorted(union.items()):
            fo.write('%s\t%s\t%s\t%s\t%s\n' % (p, w, why, ','.join(str(x) for x in sorted(d['lines'])), 'ALL' if len(d['imgs']) == len(IMAGES) else ','.join(d['imgs'])))
    res[v] = union
a = set(res['19']); b = set(res['110'])
with open(W + '/out/sh/DIFF.txt', 'w') as fo:
    fo.write('##### unresolved only in 1.10 (file, word)\n')
    for k in sorted(b - a):
        d = res['110'][k]
        fo.write('%s\t%s\t%s\tlines %s\t[%s]\n' % (k[0], k[1], k[2], ','.join(str(x) for x in sorted(d['lines'])), 'ALL' if len(d['imgs']) == len(IMAGES) else ','.join(d['imgs'])))
    fo.write('\n##### unresolved only in 1.9\n')
    for k in sorted(a - b):
        d = res['19'][k]
        fo.write('%s\t%s\t%s\tlines %s\t[%s]\n' % (k[0], k[1], k[2], ','.join(str(x) for x in sorted(d['lines'])), 'ALL' if len(d['imgs']) == len(IMAGES) else ','.join(d['imgs'])))
    fo.write('\n##### unresolved in both\n')
    for k in sorted(a & b):
        d = res['110'][k]
        fo.write('%s\t%s\t%s\tlines %s\t[%s]\n' % (k[0], k[1], k[2], ','.join(str(x) for x in sorted(d['lines'])), 'ALL' if len(d['imgs']) == len(IMAGES) else ','.join(d['imgs'])))
