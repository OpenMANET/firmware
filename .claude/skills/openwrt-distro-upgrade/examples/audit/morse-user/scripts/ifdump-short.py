#!/usr/bin/env python3
# ifdump-short.py <ifdump.json>... : one line per interface (name, up, available, device, errors)
import json,sys
for p in sys.argv[1:]:
    print('==',p)
    try: d=json.load(open(p))
    except Exception as e: print('  unreadable',e); continue
    for i in d.get('interface',[]):
        print('  %-9s up=%-5s available=%-5s device=%-10s errors=%s'%(i.get('interface'),i.get('up'),i.get('available'),i.get('device'),[e.get('code') for e in i.get('errors',[])]))
