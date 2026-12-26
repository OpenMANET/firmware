#!/usr/bin/python3 -I
# usage: enumvals.py <header>  -> prints "NAME value" for every enumerator of every enum in a C header
import sys, re
src = open(sys.argv[1], errors='replace').read()
src = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
src = re.sub(r'//[^\n]*', '', src)
src = re.sub(r'^\s*#.*$', '', src, flags=re.M)
vals = {}
def ev(expr):
    e = expr.strip()
    e = re.sub(r'\b([A-Za-z_][A-Za-z0-9_]*)\b', lambda m: str(vals[m.group(1)]) if m.group(1) in vals else m.group(1), e)
    e = re.sub(r'(\d+)[uUlL]+\b', r'\1', e)
    try: return int(eval(e, {'__builtins__': {}}, {}))
    except Exception: return None
for m in re.finditer(r'\benum\s+(\w+)?\s*\{(.*?)\}', src, flags=re.S):
    cur = -1
    for item in m.group(2).split(','):
        item = item.strip()
        if not item: continue
        if '=' in item:
            n, e = item.split('=', 1); n = n.strip(); v = ev(e)
            if v is None: print("%s ?(%s)" % (n, e.strip())); continue
            cur = v
        else:
            n = item; cur += 1
        vals[n] = cur
        print(n, cur)
