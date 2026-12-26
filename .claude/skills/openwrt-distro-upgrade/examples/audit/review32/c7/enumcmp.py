import re, sys
def enums(path, enum_name):
    s = open(path, encoding='utf-8', errors='replace').read()
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    m = re.search(r'enum\s+' + enum_name + r'\s*\{(.*?)\}\s*;', s, re.S)
    body = m.group(1)
    vals = {}; cur = -1; order = []
    for item in body.split(','):
        item = item.strip()
        if not item: continue
        item = re.sub(r'#\s*define.*', '', item).strip()
        if not item: continue
        if '=' in item:
            n, v = [x.strip() for x in item.split('=', 1)]
            try: cur = int(v, 0)
            except ValueError:
                # alias or expression
                e = v
                for k in sorted(vals, key=len, reverse=True):
                    e = re.sub(r'\b' + k + r'\b', str(vals[k]), e)
                cur = eval(e)
        else:
            n = item; cur += 1
        n = n.split()[-1]
        vals[n] = cur; order.append(n)
    return vals
iw, k = sys.argv[1], sys.argv[2]
for en in ('nl80211_commands', 'nl80211_attrs'):
    a = enums(iw, en); b = enums(k, en)
    diff = [(n, a[n], b.get(n)) for n in a if b.get(n) != a[n]]
    print(en, ': names in iwinfo header', len(a), 'in kernel header', len(b), 'names with a different or missing value:', len(diff))
    for d in diff: print('   ', d)
    missing = sorted((v, n) for n, v in b.items() if n not in a)
    print('   kernel names not in the iwinfo header:', len(missing))
    for v, n in missing: print('      ', v, n)
