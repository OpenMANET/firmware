# Compare the driver's generated S1G channel tables (dot11ah/s1g_channels_rules.c) with a regdb channels.csv.
# usage: python3 -I drvreg.py <s1g_channels_rules.c> <channels.csv> [-v]
import sys,re,csv,collections
src=open(sys.argv[1]).read(); verbose='-v' in sys.argv
BW={'IEEE80211_CHAN_1MHZ':1,'IEEE80211_CHAN_2MHZ':2,'IEEE80211_CHAN_4MHZ':4,'IEEE80211_CHAN_8MHZ':8,'IEEE80211_CHAN_16MHZ':16}
drv=collections.defaultdict(set); pw={}
for m in re.finditer(r'static struct morse_dot11ah_channel (\w+)_s1g_channels\[\] = \{(.*?)\n\};',src,re.S):
    name=m.group(1)
    for c in re.finditer(r'CHANS1GHZ\(\s*(\d+),\s*(\d+),\s*(\d+),\s*(\w+),\s*(\d+),\s*(\d+)\)',m.group(2)):
        ch,f,off,fl,p,c5=c.groups()
        k=(BW[fl],int(ch),round(int(f)+int(off)/1000.0,3),int(c5)); drv[name].add(k); pw[(name,k)]=int(p)/100.0
reg=collections.defaultdict(set); rpw={}
for r in csv.DictReader(open(sys.argv[2])):
    cz=r.get('channelizations','') or ''
    name=r['country_code'].lower()+(('_'+cz) if cz else '')
    k=(int(r['bw']),int(r['s1g_chan']),round(float(r['centre_freq_mhz']),3),int(r['map_5g_chan'] or -1)); reg[name].add(k); rpw[(name,k)]=float(r['tx_power_max'])
print("driver tables:",len(drv),"csv groups:",len(reg))
print("csv groups:",' '.join(sorted(reg)))
print("driver tables:",' '.join(sorted(drv)))
same=[];diff=[]
for n in sorted(set(drv)|set(reg)):
    if n not in drv: print(f"  {n}: csv only ({len(reg[n])} channels)"); continue
    if n not in reg: print(f"  {n}: driver only ({len(drv[n])} channels)"); continue
    a,b=drv[n],reg[n]
    pd=[k for k in a&b if abs(pw[(n,k)]-rpw[(n,k)])>0.011]
    if a==b and not pd: same.append(n); continue
    diff.append(n)
    print(f"  {n}: driver {len(a)} channels, csv {len(b)}; driver-only {len(a-b)}, csv-only {len(b-a)}, power differs {len(pd)}")
    if verbose:
        for k in sorted(a-b): print(f"       driver-only bw{k[0]} ch{k[1]} {k[2]}MHz 5g={k[3]}")
        for k in sorted(b-a): print(f"       csv-only    bw{k[0]} ch{k[1]} {k[2]}MHz 5g={k[3]}")
        for k in sorted(pd): print(f"       power bw{k[0]} ch{k[1]}: driver {pw[(n,k)]} csv {rpw[(n,k)]}")
print("MATCH:",' '.join(same))
print("MISMATCH:",' '.join(diff))
