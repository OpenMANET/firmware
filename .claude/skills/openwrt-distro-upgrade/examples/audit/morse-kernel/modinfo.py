# print selected .modinfo keys of kernel modules. usage: python3 -I modinfo.py <key,key> <file.ko>...
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
keys=sys.argv[1].split(',')
for p in sys.argv[2:]:
    mi=Elf(p).modinfo()
    for k in keys:
        for v in mi.get(k,[]): print(f"{os.path.basename(p)}: {k}={v}")
