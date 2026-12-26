#!/usr/bin/python3 -I
# dump every menu.d entry of an image root as: path \t json(action,depends,title,order,...)
import json,sys,os,glob
root=sys.argv[1]
out={}
for f in sorted(glob.glob(os.path.join(root,'usr/share/luci/menu.d/*.json'))):
    d=json.load(open(f))
    for k,v in d.items():
        out.setdefault(k,[]).append((os.path.basename(f),v))
for k in sorted(out):
    for f,v in out[k]:
        print(k+"\t"+f+"\t"+json.dumps(v,sort_keys=True))
