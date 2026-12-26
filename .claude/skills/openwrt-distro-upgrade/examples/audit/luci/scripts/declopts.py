#!/usr/bin/python3 -I
# Static (no execution) extraction of the UCI options that the morse wireless handler declares to netifd.
# Reads <root>/lib/netifd/{netifd-wireless.sh,hostapd.sh,wireless/morse.sh}; follows the functions that
# init_wireless_driver "dump" calls: _wdev_common_{device,iface}_config, drv_morse_init_{device,iface}_config
# and every function they call (hostapd_common_add_device_config, hostapd_common_add_bss_config, ...).
import re,sys,os,json
root=sys.argv[1]
files=['lib/netifd/netifd-wireless.sh','lib/netifd/hostapd.sh','lib/netifd/wireless/morse.sh','lib/netifd/morse/morse_overrides.sh','lib/netifd/morse/morse_utils.sh']
funcs={}; variables={}
for f in files:
    txt=open(os.path.join(root,f),errors='replace').read()
    # top-level VAR="...." (possibly multi-line)
    for m in re.finditer(r'^([A-Z_0-9]+)="([^"]*)"',txt,re.M): variables[m.group(1)]=m.group(2).split()
    for m in re.finditer(r'^([A-Za-z_0-9]+)\(\)\s*\{\n(.*?)^\}',txt,re.M|re.S): funcs[m.group(1)]=m.group(2)
def collect(fn,seen,out):
    if fn in seen or fn not in funcs: return
    seen.add(fn)
    for line in funcs[fn].split('\n'):
        line=line.split('#')[0].strip()
        m=re.match(r'config_add_(string|int|boolean|array|double|bool)\s+(.*)',line)
        if m:
            for tok in m.group(2).replace("'",'').replace('"','').split():
                if tok.startswith('$'):
                    for t in variables.get(tok[1:],['<UNRESOLVED:%s>'%tok]): out[t.split(':')[0]]=m.group(1)
                else: out[tok.split(':')[0]]=m.group(1)
        else:
            w=line.split()
            if w and w[0] in funcs: collect(w[0],seen,out)
res={}
for kind,fns in (('device',['_wdev_common_device_config','drv_morse_init_device_config']),('iface',['_wdev_common_iface_config','drv_morse_init_iface_config'])):
    out={}; seen=set()
    for fn in fns: collect(fn,seen,out)
    res[kind]=out
json.dump(res,sys.stdout,indent=0,sort_keys=True)
