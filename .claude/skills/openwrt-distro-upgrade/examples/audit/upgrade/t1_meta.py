#!/usr/bin/python3 -I
# usage: t1_meta.py   (run in the work folder)
# Compares the fwtool metadata of the 1.9 and 1.10 sysupgrade images (meta/*.json, extracted with the build
# tree's host fwtool: fwtool -i <out.json> <image>; for .img.gz the metadata trailer is appended after the gzip data).
import json,glob,os,re
m={}
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'meta','*.json'))):
    b=os.path.basename(f); k=re.sub(r'^(b19|build31)-openmanet-[0-9.]+-','',b); k=re.sub(r'-squashfs.*','',k)
    m.setdefault(k,{})['19' if b.startswith('b19') else '110']=json.load(open(f))
for n,v in sorted(m.items()):
    a,b=v['19'],v['110']
    sa=set(a.get('supported_devices',[])); sb=set(b.get('supported_devices',[])); nb=set(b.get('new_supported_devices',[]))
    print(f"{n}: compat_version 1.9={a.get('compat_version','(none)')} 1.10={b.get('compat_version','(none)')}; supported_devices 1.9={len(sa)} 1.10={len(sb)}; new_supported_devices 1.10={sorted(nb) or '-'}; only in 1.9: {sorted(sa-sb-nb) or '-'}; only in 1.10: {sorted((sb|nb)-sa) or '-'}; 1.10 supported_devices={sorted(sb) if len(sb)<4 else '(list as 1.9 plus the above)'}; compat_message 1.10={b.get('compat_message','-')}")
