#!/usr/bin/python3 -I
# aclcheck.py <acl tsv (from acl.py)> <calls tsv (from calls.py)>
# rpcd semantics (rpcd session.c:144-147): a grant matches when fnmatch(acl.object, obj) and fnmatch(acl.function, func).
# root logs in with read '*' / write '*' (/etc/config/rpcd) so every group in acl.d applies.
import sys,fnmatch,re
acl=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])]
def allowed(scope,obj,func):
    return [a for a in acl if a[0]==scope and fnmatch.fnmatchcase(obj,a[1]) and fnmatch.fnmatchcase(func,a[2])]
def prefix_grants(scope,path,func):
    return [a for a in acl if a[0]==scope and a[2]==func and (a[1]==path or a[1].startswith(path+' ') or fnmatch.fnmatchcase(path,a[1]))]
fsperm={'exec':'exec','exec_direct':'exec','read':'read','read_direct':'read','lines':'read','trimmed':'read','write':'write','list':'list','stat':'list','remove':'write'}
for l in open(sys.argv[2]):
    k,f,a,b=l.rstrip('\n').split('\t')
    if k=='RPC':
        obj=a.replace('%s','wlan0'); 
        if obj=='?DYNAMIC': print("DYN  ",l.strip()); continue
        if not allowed('ubus',obj,b): print("NOACL",k,f,a,b)
    elif k=='FS':
        m=re.match(r"^'([^']+)'$",b)
        if not m: print("DYN  ",l.strip()); continue
        p=m.group(1); perm=fsperm[a]
        scope='file'
        g=prefix_grants(scope,p,perm)
        if a=='exec_direct' or a=='read_direct':
            g=g  # cgi-io checks the same "file" scope (verified separately)
        if not g: print("NOACL",k,f,a,p,"(needs file:%s)"%perm)
    elif k in('UCI','UCIMAP'):
        for c in re.findall(r"['\"]([a-z0-9_-]+)['\"]",b) or ([b] if k=='UCIMAP' else []):
            if not allowed('uci',c,'read'): print("NOACL",k,f,'read',c)
            if k=='UCIMAP' and not allowed('uci',c,'write'): print("NOACL",k,f,'write',c)
        if k=='UCI' and not re.findall(r"['\"]([a-z0-9_-]+)['\"]",b): print("DYN  ",l.strip())
    elif k=='UCIUSE':
        if a in('set','unset','add','remove','set_first') and not allowed('uci',b,'write'): print("NOACL",k,f,'write',b)
        if not allowed('uci',b,'read'): print("NOACL",k,f,'read',b)
