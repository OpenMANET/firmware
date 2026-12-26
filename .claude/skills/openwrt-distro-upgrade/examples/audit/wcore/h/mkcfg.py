#!/usr/bin/python3 -I
# usage: mkcfg.py <uci-file> <dump19.json> <radio> <outdir>
# Writes: <outdir>/uci.json   = the sections as the ucode uci cursor's get_all() returns them (for the 1.10 side)
#         <outdir>/json19.txt = the JSON that netifd 1.9 (C) passes to the handler script, emulating
#                               config.c (config_parse_wireless_*), libuci blob.c (uci_attr_to_blob) and wireless.c (prepare_config)
import sys, json, shlex, re, os, collections
ucifile, dumpfile, radio, out = sys.argv[1:5]
sections = collections.OrderedDict(); cur = None; anon = 0
for line in open(ucifile):
    t = shlex.split(line, comments=True)
    if not t: continue
    if t[0] == 'config':
        if len(t) > 2: name, an = t[2], False
        else:
            anon += 1; name, an = 'cfg%02d' % anon, True
        cur = sections[name] = collections.OrderedDict([('.anonymous', an), ('.type', t[1]), ('.name', name), ('.index', len(sections))])
    elif t[0] == 'option': cur[t[1]] = t[2]
    elif t[0] == 'list': cur.setdefault(t[1], []).append(t[2])
os.makedirs(out, exist_ok=True)
json.dump(sections, open(os.path.join(out, 'uci.json'), 'w'), indent=1)

dump = json.load(open(dumpfile))
ARRAY, STRING, INT32, BOOL = 1, 3, 5, 7
def strtol0(s):
    # strtol(str, &err, 0) with "if (*err) reject": leading whitespace allowed, optional sign, 0x / 0 prefixes
    m = re.fullmatch(r'[ \t\n\v\f\r]*([+-]?)(0[xX][0-9a-fA-F]+|0[0-7]*|[1-9][0-9]*)', s)
    if not m: return None
    v = int(m.group(2), 16 if m.group(2)[:2].lower() == '0x' else (8 if m.group(2).startswith('0') and len(m.group(2)) > 1 else 10))
    return -v if m.group(1) == '-' else v
def to_blob(sec, params):
    r = collections.OrderedDict()
    for name, typ in params:
        name = name.split(':')[0]
        if name not in sec: continue
        v = sec[name]
        if typ == ARRAY:
            r[name] = list(v) if isinstance(v, list) else [w for w in re.split(r'[ \t]+', v) if w]
            continue
        if isinstance(v, list): continue          # blob.c: lists are skipped for non-array params
        if typ == STRING: r[name] = v
        elif typ == BOOL:
            if v in ('true', '1'): r[name] = True
            elif v in ('false', '0'): r[name] = False
        elif typ == INT32:
            n = strtol0(v)
            if n is not None: r[name] = n
    return r
def bridge(nets):
    # stand-in for vif_config_add_bridge(): network "lan" is a bridge br-lan; other networks have no device
    for n in nets or []:
        if n == 'lan': return collections.OrderedDict([('bridge', 'br-lan'), ('bridge-ifname', 'br-lan')])
    return collections.OrderedDict()
# wireless.c: netifd chains its own attribute lists (wdev_policy / vif_policy) after the handler's lists
WDEV=[['disabled',BOOL],['reconf',BOOL],['serialize',BOOL]]
VIF=[['disabled',BOOL],['network',ARRAY],['network_vlan',ARRAY],['bridge_isolate',BOOL],['isolate',BOOL],['mode',STRING],['proxy_arp',BOOL],['multicast_to_unicast',BOOL]]
dev = sections[radio]
cfg = to_blob(dev, dump['device'] + WDEV)
ifs = collections.OrderedDict(); idx = 0
for name, s in sections.items():
    if s['.type'] != 'wifi-iface' or s.get('device') != radio: continue
    c = to_blob(s, dump['iface'] + VIF)
    if c.get('disabled') is True: continue        # wireless.c wireless_interface_create(): disabled vif is not created
    e = bridge(c.get('network'))
    e['config'] = c; e['vlans'] = {}; e['stas'] = {}
    ifs[str(idx)] = e; idx += 1
res = collections.OrderedDict([('config', cfg), ('interfaces', ifs)])
open(os.path.join(out, 'json19.txt'), 'w').write(json.dumps(res))
open(os.path.join(out, 'disabled19.txt'), 'w').write('1' if cfg.get('disabled') is True else '0')
