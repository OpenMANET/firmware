# dump one section of a BCF as hex / text. usage: python3 -I bcfsec.py <file> <section> [text]
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
e=Elf(sys.argv[1]); b=e.sec(sys.argv[2])
if b is None: print("no section"); sys.exit()
if len(sys.argv)>3: print(b.decode(errors='replace'))
else:
    for i in range(0,len(b),16): print(f"{i:04x}: "+' '.join(f"{x:02x}" for x in b[i:i+16]))
