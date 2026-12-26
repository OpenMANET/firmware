#!/usr/bin/python3 -I
# simulate halow.loadChannelMap(): 1.9 (luci19 halow.js:21-42) on the 1.9 csv, 1.10 (luci110 halow.js loadChannelMap/getMap/_setHaLowChannelMap) on the 1.10 csv
import csv,sys
def rows(p): return list(csv.DictReader(open(p)))
def map19(rs):
    m={}
    for c in rs: m.setdefault(c['country_code'],{})[c['s1g_chan']]=c
    return m
def map110(rs):
    m={}
    for c in rs:
        chz=set(c['channelizations'].split(';')) if c['channelizations'] else set()
        dflt=c['default_channelization']=='True'
        if len(chz)!=0 and not dflt: continue   # channelization==null -> only default channelization rows
        m.setdefault(c['country_code'],{})[c['s1g_chan']]=c
    return m
a=map19(rows(sys.argv[1])); b=map110(rows(sys.argv[2])); b19sem=map19(rows(sys.argv[2]))
print("countries 1.9: %d ; 1.10: %d"%(len(a),len(b)))
print("only 1.9 :",sorted(set(a)-set(b))); print("only 1.10:",sorted(set(b)-set(a)))
keys=['bw','centre_freq_mhz','tx_power_max','duty_cycle_ap','duty_cycle_sta','s1g_op_class','global_op_class']
for cc in sorted(set(a)&set(b)):
    ca,cb=a[cc],b[cc]
    d=[]
    if set(ca)!=set(cb): d.append("channels 1.9-only=%s 1.10-only=%s"%(sorted(set(ca)-set(cb),key=int),sorted(set(cb)-set(ca),key=int)))
    for ch in sorted(set(ca)&set(cb),key=int):
        dd=[(k,ca[ch][k],cb[ch][k]) for k in keys if ca[ch][k]!=cb[ch][k]]
        if dd: d.append("ch%s: %s"%(ch,dd))
    if d: print(cc,"|"," ; ".join(d)[:600])
# channelization use in 1.10 csv
chz={}
for c in rows(sys.argv[2]):
    if c['channelizations']: chz.setdefault(c['country_code'],set()).add((c['channelizations'],c['default_channelization']))
print("1.10 csv countries with channelizations:",{k:sorted(v) for k,v in chz.items()})
chz={}
for c in rows(sys.argv[1]):
    if c['channelizations']: chz.setdefault(c['country_code'],set()).add((c['channelizations'],c['default_channelization']))
print("1.9 csv countries with channelizations:",{k:sorted(v) for k,v in chz.items()})
