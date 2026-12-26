import json, os, sys
W = sys.argv[1]
def setups(path):
    out = []
    try:
        for line in open(path):
            parts = line.rstrip('\n').split(' ', 3)
            if len(parts) == 4 and parts[1] == 'setup' and parts[0].endswith('morse.sh'):
                out.append(json.loads(parts[3]))
    except FileNotFoundError:
        pass
    return out
def br(d):
    out = []
    for k in sorted(d.get('interfaces', {})):
        i = d['interfaces'][k]
        s = 'if:%s/%s' % (i.get('bridge', '-'), i.get('bridge-ifname', '-'))
        if 'multicast_to_unicast' in i: s += '/m2u=%s' % i['multicast_to_unicast']
        for vk in sorted(i.get('vlans', {})):
            v = i['vlans'][vk]
            s += ' vlan[%s]:%s/%s' % (v.get('config', {}).get('name', vk), v.get('bridge', '-'), v.get('bridge-ifname', '-'))
        out.append(s)
    return '; '.join(out) if out else '(no interfaces)'
def ifstate(d, name):
    try:
        j = json.load(open(d + '/ifdump.json'))
        for i in j['interface']:
            if i['interface'] == name: return 'up=%s' % i.get('up')
    except Exception as e:
        return 'ERR'
    return '-'
sets = [('bridge scenarios', 'c5/res', '19', '110wd', 'fu/res-b', None),
        ('refused interface, empty bridge', 'c5/res-p', 'p19', 'p110wd', 'fu/res-p', 'emptybr'),
        ('batman hard-interface network', 'c5/res-n', 'p19', 'p110wd', 'fu/res-n', None)]
bad = 0; total = 0
for title, base, s19, snew, fbase, ifn in sets:
    print('###', title)
    for sc in sorted(os.listdir(os.path.join(W, base, s19))):
        row = []
        for d in (os.path.join(W, base, s19, sc), os.path.join(W, base, snew, sc), os.path.join(W, fbase, 'f110', sc)):
            su = setups(d + '/handler-args.log')
            s = '%d run(s) %s' % (len(su), br(su[0]) if su else 'NO-RUN')
            if ifn: s += ' %s:%s' % (ifn, ifstate(d, ifn))
            row.append(s)
        total += 1
        same = row[0] == row[2]
        if not same: bad += 1
        print('%-28s | 1.9: %-40s | 00404efd: %-40s | follow-up: %-40s | follow-up==1.9: %s' % (sc, row[0], row[1], row[2], 'same' if same else 'DIFF'))
print('scenarios: %d, follow-up differs from 1.9 in: %d' % (total, bad))
