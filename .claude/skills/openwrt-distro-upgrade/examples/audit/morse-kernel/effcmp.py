#!/usr/bin/env python3
# Compare two effective diffs (diff -up): per (file, enclosing function) the set of added/removed lines.
import sys,re,collections
def norm(s): return re.sub(r'\s+',' ',s.strip())
def load(p):
    d=collections.OrderedDict(); f=None; fn=None
    for l in open(p,errors='replace').read().split('\n'):
        if l.startswith('+++ '): f=l[4:].strip(); continue
        if l.startswith('--- '): continue
        m=re.match(r'@@ [^@]+ @@ ?(.*)',l)
        if m:
            fn=m.group(1).strip()
            fn=re.sub(r'\(.*','',fn).split()[-1].lstrip('*') if fn else '(file scope)'
            continue
        if f is None: continue
        if l.startswith('+') or l.startswith('-'):
            n=norm(l[1:])
            if n in ('','{','}'): continue
            d.setdefault((f,fn),{'+':[],'-':[]})[l[0]].append(n)
    return d
a=load(sys.argv[1]); b=load(sys.argv[2])
keys=list(a.keys())+[k for k in b if k not in a]
ok=True
for k in keys:
    x=a.get(k,{'+':[],'-':[]}); y=b.get(k,{'+':[],'-':[]})
    same = x['+']==y['+'] and x['-']==y['-']
    print(f"{'same' if same else 'DIFF'} {k[0]} :: {k[1]}  1.9(+{len(x['+'])} -{len(x['-'])}) 1.10(+{len(y['+'])} -{len(y['-'])})")
    if not same:
        ok=False
        for sign in '+-':
            for n in x[sign]:
                if n not in y[sign]: print(f"     only 1.9 {sign} {n[:150]}")
            for n in y[sign]:
                if n not in x[sign]: print(f"     only 1.10 {sign} {n[:150]}")
print("RESULT:", "ALL HUNKS SAME (file, function, changed lines)" if ok else "DIFFERENCES")
