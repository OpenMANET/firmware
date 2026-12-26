#!/usr/bin/env python3
# print a C function body from a file: fn.py file name [name...]
import sys,re
src=open(sys.argv[1],errors='replace').read().split('\n')
for name in sys.argv[2:]:
    pat=re.compile(r'(^|[\s\*])'+re.escape(name)+r'\s*\(')
    found=False
    for i,l in enumerate(src):
        if pat.search(l) and not l.startswith((' ','\t')) or (pat.search(l) and i>0 and not src[i].startswith(('\t',' ')) ):
            # definition candidates: next non-continuation contains '{' before ';'
            j=i; txt=''
            while j<len(src) and '{' not in src[j] and ';' not in src[j]: j+=1
            if j>=len(src) or ';' in src[j].split('{')[0]: continue
            # walk back to include return type line
            s=i
            while s>0 and src[s-1].strip() and not src[s-1].rstrip().endswith((';','}','*/')) and not src[s-1].startswith('#'): s-=1
            depth=0;k=j
            while k<len(src):
                depth+=src[k].count('{')-src[k].count('}')
                if depth==0: break
                k+=1
            print(f"/* {sys.argv[1].split('/')[-1]}:{s+1}-{k+1} */")
            for n in range(s,k+1): print(f"{n+1:6d}  {src[n]}")
            found=True; break
    if not found: print(f"/* {name}: NOT FOUND in {sys.argv[1]} */")
