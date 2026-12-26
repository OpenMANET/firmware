import sys, os, json, re, hashlib
res = sys.argv[1]; sides = sys.argv[2:]
def sig(d):
    out = {}
    try:
        st = json.load(open(d + '/status.0.json'))
        r = st.get('radio1', {})
        out['up'] = r.get('up'); out['failed'] = r.get('retry_setup_failed')
        out['ifs'] = ','.join(sorted('%s:%s' % (i.get('config', {}).get('mode'), i.get('ifname')) for i in r.get('interfaces', [])))
    except Exception as e:
        out['up'] = 'ERR'; out['ifs'] = ''
    log = open(d + '/netifd.log', errors='replace').read() if os.path.exists(d + '/netifd.log') else ''
    out['ignored'] = ' | '.join(sorted(set(re.sub(r'wifi-iface \S+', 'wifi-iface N', m.group(1).strip()) for m in re.finditer(r'(wifi-iface \S+ mode=\S+ ignored;[^\n]*)', log))))
    cm = open(d + '/cmds.log', errors='replace').read() if os.path.exists(d + '/cmds.log') else ''
    out['iwadd'] = ';'.join(m.group(1) for m in re.finditer(r'^iw phy \S+ interface add (\S+ type \S+)', cm, re.M))
    out['daemons'] = ','.join(sorted(set(m.group(1) for m in re.finditer(r'^(hostapd_s1g|wpa_supplicant_s1g) ', cm, re.M))))
    ha = open(d + '/handler-args.log').read().splitlines() if os.path.exists(d + '/handler-args.log') else []
    out['runs'] = '%ds/%dt' % (sum(1 for l in ha if ' setup ' in l), sum(1 for l in ha if ' teardown ' in l))
    confs = {}
    od = d + '/out'
    if os.path.isdir(od):
        for f in sorted(os.listdir(od)):
            confs[f] = open(od + '/' + f, errors='replace').read()
    out['confs'] = confs
    return out
names = sorted(os.listdir(res + '/' + sides[0]))
for n in names:
    s = {x: sig(res + '/' + x + '/' + n) for x in sides}
    print('##', n)
    for x in sides:
        o = s[x]
        ch = []
        for f, c in o['confs'].items():
            keys = [l for l in c.splitlines() if re.match(r'(channel|op_class|country_code|s1g_prim|mode|ssid|mesh|frequency|freq_list|acs|chanlist)', l)]
            ch.append(f + '{' + ' '.join(keys) + '}')
        print('  %-6s up=%s failed=%s runs=%s ifs=[%s] iw=[%s] d=[%s] %s' % (x, o['up'], o['failed'], o['runs'], o['ifs'], o['iwadd'], o['daemons'], ('IGN: ' + o['ignored']) if o['ignored'] else ''))
        for c in ch: print('         ', c[:400])
    if len(sides) >= 3:
        a, b, c = (s[x] for x in sides[:3])
        def cmpkey(o): return (o['up'], o['ifs'], o['iwadd'], o['daemons'], o['ignored'], o['runs'], json.dumps(o['confs'], sort_keys=True))
        print('  => new==before: %s ; new==1.9 (up/ifs/iw/daemons/msg): %s ; confs new==before: %s' % (cmpkey(c) == cmpkey(b), (c['up'], c['ifs'], c['iwadd'], c['daemons'], c['ignored']) == (a['up'], a['ifs'], a['iwadd'], a['daemons'], a['ignored']), c['confs'] == b['confs']))
