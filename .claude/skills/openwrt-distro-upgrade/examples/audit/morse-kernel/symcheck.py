#!/usr/bin/env python3
# For every image: undefined symbols of morse.ko (and optionally other modules) must be exported by a module in the same
# image or be present in the kernel image's exported-symbol strings. Also prints vermagic / depends.
import sys,os,re,lzma,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
A=sys.argv[1]; target=sys.argv[2] if len(sys.argv)>2 else 'morse.ko'
imgs=["rpi3-mm6108-sdio","rpi3-mm6108-spi","rpi4-mm6108-sdio","rpi4-mm6108-spi","rpi4-mm8108-usb","raven-mm8108-usb","venice-mm8108-usb","halowlink2-mm8108","heltec_ht-hd01-v2-mm6108"]
def kernel_blob(img):
    b=f"{img}/boot"
    for n in ('kernel8.img','Image'):
        if os.path.exists(f"{b}/{n}"): return open(f"{b}/{n}",'rb').read(), n
    u=open(f"{b}/uImage",'rb').read()
    assert u[:4]==b'\x27\x05\x19\x56'
    comp=u[31]; body=u[64:]
    if comp==3:
        # lzma-alone stream; OpenWrt writes unknown size -> use raw decoder with header props
        dec=lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
        try: out=dec.decompress(body)
        except lzma.LZMAError as e: raise
        return out, 'uImage(lzma)'
    return body,'uImage(comp=%d)'%comp
for side in ("19","110-build31"):
    for img in imgs:
        root=f"{A}/img/{side}/{img}"
        mods=glob.glob(f"{root}/root/lib/modules/*/*.ko")
        kb,kn=kernel_blob(root)
        # for mips uImage the lzma payload may itself be a loader + kernel; collect strings anyway
        class K:
            def __contains__(self,u): return (u.encode()+b'\0') in kb
        kstr=K()
        exp={}
        for m in mods:
            try: e=Elf(m)
            except Exception as ex: print("ELFERR",m,ex); continue
            for n in e.exports(): exp.setdefault(n,[]).append(os.path.basename(m))
        tm=[m for m in mods if os.path.basename(m)==target]
        if not tm: print(f"{side} {img}: no {target}"); continue
        e=Elf(tm[0]); und=e.undefined(); mi=e.modinfo()
        prov={}; missing=[]
        for u in und:
            if u in exp: prov.setdefault(exp[u][0],[]).append(u)
            elif u in kstr: prov.setdefault('vmlinux',[]).append(u)
            else: missing.append(u)
        print(f"{side} {img}: {target} undefined={len(und)} kernel={kn}({len(kb)} bytes) vermagic='{mi.get('vermagic',['?'])[0]}' depends='{mi.get('depends',['?'])[0]}' version='{mi.get('version',['-'])[0]}'")
        print("   providers: "+", ".join(f"{k}:{len(v)}" for k,v in sorted(prov.items())))
        print("   MISSING: "+(", ".join(missing) if missing else "none"))
        if len(sys.argv)>3:
            for k in sorted(prov):
                if k!='vmlinux': print(f"   from {k}: "+" ".join(sorted(prov[k])))
