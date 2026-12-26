import sys,re
def load(p):
    d={}
    for l in open(p):
        l=l.rstrip('\n')
        m=re.match(r'^(CONFIG_[A-Za-z0-9_+.-]+)=(.*)$',l)
        if m: d[m.group(1)]=m.group(2); continue
        m=re.match(r'^# (CONFIG_[A-Za-z0-9_+.-]+) is not set$',l)
        if m: d[m.group(1)]='n'
    return d
a=load(sys.argv[1]); b=load(sys.argv[2])
def on(v): return v not in ('n',None,'""')
keys=sorted(set(a)|set(b))
cats={'pkg-lost':[], 'pkg-new':[], 'pkg-ym':[], 'opt-lost':[], 'opt-new':[], 'opt-chg':[]}
for k in keys:
    va=a.get(k); vb=b.get(k)
    if va==vb: continue
    pk=k.startswith('CONFIG_PACKAGE_')
    if on(va) and not on(vb): cats['pkg-lost' if pk else 'opt-lost'].append((k,va,vb))
    elif on(vb) and not on(va): cats['pkg-new' if pk else 'opt-new'].append((k,va,vb))
    elif on(va) and on(vb): cats['pkg-ym' if pk else 'opt-chg'].append((k,va,vb))
for c,v in cats.items():
    print('#',c,len(v))
    for x in v: print(c,*x)
