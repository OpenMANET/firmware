import sys,json,os,re
res=sys.argv[1]
for sc in sorted(os.listdir(res+'/p19')):
    print('##',sc)
    for side,label in (('p19','1.9'),('p110','1.10 before'),('p110wd','1.10 new')):
        d='%s/%s/%s'%(res,side,sc)
        ha=open(d+'/handler-args.log').read().splitlines() if os.path.exists(d+'/handler-args.log') else []
        br=[]
        for l in ha:
            if ' setup ' in l:
                cfg=json.loads(l.split(' ',3)[3])
                for k,v in cfg.get('interfaces',{}).items():
                    br.append(v.get('bridge'))
        cm=open(d+'/cmds.log',errors='replace').read() if os.path.exists(d+'/cmds.log') else ''
        sup=[m.group(0)[:150] for m in re.finditer(r'^wpa_supplicant_s1g .*$',cm,re.M)]
        ws=json.load(open(d+'/status.0.json')).get('radio1',{})
        ifn=[i.get('ifname') for i in ws.get('interfaces',[])]
        try:
            j=json.load(open(d+'/ifdump.json'))
            st={i['interface']:(i.get('up'),i.get('device')) for i in j['interface']}
        except Exception as e: st={}
        print('  %-12s setup-runs=%d handler bridge=%s ifname=%s batmesh0(up,device)=%s' % (label,sum(1 for l in ha if ' setup ' in l),br,ifn,st.get('batmesh0')))
        for s in sup: print('       ',s)
