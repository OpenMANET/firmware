#!/usr/bin/python3 -I
# carry.py <base2305 file> <luci19 file> <upluci2512 file> <luci110 file>
# Morse/OpenMANET delta in 1.9 = lines that luci19 adds to / removes from its base.
# Reports, for each added line of that delta, whether the luci110 file contains it (whitespace-normalised),
# and for each removed line whether luci110 still has it; and lines luci110 adds over upstream 25.12 that are not in luci19.
import sys,difflib,re
def rd(p):
    try: return open(p,encoding='utf-8',errors='replace').read().split('\n')
    except FileNotFoundError: return None
def norm(s): return re.sub(r'\s+',' ',s.strip())
base,l19,up,l110=[rd(p) for p in sys.argv[1:5]]
verbose=len(sys.argv)>5
def delta(a,b):
    add=[];rem=[]
    a=a or []; b=b or []
    sm=difflib.SequenceMatcher(None,[norm(x) for x in a],[norm(x) for x in b],autojunk=False)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag in('replace','delete'): rem+= [(i,a[i]) for i in range(i1,i2)]
        if tag in('replace','insert'): add+= [(j,b[j]) for j in range(j1,j2)]
    return add,rem
add19,rem19=delta(base,l19)
add110,rem110=delta(up,l110)
s110=set(norm(x) for x in (l110 or [])); s19=set(norm(x) for x in (l19 or [])); sup=set(norm(x) for x in (up or []))
triv=lambda s: len(norm(s))<4
a_car=[(i,x) for i,x in add19 if not triv(x) and norm(x) in s110]
a_mis=[(i,x) for i,x in add19 if not triv(x) and norm(x) not in s110]
r_back=[(i,x) for i,x in rem19 if not triv(x) and norm(x) in s110 and norm(x) not in s19]
n_new=[(i,x) for i,x in add110 if not triv(x) and norm(x) not in s19]
print("1.9 delta: +%d -%d lines | 1.10 delta: +%d -%d lines"%(len(add19),len(rem19),len(add110),len(rem110)))
print("1.9-added lines present in 1.10 file: %d ; NOT present: %d"%(len(a_car),len(a_mis)))
print("1.9-removed base lines that are present in 1.10 file: %d"%len(r_back))
print("1.10-added lines (vs upstream 25.12) that 1.9 does not have: %d"%len(n_new))
if verbose:
    print("--- 1.9-added lines NOT in 1.10 (luci19 line no):")
    for i,x in a_mis: print("  19:%d: %s"%(i+1,x.rstrip()[:200]))
    print("--- 1.9-removed base lines present in 1.10 (base line no):")
    for i,x in r_back: print("  base:%d: %s"%(i+1,x.rstrip()[:200]))
    print("--- 1.10-added lines not in 1.9 (luci110 line no):")
    for i,x in n_new: print("  110:%d: %s"%(i+1,x.rstrip()[:200]))
