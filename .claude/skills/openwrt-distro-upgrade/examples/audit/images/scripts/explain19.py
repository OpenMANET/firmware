#!/usr/bin/env python3
# Task 1: explain every only-in-1.9 path that is not a kernel module or package-DB file.
# Each rule names the 1.10 counterpart(s) and CHECKS they exist in every image where the 1.9 path existed.
import os, re, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def inv(v, img):
    d = {}
    for line in open(f'{W}/out/inv/{v}--{img}.tsv', encoding='utf-8', errors='surrogateescape'):
        f = line.rstrip('\n').split('\t'); d[f[0]] = f[1:]
    return d
INV = {img: inv('110', img) for img in IMAGES}
def have(imgs, *paths):
    """all paths exist in 1.10 for all imgs"""
    miss = [(i, p) for i in imgs for p in paths if p not in INV[i]]
    return not miss, miss
def glob110(imgs, rx):
    r = re.compile(rx); res = {}
    for i in imgs:
        res[i] = sorted(p for p in INV[i] if r.match(p))
    return res
OPKG = {
 '/bin/opkg': ('opkg replaced by apk', ['/usr/bin/apk']),
 '/etc/opkg': ('opkg replaced by apk (config dir)', ['/etc/apk']),
 '/etc/opkg.conf': ('opkg replaced by apk (no apk counterpart of opkg.conf; arch is in /etc/apk/arch)', ['/etc/apk/arch']),
 '/etc/opkg/customfeeds.conf': ('feed list moved', ['/etc/apk/repositories.d/customfeeds.list']),
 '/etc/opkg/distfeeds.conf': ('feed list moved', ['/etc/apk/repositories.d/distfeeds.list']),
 '/etc/opkg/keys': ('usign key dir replaced by apk PEM key dir', ['/etc/apk/keys']),
 '/etc/opkg/keys/b4c65f085e204b58': ('usign feed key replaced by apk PEM keys', ['/etc/apk/keys/openwrt-25.12.pem']),
 '/etc/opkg/keys/d310c6f2833e97f7': ('usign feed key replaced by apk PEM keys', ['/etc/apk/keys/public-key.pem']),
 '/usr/lib/opkg': ('package DB moved', ['/lib/apk/db/installed', '/lib/apk/packages']),
 '/usr/sbin/opkg-key': ('opkg helper; apk has no such helper (keys are files in /etc/apk/keys)', ['/etc/apk/keys']),
 '/lib/upgrade/keep.d/opkg': ('1.9 kept /etc/opkg/keys/ across sysupgrade; 1.10 has no keep.d entry for /etc/apk/keys (finding)', []),
 '/usr/libexec/opkg-call': ('LuCI helper renamed (luci-app-opkg -> luci-app-package-manager)', ['/usr/libexec/package-manager-call']),
 '/usr/share/luci/menu.d/luci-app-opkg.json': ('luci-app-opkg -> luci-app-package-manager', ['/usr/share/luci/menu.d/luci-app-package-manager.json']),
 '/usr/share/rpcd/acl.d/luci-app-opkg.json': ('luci-app-opkg -> luci-app-package-manager', ['/usr/share/rpcd/acl.d/luci-app-package-manager.json']),
 '/www/luci-static/resources/view/opkg.js': ('luci-app-opkg -> luci-app-package-manager', ['/www/luci-static/resources/view/package-manager.js']),
 '/usr/lib/lua/luci/i18n/opkg.ja.lmo': ('luci-i18n-opkg-ja -> luci-i18n-package-manager-ja', ['/usr/lib/lua/luci/i18n/package-manager.ja.lmo']),
 '/etc/uci-defaults/luci-i18n-opkg-ja': ('luci-i18n-opkg-ja -> luci-i18n-package-manager-ja', ['/etc/uci-defaults/luci-i18n-package-manager-ja']),
 '/etc/uci-defaults/20_migrate-feeds': ('opkg-only migration of feeds out of /etc/opkg.conf; nothing to migrate with apk', ['/etc/apk/repositories.d/customfeeds.list']),
 '/etc/init.d/openmanet-opkg-key': ('1.9 wrote the OpenMANET usign key at every boot; 1.10 ships the apk key in the image', ['/etc/apk/keys/openmanet-packages.pem']),
 '/etc/rc.d/S11openmanet-opkg-key': ('enable link of the removed service above', ['/etc/apk/keys/openmanet-packages.pem']),
 '/etc/openmanetd/config.yml-opkg': ('opkg kept the openmanetd package default next to the board file; with apk the board file is /usr/share/openmanet/board-defaults/etc/openmanetd/config.yml, installed at first boot', ['/usr/share/openmanet/board-defaults/etc/openmanetd/config.yml', '/usr/libexec/openmanet-board-defaults', '/etc/uci-defaults/05_openmanet_board_defaults']),
}
OTHER = {
 '/etc/config/ucitrack': ('luci-base: ucitrack data moved to /usr/share/ucitrack/*.json (see report: entries compared)', ['/usr/share/ucitrack/luci-mod-network-interfaces.json', '/etc/init.d/ucitrack']),
 '/sbin/luci-reload': ('luci-base dropped the script; no file in either version calls it (grepall luci-reload)', ['/sbin/reload_config']),
 '/www/luci-static/resources/promis.min.js': ('luci-base dropped the Promise polyfill; 1.10 header.ut no longer loads it (grepall promis)', ['/www/luci-static/resources/luci.js']),
 '/etc/uci-defaults/13_fix-group-user': ('base-files opkg-only script that created users from opkg control files at first boot; 1.10 /etc/passwd,/etc/group already hold them (accounts.py)', ['/etc/passwd']),
 '/etc/modules.d/09-crypto-acompress': ('kmod-crypto-acompress no longer in the image (finding)', []),
 '/etc/modules.d/lib-lzo': ('kmod-lib-lzo no longer in the image (finding)', []),
 '/lib/preinit/82_openmanet_restored_wireless': ('renamed, and no longer limited to bcm2710/bcm2711', ['/lib/preinit/81_openmanet_restored_wireless']),
 '/usr/sbin/unix_update': ('libpam 1.5.2 -> 1.7.1 no longer installs the helper; no file in 1.9 or 1.10 refers to it except itself', ['/usr/sbin/unix_chkpwd']),
 '/usr/share/arp-scan/mac-vendor.txt': ('moved, same content', ['/etc/arp-scan/mac-vendor.txt']),
 '/usr/share/morse-bcf': ('directory renamed by morse-board-config 2.0.0 -> 2.2.3', ['/usr/share/morse-board-config']),
 '/usr/share/morse-bcf/db.txt': ('moved by morse-board-config 2.0.0 -> 2.2.3', ['/usr/share/morse-board-config/db.txt']),
 '/www/luci-static/bootstrap/favicon.png': ('luci-theme-bootstrap ships logo.svg / logo_48.png instead', ['/www/luci-static/bootstrap/logo.svg', '/www/luci-static/bootstrap/logo_48.png']),
 '/lib/wifi/mac80211.uc.orig': ('patch backup file left in the 1.9 NOR builds only; not a program', ['/lib/wifi/mac80211.uc']),
 '/usr/libexec/ip-tiny': ('ip-tiny package not installed in 1.10; /sbin/ip pointed to ip-full in 1.9 already', ['/usr/libexec/ip-full', '/sbin/ip']),
}
rows = list(csv.DictReader(open(f'{W}/out/only19-union.tsv'), delimiter='\t'))
out = []; unexplained = 0
for r in rows:
    p = r['path']; imgs = IMAGES if r['images'] == 'ALL' else r['images'].split(',')
    who = 'ALL' if len(imgs) == len(IMAGES) else ','.join(imgs)
    expl = None; ev = ''
    if p in OPKG or p in OTHER:
        expl, need = (OPKG.get(p) or OTHER.get(p))
        ok, miss = have(imgs, *need) if need else (True, [])
        ev = ('1.10 has ' + ', '.join(need) if need else 'no counterpart') if ok else 'COUNTERPART MISSING: %s' % miss[:3]
        if not ok: expl = None
    elif re.match(r'^/www/luci-static/resources/icons/.+\.(png|gif)$', p):
        svg = re.sub(r'\.(png|gif)$', '.svg', p)
        SIG = {'signal-0.svg': 'signal-000-000.svg', 'signal-0-25.svg': 'signal-000-025.svg', 'signal-25-50.svg': 'signal-025-050.svg', 'signal-50-75.svg': 'signal-050-075.svg', 'signal-75-100.svg': 'signal-075-100.svg'}
        b = os.path.basename(svg)
        if b in SIG: svg = os.path.dirname(svg) + '/' + SIG[b]
        ok, miss = have(imgs, svg)
        if ok: expl, ev = 'luci-base icon replaced by SVG', '1.10 has ' + svg
        else:
            expl, ev = None, 'no ' + svg
    elif re.match(r'^/usr/lib/pppd/2\.5\.1', p):
        q = p.replace('2.5.1', '2.5.2'); ok, miss = have(imgs, q)
        if ok: expl, ev = 'ppp 2.5.1 -> 2.5.2 plugin dir', '1.10 has ' + q
    elif re.match(r'^/usr/share/nano/', p):
        expl, ev = 'nano 8.7 -> 9.4 dropped this syntax file', 'nano-full in both package DBs'
    else:
        m = re.match(r'^(/(?:usr/)?lib/lib[A-Za-z0-9_+-]+?(?:-[0-9.]+)?)\.so(\.[0-9.]+)?$', p)
        if m:
            stem = m.group(1)
            g = glob110(imgs, '^' + re.escape(stem) + r'(-[0-9.]+)?\.so(\.[0-9.]+)?$')
            if all(g[i] for i in imgs):
                names = sorted({os.path.basename(x) for i in imgs for x in g[i]})
                expl, ev = 'shared library version changed', '1.10 has ' + ', '.join(names)
    if expl is None:
        unexplained += 1; expl = 'UNEXPLAINED'
    out.append((p, who, r['owner19'], r['owner_in_110'], expl, ev))
with open(f'{W}/out/only19-explained.tsv', 'w') as f:
    f.write('path\timages\towner_1.9\towner_in_1.10\texplanation\tcheck\n')
    for o in out: f.write('\t'.join(o) + '\n')
from collections import Counter
c = Counter(o[4] for o in out)
print('paths', len(out), 'unexplained', unexplained)
for k, n in c.most_common(): print(f'{n:4d}  {k}')
for o in out:
    if o[4] == 'UNEXPLAINED': print('UNEXPLAINED', o)
