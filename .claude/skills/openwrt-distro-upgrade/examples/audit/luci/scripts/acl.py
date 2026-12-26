#!/usr/bin/python3 -I
# acl.py <image root> : print union of all ACL grants (all groups, read+write) as TSV: scope  pattern  perms/methods  group(s)
import json,sys,os,glob
root=sys.argv[1]
out={}
for f in sorted(glob.glob(os.path.join(root,'usr/share/rpcd/acl.d/*.json'))):
    d=json.load(open(f))
    for group,spec in d.items():
        for rw in ('read','write'):
            for scope,val in (spec.get(rw) or {}).items():
                if isinstance(val,dict):
                    for k,v in val.items():
                        for x in (v if isinstance(v,list) else [v]):
                            out.setdefault((scope,k,x),set()).add(group+':'+rw)
                elif isinstance(val,list):
                    for k in val: out.setdefault((scope,k,rw),set()).add(group+':'+rw)
for (scope,k,x),g in sorted(out.items()): print(scope,k,x,",".join(sorted(g)),sep='\t')
