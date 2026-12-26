#!/usr/bin/python3 -I
# usage: t2_wopts.py <1.9 image root> <1.10 image root>
# 1.9 side: option names declared with config_add_<type> in /lib/netifd/wireless/mac80211.sh, /lib/netifd/hostapd.sh
#           and /lib/netifd/netifd-wireless.sh (the mac80211 handler of 24.10).
# 1.10 side: property names in /usr/share/schema/wireless.*.json (used by the ucode mac80211 handler of 25.12).
# Prints the 1.9 names that no 1.10 schema declares. Also the same comparison for the Morse shell handler
# /lib/netifd/wireless/morse.sh (config_add_* in both versions).
import sys,re,json,glob
def decl(files):
    s=set()
    for f in files:
        txt=open(f,errors='replace').read().replace('\\\n',' ')
        for m in re.finditer(r'config_add_(?:string|int|boolean|array|double)\s+([^\n;#]*)',txt):
            for w in m.group(1).split():
                w=w.strip('\'"'); w=w.split(':')[0]
                if re.fullmatch(r'[A-Za-z0-9_]+',w): s.add(w)
    return s
def schema(root):
    s=set()
    def walk(o):
        if isinstance(o,dict):
            for k,v in o.items():
                if k=='properties' and isinstance(v,dict): s.update(v.keys())
                walk(v)
        elif isinstance(o,list):
            for x in o: walk(x)
    for f in sorted(glob.glob(root+'/usr/share/schema/wireless.*.json')): walk(json.load(open(f)))
    return s
a,b=sys.argv[1].rstrip('/'),sys.argv[2].rstrip('/')
o19=decl([a+'/lib/netifd/wireless/mac80211.sh',a+'/lib/netifd/hostapd.sh',a+'/lib/netifd/netifd-wireless.sh'])
s110=schema(b)
print(f"1.9 mac80211/hostapd declared option names: {len(o19)}; 1.10 schema property names: {len(s110)}")
print("declared in 1.9, in no 1.10 schema:", ' '.join(sorted(o19-s110)))
m19=decl([a+'/lib/netifd/wireless/morse.sh']); m110=decl([b+'/lib/netifd/wireless/morse.sh'])
print(f"Morse handler: 1.9 declares {len(m19)}, 1.10 declares {len(m110)}; only in 1.9: {' '.join(sorted(m19-m110)) or '(none)'}; only in 1.10: {' '.join(sorted(m110-m19)) or '(none)'}")
h19=decl([a+'/lib/netifd/hostapd.sh']); h110=decl([b+'/lib/netifd/hostapd.sh'])
print(f"hostapd.sh (used by the Morse handler): 1.9 declares {len(h19)}, 1.10 declares {len(h110)}; only in 1.9: {' '.join(sorted(h19-h110)) or '(none)'}; only in 1.10: {' '.join(sorted(h110-h19)) or '(none)'}")
