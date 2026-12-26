#!/usr/bin/python3 -I
# Compare installed files of in-scope packages between a 1.9 image root and a 1.10 image root.
import os, sys, subprocess, stat, hashlib
r19, r110, outdir, tag = sys.argv[1:5]
PK = ["alfred","avahi-daemon-service-http","avahi-daemon-service-ssh","avahi-dbus-daemon","avahi-utils",
 "libavahi-client","libavahi-dbus-support","batctl-full","kmod-batman-adv","bluez-alsa","bsp-common","bsp-bcm271x",
 "bsp-halowlink2","bsp-ht-hd01-v2","bsp-raven","bsp-venice","camera-onvif-server","gpsd","gpsd-clients","gpsd-utils",
 "libgps","libcamera","libcamera-utils","mediamtx","openmanet_mesh11sd","openmanetd","openvlm","rpi-bluez-firmware",
 "videorate","tailscale","ht-service","adsbtocot","aiscot","halow-scanner","mavp2p","python3-aircot","python3-pytak",
 "python3-pyrtlsdr","python3-websockets10"]
ALIAS19={"libgps":"libgps30"}; ALIAS110={"libgps":"libgps31"}
def lst(root, rel):
    p=os.path.join(root, rel)
    if not os.path.exists(p): return None
    out=[]
    for l in open(p, errors="replace"):
        l=l.strip()
        if l: out.append("/"+l.lstrip("/"))
    return out
def kind(p):
    if os.path.islink(p): return "link->"+os.readlink(p)
    if not os.path.exists(p): return "MISSING"
    if os.path.isdir(p): return "dir"
    with open(p,"rb") as f: h=f.read(4)
    if h==b"\x7fELF": return "ELF"
    return "file"
def sha(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest()[:12]
def elf(p):
    try:
        o=subprocess.run(["readelf","-hd",p],capture_output=True,text=True).stdout
    except Exception as e: return ("?",[])
    mach=""; need=[]
    for l in o.splitlines():
        if "Machine:" in l: mach=l.split(":",1)[1].strip()
        if "(NEEDED)" in l: need.append(l.split("[")[1].rstrip("]"))
    return mach,need
def haslib(root,n):
    for d in ("lib","usr/lib"):
        if os.path.lexists(os.path.join(root,d,n)): return True
    return False
rows=[]; summ=[]
for pk in PK:
    a=lst(r19,"usr/lib/opkg/info/%s.list"%ALIAS19.get(pk,pk)); b=lst(r110,"lib/apk/packages/%s.list"%ALIAS110.get(pk,pk))
    if a is None and b is None: continue
    if a is None: summ.append((pk,"ONLY-1.10",len(b),"")); a=[]
    elif b is None: summ.append((pk,"ONLY-1.9",len(a),"")); b=[]
    sa=set(a); sb=set(b)
    # ABI-renamed libs: normalise libgps.so.30 -> libgps.so.N
    for f in sorted(sa-sb): rows.append((pk,f,"only-1.9",kind(r19+f),""))
    for f in sorted(sb-sa):
        k=kind(r110+f); extra=""
        if k=="ELF":
            m,n=elf(r110+f); miss=[x for x in n if not haslib(r110,x)]
            extra="%s; NEEDED-missing=%s"%(m,miss)
        rows.append((pk,f,"only-1.10",k,extra))
    same=diff=0
    for f in sorted(sa&sb):
        pa=r19+f; pb=r110+f; ka=kind(pa); kb=kind(pb)
        if ka!=kb: rows.append((pk,f,"kind-differs","%s | %s"%(ka,kb),"")); diff+=1; continue
        if ka in ("dir","MISSING") or ka.startswith("link"):
            if ka=="MISSING": rows.append((pk,f,"MISSING-both","",""))
            same+=1; continue
        ma=stat.S_IMODE(os.lstat(pa).st_mode); mb=stat.S_IMODE(os.lstat(pb).st_mode)
        md="" if ma==mb else "mode %o->%o"%(ma,mb)
        if ka=="ELF":
            (m1,n1),(m2,n2)=elf(pa),elf(pb)
            miss=[x for x in n2 if not haslib(r110,x)]
            nd="" if n1==n2 else "NEEDED %s -> %s"%(",".join(n1),",".join(n2))
            rows.append((pk,f,"ELF","%s | %s"%(m1,m2),"; ".join(x for x in [md,nd,("NEEDED-missing=%s"%miss) if miss else ""] if x)))
            same+=1
        else:
            if sha(pa)==sha(pb):
                same+=1
                if md: rows.append((pk,f,"same-content",md,""))
            else:
                diff+=1; rows.append((pk,f,"CONTENT-DIFFERS",md,""))
    summ.append((pk,"both","19:%d 110:%d"%(len(a),len(b)),"same/elf=%d differ=%d only19=%d only110=%d"%(same,diff,len(sa-sb),len(sb-sa))))
with open(os.path.join(outdir,tag+".rows.tsv"),"w") as f:
    for r in rows: f.write("\t".join(map(str,r))+"\n")
with open(os.path.join(outdir,tag+".summary.tsv"),"w") as f:
    for r in summ: f.write("\t".join(map(str,r))+"\n")
