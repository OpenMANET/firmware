#!/usr/bin/python3 -I
# removedapi.py <luci19 dir> <luci110 dir> <app js files...>
# Names N that the app files reference as ".N" (property or method) and that luci19's luci-base JS defines
# (as method/property "N: ..." / "N(...) {" / "N = ") but luci110's luci-base JS does not define anywhere.
import re,sys,os,glob
def defs(tree):
    names=set()
    base=os.path.join(tree,'modules/luci-base/htdocs/luci-static/resources')
    for dp,dn,fn in os.walk(base):
        for f in fn:
            if not f.endswith('.js'): continue
            t=open(os.path.join(dp,f),errors='replace').read()
            for m in re.finditer(r'^\s*(?:async\s+|static\s+|get\s+|set\s+)?([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{',t,re.M): names.add(m.group(1))
            for m in re.finditer(r'(?:^|[\s,{])([A-Za-z_$][\w$]*)\s*:',t,re.M): names.add(m.group(1))
            for m in re.finditer(r'(?:^|[\s.])([A-Za-z_$][\w$]*)\s*=[^=]',t,re.M): names.add(m.group(1))
            for m in re.finditer(r'function\s+([A-Za-z_$][\w$]*)',t): names.add(m.group(1))
    return names
d19=defs(sys.argv[1]); d110=defs(sys.argv[2])
used={}
for f in sys.argv[3:]:
    t=open(f,errors='replace').read()
    for m in re.finditer(r'\.([A-Za-z_$][\w$]*)',t): used.setdefault(m.group(1),set()).add(os.path.basename(f))
gone=sorted(n for n in used if n in d19 and n not in d110)
print("names used by apps: %d ; defined in luci19 base: %d ; of those not defined in luci110 base: %d"%(len(used),len([n for n in used if n in d19]),len(gone)))
for n in gone: print("  ",n,"<-",",".join(sorted(used[n])))
