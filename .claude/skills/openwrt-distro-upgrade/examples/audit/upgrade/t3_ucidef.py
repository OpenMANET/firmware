#!/usr/bin/python3 -I
# usage: t3_ucidef.py <img19 dir> <img110 dir>
# Lists every /etc/uci-defaults script of all nine images in both versions with its md5 (first 8 hex digits)
# and the images that carry it: same / CHANGED / NEW-in-1.10 / GONE-in-1.9.
import sys,os,hashlib,collections
short={'halowlink2-mm8108':'hl2','heltec_ht-hd01-v2-mm6108':'hd01','raven-mm8108-usb':'raven','rpi3-mm6108-sdio':'3sd','rpi3-mm6108-spi':'3sp','rpi4-mm6108-sdio':'4sd','rpi4-mm6108-spi':'4sp','rpi4-mm8108-usb':'4usb','venice-mm8108-usb':'ven'}
def scan(d):
    r=collections.defaultdict(lambda: collections.defaultdict(list))
    for img in sorted(os.listdir(d)):
        u=os.path.join(d,img,'root/etc/uci-defaults')
        for f in sorted(os.listdir(u)):
            r[f][hashlib.md5(open(os.path.join(u,f),'rb').read()).hexdigest()[:8]].append(short.get(img,img))
    return r
a,b=scan(sys.argv[1]),scan(sys.argv[2])
def fmt(x): return ' '.join(f"{h}[{'all9' if len(v)==9 else ','.join(v)}]" for h,v in x.items())
for n in sorted(set(a)|set(b)):
    st='NEW-in-1.10' if n not in a else 'GONE-in-1.10' if n not in b else 'same' if a[n]==b[n] else 'CHANGED'
    print(f"{n:45s} {st:32s} 1.9: {fmt(a.get(n,{}))} | 1.10: {fmt(b.get(n,{}))}")
