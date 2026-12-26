import csv,sys,collections
old,new=sys.argv[1],sys.argv[2]
def rows(p): return list(csv.DictReader(open(p)))
O,N=rows(old),rows(new)
cept="AL AT BA BE BG CH CY CZ DE DK EE ES EU FI FR GB GR HR HU IE IS IT LT LU LV MD MK MT NL NO PL PT RO SE SI SK TR".split()
print("CEPT count",len(cept))
def chans(R,cc,dflt=True):
    s=collections.defaultdict(set)
    for r in R:
        if r['country_code']==cc and (not dflt or r['channelizations']=='' or r['default_channelization']=='True'):
            s[int(r['s1g_chan'])].add(int(r['bw']))
    return s
# 1. CEPT and LI: any channel 2 or 6 in v2.15.0 (any row, any chzn)?
for cc in cept+['LI']:
    a=chans(N,cc,False)
    if 2 in a or 6 in a: print("CEPT/LI has ch2/6 in new:",cc)
    if any(2 in b for b in a.values()): print("has 2MHz in new:",cc,sorted((c,sorted(b)) for c,b in a.items()))
print("CEPT/LI ch2/6 and 2MHz check done")
# 2. FL old rows and LI new rows
print("FL old", sorted(chans(O,'FL').items())); print("LI new", sorted(chans(N,'LI').items()))
# 3. SG lost channels existence in new
sgn=chans(N,'SG',False); print("SG new", sorted((c,sorted(b)) for c,b in sgn.items()))
print("SG old", sorted((c,sorted(b)) for c,b in chans(O,'SG',False).items()))
# 4. KR new / old
print("KR new", sorted((c,sorted(b)) for c,b in chans(N,'KR',False).items()))
print("KR old", sorted((c,sorted(b)) for c,b in chans(O,'KR',False).items()))
# 5. full-row comparison for every country incl. chzn rows: countries whose row set changed
def key(R):
    d=collections.defaultdict(set)
    for r in R: d[r['country_code']].add((r['channelizations'],r['default_channelization'],r['bw'],r['s1g_chan'],r['s1g_op_class'],r['global_op_class'],r['centre_freq_mhz']))
    return d
ko,kn=key(O),key(N)
chg=[c for c in sorted(ko) if c in kn and not ko[c]<=kn[c]]
print("countries where some old row (any chzn, op classes, freq) is not in new:",chg)
# 6. AU detail
print("AU old rows",len(ko['AU']),"new rows",len(kn['AU']),"old-not-in-new",len(ko['AU']-kn['AU']))
# 7. op classes per affected country old vs new
for cc in ['EU','GB','KR','SG','AR','CO']:
    oo=sorted({(r['s1g_op_class'],r['global_op_class']) for r in O if r['country_code']==cc}); nn=sorted({(r['s1g_op_class'],r['global_op_class']) for r in N if r['country_code']==cc})
    print(cc,"opclasses old",oo,"new",nn)
