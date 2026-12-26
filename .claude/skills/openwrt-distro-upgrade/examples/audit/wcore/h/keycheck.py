#!/usr/bin/python3 -I
# usage: keycheck.py <hostapd-src-tree> <version-dir-name 19|110> <out-dir>...
# Lists config keys found in generated hostapd-phy0*.conf / wpa*supplicant*.conf files that the parser source does not contain.
import sys, os, re, collections
tree, ver = sys.argv[1], sys.argv[2]
hsrc = open(os.path.join(tree, 'hostapd/config_file.c'), errors='replace').read()
hkeys = set(re.findall(r'os_strcmp\(buf, "([^"]+)"\)', hsrc)) | set(re.findall(r'os_strncmp\(buf, "([^"]+)"', hsrc))
ssrc = open(os.path.join(tree, 'wpa_supplicant/config.c'), errors='replace').read()
skeys = set(re.findall(r'\b(?:_?INTe?|INT_RANGEe?|STRe?|STR_KEYe?|STR_LENe?|STR_RANGEe?|FUNC|FUNC_KEY|_STRe?|_STR_KEY|BIN|IPV4|N_STR|N_INT|STR_RANGE_KEY|INT_KEY|FUNC_NO_VAR)\(\s*([a-z0-9_]+)', ssrc))
skeys |= set(re.findall(r'"([a-z0-9_]+)"', ssrc))
unk = collections.defaultdict(list)
for out in sys.argv[3:]:
    for c in sorted(os.listdir(out)):
        d = os.path.join(out, c, ver)
        if not os.path.isdir(d): continue
        for f in os.listdir(d):
            if not f.endswith('.conf'): continue
            keys = hkeys if f.startswith('hostapd') else skeys
            for l in open(os.path.join(d, f)):
                l = l.strip()
                if not l or l.startswith('#') or '=' not in l or l in ('network={',): continue
                k = l.split('=')[0].strip()
                if k not in keys and not any(k.startswith(p) for p in keys if p.endswith('_')) :
                    unk[(f.split('-')[0], k)].append(c)
for (kind, k), cs in sorted(unk.items()):
    print("%-15s %-34s %4d cases  e.g. %s" % (kind, k, len(cs), ','.join(cs[:2])))
print("hostapd keys known: %d, supplicant names known: %d" % (len(hkeys), len(skeys)))
