import sys, os, re, subprocess, filecmp
fw, up = sys.argv[1], sys.argv[2]
def ver(mk):
    t = open(mk, errors='replace').read()
    d = {}
    for k in ('PKG_VERSION', 'PKG_RELEASE', 'PKG_SOURCE_DATE', 'PKG_SOURCE_VERSION'):
        m = re.search(r'^%s\s*:?=\s*(.*)$' % k, t, re.M)
        d[k] = m.group(1).strip() if m else ''
    return d
def differs(a, b):
    c = filecmp.dircmp(a, b)
    if c.left_only or c.right_only or c.diff_files or c.funny_files: return True
    return any(differs(os.path.join(a, s), os.path.join(b, s)) for s in c.common_dirs)
n = 0
for root, dirs, files in os.walk(fw + '/package'):
    if 'Makefile' in files and re.search(r'^PKG_NAME|include \$\(INCLUDE_DIR\)/package.mk|kernel.mk', open(root + '/Makefile', errors='replace').read(), re.M):
        rel = os.path.relpath(root, fw)
        u = os.path.join(up, rel)
        dirs[:] = []
        if not os.path.isdir(u):
            continue
        if differs(root, u):
            a, b = ver(root + '/Makefile'), ver(u + '/Makefile')
            n += 1
            print('%-45s fw %s-r%s %s | up %s-r%s %s %s' % (rel, a['PKG_VERSION'], a['PKG_RELEASE'], a['PKG_SOURCE_DATE'], b['PKG_VERSION'], b['PKG_RELEASE'], b['PKG_SOURCE_DATE'], '' if (a != b) else '<== same version, different content'))
print('differing package dirs:', n)
