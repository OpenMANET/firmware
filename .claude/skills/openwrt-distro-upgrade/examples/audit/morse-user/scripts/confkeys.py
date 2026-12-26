#!/usr/bin/env python3
# confkeys.py <side> <res-dir> <hostapd config_file.c> <wpa_supplicant config.c>
# For every generated hostapd conf key: is there a parser branch os_strcmp(buf, "<key>") in config_file.c ?
# For every wpa_supplicant conf key (global and in network={}): is the name present as a quoted/STR/INT field in config.c ?
import sys, os, re, glob, collections
side, res, hcf, wcf = sys.argv[1:5]
hsrc = open(hcf, errors='replace').read()
hkeys = set(re.findall(r'os_strcmp\(buf, "([^"]+)"\)', hsrc))
hpref = set(re.findall(r'os_strncmp\(buf, "([^"]+)"', hsrc))
wsrc = open(wcf, errors='replace').read()
unknown_h = collections.defaultdict(set); unknown_w = collections.defaultdict(set)
nh = nw = 0
for f in glob.glob(os.path.join(res, side, '*', 'varrun', 'hostapd-*.conf')):
    sc = f.split('/')[-3]
    for line in open(f, errors='replace'):
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line: continue
        k = line.split('=', 1)[0]
        nh += 1
        if k in hkeys or any(k.startswith(p) for p in hpref): continue
        unknown_h[k].add(sc)
for f in glob.glob(os.path.join(res, side, '*', 'varrun', 'wpa_supplicant-*.conf')):
    sc = f.split('/')[-3]
    for line in open(f, errors='replace'):
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line or line.startswith('network='): continue
        k = line.split('=', 1)[0]
        nw += 1
        pats = [r'\b(STR|INT|FUNC|FUNC_KEY|STR_KEY|INT_RANGE|STR_RANGE|STR_LEN|STRe|STR_KEYe|STR_RANGE_KEY|INTe|INT_RANGEe|FUNC_NO_VAR|BIN|IPV4|_STR|_INT|_FUNC|_STRe|_INTe|_STR_KEY|_STR_LEN|_INT_RANGE|_FUNC_KEY|_STR_RANGE)\w*\(\s*%s\b' % re.escape(k), r'"%s"' % re.escape(k)]
        if any(re.search(p, wsrc) for p in pats): continue
        unknown_w[k].add(sc)
print("side %s: hostapd conf key occurrences checked: %d; parser branches: %d; keys without parser branch: %d" % (side, nh, len(hkeys), len(unknown_h)))
for k, s in sorted(unknown_h.items()):
    print("  hostapd  %-34s in %d scenario(s): %s" % (k, len(s), ' '.join(sorted(s)[:6])))
print("side %s: wpa_supplicant conf key occurrences checked: %d; keys not found in config.c: %d" % (side, nw, len(unknown_w)))
for k, s in sorted(unknown_w.items()):
    print("  wpa_supp %-34s in %d scenario(s): %s" % (k, len(s), ' '.join(sorted(s)[:6])))
