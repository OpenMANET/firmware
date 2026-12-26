#!/usr/bin/python3 -I
# Compare the attribute sets that netifd reports for a radio (ubus call network.wireless get_validate).
# Duplicate keys in the 24.10 output are kept (json object_pairs_hook) to show type conflicts.
import sys, json
def load(p):
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d and not isinstance(v, dict):
                if not isinstance(d[k], list): d[k] = [d[k]]
                d[k].append(v)
            else: d[k] = v
        return d
    return json.load(open(p), object_pairs_hook=hook)
a = load(sys.argv[1]); b = load(sys.argv[2])
for radio in sorted(set(a) | set(b)):
    for sec in ('device', 'interface', 'vlan', 'station'):
        x = a.get(radio, {}).get(sec, {}); y = b.get(radio, {}).get(sec, {})
        only_a = sorted(set(x) - set(y)); only_b = sorted(set(y) - set(x))
        diff = sorted(k for k in set(x) & set(y) if x[k] != y[k])
        print('[%s/%s] 1.9: %d attrs, 1.10: %d attrs' % (radio, sec, len(x), len(y)))
        print('   only in 1.9 :', ', '.join('%s(%s)' % (k, x[k]) for k in only_a) or '-')
        print('   only in 1.10:', ', '.join('%s(%s)' % (k, y[k]) for k in only_b) or '-')
        print('   type differs:', ', '.join('%s(1.9=%s 1.10=%s)' % (k, x[k], y[k]) for k in diff) or '-')
