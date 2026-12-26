import sys,re
# hdrfix.py SRC DST : replace DST's header block with SRC's header block (as build/i18n-update.pl does)
pat=re.compile(r'^(msgid ""\nmsgstr ""\n(?:"[^\n]+"\n)+\n)', re.M)
a=open(sys.argv[1],encoding='utf-8').read(); b=open(sys.argv[2],encoding='utf-8').read()
ha=pat.search(a); hb=pat.search(b)
if not ha or not hb: sys.exit('header not found in '+(sys.argv[1] if not ha else sys.argv[2]))
open(sys.argv[2],'w',encoding='utf-8').write(b[:hb.start()]+ha.group(1)+b[hb.end():])
