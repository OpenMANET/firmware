import json, os, sys
base = sys.argv[1]
sides = ['19', '110', '110wd']
def first_setup(path):
    try:
        for line in open(path):
            parts = line.rstrip('\n').split(' ', 3)
            if len(parts) == 4 and parts[1] == 'setup':
                return json.loads(parts[3])
    except FileNotFoundError:
        return None
    return None
def br(d):
    if d is None: return 'NO-RUN'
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
scs = sorted(os.listdir(os.path.join(base, sides[0])))
print('%-28s | %-34s | %-34s | %-34s | %s' % ('scenario', '1.9 (24.10 netifd)', '1.10 before (69dd8e9d)', '1.10 with 00404efd', 'new==1.9'))
for sc in scs:
    r = [br(first_setup(os.path.join(base, s, sc, 'handler-args.log'))) for s in sides]
    print('%-28s | %-34s | %-34s | %-34s | %s' % (sc, r[0], r[1], r[2], 'same' if r[0] == r[2] else 'DIFF'))
