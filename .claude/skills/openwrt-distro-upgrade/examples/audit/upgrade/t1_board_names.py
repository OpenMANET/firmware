#!/usr/bin/env python3
# usage: python3 -I t1_board_names.py <img19 dir> <img110 dir> <meta dir>
# For each image: derive the board name a 1.9 device reports (/tmp/sysinfo/board_name) from the
# 1.9 image itself, and check it against supported_devices / new_supported_devices of the 1.10 image.
import sys, os, json, struct, glob, re, subprocess
i19, i110, meta = sys.argv[1:4]
def first_compat(dtb):
    b = open(dtb, 'rb').read()
    magic, total, off_struct, off_str = struct.unpack('>4I', b[:16])
    assert magic == 0xd00dfeed
    size_str = struct.unpack('>I', b[32:36])[0]
    strs = b[off_str:off_str+size_str]
    p = off_struct; depth = 0
    while True:
        tok = struct.unpack('>I', b[p:p+4])[0]; p += 4
        if tok == 1:
            e = b.index(b'\0', p); p = (e + 4) & ~3; depth += 1
        elif tok == 2:
            depth -= 1
        elif tok == 3:
            ln, noff = struct.unpack('>II', b[p:p+8]); p += 8
            val = b[p:p+ln]; p = (p + ln + 3) & ~3
            name = strs[noff:strs.index(b'\0', noff)].decode()
            if depth == 1 and name == 'compatible':
                return val.split(b'\0')[0].decode()
        elif tok == 4: continue
        elif tok == 9: return None
def metas(name):
    out = {}
    for v in ('b19', 'build31'):
        fs = [f for f in glob.glob(os.path.join(meta, v + '-*' + name + '-squashfs-sysupgrade.*.json'))]
        assert len(fs) == 1, (name, fs)
        out[v] = json.load(open(fs[0]))
    return out
def accept(dev, devcompat, m, save_config=1):
    # transcription of 1.9 /lib/upgrade/fwtool.sh fwtool_check_image lines 46-92
    imagecompat = m.get('compat_version') or '1.0'
    sup = 'supported_devices' if imagecompat == '1.0' else 'new_supported_devices'
    if sup not in m: return 'REJECT (no %s list)' % sup
    if dev in m[sup]:
        if devcompat.rsplit('.', 1)[0] != imagecompat.rsplit('.', 1)[0]:
            return 'REJECT major compat %s->%s' % (devcompat, imagecompat)
        # shell: ${devicecompat#.*} removes a leading ".<anything>": a no-op for "1.x", so whole strings are compared
        if devcompat != imagecompat and save_config:
            return 'REJECT with keep-settings (minor compat %s->%s); accepted with -n or --ignore-minor-compat-version' % (devcompat, imagecompat)
        return 'ACCEPT'
    return 'REJECT device %s not in %s' % (dev, sup)
rows = []
for name in sorted(os.listdir(i19)):
    m = metas(name)
    boot = os.path.join(i19, name, 'boot')
    names = []
    if os.path.exists(os.path.join(boot, 'distroconfig.txt')):
        txt = open(os.path.join(boot, 'distroconfig.txt')).read() + open(os.path.join(boot, 'config.txt')).read()
        mm = re.findall(r'^dtoverlay=sysinfo,board-name="([^"]+)"', txt, re.M)
        assert len(mm) == 1, mm
        names = [(mm[0], 'distroconfig.txt dtoverlay=sysinfo')]
    elif os.path.exists(os.path.join(boot, 'uImage')):
        outd = os.path.join(os.environ['W'], 'dtb', '19-' + name)
        os.makedirs(outd, exist_ok=True)
        subprocess.run(['python3', '-I', os.path.join(os.environ['A'], 'tools', 'fdtdump.py'), '--extract', os.path.join(boot, 'uImage'), outd], check=True, stdout=subprocess.DEVNULL)
        for d in sorted(glob.glob(outd + '/*')):
            names.append((first_compat(d), 'DTB in uImage ' + os.path.basename(d)))
    else:
        for d in sorted(glob.glob(boot + '/*.dtb')):
            names.append((first_compat(d), os.path.basename(d)))
    for dev, src in names:
        for devcompat in ('1.0', '1.1'):
            rows.append((name, dev, src, devcompat, accept(dev, devcompat, m['build31']), accept(dev, devcompat, m['b19'])))
print('image | 1.9 board_name | from | device compat_version | flash 1.10 image (keep settings) | flash 1.9 image (keep settings)')
for r in rows: print(' | '.join(r))
