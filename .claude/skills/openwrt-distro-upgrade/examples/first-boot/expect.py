import csv,sys
new=list(csv.DictReader(open(sys.argv[1]))); old=list(csv.DictReader(open(sys.argv[2])))
def ok(r,cc,chzn=''):
    return r['country_code']==cc and (not r['channelizations'] or (not chzn and r['default_channelization']=='True') or chzn in r['channelizations'].split(';'))
def maxbw(cc): return max(int(r['bw']) for r in new if ok(r,cc))
def default(cc,bw):
    rows=sorted((float(r['centre_freq_mhz']),int(r['s1g_chan'])) for r in new if ok(r,cc) and int(r['bw'])==bw)
    return rows[(len(rows)+1)//2-1] if rows else None
for cc,bw in [('EU',None),('GB',None),('LI',None),('KR',None),('KR',1),('AR',1),('CO',None),('SG',None)]:
    b=bw or maxbw(cc); print(cc,'bw',b,'default(freq,ch)',default(cc,b))
def f(R,cc,ch): return sorted({(r['bw'],r['centre_freq_mhz']) for r in R if r['country_code']==cc and r['s1g_chan']==str(ch) and (not r['channelizations'] or r['default_channelization']=='True')})
print('FL ch3 old',f(old,'FL',3),'LI ch3 new',f(new,'LI',3))
print('SG ch37 old',f(old,'SG',37),'new',f(new,'SG',37))
print('DE ch1 old',f(old,'DE',1),'new',f(new,'DE',1))
print('SG op classes ch37 new',sorted({(r['s1g_op_class'],r['global_op_class']) for r in new if r['country_code']=='SG' and r['s1g_chan']=='37'}))
print('US ch42 op',sorted({(r['bw'],r['s1g_op_class'],r['global_op_class']) for r in new if r['country_code']=='US' and r['s1g_chan']=='42'}))
print('AU ch27 rows',sorted({(r['channelizations'],r['default_channelization'],r['bw']) for r in new if r['country_code']=='AU' and r['s1g_chan']=='27'}))
