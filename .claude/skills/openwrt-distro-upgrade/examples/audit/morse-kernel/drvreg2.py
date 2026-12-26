# Compare driver tables with csv groups that carry a channelization suffix (xx_80211_revmf etc.).
# usage: python3 -I drvreg2.py <s1g_channels_rules.c> <channels.csv>
import sys,re,csv,collections
src=open(sys.argv[1]).read()
BW={'IEEE80211_CHAN_1MHZ':1,'IEEE80211_CHAN_2MHZ':2,'IEEE80211_CHAN_4MHZ':4,'IEEE80211_CHAN_8MHZ':8,'IEEE80211_CHAN_16MHZ':16}
drv=collections.defaultdict(dict)
for m in re.finditer(r'static struct morse_dot11ah_channel (\w+)_s1g_channels\[\] = \{(.*?)\n\};',src,re.S):
    for c in re.finditer(r'CHANS1GHZ\(\s*(\d+),\s*(\d+),\s*(\d+),\s*(\w+),\s*(\d+),\s*(\d+)\)',m.group(2)):
        ch,f,off,fl,p,c5=c.groups()
        drv[m.group(1)][(BW[fl],int(ch),round(int(f)+int(off)/1000.0,3))]=(int(c5),int(p)/100.0)
reg=collections.defaultdict(dict)
for r in csv.DictReader(open(sys.argv[2])):
    cz=r.get('channelizations','') or ''
    name=r['country_code'].lower()+(('_'+cz) if cz else '')
    reg[name][(int(r['bw']),int(r['s1g_chan']),round(float(r['centre_freq_mhz']),3))]=(r['map_5g_chan'],float(r['tx_power_max']))
pairs=[('ar','ar_80211_revmf'),('cl','cl_80211_revmf'),('co','co_80211_revmf'),('ec','ec_80211_revmf'),('ht','ht_80211_revmf'),('sv','sv_80211_revmf'),('uy','uy_80211_revmf'),('au_2020','au_80211_2020'),('au_2024','au_80211_2024;80211_revmf')]
for d,c in pairs:
    if d not in drv or c not in reg: print(d,c,'missing: drv' if d not in drv else 'missing: csv'); continue
    a,b=drv[d],reg[c]
    ko=sorted(set(a)-set(b)); ro=sorted(set(b)-set(a)); common=sorted(set(a)&set(b))
    mapdiff=[(k,a[k][0],b[k][0]) for k in common if str(a[k][0])!=b[k][0]]
    pwdiff=[(k,a[k][1],b[k][1]) for k in common if abs(a[k][1]-b[k][1])>0.011]
    print(f"{d} vs {c}: driver {len(a)} csv {len(b)} driver-only {len(ko)} csv-only {len(ro)} map_5g differs {len(mapdiff)} power differs {len(pwdiff)}")
    for k,x,y in mapdiff: print(f"    bw{k[0]} ch{k[1]} {k[2]}MHz: driver 5g={x} csv map_5g_chan='{y}'")
