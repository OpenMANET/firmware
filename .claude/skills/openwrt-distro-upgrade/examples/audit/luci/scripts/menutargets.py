#!/usr/bin/python3 -I
# menutargets.py <menus json from menu2json.uc> <image root> : for each menu node, check that the action target exists in the image
# (view -> /www/luci-static/resources/view/<path>.js ; template -> ucode .ut or Lua .htm ; call -> Lua controller module ; function -> ucode module)
# and that fs/uci "depends" can be satisfied by files in the image (reports what is missing; uci sections are not evaluated).
import json,sys,os
mm=json.load(open(sys.argv[1])); r=sys.argv[2]
m={}
for f in mm:
    for k in (mm[f] or {}): m[k]=mm[f][k]
def ex(p): return os.path.lexists(os.path.join(r,p.lstrip('/')))
for path in sorted(m):
    n=m[path]; a=n.get('action') or {}; t=a.get('type'); st=[]
    if t=='view':
        if not ex('www/luci-static/resources/view/%s.js'%a['path']): st.append('VIEW-MISSING www/luci-static/resources/view/%s.js'%a['path'])
    elif t=='template':
        p=a['path']
        if not (ex('usr/share/ucode/luci/template/%s.ut'%p) or ex('usr/lib/lua/luci/view/%s.htm'%p)): st.append('TEMPLATE-MISSING '+p)
        elif not ex('usr/share/ucode/luci/template/%s.ut'%p): st.append('lua-template '+p)
    elif t=='call':
        mod=a.get('module','')
        if not ex('usr/lib/lua/%s.lua'%mod.replace('.','/')): st.append('LUA-MODULE-MISSING %s (%s)'%(mod,a.get('function')))
    elif t=='function':
        mod=a.get('module','')
        if not ex('usr/share/ucode/%s.uc'%mod.replace('.','/')): st.append('UCODE-MODULE-MISSING %s (%s)'%(mod,a.get('function')))
    d=n.get('depends') or {}
    fs=d.get('fs')
    if fs:
        alts=fs if isinstance(fs,list) else [fs]
        ok=False; miss=[]
        for alt in alts:
            bad=[]
            for pth,kind in alt.items():
                q=os.path.join(r,pth.lstrip('/'))
                if kind=='absent':
                    if os.path.lexists(q): bad.append(pth+' (must be absent)')
                elif kind=='directory':
                    if not (os.path.isdir(q) and os.listdir(q)): bad.append(pth+' (dir)')
                elif kind=='executable':
                    if not (os.path.isfile(q) and os.access(q,os.X_OK)): bad.append(pth+' (exec)')
                elif kind=='file':
                    if not os.path.isfile(q): bad.append(pth+' (file)')
            ok=ok or not bad
            miss+=bad
        if not ok: st.append('FS-DEPENDS-UNSATISFIED '+','.join(sorted(set(miss))))
    u=d.get('uci')
    if u:
        for cfg in u:
            if not ex('etc/config/'+cfg): st.append('UCI-CONFIG-ABSENT-IN-IMAGE '+cfg)
    for acl in (d.get('acl') or []):
        found=False
        ad=os.path.join(r,'usr/share/rpcd/acl.d')
        for f in os.listdir(ad):
            try:
                if acl in json.load(open(os.path.join(ad,f))): found=True
            except Exception as e: pass
        if not found: st.append('ACL-GROUP-MISSING '+acl)
    if st: print(path, '['+str(t)+']', ' ; '.join(st))
