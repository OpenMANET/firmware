#!/usr/bin/env python3
# mig-gen.py <channels.csv 1.9> <out wireless> <out list>
# One wifi-device (type morse) per setting that the 1.9 regdb allows:
#  A country+channel; B +s1g_chanbw; C +op_class(global); L +op_class(local s1g); per country and width: D auto+s1g_chanbw; F auto+s1g_chanbw+op_class; per country: E auto
import sys, csv
rows = list(csv.DictReader(open(sys.argv[1])))
w = open(sys.argv[2], 'w'); l = open(sys.argv[3], 'w')
n = 0
def emit(kind, cc, ch, bw='', op=''):
    global n
    n += 1; s = 'm%d' % n
    w.write("config wifi-device '%s'\n\toption type 'morse'\n\toption country '%s'\n\toption channel '%s'\n" % (s, cc, ch))
    if bw: w.write("\toption s1g_chanbw '%s'\n" % bw)
    if op: w.write("\toption op_class '%s'\n" % op)
    w.write("\n")
    l.write("%s %s %s %s %s %s\n" % (s, kind, cc, ch, bw or '-', op or '-'))
seen_bw = set(); seen_cc = set()
for r in rows:
    cc, bw, ch, lop, gop = r['country_code'], r['bw'], r['s1g_chan'], r['s1g_op_class'], r['global_op_class']
    emit('A', cc, ch); emit('B', cc, ch, bw); emit('C', cc, ch, '', gop); emit('L', cc, ch, '', lop)
    if (cc, bw) not in seen_bw:
        seen_bw.add((cc, bw)); emit('D', cc, 'auto', bw); emit('F', cc, 'auto', bw, gop)
    if cc not in seen_cc:
        seen_cc.add(cc); emit('E', cc, 'auto')
print(n, 'sections')
