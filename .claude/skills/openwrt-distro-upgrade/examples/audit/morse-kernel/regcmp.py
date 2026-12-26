# Compare two Morse regdb channels.csv files per country. usage: python3 -I regcmp.py <old.csv> <new.csv> [-v]
import sys,csv,collections
def load(p):
    d=collections.defaultdict(dict)
    for r in csv.DictReader(open(p)):
        key=(r.get('channelizations',''),r['bw'],r['s1g_chan'])
        d[r['country_code']][key]=r
    return d
a,b=load(sys.argv[1]),load(sys.argv[2]); verbose='-v' in sys.argv
F=['centre_freq_mhz','duty_cycle_ap','duty_cycle_sta','tx_power_max','duty_cycle_omit_ctrl_resp','pkt_spacing_ms','airtime_min_ms','airtime_max_ms','map_5g_chan','s1g_op_class','global_op_class','default_channelization']
print(f"countries old={len(a)} new={len(b)}")
print("ONLY-OLD countries:",' '.join(sorted(set(a)-set(b))) or '-')
print("ONLY-NEW countries:",' '.join(sorted(set(b)-set(a))) or '-')
same=[]
for c in sorted(set(a)&set(b)):
    A,B=a[c],b[c]
    gone=sorted(set(A)-set(B)); new=sorted(set(B)-set(A)); chg=[]
    for k in sorted(set(A)&set(B)):
        d=[(f,A[k].get(f),B[k].get(f)) for f in F if A[k].get(f)!=B[k].get(f)]
        if d: chg.append((k,d))
    if not gone and not new and not chg: same.append(c); continue
    print(f"== {c}: channels {len(A)} -> {len(B)}; removed {len(gone)}, added {len(new)}, changed {len(chg)}")
    def fmt(k,r): return f"[{k[0] or '-'}] bw{k[1]} ch{k[2]} {r['centre_freq_mhz']}MHz dc_ap={r['duty_cycle_ap']} dc_sta={r['duty_cycle_sta']} pwr={r['tx_power_max']} 5g={r['map_5g_chan']}"
    if verbose:
        for k in gone: print("   - "+fmt(k,A[k]))
        for k in new: print("   + "+fmt(k,B[k]))
    # summarise field changes
    summ=collections.Counter()
    for k,d in chg:
        for f,x,y in d: summ[(f,x,y)]+=1
    for (f,x,y),n in sorted(summ.items()): print(f"   ~ {f}: {x} -> {y}  ({n} channels)")
print("UNCHANGED countries:",' '.join(same))
