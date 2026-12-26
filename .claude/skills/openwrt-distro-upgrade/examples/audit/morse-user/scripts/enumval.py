#!/usr/bin/env python3
# enumval.py <header> <enum-first-member> <name...> : value of enum members in a C header (handles "= N" and "= NAME" assignments)
import re, sys
src = open(sys.argv[1]).read()
src = re.sub(r'/\*.*?\*/', '', src, flags=re.S); src = re.sub(r'//.*', '', src)
first = sys.argv[2]
m = re.search(r'enum\s+\w*\s*\{([^{}]*\b' + re.escape(first) + r'\b[^{}]*)\}', src)
vals = {}; cur = -1
for item in m.group(1).split(','):
    item = item.strip()
    if not item or item.startswith('#'): 
        item = re.sub(r'#.*', '', item).strip()
        if not item: continue
    item = ' '.join(l for l in item.splitlines() if not l.strip().startswith('#')).strip()
    if not item: continue
    if '=' in item:
        n, v = [x.strip() for x in item.split('=', 1)]
        try: cur = int(v, 0)
        except ValueError:
            mm = re.fullmatch(r'(\w+)(?:\s*([-+])\s*(\d+))?', v)
            cur = vals[mm.group(1)] + (int(mm.group(3)) * (1 if mm.group(2) == '+' else -1) if mm.group(2) else 0)
    else:
        n = item; cur += 1
    vals[n] = cur
for n in sys.argv[3:]: print(n, vals.get(n))
