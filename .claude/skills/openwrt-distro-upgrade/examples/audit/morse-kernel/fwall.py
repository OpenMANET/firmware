# Compare every file under lib/firmware of each image between two sides. usage: python3 -I fwall.py <img19> <img110>
import sys,os,hashlib,collections
def scan(root):
    out={}
    base=os.path.join(root,'root','lib','firmware')
    for dp,dn,fn in os.walk(base):
        for f in fn:
            p=os.path.join(dp,f); rel=os.path.relpath(p,base)
            if os.path.islink(p): out[rel]='link->'+os.readlink(p)
            else: out[rel]=hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]
    return out
a,b=sys.argv[1],sys.argv[2]
chg=collections.defaultdict(list);oo=collections.defaultdict(list);on=collections.defaultdict(list)
for img in sorted(os.listdir(b)):
    x,y=scan(os.path.join(a,img)),scan(os.path.join(b,img))
    same=[k for k in x if k in y and x[k]==y[k]]
    print(f"{img}: 1.9 files={len(x)} 1.10 files={len(y)} identical={len(same)} changed={len([k for k in x if k in y and x[k]!=y[k]])} only-1.9={len(set(x)-set(y))} only-1.10={len(set(y)-set(x))}")
    for k in x:
        if k in y and x[k]!=y[k]: chg[(k,x[k],y[k])].append(img)
    for k in set(x)-set(y): oo[(k,x[k])].append(img)
    for k in set(y)-set(x): on[(k,y[k])].append(img)
print("\nCHANGED (file, 1.9, 1.10, number of images):")
for (k,p,q),im in sorted(chg.items()): print(f"  {k}  {p} -> {q}  [{len(im)}]")
print("\nONLY 1.9:")
for (k,p),im in sorted(oo.items()): print(f"  {k}  {p}  [{len(im)}: {' '.join(im) if len(im)<4 else str(len(im))+' images'}]")
print("\nONLY 1.10:")
for (k,p),im in sorted(on.items()): print(f"  {k}  {p}  [{len(im)}: {' '.join(im) if len(im)<4 else str(len(im))+' images'}]")
