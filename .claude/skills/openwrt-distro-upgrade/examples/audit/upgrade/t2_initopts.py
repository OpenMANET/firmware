#!/usr/bin/python3 -I
# usage: t2_initopts.py <img19 dir> <img110 dir>
# For every /etc/init.d script present in both versions (union over the nine images): the UCI option names it
# reads (config_get / config_get_bool / config_list_foreach / uci_validate_section 'name:type' / uci get|-q get
# x.y.name / append_arg|append_bool|append_parm style helpers "cfg" "name"). Prints the names read by the 1.9
# script that the 1.10 script no longer reads, the reverse, and scripts only in one version.
import sys,os,re,collections
def opts(txt):
    s=set()
    txt=txt.replace('\\\n',' ')
    for m in re.finditer(r'config_get(?:_bool)?\s+\S+\s+\S+\s+["\']?([A-Za-z0-9_]+)',txt): s.add(m.group(1))
    for m in re.finditer(r'config_list_foreach\s+\S+\s+["\']?([A-Za-z0-9_]+)',txt): s.add(m.group(1))
    for m in re.finditer(r'["\']([A-Za-z0-9_]+):(?:string|bool|uinteger|integer|port|host|ipaddr|ip4addr|ip6addr|list|or|range|file|network|hostname|cidr|macaddr|regex|uciname|directory|device|tuple|rangelength|maxlength|minlength|and)\b',txt): s.add(m.group(1))
    for m in re.finditer(r'append_(?:arg|bool|parm|list|ifname|addnhosts|server|address|ipset|interface_name|interface|notinterface|rev_server|connmark_allowlist)\s+["\']?\$?\w+["\']?\s+["\']?([A-Za-z0-9_]+)',txt): s.add(m.group(1))
    for m in re.finditer(r'uci(?:\s+-q)?\s+get\s+["\']?[A-Za-z0-9_@\[\]$.-]+\.([A-Za-z0-9_]+)\b',txt): s.add(m.group(1))
    return s
def scan(d):
    r=collections.defaultdict(set); present=set()
    for img in os.listdir(d):
        p=os.path.join(d,img,'root/etc/init.d')
        for f in os.listdir(p):
            fp=os.path.join(p,f)
            if os.path.isfile(fp):
                present.add(f); r[f]|=opts(open(fp,errors='replace').read())
    return r,present
a,pa=scan(sys.argv[1]); b,pb=scan(sys.argv[2])
print("init scripts only in 1.9:",' '.join(sorted(pa-pb)) or '-'); print("init scripts only in 1.10:",' '.join(sorted(pb-pa)) or '-')
n=0
for f in sorted(pa&pb):
    x=sorted(a[f]-b[f]); y=sorted(b[f]-a[f])
    if x or y: print(f"{f}: read only by 1.9: {' '.join(x) or '-'} | read only by 1.10: {' '.join(y) or '-'}")
    else: n+=1
print(f"init scripts in both versions with the same set of option names: {n} of {len(pa&pb)}")
