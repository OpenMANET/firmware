#!/usr/bin/env python3
import sys,glob,re,os
B19,B110=sys.argv[1:3]
pat=re.compile(r'^(wpad|hostapd|wpa[-_]supplicant|wpa-cli|iw$|iw-full|iwinfo|libiwinfo|netifd|wifi-scripts|ucode|kmod-mt7|rpcd-mod-iwinfo|wireless-regdb|kmod-cfg80211|kmod-mac80211|kmod-brcm|brcmfmac|cypress|libnl|libubox|libubus|ubus|uci|libuci|jshn|jsonfilter|kmod-ath|kmod-rt|kmod-rtl|kmod-iwl|iwlwifi|kmod-lib80211|kmod-morse|morse|kmod-mwifiex|mwifiex)')
def load(d):
    r={}
    for m in glob.glob(d+'/bin/**/*.manifest',recursive=True):
        if os.path.basename(m)=='Packages.manifest': continue
        for l in open(m):
            if ' - ' in l:
                n,v=l.strip().split(' - ',1); r[n]=v
    return r
out=[]
for b in ['ekh-bcm2711','ekh-bcm2710','venice','raven','ht-hd01-v2','halowlink2']:
    a=load(B19+'/'+b); c=load(B110+'/'+b)
    def norm(n): return re.sub(r'^(libiwinfo|libubox|libubus|libuci|libucode|libnl-tiny)\d+$',r'\1<abi>',n)
    na={norm(k):(k,v) for k,v in a.items()}; nc={norm(k):(k,v) for k,v in c.items()}
    for n in sorted(set(na)|set(nc)):
        if not pat.match(n): continue
        x=na.get(n); y=nc.get(n)
        out.append((b,n,x[1] if x else '-',y[1] if y else '-', (x[0] if x else '')+('' if not x or not y or x[0]==y[0] else '→'+y[0])))
for r in out: print('\t'.join(r))
