import sys,json,os,re
res=sys.argv[1]
for sc in sorted(os.listdir(res+'/p19')):
    print('##',sc)
    for side in ('p19','p110','p110wd'):
        d='%s/%s/%s'%(res,side,sc)
        try:
            j=json.load(open(d+'/ifdump.json'))
            st={i['interface']:(i.get('up'),i.get('available'),i.get('pending')) for i in j['interface']}
        except Exception as e:
            st={'ERR':str(e)}
        ha=open(d+'/handler-args.log').read().splitlines() if os.path.exists(d+'/handler-args.log') else []
        br=[]
        for l in ha:
            if ' setup ' in l:
                cfg=json.loads(l.split(' ',3)[3])
                for k,v in cfg.get('interfaces',{}).items():
                    br.append(v.get('bridge'))
        ws=json.load(open(d+'/status.0.json')).get('radio1',{})
        ifn=[i.get('ifname') for i in ws.get('interfaces',[])]
        print('  %-7s setup-runs=%d bridge-arg=%s radio up=%s ifname=%s | emptybr(up,available,pending)=%s lan=%s'%(side,sum(1 for l in ha if ' setup ' in l),br[:1],ws.get('up'),ifn,st.get('emptybr'),st.get('lan')))
