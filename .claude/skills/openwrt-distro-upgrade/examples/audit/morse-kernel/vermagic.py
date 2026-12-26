import sys,os,glob,lzma
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
A=sys.argv[1]
for side in ("19","110-build31"):
    for img in sorted(os.listdir(f"{A}/img/{side}")):
        b=f"{A}/img/{side}/{img}/boot"
        kb=None
        for n in ('kernel8.img','Image'):
            if os.path.exists(f"{b}/{n}"): kb=open(f"{b}/{n}",'rb').read()
        if kb is None:
            u=open(f"{b}/uImage",'rb').read(); kb=lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(u[64:])
        vm=set(); bad=[]
        mods=glob.glob(f"{A}/img/{side}/{img}/root/lib/modules/*/*.ko")
        for m in mods:
            v=Elf(m).modinfo().get('vermagic',['?'])[0]; vm.add(v)
        res=[(v, (v.encode() in kb)) for v in vm]
        print(f"{side} {img}: modules={len(mods)} distinct vermagic={res} moddir={sorted(set(os.path.basename(os.path.dirname(m)) for m in mods))}")
