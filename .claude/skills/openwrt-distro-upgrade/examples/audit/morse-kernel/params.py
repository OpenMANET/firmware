import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
A=sys.argv[1]
def script_params(root):
    s=open(root+"/lib/netifd/wireless/morse.sh").read()
    names=set()
    for v in ("MM_MOD_INT","MM_MOD_BOOL","MM_MOD_STRING"):
        m=re.search(v+r'="(.*?)"',s,flags=re.S); names|=set(m.group(1).split())
    # literal NAME= tokens added to MOD_PARAMS / DOT11AH_MOD_PARAMS
    for m in re.finditer(r'MOD_PARAMS="[^"]*?\b([a-z0-9_]+)=',s): names.add(m.group(1))
    for f in glob.glob(root+"/etc/modules.d/*"):
        for l in open(f):
            w=l.split()
            if w and w[0]=='morse':
                for t in w[1:]: names.add(t.split('=')[0])
    return names
res={}
for side in ("19","110-build31"):
    for img in sorted(os.listdir(f"{A}/img/{side}")):
        root=f"{A}/img/{side}/{img}/root"
        ko=glob.glob(root+"/lib/modules/*/morse.ko")[0]
        e=Elf(ko); parms=set(x.split(':')[0] for x in e.modinfo().get('parmtype',[]))
        # also __param strings (names are stored as "<name>" in .rodata; __param_str symbols)
        sp=script_params(root)
        res[(side,img)]=(parms,sp)
        print(f"{side} {img}: module params={len(parms)} script-passable={len(sp)} NOT-IN-MODULE={sorted(sp-parms)}")
for img in sorted(os.listdir(f"{A}/img/19")):
    a=res[("19",img)][0]; b=res[("110-build31",img)][0]
    print(f"{img}: module params only in 1.9: {sorted(a-b)} only in 1.10: {sorted(b-a)}")
