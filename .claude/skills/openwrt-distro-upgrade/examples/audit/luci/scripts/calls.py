#!/usr/bin/python3 -I
# calls.py <js source files...> : extract rpc.declare objects/methods, fs.* calls with literal paths, uci.load / uci.* config names
import re,sys,os
def strip_comments(t):
    t=re.sub(r'/\*.*?\*/','',t,flags=re.S)
    return re.sub(r'(?m)(^|[^:\'"\\])//[^\n]*',r'\1',t)
for f in sys.argv[1:]:
    t=strip_comments(open(f,errors='replace').read())
    b=os.path.basename(f)
    for m in re.finditer(r'rpc\.declare\(\s*\{(.*?)\}\s*\)',t,re.S):
        body=m.group(1)
        o=re.search(r'object\s*:\s*[\'"`]([^\'"`]+)[\'"`]',body); me=re.search(r'method\s*:\s*[\'"`]([^\'"`]+)[\'"`]',body)
        print("RPC",b,o.group(1) if o else '?DYNAMIC',me.group(1) if me else '?DYNAMIC',sep='\t')
    for m in re.finditer(r'\bfs\.(exec_direct|exec|read_direct|read|write|list|stat|remove|lines|trimmed)\(\s*([^,)]*)',t):
        arg=m.group(2).strip()
        print("FS",b,m.group(1),arg[:120],sep='\t')
    for m in re.finditer(r'\buci\.(load|unload)\(\s*([^)]*)\)',t):
        print("UCI",b,m.group(1),m.group(2).strip()[:120],sep='\t')
    for m in re.finditer(r'\b(?:uci|morseuci)\.(get|set|unset|add|remove|sections|get_first|set_first|get_bool)\(\s*[\'"`]([a-z0-9_-]+)[\'"`]',t):
        print("UCIUSE",b,m.group(1),m.group(2),sep='\t')
    for m in re.finditer(r'form\.(?:Map|JSONMap)\(\s*[\'"`]([a-z0-9_-]+)[\'"`]',t):
        print("UCIMAP",b,'map',m.group(1),sep='\t')
    for m in re.finditer(r'(?:request|Request)\.(get|post)\(\s*([^,)]*)',t):
        print("HTTP",b,m.group(1),m.group(2).strip()[:120],sep='\t')
    for m in re.finditer(r'[\'"`](/cgi-bin/[a-z-]+)',t):
        print("CGI",b,m.group(1),'',sep='\t')
