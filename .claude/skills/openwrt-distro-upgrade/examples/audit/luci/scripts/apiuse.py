#!/usr/bin/python3 -I
# apiuse.py <luci19 dir> <luci110 dir> <js files...>
# For every "<module alias>.<member>" used in the given JS files (module = a luci-base module the file requires),
# report whether <member> is defined in that module's source in luci19 and in luci110.
import re,sys,os
l19,l110=sys.argv[1],sys.argv[2]
RES='modules/luci-base/htdocs/luci-static/resources/'
modfile={'form':'form.js','ui':'ui.js','uci':'uci.js','network':'network.js','firewall':'firewall.js','rpc':'rpc.js','fs':'fs.js','dom':'luci.js','poll':'luci.js','request':'luci.js','view':'luci.js','baseclass':'luci.js','tools.widgets':'tools/widgets.js','halow':'halow.js','validation':'validation.js','L':'luci.js'}
src={}
def defined(tree,mod,member):
    p=os.path.join(tree,RES,modfile[mod])
    if p not in src: src[p]=open(p,errors='replace').read() if os.path.exists(p) else ''
    t=src[p]
    pats=[r'(^|[\s,{])%s\s*[:(]'%re.escape(member), r'(^|[\s,{])%s\s*=\s*'%re.escape(member), r'\b%s\s*:\s*function'%re.escape(member), r'^\s*(async\s+|static\s+|get\s+|set\s+)?%s\s*\('%re.escape(member), r'\b(const|var|let)\s+%s\b'%re.escape(member), r'^\s*%s\s*,?\s*$'%re.escape(member)]
    return any(re.search(x,t,re.M) for x in pats)
rows={}
for f in sys.argv[3:]:
    t=open(f,errors='replace').read()
    alias={'L':'L'}
    for m in re.finditer(r"^'require ([^']+)'",t,re.M):
        spec=m.group(1).strip()
        mm=re.match(r'(\S+)\s+as\s+(\S+)',spec)
        mod,al=(mm.group(1),mm.group(2)) if mm else (spec,spec.split('.')[-1])
        if mod in modfile: alias[al]=mod
    for al,mod in alias.items():
        for m in re.finditer(r'(?<![\w.$])%s\.([A-Za-z_]\w*)'%re.escape(al),t):
            rows.setdefault((mod,m.group(1)),set()).add(os.path.basename(f))
bad=0
for (mod,mem),fs in sorted(rows.items()):
    d19=defined(l19,mod,mem); d110=defined(l110,mod,mem)
    if not d110:
        bad+=1; print("%-14s %-34s in19=%-5s in110=%-5s used by %s"%(mod,mem,d19,d110,",".join(sorted(fs))))
print("checked %d distinct module.member uses; %d not found in luci110"%(len(rows),bad))
