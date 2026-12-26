#!/usr/bin/python3 -I
# For each in-scope script in a 1.10 image: list external commands that resolve in the image, and how they resolve in 1.9 vs 1.10.
import os, re, sys
r110, r19, listfile, img = sys.argv[1:5]
PATHS=("usr/sbin","usr/bin","sbin","bin")
def res(root, cmd):
    cands=[cmd.lstrip("/")] if cmd.startswith("/") else [os.path.join(d,cmd) for d in PATHS]
    for c in cands:
        p=os.path.join(root,c)
        if os.path.lexists(p):
            t=os.readlink(p) if os.path.islink(p) else "file"
            return "/"+c+("->"+t if t!="file" else "")
    return None
tok=re.compile(r'(?<![A-Za-z0-9_$./-])([a-z][a-z0-9_.+-]{1,30}|/(?:usr/|s?bin/|etc/init\.d/)[A-Za-z0-9_./+-]+)(?![A-Za-z0-9_=/(-])')
seen={}
for line in open(listfile, errors="replace"):
    parts=line.rstrip("\n").split("\t")
    if len(parts)<4 or parts[0]!=img: continue
    p,f=parts[1],parts[2]
    try: txt=open(r110+f,errors="replace").read()
    except Exception: continue
    first=txt.split("\n",1)[0]
    if not (first.startswith("#!") or first.startswith("#/bin/sh") or any(x in f for x in ("/uci-defaults/","/board.d/","/preinit/","/hotplug.d/","/netifd/proto/","/libexec/","/rpcd/ucode/"))): continue
    for n,l in enumerate(txt.split("\n"),1):
        if l.strip().startswith("#"): continue
        for c in tok.findall(l):
            a=res(r110,c)
            if a is None: continue
            b=res(r19,c)
            seen.setdefault((p,f,c),(n,a,b))
for (p,f,c),(n,a,b) in sorted(seen.items()):
    print("\t".join([img,p,f,str(n),c,a,str(b)]))
