#!/usr/bin/env python3
# status-cmp.py <res-dir> : structured comparison of the last "ubus call network.wireless status" of each scenario
import sys, os, json, glob, collections
res = sys.argv[1]
def last_status(d):
    fs = sorted(glob.glob(os.path.join(d, 'status.*.json')), key=lambda p: int(p.split('.')[-2]))
    if not fs: return None
    try: return json.load(open(fs[-1]))
    except Exception as e: return 'ERR %s' % e
def summ(st):
    if st is None or isinstance(st, str): return st
    out = {}
    for dev, v in sorted(st.items()):
        ifs = []
        for i in v.get('interfaces', []):
            ifs.append((i.get('section'), i.get('ifname'), (i.get('config') or {}).get('mode')))
        out[dev] = dict(up=v.get('up'), pending=v.get('pending'), autostart=v.get('autostart'), disabled=v.get('disabled'), rsf=v.get('retry_setup_failed'), ifs=ifs)
    return out
same = 0; groups = collections.defaultdict(list)
for d in sorted(os.listdir(os.path.join(res, '19'))):
    a = summ(last_status(os.path.join(res, '19', d))); b = summ(last_status(os.path.join(res, '110', d)))
    if a == b: same += 1; continue
    if isinstance(a, dict) and isinstance(b, dict):
        keys = []
        for dev in sorted(set(a)|set(b)):
            x, y = a.get(dev), b.get(dev)
            if x is None or y is None: keys.append('%s: device present 19=%s 110=%s' % (dev, x is not None, y is not None)); continue
            for k in x:
                if x[k] != y[k]: keys.append('%s.%s: 19=%s 110=%s' % (dev, k, x[k], y[k]))
        groups[' | '.join(keys)].append(d)
    else:
        groups['19=%s 110=%s' % (a, b)].append(d)
print('status summary identical: %d' % same)
for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    print('%3d  %s\n       %s' % (len(v), k, ' '.join(v[:12]) + (' ...' if len(v) > 12 else '')))
