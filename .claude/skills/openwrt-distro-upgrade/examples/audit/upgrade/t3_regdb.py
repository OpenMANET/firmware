#!/usr/bin/python3 -I
# usage: t3_regdb.py <1.9 channels.csv> <1.10 channels.csv>
# For every row of the 1.9 file: is the identical row (all columns) in the 1.10 file?
# Prints per country: rows identical / changed (same channel+bw key, other columns differ) / gone.
import csv,sys,collections
a=list(csv.DictReader(open(sys.argv[1]))); b=list(csv.DictReader(open(sys.argv[2])))
print("columns equal:", list(a[0].keys())==list(b[0].keys()))
bs=set(tuple(r.values()) for r in b)
bk=collections.defaultdict(list)
for r in b: bk[(r['country_code'],r['channelizations'],r['s1g_chan'],r['bw'])].append(r)
res=collections.defaultdict(lambda:[0,[],[]])
for r in a:
    cc=r['country_code']
    if tuple(r.values()) in bs: res[cc][0]+=1; continue
    k=(cc,r['channelizations'],r['s1g_chan'],r['bw'])
    if k in bk:
        o=bk[k][0]; d=[f"{c}:{r[c]}->{o[c]}" for c in r if r[c]!=o[c]]
        res[cc][1].append(f"ch{r['s1g_chan']}/bw{r['bw']}[{','.join(d)}]")
    else: res[cc][2].append(f"ch{r['s1g_chan']}/bw{r['bw']}@{r['centre_freq_mhz']}")
same=[c for c,v in res.items() if not v[1] and not v[2]]
print("countries in 1.9 file:",len(res)," all rows identical in 1.10:",len(same),":"," ".join(sorted(same)))
for c,v in sorted(res.items()):
    if v[1] or v[2]: print(f"{c}: identical={v[0]} changed={len(v[1])} gone={len(v[2])}"); 
    if v[1]: print("   changed:"," ".join(v[1])[:900])
    if v[2]: print("   gone:"," ".join(v[2])[:600])
new=sorted(set(r['country_code'] for r in b)-set(res)); print("countries only in 1.10:",len(new)," ".join(new))
