#!/usr/bin/python3 -I
# usage: filepatch.py <patch> <path-suffix>  -> prints only the diff sections of <patch> whose target ends with <path-suffix>
import sys
out=[]; keep=False; pend=None
L=open(sys.argv[1],errors='replace').read().split('\n')
i=0
while i < len(L):
    l=L[i]
    if l.startswith('--- ') and i+1 < len(L) and L[i+1].startswith('+++ '):
        t=L[i+1][4:].split('\t')[0]
        keep = t.endswith(sys.argv[2])
        if keep: out += [l, L[i+1]]
        i += 2; continue
    if l.startswith('diff ') or l.startswith('index '):
        keep=False
    elif keep: out.append(l)
    i += 1
sys.stdout.write('\n'.join(out)+'\n' if out else '')
