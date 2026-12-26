#!/usr/bin/env python3
# usage: python3 -I t2_keeplist.py <image root>
# Emulates 1.9 /sbin/sysupgrade build_list_of_backup_config_files (lines 135-175) + add_luci_conffiles
# against an unpacked image root (= the state of the read-only ROM; files created at run time are not there).
# Output: one line per kept path: <path>\t<reason>
import sys, os, glob, hashlib, re
root = sys.argv[1].rstrip('/')
out = {}
def add(p, why):
    out.setdefault(p, []).append(why)
# list_static_conffiles: find $(sed -ne '/^[[:space:]]*$/d; /^#/d; p' /etc/sysupgrade.conf /lib/upgrade/keep.d/*) \( -type f -o -type l \)
srcs = [root + '/etc/sysupgrade.conf'] + sorted(glob.glob(root + '/lib/upgrade/keep.d/*'))
for s in srcs:
    for line in open(s):
        line = line.rstrip('\n')
        if re.match(r'^\s*$', line) or line.startswith('#'): continue
        for word in line.split():
            for g in (glob.glob(root + word) or [root + word]):
                rel = g[len(root):]
                why = os.path.relpath(s, root)
                if os.path.islink(g) or os.path.isfile(g):
                    add(rel, why)
                elif os.path.isdir(g):
                    for dp, dn, fn in os.walk(g):
                        for f in fn:
                            add(os.path.join(dp, f)[len(root):], why + ' (' + word + ')')
                else:
                    add(rel + '   [not present in ROM]', why)
# list_changed_conffiles from /usr/lib/opkg/status
st = root + '/usr/lib/opkg/status'
conf = []
if os.path.exists(st):
    pkg = None; inconf = False
    for line in open(st):
        if line.startswith('Package:'): pkg = line.split()[1]
        if line.startswith('Conffiles:'): inconf = True; continue
        if not line.startswith(' '): inconf = False; continue
        if inconf:
            f, cs = line.split()
            conf.append((pkg, f, cs))
else:
    for f in sorted(glob.glob(root + '/lib/apk/packages/*.conffiles_static')):
        for line in open(f):
            if line.strip():
                p, cs = line.split()
                conf.append((os.path.basename(f).replace('.conffiles_static', ''), p, cs))
for pkg, f, cs in conf:
    p = root + f
    if not os.path.exists(p):
        continue
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if h != cs:
        add(f, 'conffile of %s, already differs from its recorded checksum in the ROM' % pkg)
for f in ('/etc/uhttpd.key', '/etc/uhttpd.crt'):
    if os.path.isfile(root + f): add(f, 'add_luci_conffiles')
for p in sorted(out): print(p + '\t' + '; '.join(sorted(set(out[p]))))
print('# conffiles listed in package db: %d' % len(conf), file=sys.stderr)
open(os.environ.get('CONFOUT', '/dev/null'), 'w').write(''.join('%s\t%s\t%s\n' % c for c in conf))
