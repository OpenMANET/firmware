# Compare two Morse BCF files (ELF32) section by section. Data only.
# usage: python3 -I bcfcmp.py <old.bin> <new.bin>   |  python3 -I bcfcmp.py --list <file.bin>
import sys,os,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
def secs(p):
    e=Elf(p); out={}
    for s in e.sh:
        if s['n'] and s['type']!=8: out[s['n']]=e.d[s['off']:s['off']+s['size']]
    return out
if sys.argv[1]=='--list':
    for n,b in secs(sys.argv[2]).items(): print(f"{n:24s} {len(b):6d} {hashlib.sha256(b).hexdigest()[:12]}")
    sys.exit()
a,b=secs(sys.argv[1]),secs(sys.argv[2])
for n in sorted(set(a)|set(b)):
    if n not in a: print(f"  ONLY-NEW {n} ({len(b[n])} B)")
    elif n not in b: print(f"  ONLY-OLD {n} ({len(a[n])} B)")
    elif a[n]!=b[n]:
        x,y=a[n],b[n]; nd=sum(1 for i in range(min(len(x),len(y))) if x[i]!=y[i])
        print(f"  DIFF     {n}: {len(x)} -> {len(y)} B, differing bytes in common part: {nd}")
    else: print(f"  same     {n} ({len(a[n])} B)")
