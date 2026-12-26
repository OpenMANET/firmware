#!/usr/bin/python3 -I
# exists.py <img19 dir> <img110 dir> <path>... : presence matrix (Y present, x executable, - missing) per image, 1.9 | 1.10
import os,sys
imgs="rpi3-mm6108-sdio rpi3-mm6108-spi rpi4-mm6108-sdio rpi4-mm6108-spi rpi4-mm8108-usb raven-mm8108-usb venice-mm8108-usb halowlink2-mm8108 heltec_ht-hd01-v2-mm6108".split()
def st(root,p):
    q=os.path.join(root,'root',p.lstrip('/'))
    if os.path.islink(q): return 'L'
    if not os.path.exists(q): return '-'
    return 'x' if os.access(q,os.X_OK) and not os.path.isdir(q) else ('d' if os.path.isdir(q) else 'f')
print("%-44s %s | %s   (order: %s)"%("path","1.9","1.10"," ".join(i.split('-')[0][:6]+i[-4:] for i in imgs)))
for p in sys.argv[3:]:
    a="".join(st(os.path.join(sys.argv[1],i),p) for i in imgs); b="".join(st(os.path.join(sys.argv[2],i),p) for i in imgs)
    print("%-44s %s | %s"%(p,a,b))
