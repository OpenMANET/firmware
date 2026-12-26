#!/usr/bin/env python3
# Task 4: availability (1.9 vs 1.10) of the commands named in the scope list, per image, and use counts in shell files.
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
CMDS = ['opkg','apk','lua','luac','swconfig','iptables','ip6tables','ebtables','nft','fw4','ifconfig','route','brctl','iwconfig','iw','iwinfo','wget','curl','uclient-fetch','nc','jsonfilter','jq','python3','python','perl','bash','awk','sed','grep','bc','stat','strings','hexdump','xxd','base64','flock','timeout','pgrep','seq','mktemp','readlink','realpath','ip','bridge','tc','ethtool','batctl','morsectrl','morse_cli','wpa_cli_s1g','hostapd_cli_s1g','ucode','uci','ubus','jshn','fw_printenv','fw_setenv','gpiofind','gpioset','gpioget','persistent_vars_storage.sh','logread','logger','sha256sum','md5sum','find','xargs','tar','dd','devmem','i2cget','lsusb','lspci','mmc','iperf3','tcpdump','socat']
def load(v, img):
    d = {}
    for i, l in enumerate(open(f'{W}/out/cmds/{v}--{img}.tsv')):
        c = l.rstrip('\n').split('\t')
        if i == 0 and c[0] in ('cmd', 'name'): continue
        d[c[0]] = c[1:]
    return d
out = []
for c in CMDS:
    row = []
    for img in IMAGES:
        a = load('19', img).get(c); b = load('110', img).get(c)
        fa = (a[0] + ':' + a[1] if a and len(a) > 1 else (a[0] if a else '-')); fb = (b[0] + ':' + b[1] if b and len(b) > 1 else (b[0] if b else '-'))
        row.append((fa, fb))
    vals = set(row)
    if len(vals) == 1:
        out.append(f'{c}\tALL\t1.9={row[0][0]}\t1.10={row[0][1]}')
    else:
        for val in sorted(vals):
            who = ','.join(i for i, r in zip(IMAGES, row) if r == val)
            out.append(f'{c}\t{who}\t1.9={val[0]}\t1.10={val[1]}')
open(f'{W}/out/cmds/SCOPE-CMDS.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
