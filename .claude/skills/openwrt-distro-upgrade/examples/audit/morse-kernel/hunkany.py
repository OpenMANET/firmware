#!/usr/bin/env python3
# For every added line of a patch that is NOT in the same file of <tree>: is it anywhere else in the tree (include/, net/, drivers/)?
# usage: python3 -I hunkany.py <patch> <tree>
import sys,re,os
patch,tree=sys.argv[1],sys.argv[2]
def norm(s): return re.sub(r'\s+',' ',s.strip())
TRIV={'','{','}','};','else','} else {','break;','return;','#endif','#else','/*','*/','continue;','return 0;','out:','} else','do {','rcu_read_unlock();','rcu_read_lock();','return ret;','return false;','return true;','int ret;','int i;','default:','u8 *pos;','int err;','return err;','goto out;','struct sk_buff *skb;','return -EINVAL;','return NULL;','return;','*'}
idx={}
for top in ('include','net','drivers','backport-include'):
    for dp,dn,fn in os.walk(os.path.join(tree,top)):
        for f in fn:
            if not f.endswith(('.c','.h')): continue
            p=os.path.join(dp,f); rel=os.path.relpath(p,tree)
            for i,l in enumerate(open(p,errors='replace'),1):
                idx.setdefault(norm(l),[]).append(f"{rel}:{i}")
cur=None;hn=0;same=0;else_=0;none=0
for l in open(patch,errors='replace').read().split('\n'):
    if l.startswith('+++ '):
        p=l[4:].split('\t')[0]; cur=p.split('/',1)[1] if '/' in p else p; hn=0; continue
    if l.startswith('@@'): hn+=1; continue
    if cur is None or not l.startswith('+'): continue
    x=norm(l[1:])
    if x in TRIV: continue
    locs=idx.get(x,[])
    if any(a.split(':')[0]==cur for a in locs): same+=1; continue
    if locs: else_+=1; print(f"ELSEWHERE {cur} #{hn}: {x[:110]}  -> {locs[0]}{' (+%d)'%(len(locs)-1) if len(locs)>1 else ''}")
    else: none+=1; print(f"ABSENT    {cur} #{hn}: {x[:150]}")
print(f"TOTAL same-file={same} elsewhere={else_} absent={none}")
