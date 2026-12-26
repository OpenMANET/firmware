#!/usr/bin/env python3
# For every hunk of a patch: are its added lines present in the given trees (same file)?
# usage: hunkcheck.py <patch> <label=tree> [<label=tree> ...]   ; -v prints missing lines
import sys,re,os
args=[a for a in sys.argv[1:] if a!='-v']; verbose='-v' in sys.argv
patch=args[0]; trees=[a.split('=',1) for a in args[1:]]
def norm(s): return re.sub(r'\s+',' ',s.strip())
TRIV={'','{','}','};','else','} else {','break;','return;','#endif','#else','/*','*/','continue;','return 0;','out:','} else','do {','rcu_read_unlock();','rcu_read_lock();','return ret;','return false;','return true;','int ret;','int i;','default:','u8 *pos;','int err;','return err;','goto out;','struct sk_buff *skb;','return -EINVAL;','return NULL;','return;'}
files=[];cur=None;h=None
for l in open(patch,errors='replace').read().split('\n'):
    if l.startswith('--- '): old=l[4:].split('\t')[0]; continue
    if l.startswith('+++ '):
        p=l[4:].split('\t')[0]
        p=p.split('/',1)[1] if '/' in p else p
        cur={'file':p,'hunks':[]}; files.append(cur); h=None; continue
    if l.startswith('@@') and cur is not None:
        h={'hdr':l,'add':[],'del':[]}; cur['hunks'].append(h); continue
    if h is None: continue
    if l.startswith('+'): h['add'].append(l[1:])
    elif l.startswith('-'): h['del'].append(l[1:])
cache={}
def lines(tree,f):
    k=(tree,f)
    if k not in cache:
        p=os.path.join(tree,f)
        cache[k]=set(norm(x) for x in open(p,errors='replace')) if os.path.exists(p) else None
    return cache[k]
tot={lab:[0,0] for lab,_ in trees}
for f in files:
    for i,h in enumerate(f['hunks'],1):
        add=[norm(x) for x in h['add'] if norm(x) not in TRIV]
        dele=[norm(x) for x in h['del'] if norm(x) not in TRIV]
        row=f"{f['file']} #{i} {h['hdr'][:70]} +{len(add)} -{len(dele)}"
        outs=[];miss={}
        for lab,tree in trees:
            s=lines(tree,f['file'])
            if s is None: outs.append(f"{lab}:NOFILE"); continue
            fa=[x for x in add if x in s]; 
            fd=[x for x in dele if x in s]
            tot[lab][0]+=len(fa); tot[lab][1]+=len(add)
            outs.append(f"{lab}:add {len(fa)}/{len(add)} del-still-present {len(fd)}/{len(dele)}")
            miss[lab]=[x for x in add if x not in s]
        print(row+" | "+" | ".join(outs))
        if verbose:
            for lab in miss:
                for x in miss[lab]: print(f"      MISSING[{lab}]: {x[:150]}")
print("TOTAL "+" ".join(f"{lab}:{a}/{b}" for lab,(a,b) in tot.items()))
