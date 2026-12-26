#!/usr/bin/python3 -I
# wopts.py <wireless.js> <decl.json> : UCI options defined inside "hwtype == 'morse'" blocks of the wireless view,
# with the section kind (device/iface, from the nearest preceding SectionValue of type wifi-device/wifi-iface) and whether
# the morse netifd handler declares the option (decl json from declopts.py). Brace matching ignores strings/comments.
import re,sys,json
src=open(sys.argv[1],encoding='utf-8').read()
decl=json.load(open(sys.argv[2]))
dev=set(decl['device']); ifc=set(decl['iface'])
# mask strings/comments/templates with spaces (keep newlines)
out=[];i=0;n=len(src)
while i<n:
    c=src[i]
    if src.startswith('//',i):
        j=src.find('\n',i); j=n if j<0 else j; out.append(' '*(j-i)); i=j; continue
    if src.startswith('/*',i):
        j=src.find('*/',i)+2; out.append(re.sub(r'[^\n]',' ',src[i:j])); i=j; continue
    if c in '\'"`':
        j=i+1
        while j<n and src[j]!=c:
            if src[j]=='\\': j+=1
            j+=1
        out.append(c+re.sub(r'[^\n]',' ',src[i+1:j])+c); i=j+1; continue
    out.append(c); i+=1
m=''.join(out)
lines=src.split('\n'); 
def lineno(pos): return src.count('\n',0,pos)+1
blocks=[]
for mm in re.finditer(r"hwtype\s*===?\s*'morse'\s*\)\s*\{",src):
    # find matching brace in masked text
    p=mm.end()-1; d=0; q=p
    while q<n:
        if m[q]=='{': d+=1
        elif m[q]=='}':
            d-=1
            if d==0: break
        q+=1
    blocks.append((lineno(p),lineno(q)))
print("morse blocks (lines):",blocks)
kind=None; res=[]
for ln,l in enumerate(lines,1):
    k=re.search(r"form\.NamedSection,[^,]+(?:\([^)]*\))?[^,]*,\s*'(wifi-device|wifi-iface)'",l)
    if k: kind='device' if k.group(1)=='wifi-device' else 'iface'
    if not any(a<=ln<=b for a,b in blocks): continue
    o=re.search(r"\b(\w+)\.(taboption|option)\(\s*(?:[\"'][\w-]+[\"']\s*,\s*)?(form\.\w+|widgets\.\w+|\w+)\s*,\s*([\"'`])([^\"'`]+)\4",l)
    if o:
        name=o.group(5); recv=o.group(1)
        res.append((ln,recv,kind,o.group(3),name))
for ln,recv,kind,typ,name in res:
    if name.startswith('_'): st='virtual'
    elif recv!='ss': st='subsection(%s)'%recv
    else:
        d=dev if kind=='device' else ifc
        st='declared' if name in d else ('DECLARED-IN-OTHER' if name in (dev|ifc) else 'NOT-DECLARED')
    print("%d\t%s\t%s\t%s\t%s\t%s"%(ln,recv,kind,typ,name,st))
