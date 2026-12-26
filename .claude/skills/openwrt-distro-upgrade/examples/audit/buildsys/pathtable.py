# Usage: python3 -I pathtable.py pathacct-raw.tsv > path-accounting.md
# Turns the raw comparison (pathacct.py) into the report table. Verdict text comes from the
# rules and notes below; every note refers to a check listed in report.md.
import sys, os
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1])]
BOARDS = ['ekh-bcm2710', 'ekh-bcm2711', 'raven', 'venice', 'halowlink2', 'ht-hd01-v2']
EXTRA_USERS = {  # which boards link each common_extras fragment (boards110.full; identical in 1.9)
 'camera': 'ekh-bcm2710, ekh-bcm2711, raven', 'cameraapp': 'ekh-bcm2711, raven', 'dppqrcode': 'ekh-bcm2711',
 'languages': 'ekh-bcm2710, ekh-bcm2711', 'morseguide': 'ekh-bcm2710, ekh-bcm2711, venice',
 'prplmesh': 'ekh-bcm2710, ekh-bcm2711, venice', 'rangetest': 'ekh-bcm2710, ekh-bcm2711, venice',
 'spi': 'ekh-bcm2710, ekh-bcm2711', 'usb': 'ekh-bcm2710, ekh-bcm2711', 'utils': 'ekh-bcm2710, ekh-bcm2711, raven, venice',
 'video': 'ekh-bcm2710, ekh-bcm2711', 'wireshark': 'ekh-bcm2710, ekh-bcm2711',
 'dev': None, 'kitchensink': None, 'matter': None }
NOTE = {  # path -> (what changed 1.9 -> 1.10, proof pointer)
 'boards/common/general_diffconfig': 'VERSION_NUMBER 24.10 -> 25.12, VERSION_CODE 1.9.0 -> 1.10.0 (T1)',
 'boards/common/kitchensink_diffconfig': 'luci-lib-docker=m removed; package no longer in the luci feed (T1)',
 'boards/common/kmods_diffconfig': 'kmods gone or renamed in 25.12; typo fix for kmod-ip6tables (resolved =m in both) (T1)',
 'boards/common/morse_diffconfig': 'WLAN_VENDOR_MORSE=m removed; symbol absent from the resolved config in both versions (T1)',
 'boards/common/openmanet_diffconfig': 'luci-app-opkg -> luci-app-package-manager; two CFG80211_* kernel lines removed (absent from the resolved config in both) (T1, buildsys-08)',
 'boards/common_extras/kitchensink_diffconfig': 'renames as in common/kmods; +kmod-btusb/hci-uart =m',
 'boards/common_extras/languages_diffconfig': 'LUCI_LANG_en=y removed; symbol absent from the resolved config in both (T1)',
 'boards/common_extras/video_diffconfig': 'gst1-mod-videoconvert -> gst1-mod-videoconvertscale (the old name did not exist in the 1.9 feed either) (T1)',
 'boards/ekh-bcm2710/target_diffconfig': '+kmod-hci-uart=y +kmod-btusb=y (25.12 split of kmod-bluetooth; same .ko set in the images); kmod-dot11ah=n line removed (no effect in 1.9) (T1, T3)',
 'boards/ekh-bcm2711/target_diffconfig': '+kmod-hci-uart=y +kmod-btusb=y (25.12 split of kmod-bluetooth; same .ko set in the images); kmod-dot11ah=n line removed (no effect in 1.9) (T1, T3)',
 'boards/halowlink2/target_diffconfig': 'ip-tiny removed, apk-openssl instead of apk-mbedtls, squashfs block 256k -> 1024k, dead kernel-symbol lines removed (buildsys-02, buildsys-08)',
 'boards/ht-hd01-v2/target_diffconfig': 'ip-tiny removed; kmod-hwmon-pwmfan=n (25.12 needs PWM_SUPPORT) (buildsys-08, buildsys-13)',
 'boards/raven/target_diffconfig': 'comment only',
 'boards/venice/target_diffconfig': 'VERSION_REPO override removed; ZRAM option renamed; typo fix and rename for the usb gadget kmods (=y in both); dead lines removed (buildsys-07, T1)',
}
PATCH = {  # basename -> (target, 1.9->1.10 change)
 '0001-bcm27xx-disable-generic-morse-reset.patch': ('feeds/morse morse-bundle (rpi reset script, PKG_RELEASE)', 'one context line (morse.sh -> morse-hostname.sh)'),
 '0002-APP-4789-collectd-Increase-buffer-size-for-HaLow-ass.patch': ('feeds/packages collectd patch 951', 'identical'),
 '004-APP-4789-collectd-Increase-buffer-size-for-HaLow-ass.patch': ('feeds/packages collectd patch 951', 'whitespace of the inner patch only (now the 0002 content)'),
 '0006-glib2-disable-implicit-libelf.patch': ('feeds/packages glib2 Makefile', 'hunk position only'),
 '0007-kernel-enable-broadcom-hci-uart.patch': ('package/kernel/linux/modules (BT HCI UART BCM)', 'retargeted other.mk -> bluetooth.mk (kmod-hci-uart); same KCONFIG lines; same kernel options and .ko set in the images'),
 '0001-kernel-add-support-for-HCIUART_BCM.patch': ('package/kernel/linux/modules (BT HCI UART BCM)', 'retargeted other.mk -> bluetooth.mk (kmod-hci-uart); same KCONFIG lines; same kernel options in the venice kernel config'),
 '0010-collectd-share-legacy-librrd-lock.patch': ('feeds/packages collectd patch 952', 'Makefile context only (collectd 5.12.0 -> 5.12.3)'),
 '0011-collectd-publish-config-atomically.patch': ('feeds/packages collectd init', 'Makefile context only'),
 '0001-wifi-scripts-skip-morse-halow-devices-in-mac80211.patch': ('package/network/config/wifi-scripts mac80211.uc', 'hunk line numbers only'),
 '0003-imx-cortexa53-add-TIS-TPM-support.patch': ('target/linux/imx/cortexa53/config-default (TPM)', 'hunk line numbers only; TCG_* options equal in both kernel configs'),
 '0001-add_videoparser_plugin_bad.patch': ('feeds/packages gst1-plugins-bad Makefile', None),
 '0003-iperf3_3_19_1.patch': ('feeds/packages iperf3 3.17.1 -> 3.19.1', None),
 '0005-golang-Fix-host-build-compatibility-with-GCC-15.patch': ('feeds/packages golang Makefile', None),
 '0008-glib2-disable-implicit-sysprof.patch': ('feeds/packages glib2 Makefile', None),
 '0020-morse-feed-apk-valid-versions.patch': ('feeds/morse mm-board-config, morse-fw, morse-regdb Makefiles', None),
 '0021-morse-bundle-wireless-defaults-openwrt-25.12-template.patch': ('feeds/morse morse-bundle morse-wireless-defaults', None),
 '0022-morse-bundle-ttyd-defaults-without-ttyd.patch': ('feeds/morse morse-bundle 50-ttyd', None),
}
DROPPED = {
 '0001-add_videoparser_plugin_bad.patch': 'UPSTREAM-HAS-IT: packages feed pin has the same line (up-packages-110 gst1-plugins-bad/Makefile:434); also NOT-USED: no board selects gst1-mod-videoparsersbad in either version',
 '0003-iperf3_3_19_1.patch': 'UPSTREAM-HAS-IT: packages feed pin has iperf3 3.22 (up-packages-110 net/iperf3/Makefile:11); iperf3 is not selected on this board in either version',
 '0005-golang-Fix-host-build-compatibility-with-GCC-15.patch': 'NOT-USED (non-functional in 1.9): the 1.9 packages pin already had the line (up-packages-19 golang/Makefile:270), the patch was rejected in the 1.9 build (setup.log), and golang is built from the OpenMANET feed in both versions',
}
NEW110 = {
 '0006-glib2-disable-implicit-libelf.patch': 'NEW on this board (1.9 had it on the two ekh boards only): build determinism of glib2; glib2 is not in this board\'s image in either version (buildsys-15)',
 '0008-glib2-disable-implicit-sysprof.patch': 'NEW: build determinism of glib2 (1.9 rpi3 libglib had sysprof strings, rpi4 did not; 1.10 has none) (buildsys-15)',
 '0020-morse-feed-apk-valid-versions.patch': 'NEEDED-FOR APK: apk rejects versions that do not start with a digit (apk-3.0.5 src/version.c:144,149; src/apk_adb.c:197)',
 '0021-morse-bundle-wireless-defaults-openwrt-25.12-template.patch': 'NEEDED-FOR 1.9 parity: 25.12 mac80211.uc puts disabled=1 on the wifi-iface (fw110 mac80211.uc:121), 24.10 on the wifi-device (fw19 :107); result not functionally tested by me',
 '0022-morse-bundle-ttyd-defaults-without-ttyd.patch': 'NEEDED-FOR 1.9 parity on boards without ttyd: the new Morse 50-ttyd adds a uhttpd reverse proxy before touching ttyd (morse110 50-ttyd:19-22); the 1.9 one only touched ttyd (morse19 50-ttyd:5-8)',
}
GH = {
 '.github/FUNDING.yml': ('upstream funding file', 'deleted in both'),
 '.github/ISSUE_TEMPLATE/bug-report.yml': ('issue template', None),
 '.github/ISSUE_TEMPLATE/config.yml': ('issue template config', None),
 '.github/pull_request_template': ('PR template', None),
 '.github/workflows/build-firmware.yml': ('reusable board build workflow', 'usign key step -> APK key step (buildsys-06); rest identical'),
 '.github/workflows/build-pr-bcm2710.yml': ('PR build ekh-bcm2710', 'more path filters (patches/<board>, setup script)'),
 '.github/workflows/build-pr-bcm2711.yml': ('PR build ekh-bcm2711', 'more path filters'),
 '.github/workflows/build-pr-halowlink2.yml': ('PR build halowlink2', 'more path filters'),
 '.github/workflows/build-pr-hd01v2.yml': ('PR build ht-hd01-v2', 'more path filters (now also boards/common)'),
 '.github/workflows/build-pr-venice.yml': ('PR build venice', 'more path filters (now also boards/common)'),
 '.github/workflows/build-release.yml': ('release build + package publish + GitHub release', None),
 '.github/workflows/coverity.yml': ('upstream workflow', 'deleted in both'),
 '.github/workflows/formal.yml': ('PR formalities check', None),
 '.github/workflows/kernel.yml': ('kernel build check (5 targets)', 'branches-ignore 24.10 -> 25.12, +workflow_dispatch, concurrency group (buildsys-12)'),
 '.github/workflows/packages.yml': ('upstream workflow', 'deleted in both'),
 '.github/workflows/push-containers.yml': ('upstream container workflow', 'branches-ignore 24.10 -> 25.12 (buildsys-12)'),
 '.github/workflows/toolchain.yml': ('upstream toolchain workflow', 'branches-ignore 24.10 -> 25.12 (buildsys-12)'),
 '.github/workflows/tools.yml': ('upstream tools workflow', 'branches-ignore 24.10 -> 25.12 (buildsys-12)'),
 '.github/formalities.json': ('upstream 25.12 CI helper', None),
 '.github/llm-review-rules.md': ('upstream 25.12 CI helper', None),
 '.github/workflows/build-pr-profile.yml': ('upstream 25.12 workflow', None),
 '.github/workflows/llm-review.yml': ('upstream 25.12 workflow', None),
 '.gitignore': ('git ignore list', None),
 '.vscode/settings.json': ('upstream editor settings', 'deleted in both'),
 'README.md': ('project readme', 'version statements updated; they match the images (T7)'),
 'docs/mesh-batman-up6.md': ('doc', 'backports version number in two lines'),
 'docs/mt7915-mesh-er-su.md': ('doc', None),
 'docs/openwrt-25.12-migration.md': ('migration document', None),
 'feeds.conf.default': ('feed list and pins', 'all pins moved; video feed added; openmanet still a branch ref (buildsys-03, -04, -05)'),
 'scripts/ext-tools.sh': ('upstream script', None), 'scripts/feeds': ('upstream script', None), 'scripts/patch-kernel.sh': ('upstream script', None),
 'scripts/openmanet_setup.sh': ('board setup script', 'three behaviour changes (buildsys-10, -11)'),
 'scripts/tests/test_collectd_config_publish.py': ('test', None), 'scripts/tests/test_collectd_rrd_lock.py': ('test', None),
 'scripts/tests/test_mesh_batman_up6.py': ('test', None), 'scripts/tests/test_rpi_bluetooth_uart.py': ('test', None),
 'scripts/tests/test_rpi_ramoops_map.py': ('test', None), 'scripts/tests/test_setup_board_patches.sh': ('test of the setup script patch step', None),
}
def what(p):
    parts = p.split('/')
    if p in GH: return GH[p][0]
    if parts[0] == 'boards':
        if parts[1] == 'common': return 'config fragment for every board'
        if parts[1] == 'common_extras':
            k = parts[2].replace('_diffconfig', ''); u = EXTRA_USERS.get(k)
            return 'optional fragment, linked by: ' + u if u else 'optional fragment, linked by no board (only with -x)'
        if parts[2] == 'target_diffconfig': return 'board config'
        if parts[2] == 'README.md': return 'board readme'
        return 'link to ../common_extras/' + parts[2]
    if parts[0] == 'patches':
        if parts[1] == '.gitkeep': return 'placeholder'
        return 'board patch: ' + PATCH[parts[2]][0]
    return '?'
out = []
for s, status, kind, p, st19, st110, c19, c110, u24, u25 in rows:
    is19 = s.startswith('1.9')
    parts = p.split('/'); base = parts[-1]
    link = (st110 if not is19 else st19).startswith('L:')
    where = ''; verdict = ''
    if is19:
        if status == 'D':
            where = 'absent in 1.10 too'; verdict = 'CARRIED-SAME (same upstream file left out)'
        elif st110 == '-':
            where = 'not in 1.10'; verdict = 'DROPPED, proven: ' + DROPPED[base]
        elif c19 == c110:
            where = 'same path, identical' + (' (link, same target)' if link else ''); verdict = 'CARRIED-SAME'
            if p.startswith('boards/common_extras/') and EXTRA_USERS.get(parts[2].replace('_diffconfig', '')) is None: verdict += '; NOT-USED by any image build'
            if p == '.github/workflows/build-release.yml': verdict = 'CARRIED-SAME, and that is the defect: still publishes to 24.10/ (buildsys-01); raven not built (buildsys-14)'
        else:
            where = 'same path' + (' (link, same target; target content changed)' if link else '')
            n = NOTE.get(p) or (GH[p][1] if p in GH else None)
            if parts[0] == 'patches': n = PATCH[base][1]
            if parts[0] == 'boards' and link: n = NOTE['boards/common_extras/' + parts[2]]
            if p in ('scripts/ext-tools.sh', 'scripts/feeds', 'scripts/patch-kernel.sh'):
                verdict = 'UPSTREAM-HAS-IT: 1.9 file equals an older upstream 24.10 tag, 1.10 file equals v25.12.7'
            else:
                verdict = 'CARRIED-ADAPTED: ' + (n or '')
                if p == 'boards/common_extras/kitchensink_diffconfig': verdict += '; NOT-USED by any image build'
    else:
        if status == 'D':
            where = 'absent in 1.9' if u24 == '-' else 'absent in 1.9 too'
            verdict = ('NEEDED-FOR 1.9 parity (same upstream file left out in 1.9)' if u24 != '-' else 'NEW: upstream 25.12 CI file left out; not part of any image')
        elif st19 == '-':
            where = 'not in 1.9'
            if parts[0] == 'patches': verdict = NEW110[base]
            elif p == 'docs/openwrt-25.12-migration.md': verdict = 'NEW: documentation; not opened (excluded by the audit rules); not part of any image'
            elif p == 'scripts/tests/test_setup_board_patches.sh': verdict = 'NEW: test for the new patch step; run by me, all 14 checks pass (T4)'
            else: verdict = 'NEW'
        elif c19 == c110:
            where = 'same path in 1.9, identical' + (' (link)' if link else '')
            verdict = 'NEEDED-FOR 1.9 parity (carried unchanged)'
            if p == '.github/workflows/build-release.yml': verdict = 'WRONG: carried unchanged, publishes 1.10 packages to 24.10/ (buildsys-01)'
            if p == '.github/workflows/formal.yml': verdict = 'NEEDED-FOR 1.9 parity (carried unchanged; upstream 25.12 has no formal.yml)'
            if p.startswith('boards/common_extras/') and EXTRA_USERS.get(parts[2].replace('_diffconfig', '')) is None: verdict += '; NOT-USED by any image build'
        else:
            where = 'same path in 1.9' + (' (link; target content changed)' if link else '')
            n = NOTE.get(p) or (GH[p][1] if p in GH else None)
            if parts[0] == 'patches': n = PATCH[base][1]
            if parts[0] == 'boards' and link: n = NOTE['boards/common_extras/' + parts[2]]
            verdict = 'NEEDED-FOR 1.9 parity, adapted: ' + (n or '')
            if p == 'feeds.conf.default': verdict = 'NEEDED-FOR the 25.12 base: ' + n
            if p == '.github/workflows/build-firmware.yml': verdict = 'NEEDED-FOR APK signing: ' + n
    out.append((s, status, p, what(p), where, verdict))
print('| # | set | st | path | what it is | where in the other version | verdict |')
print('|---|---|---|---|---|---|---|')
for i, (s, status, p, w, where, v) in enumerate(out, 1):
    print(f"| {i} | {'1.9' if s.startswith('1.9') else '1.10'} | {status} | `{p}` | {w} | {where} | {v} |")
import collections
c = collections.Counter(v.split(':')[0].split(',')[0].split(' (')[0].split(';')[0].strip() for *_, v in out)
sys.stderr.write(str(len(out)) + ' rows; ' + str(dict(c)) + '\n')
empties = [o for o in out if not o[5] or o[5].endswith(': ') or o[3] == '?']
sys.stderr.write('rows without a full verdict: %d\n' % len(empties))
for e in empties: sys.stderr.write('   ' + str(e) + '\n')
