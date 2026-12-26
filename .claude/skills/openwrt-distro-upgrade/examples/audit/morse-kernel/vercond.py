#!/usr/bin/env python3
# Evaluate every KERNEL_VERSION() preprocessor conditional of the driver for both sides.
import sys,re,os
root=sys.argv[1]
def KV(a,b,c): return (a<<16)+(b<<8)+c
sides={'1.9':{'LINUX_VERSION_CODE':KV(6,6,138) if False else (6<<16)+(6<<8)+138,'MAC80211_VERSION_CODE':KV(6,12,61),'MAC80211_BACKPORT_VERSION_CODE':KV(6,12,61)},
       '1.10':{'LINUX_VERSION_CODE':(6<<16)+(12<<8)+122,'MAC80211_VERSION_CODE':KV(6,18,67),'MAC80211_BACKPORT_VERSION_CODE':KV(6,18,67)}}
# NOTE: LINUX_VERSION_CODE in linux/version.h clamps sublevel to 255: KERNEL_VERSION(a,b,c)=((a)<<16)+((b)<<8)+((c)>255?255:(c))
rx=re.compile(r'KERNEL_VERSION\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)')
out=[]
for dp,dn,fns in os.walk(root):
    for fn in sorted(fns):
        if not fn.endswith(('.c','.h')) : continue
        p=os.path.join(dp,fn)
        lines=open(p,errors='replace').read().split('\n')
        i=0
        while i<len(lines):
            l=lines[i]
            if re.match(r'\s*#\s*(if|elif)\b',l) and ('KERNEL_VERSION' in l or 'VERSION_CODE' in l):
                full=l; j=i
                while full.rstrip().endswith('\\'):
                    j+=1; full=full.rstrip()[:-1]+' '+lines[j].strip()
                expr=re.sub(r'^\s*#\s*(if|elif)\s*','',full)
                res={}
                for s,env in sides.items():
                    e=rx.sub(lambda m:str(KV(int(m.group(1)),int(m.group(2)),int(m.group(3)))),expr)
                    e=re.sub(r'defined\s*\(\s*(\w+)\s*\)',lambda m:'1' if m.group(1) in env or m.group(1) in ('CONFIG_MORSE_RC',) else ('DEF_'+m.group(1)),e)
                    e=re.sub(r'defined\s+(\w+)',lambda m:'1' if m.group(1) in env else ('DEF_'+m.group(1)),e)
                    for k,v in env.items(): e=re.sub(r'\b'+k+r'\b',str(v),e)
                    e=e.replace('&&',' and ').replace('||',' or ').replace('!',' not ').replace(' not =','!=')
                    try: res[s]=bool(eval(e,{'__builtins__':{}},{}))
                    except Exception as ex: res[s]='?('+e.strip()[:60]+')'
                out.append((os.path.relpath(p,root),i+1,expr.strip(),res['1.9'],res['1.10']))
                i=j
            i+=1
diff=[o for o in out if o[3]!=o[4]]
print(f"total version conditionals: {len(out)}; evaluate differently on the two sides: {len(diff)}")
for o in out:
    mark='DIFF' if o[3]!=o[4] else 'same'
    print(f"{mark} {o[0]}:{o[1]}: [{o[2][:110]}] 1.9={o[3]} 1.10={o[4]}")
