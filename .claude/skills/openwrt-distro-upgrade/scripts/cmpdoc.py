#!/usr/bin/env python3
"""usage: cmpdoc.py <Markdown file in the repo> <Markdown export of the hosted copy>

Prints the lines that differ between the two after normalising what a hosted
editor changes on its own (quote characters, backslash escapes, list markers,
table spacing), then a last line "difflines N <lines of first> <lines of second>".
Record N before an edit; after the same edit was applied to both, N must be
unchanged (references/records.md).
"""
import sys,re,difflib
def norm(path):
    t=open(path,encoding='utf-8').read()
    t=t.translate(str.maketrans({'\u2018':"'", '\u2019':"'", '\u201c':'"', '\u201d':'"'}))
    t=re.sub(r'\\([\\`*_{}\[\]()#+\-.!|<>~])', r'\1', t)
    out=[]
    for l in t.split('\n'):
        l=l.strip()
        if not l: continue
        if re.fullmatch(r'\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?', l): continue
        l=re.sub(r'^([-*+]|\d+\.)\s+', '- ', l)
        l=re.sub(r'\s+', ' ', l)
        l=re.sub(r'\s*\|\s*', '|', l)
        out.append(l)
    return out
a=norm(sys.argv[1]); b=norm(sys.argv[2])
n=0
for x in difflib.unified_diff(a,b,'repo','doc',n=0,lineterm=''):
    print(x[:400]); n+=1
print("difflines",n, len(a), len(b))
