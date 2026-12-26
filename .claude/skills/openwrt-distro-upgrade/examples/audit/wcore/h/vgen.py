#!/usr/bin/python3 -I
# usage: vgen.py  -> vcases/: retest cases with valid values for options whose generic sweep value was not valid
import sys, os
sys.argv = ['vgen', 'vcases']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gencases as G, sweep as SW
out = 'vcases'; lst = []
T = [  # (kind, option, value, bases)
 ('d','airtime_mode','1',['apA']), ('d','airtime_mode','2',['apA']), ('d','multiple_bssid','1',['apA']), ('d','multiple_bssid','2',['apA']),
 ('d','vht_max_mpdu','7991',['apA','sta']), ('d','vht_max_mpdu','11454',['apA']), ('i','scan_list','2412 2437',['sta']),
 ('i','time_advertisement','2',['apA']), ('i','vlan_naming','0',['apA']), ('i','vlan_naming','1',['apA']), ('i','vlan_no_bridge','1',['apA']),
 ('i','airtime_bss_limit','1',['apA']), ('i','airtime_bss_weight','10',['apA']), ('i','txpower','10',['apA','sta','mesh']),
 ('d','txpower','17',['apA','sta','mesh']), ('i','dtim_period','3',['apA']), ('i','max_listen_int','10',['apA']),
 ('i','mesh_fwding','0',['mesh']), ('i','mesh_rssi_threshold','-70',['mesh']), ('i','mcast_rate','6000',['mesh']),
 ('i','mesh_ttl','5',['mesh']), ('i','mesh_hwmp_rootmode','4',['mesh']), ('i','mesh_gate_announcements','1',['mesh']), ('i','mesh_max_peer_links','8',['mesh']),
]
for kind, opt, val, bases in T:
    for bn in bases:
        dk, fk = SW.BASES[bn]; prof, dev = G.DEV[dk]; ifs = G.IF[fk]
        cn = 'v_%s_%s_%s_%s' % (bn, kind, opt, val.replace(' ', '_').replace('-', 'm'))
        txt = G.uci(dev, ifs, extra_dev={opt: val}) if kind == 'd' else G.uci(dev, ifs, extra_if={opt: val})
        open(os.path.join(out, cn + '.uci'), 'w').write(txt); lst.append('%s %s' % (cn, prof))
# wcore-01: mesh named with ssid instead of mesh_id (SAE and open)
for cn, fk in (('v_mesh_ssid_only', 'mesh-sae'), ('v_meshnone_ssid_only', 'mesh-none')):
    prof, dev = G.DEV['a80']; ifs = [dict(i) for i in G.IF[fk]]
    for i in ifs:
        if 'mesh_id' in i: i['ssid'] = i.pop('mesh_id')
    open(os.path.join(out, cn + '.uci'), 'w').write(G.uci(dev, ifs)); lst.append('%s %s' % (cn, prof))
for bn, (dk, fk) in SW.BASES.items():
    cn = 'v_%s_BASE' % bn; open(os.path.join(out, cn + '.uci'), 'w').write(G.uci(G.DEV[dk][1], G.IF[fk])); lst.append('%s %s' % (cn, G.DEV[dk][0]))
open(os.path.join(out, 'LIST'), 'w').write('\n'.join(lst) + '\n'); print(len(lst), 'cases')
