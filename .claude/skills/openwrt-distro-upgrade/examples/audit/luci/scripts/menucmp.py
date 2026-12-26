#!/usr/bin/python3 -I
import json,sys
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
def flat(d):
    o={}
    for f,ents in d.items():
        for p,spec in ents.items():
            o.setdefault(p,[]).append((f,spec))
    return o
fa,fb=flat(a),flat(b)
for p in sorted(set(fa)|set(fb)):
    if p not in fb: print("ONLY-1.9 ",p,json.dumps(fa[p],sort_keys=True))
    elif p not in fa: print("ONLY-1.10",p,json.dumps(fb[p],sort_keys=True))
    else:
        sa=json.dumps([s for f,s in fa[p]],sort_keys=True); sb=json.dumps([s for f,s in fb[p]],sort_keys=True)
        if sa!=sb: print("CHANGED  ",p,"\n     1.9 :",sa,"\n     1.10:",sb)
print("entries: 1.9=%d 1.10=%d"%(len(fa),len(fb)))
