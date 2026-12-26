#!/usr/bin/python3 -I
# ubusmeth.py <image root> : method names offered by rpcd ucode plugins (static regex: "<name>: {" followed by call:/args:) and C plugin strings
import re,sys,os,subprocess
r=sys.argv[1]
d=os.path.join(r,'usr/share/rpcd/ucode')
for f in sorted(os.listdir(d)):
    s=open(os.path.join(d,f),encoding='utf-8',errors='replace').read()
    objs=re.findall(r"return\s*\{\s*['\"]?([\w.-]+)['\"]?\s*:",s)
    m=sorted(set(re.findall(r"^\t([A-Za-z_]\w*)\s*:\s*\{\s*(?:\n\s*(?://[^\n]*\n\s*)*)?(?:args|call)\s*:",s,re.M)))
    print("UCODE",f,"objects=",objs,"methods=",",".join(m))
