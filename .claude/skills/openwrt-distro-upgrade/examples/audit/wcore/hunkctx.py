#!/usr/bin/env python3
# For each hunk of a unified patch: find the added-lines block in the patched file of tree A and tree B,
# and report the enclosing C function (nearest preceding line that starts at column 0 with an identifier and '(')
# plus N lines of context around; say whether the context text is identical.
import sys,re,os
patch,ta,tb=sys.argv[1:4]
N=int(sys.argv[4]) if len(sys.argv)>4 else 6
cur=None;hunks=[]
for l in open(patch,errors='replace').read().split('\n'):
    if l.startswith('+++ '):
        cur=l[4:].split('\t')[0]
        cur=cur.split('/',1)[1] if '/' in cur else cur
    elif l.startswith('@@') and cur:
        hunks.append([cur,l,[]])
    elif hunks and cur and (l.startswith('+') or l.startswith('-') or l.startswith(' ')) and not l.startswith('+++') and not l.startswith('---'):
        hunks[-1][2].append(l)
def find(tree,f,added):
    p=os.path.join(tree,f)
    if not os.path.exists(p): return None
    L=open(p,errors='replace').read().split('\n')
    n=len(added)
    res=[]
    for i in range(len(L)-n+1):
        if L[i:i+n]==added:
            j=i
            fn='?'
            while j>=0:
                if re.match(r'^[A-Za-z_].*\(',L[j]) and not L[j].startswith('static const') : fn=L[j]; break
                j-=1
            res.append((i+1,fn,'\n'.join(L[max(0,i-N):i+n+N])))
    return res
for f,hdr,body in hunks:
    # split into contiguous added blocks
    blocks=[];b=[]
    for l in body:
        if l.startswith('+'): b.append(l[1:])
        else:
            if b: blocks.append(b); b=[]
    if b: blocks.append(b)
    removed=[l[1:] for l in body if l.startswith('-')]
    for blk in blocks:
        ra=find(ta,f,blk); rb=find(tb,f,blk)
        def d(r):
            if r is None: return 'FILE-MISSING'
            if not r: return 'NOT-FOUND'
            return '; '.join('line %d in [%s]'%(x[0],x[1].strip()[:70]) for x in r)
        same = (ra and rb and [x[2] for x in ra]==[x[2] for x in rb])
        print('%s %s  +%d lines (first: %s)'%(f,hdr.split('@@')[1].strip(),len(blk),blk[0].strip()[:60]))
        print('    A: %s'%d(ra)); print('    B: %s'%d(rb)); print('    context(+-%d) identical: %s'%(N,bool(same)))
    if removed and not blocks:
        print('%s %s  removal-only hunk'%(f,hdr))
