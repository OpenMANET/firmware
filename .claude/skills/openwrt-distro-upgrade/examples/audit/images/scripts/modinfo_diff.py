#!/usr/bin/env python3
# Compare .modinfo strings (parm, parmtype, alias, firmware, depends, license, version...) of one module between 1.9 and 1.10 for all images.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from elflib import Elf
mod = sys.argv[1]
def modinfo(p):
    e = Elf(p)
    s = e.section('.modinfo')
    if s is None: return None
    d = e.secdata(s)
    return sorted(x.decode('latin-1') for x in d.split(b'\0') if x)
for img in IMAGES:
    res = []
    for v, kv in (('19', '6.6.138'), ('110', '6.12.122')):
        p = f'{root(v, img)}/lib/modules/{kv}/{mod}.ko'
        res.append(modinfo(p) if os.path.exists(p) else None)
    a, b = res
    if a is None or b is None:
        print(f'{img}: {mod}.ko present 1.9={a is not None} 1.10={b is not None}'); continue
    strip = lambda l: [x for x in l if not x.startswith(('vermagic=', 'srcversion=', 'name='))]
    sa, sb = set(strip(a)), set(strip(b))
    print(f'{img}: modinfo entries 1.9={len(a)} 1.10={len(b)} only-1.9={sorted(sa - sb)} only-1.10={sorted(sb - sa)}')
