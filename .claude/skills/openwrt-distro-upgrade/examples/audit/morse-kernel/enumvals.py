#!/usr/bin/env python3
# Evaluate all enum constants in a C header (simple parser). Output: enum_name<TAB>CONST<TAB>value
import sys,re
src=open(sys.argv[1],errors='replace').read()
src=re.sub(r'/\*.*?\*/','',src,flags=re.S); src=re.sub(r'//[^\n]*','',src)
# drop preprocessor lines but keep simple #define NAME NAME aliases out
defs={}
for m in re.finditer(r'^[ \t]*#[ \t]*define[ \t]+(\w+)[ \t]+(.+)$',src,flags=re.M): defs[m.group(1)]=m.group(2).strip()
src=re.sub(r'^[ \t]*#.*$','',src,flags=re.M)
vals={}
def ev(e):
    e=e.strip()
    e=re.sub(r'\b(0x[0-9a-fA-F]+|\d+)[uUlL]+\b',r'\1',e)
    e=re.sub(r'BIT\(([^)]+)\)',r'(1<<(\1))',e)
    def rep(m):
        n=m.group(0)
        if n in vals: return str(vals[n])
        if n in defs:
            try: return str(ev(defs[n]))
            except Exception: return n
        return n
    e2=re.sub(r'\b[A-Za-z_]\w*\b',rep,e)
    return int(eval(e2,{'__builtins__':{}},{}))
for m in re.finditer(r'enum\s+(\w+)?\s*\{(.*?)\}\s*;',src,flags=re.S):
    name=m.group(1) or '(anon)'; cur=-1
    for item in m.group(2).split(','):
        item=item.strip()
        if not item: continue
        if '=' in item:
            n,e=item.split('=',1); n=n.strip()
            try: cur=ev(e)
            except Exception as ex: cur=None
        else:
            n=item; cur=(cur+1) if cur is not None else None
        if not re.match(r'^\w+$',n): continue
        vals[n]=cur
        print(f"{name}\t{n}\t{cur}")
