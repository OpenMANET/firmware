import sys,os,re,glob
A=sys.argv[1]
imgs=["rpi3-mm6108-sdio","rpi3-mm6108-spi","rpi4-mm6108-sdio","rpi4-mm6108-spi","rpi4-mm8108-usb","raven-mm8108-usb","venice-mm8108-usb","halowlink2-mm8108","heltec_ht-hd01-v2-mm6108"]
def opkg(root):
    ver={}
    cur=None
    for l in open(root+"/usr/lib/opkg/status",errors="replace"):
        if l.startswith("Package: "): cur=l.split()[1]
        elif l.startswith("Version: ") and cur: ver[cur]=l.split()[1]
    own={}
    for f in glob.glob(root+"/usr/lib/opkg/info/*.list"):
        p=os.path.basename(f)[:-5]
        for l in open(f,errors="replace"):
            own.setdefault(l.strip().lstrip("/"),[]).append(p)
    return ver,own
def apk(root):
    ver={};own={}
    cur=None;d=None
    for l in open(root+"/lib/apk/db/installed",errors="replace"):
        l=l.rstrip("\n")
        if l.startswith("P:"): cur=l[2:]
        elif l.startswith("V:"): ver[cur]=l[2:]
        elif l.startswith("F:"): d=l[2:]
        elif l.startswith("R:"): own.setdefault((d+"/" if d else "")+l[2:],[]).append(cur)
    return ver,own
pat=re.compile(sys.argv[2])
for img in imgs:
    for side,fn in (("19",opkg),("110-build31",apk)):
        root=f"{A}/img/{side}/{img}/root"
        ver,own=fn(root)
        res={}
        for dp,dn,fns in os.walk(root):
            for f in fns:
                rel=os.path.relpath(os.path.join(dp,f),root)
                if pat.search(rel):
                    o=own.get(rel,["<NO OWNER>"])
                    for x in o: res.setdefault(x,[]).append(rel)
        print(f"## {img} {side}")
        for p in sorted(res):
            print(f"  {p} {ver.get(p,'?')}: {len(res[p])} files" + ("" if len(res[p])>6 else ": "+", ".join(sorted(res[p]))))
