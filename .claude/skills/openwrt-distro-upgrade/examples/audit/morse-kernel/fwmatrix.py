import sys,os,glob,collections
W=sys.argv[1]
imgs=["rpi3-mm6108-sdio","rpi3-mm6108-spi","rpi4-mm6108-sdio","rpi4-mm6108-spi","rpi4-mm8108-usb","raven-mm8108-usb","venice-mm8108-usb","halowlink2-mm8108","heltec_ht-hd01-v2-mm6108"]
def load(side,img):
    d={}
    for l in open(f"{W}/fw-{side}-{img}.txt"):
        l=l.rstrip("\n")
        if l.startswith("LINK->"):
            # LINK->target path ; path may contain spaces, target may too; split at ' lib/firmware'
            i=l.index(" lib/firmware")
            d[l[i+1:]]=("L:"+l[6:i],0)
        else:
            h,sz,p=l.split(" ",2)
            d[p]=(h[:12],int(sz))
    return d
data={(s,i):load(s,i) for s in ("19","110-build31") for i in imgs}
names=sorted(set(p for d in data.values() for p in d))
filt=sys.argv[2] if len(sys.argv)>2 else ""
print("file | "+" | ".join(f"{k}" for k in range(1,10))+"   (cols = images in order: "+", ".join(imgs)+"; each cell 1.9-hash/1.10-hash, '-' = absent, '=' same on both sides)")
for n in names:
    if filt and filt not in n: continue
    cells=[]
    for i in imgs:
        a=data[("19",i)].get(n); b=data[("110-build31",i)].get(n)
        if a and b and a==b: cells.append("= "+a[0][:8])
        else: cells.append(f"{a[0][:8] if a else '-'}/{b[0][:8] if b else '-'}")
    if len(set(cells))==1: print(f"{n} | ALL: {cells[0]}")
    else: print(f"{n} | "+" | ".join(cells))
