#!/usr/bin/env python3
# usage: python3 -I overlap.py <build tree> <ver> <pkgsets dir>
# Packages (binary names) that more than one source (base tree or a feed) defines,
# from the tree's feed index files and tmp/.packageinfo, plus which source dir is
# linked under package/feeds/ and which origin the images really contain.
import os, sys, re, collections
tree, ver, psets = sys.argv[1:4]
def parse(path):
    r = collections.defaultdict(set)   # pkg name -> set of source dirs
    src = None
    for line in open(path, errors='replace'):
        if line.startswith('Source-Makefile: '):
            src = os.path.dirname(line.split(': ', 1)[1].strip())
        elif line.startswith('Package: ') and src:
            r[line[9:].strip()].add(src)
    return r
defs = collections.defaultdict(set)     # name -> {(feed, srcdir)}
for fn in sorted(os.listdir(os.path.join(tree, 'feeds'))):
    if fn.endswith('.index'):
        feed = fn[:-6]
        for name, srcs in parse(os.path.join(tree, 'feeds', fn)).items():
            for s in srcs:
                defs[name].add((feed, s))
# base: tmp/.packageinfo entries whose source is package/<not feeds>
for name, srcs in parse(os.path.join(tree, 'tmp/.packageinfo')).items():
    for s in srcs:
        if not s.startswith('package/feeds/'):
            defs[name].add(('base', s))
# which feed dir is linked for each source package dir name
linked = {}
pf = os.path.join(tree, 'package/feeds')
for feed in sorted(os.listdir(pf)):
    for d in os.listdir(os.path.join(pf, feed)):
        p = os.path.join(pf, feed, d)
        linked.setdefault(d, []).append((feed, os.readlink(p) if os.path.islink(p) else '?'))
# image origins
orig = collections.defaultdict(set)
for fn in os.listdir(psets):
    if fn.startswith(ver + '-') and fn.endswith('.tsv'):
        for line in open(os.path.join(psets, fn)):
            f = line.rstrip('\n').split('\t')
            orig[f[0]].add(f[2])
multi = {n: s for n, s in defs.items() if len({f for f, _ in s}) > 1}
om = {n: s for n, s in multi.items() if any(f == 'openmanet' for f, _ in s)}
print(f'{ver}: names defined by more than one source: {len(multi)}; involving openmanet feed: {len(om)}')
bysrc = collections.defaultdict(list)
for n, s in sorted(om.items()):
    key = tuple(sorted(f'{f}:{d}' for f, d in s))
    bysrc[key].append(n)
for key, names in sorted(bysrc.items()):
    dirs = {k.split(':', 1)[1].rsplit('/', 1)[-1] for k in key}
    lk = {d: linked.get(d) for d in sorted(dirs)}
    inimg = sorted({o for n in names for o in orig.get(n, ())})
    print('SOURCES', ' | '.join(key))
    print('   names:', ' '.join(names[:12]), ('... (%d)' % len(names)) if len(names) > 12 else '')
    print('   linked under package/feeds:', lk)
    print('   origin in images:', inimg if inimg else 'not installed in any image')
other = sorted(n for n in multi if n not in om)
print('other multi-source names (no openmanet):', len(other))
bys2 = collections.defaultdict(list)
for n in other:
    bys2[tuple(sorted(f'{f}:{d}' for f, d in multi[n]))].append(n)
for key, names in sorted(bys2.items()):
    inimg = sorted({o for n in names for o in orig.get(n, ())})
    print('SOURCES', ' | '.join(key), '; names:', ' '.join(names[:6]), '; origin in images:', inimg if inimg else '-')
