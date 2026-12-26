import os, re, sys
def scan(root):
    out = {}
    for d, dirs, files in os.walk(root):
        if '.git' in dirs: dirs.remove('.git')
        if 'Makefile' in files:
            p = os.path.join(d, 'Makefile')
            try: s = open(p, encoding='utf-8', errors='replace').read()
            except Exception: continue
            if 'BuildPackage' not in s and 'luci.mk' not in s and 'KernelPackage' not in s: continue
            v = {}
            for k in ('PKG_NAME', 'PKG_VERSION', 'PKG_RELEASE', 'PKG_SOURCE_DATE', 'PKG_SOURCE_VERSION'):
                m = re.search(r'^' + k + r'\s*:?=\s*(.*)$', s, re.M)
                v[k] = m.group(1).strip() if m else ''
            name = v['PKG_NAME'] or os.path.basename(d)
            out.setdefault(name, []).append((os.path.relpath(d, root), v))
            dirs[:] = [x for x in dirs if x not in ('files', 'patches', 'src')]
    return out
om = scan(sys.argv[1])
ups = {}
for r in sys.argv[2:]:
    for n, lst in scan(r).items():
        for rel, v in lst: ups.setdefault(n, []).append((os.path.basename(r.rstrip('/')) + ':' + rel, v))
def ver(v):
    base = v['PKG_VERSION'] or (v['PKG_SOURCE_DATE'] + '~' + v['PKG_SOURCE_VERSION'][:8])
    return base + '-r' + (v['PKG_RELEASE'] or '?')
for n in sorted(om):
    if n in ups:
        for rel, v in om[n]:
            for urel, uv in ups[n]:
                print('%-28s OpenMANET %-22s %-34s | %-44s %s' % (n, rel, ver(v), urel, ver(uv)))
