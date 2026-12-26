# Compare every BCF (ELF32) in two firmware/morse dirs: per section, ignoring the first 4 bytes of regdom/board_config
# sections (they change whenever anything else changes), and print a TLV listing diff for regdom sections.
# usage: python3 -I bcfall.py <olddir> <newdir> [-v]
import sys,os,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from elfmini import Elf
def secs(p):
    e=Elf(p); out={}
    for s in e.sh:
        if s['n'] and s['type']!=8: out[s['n']]=e.d[s['off']:s['off']+s['size']]
    return out
def tlv(b):
    # regdom layout seen: [0:4] checksum, [4:8] payload length LE, [8:12] "CC\0.", then TLVs tag(1) len(1) value from offset 12
    out=[]; p=12
    try:
        while p<len(b):
            t=b[p]; 
            if p+1>=len(b): out.append(('TRAIL',b[p:].hex())); break
            l=b[p+1]; v=b[p+2:p+2+l]
            if p+2+l>len(b): out.append(('BAD@%d'%p,b[p:].hex())); break
            out.append(('%02x'%t,v.hex())); p+=2+l
    except Exception as e: out.append(('ERR',str(e)))
    return out
def chans(t):
    # group per-channel records: c9 = 4-byte LE value (kHz), following tags until next c9
    res=[];cur=None;head=[]
    for tag,v in t:
        if tag=='c9':
            cur={'khz':int.from_bytes(bytes.fromhex(v),'little'),'rest':[]}; res.append(cur)
        elif cur is None: head.append((tag,v))
        else: cur['rest'].append(f"{tag}={v}")
    return head,res
old,new=sys.argv[1],sys.argv[2]; verbose='-v' in sys.argv
names=sorted(set(f for d in (old,new) for f in os.listdir(d) if f.startswith('bcf_')))
done={}
for n in names:
    a,b=os.path.join(old,n),os.path.join(new,n)
    if not os.path.exists(a): print(f"## {n}: ONLY IN NEW"); continue
    if not os.path.exists(b): print(f"## {n}: ONLY IN OLD"); continue
    da,db=open(a,'rb').read(),open(b,'rb').read()
    if da==db: print(f"## {n}: identical"); continue
    key=(hashlib.sha256(da).hexdigest(),hashlib.sha256(db).hexdigest())
    if key in done: print(f"## {n}: same pair of contents as {done[key]}"); continue
    done[key]=n
    sa,sb=secs(a),secs(b)
    print(f"## {n}: DIFFERENT")
    for s in sorted(set(sa)|set(sb)):
        if s in ('.shstrtab',): continue
        if s not in sa:
            extra=''
            if s.startswith('.regdom_'):
                h,c=chans(tlv(sb[s])); extra=f" channels={len(c)} header-tags={len(h)}"
            print(f"   {s:14s} ONLY-NEW {len(sb[s])} B{extra}"); continue
        if s not in sb: print(f"   {s:14s} ONLY-OLD {len(sa[s])} B"); continue
        x,y=sa[s],sb[s]
        if x==y: 
            if verbose: print(f"   {s:14s} same")
            continue
        if s in ('.board_desc','.build_ver'):
            print(f"   {s:14s} differs (text/metadata)"); continue
        if x[4:]==y[4:]: print(f"   {s:14s} only bytes 0-3 differ"); continue
        if s=='.board_config':
            d=[(i,x[i],y[i]) for i in range(min(len(x),len(y))) if x[i]!=y[i]]
            print(f"   {s:14s} PAYLOAD DIFFERS {len(x)}->{len(y)} B: "+' '.join(f"@{i}:{p:02x}->{q:02x}" for i,p,q in d[:24]))
            def bt(z):
                o=[];q=16
                while q+2<=len(z):
                    t=z[q];l=z[q+1];o.append((q,'%02x'%t,z[q+2:q+2+l].hex()));q+=2+l
                return o
            ta,tb=bt(x),bt(y)
            for (qa,t1,v1),(qb,t2,v2) in zip(ta,tb):
                if (t1,v1)!=(t2,v2): print(f"        board_config TLV @{qa} tag {t1}: {v1} -> tag {t2}: {v2}")
            if len(ta)!=len(tb): print(f"        board_config TLV count {len(ta)} -> {len(tb)}")
            continue
        ha,ca=chans(tlv(x)); hb,cb=chans(tlv(y))
        print(f"   {s:14s} PAYLOAD DIFFERS {len(x)}->{len(y)} B; channel records {len(ca)}->{len(cb)}")
        if ha!=hb:
            A=dict(ha);B=dict(hb)
            for t in sorted(set(A)|set(B)):
                if A.get(t)!=B.get(t): print(f"        header tag {t}: {A.get(t)} -> {B.get(t)}")
        fa={c['khz']:c['rest'] for c in ca}; fb={c['khz']:c['rest'] for c in cb}
        la=[(c['khz'],tuple(c['rest'])) for c in ca]; lb=[(c['khz'],tuple(c['rest'])) for c in cb]
        for k in sorted(set(la)-set(lb)): print(f"        - {k[0]} kHz {' '.join(k[1])}")
        for k in sorted(set(lb)-set(la)): print(f"        + {k[0]} kHz {' '.join(k[1])}")
