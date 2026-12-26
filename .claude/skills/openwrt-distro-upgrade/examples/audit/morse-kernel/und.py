import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
for p in sys.argv[1:]:
    print("\n".join(Elf(p).undefined()))
