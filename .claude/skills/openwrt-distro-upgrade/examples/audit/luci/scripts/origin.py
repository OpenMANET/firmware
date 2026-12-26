#!/usr/bin/python3 -I
# For every file under <root>/www of an image: find the source file it was built from.
# usage: origin.py <image root> <jsmin> <label=srcdir>...   (first match wins, order = priority)
# output: TSV  path  status  srclabel  srcpath   (status: RAW = byte-identical, JSMIN = identical after jsmin, CSS = css (not byte comparable), NOSRC, DIFF)
import os,sys,subprocess,hashlib
root=sys.argv[1]; jsmin=sys.argv[2]; srcs=[a.split('=',1) for a in sys.argv[3:]]
idx={}  # rel www path -> [(label, srcfile)]
for label,d in srcs:
    for dp,dn,fn in os.walk(d):
        if '/htdocs' in dp+'/' :
            rel=dp.split('/htdocs',1)[1].lstrip('/')
            for f in fn:
                idx.setdefault(os.path.join(rel,f),[]).append((label,os.path.join(dp,f)))
        # packages that install to /www via "root/www" or files/
        for marker in ('/root/www','/files/www'):
            if marker in dp+'/':
                rel=dp.split(marker,1)[1].lstrip('/')
                for f in fn:
                    idx.setdefault(os.path.join(rel,f),[]).append((label,os.path.join(dp,f)))
cache={}
def mini(p):
    if p not in cache:
        cache[p]=subprocess.run([jsmin],stdin=open(p,'rb'),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout
    return cache[p]
www=os.path.join(root,'www')
for dp,dn,fn in sorted(os.walk(www)):
    for f in sorted(fn):
        p=os.path.join(dp,f); rel=os.path.relpath(p,www)
        if os.path.islink(p):
            print(rel,'SYMLINK',os.readlink(p),'',sep='\t'); continue
        data=open(p,'rb').read()
        cands=idx.get(rel,[])
        if not cands:
            print(rel,'NOSRC','','',sep='\t'); continue
        res=None; matches=[]
        for label,sp in cands:
            sd=open(sp,'rb').read()
            if sd==data: matches.append(('RAW',label,sp))
            elif rel.endswith('.js') and mini(sp)==data: matches.append(('JSMIN',label,sp))
        if matches:
            print(rel,matches[0][0],",".join(m[1] for m in matches),matches[0][2],sep='\t')
        else:
            st='CSS' if rel.endswith('.css') else 'DIFF'
            print(rel,st,",".join(c[0] for c in cands),cands[0][1],sep='\t')
