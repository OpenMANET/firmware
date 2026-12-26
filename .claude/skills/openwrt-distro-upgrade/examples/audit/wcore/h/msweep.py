#!/usr/bin/python3 -I
# usage: msweep.py gen <cases-dir> <dump19-morse.json>  -> one-option-changed cases for the Morse handler (type morse) + <cases-dir>/SWEEP
#        msweep.py report <out-dir> <cases-dir>
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sweep as SW
DEV = {'band': 's1g', 'hwmode': '11ah', 'reconf': '0', 'country': 'US', 'channel': '42', 'enable_mcast_whitelist': '0',
       'enable_mcast_rate_control': '1', 'enable_ps': '0', 'enable_dynamic_ps_offload': '0', 'enable_twt': '0'}
IFS = {
 'mAP':   {'mode': 'ap', 'wds': '1', 'network': 'lan', 'ssid': 'MorseMicro', 'encryption': 'sae', 'key': '12345678'},
 'mSTA':  {'mode': 'sta', 'wds': '1', 'network': 'lan', 'ssid': 'MorseMicro', 'encryption': 'sae', 'key': '12345678'},
 'mMesh': {'mode': 'mesh', 'network': 'lan', 'mesh_id': 'omesh', 'encryption': 'sae', 'key': '12345678', 'mesh_fwding': '0'},
}
SPECIAL = dict(SW.SPECIAL)
SPECIAL.update({'channel': ['28', '1', '5', '44', 'auto'], 'country': ['AU', 'EU', 'JP'], 'band': ['s1g'], 'hwmode': ['11ah'], 'htmode': ['HT20'],
 's1g_chanbw': ['1', '2', '4', '8'], 's1g_prim_chwidth': ['1', '2'], 's1g_prim_1mhz_chan_index': ['0', '1', 'auto'], 'op_class': ['68', '71'],
 'bcf': ['bcf_test.bin'], 'mcs10_mode': ['0', '1'], 'encryption': ['sae', 'owe', 'none', 'psk2', 'sae-mixed', 'wpa3', 'dpp', 'sae+dpp'],
 'mode': ['ap', 'sta', 'mesh', 'adhoc', 'monitor', 'none'], 'ifname': ['wlan-h0'], 'beacon_int': ['200', '50'], 'dtim_period': ['1', '3'],
 'txpower': ['10', '21'], 'forced_listen_interval': ['10'], 'ampdu': ['0'], 's1g_capab': [['[SHORT-GI-ALL]']], 'raw': ['1'], 'cac': ['1'], 'twt': ['1']})
def uci(dev, ifc):
    L = ["config wifi-device 'radio0'", "\toption type 'morse'", "\toption path 'platform/soc/wifi0'"]
    for k, v in dev.items(): L += (["\tlist %s '%s'" % (k, x) for x in v] if isinstance(v, list) else ["\toption %s '%s'" % (k, v)])
    L += ["", "config wifi-iface 'default_radio0'", "\toption device 'radio0'"]
    for k, v in ifc.items(): L += (["\tlist %s '%s'" % (k, x) for x in v] if isinstance(v, list) else ["\toption %s '%s'" % (k, v)])
    return '\n'.join(L) + '\n'
def gen(cases, dumpfile):
    dump = json.load(open(dumpfile)); lst = []
    for kind in ('device', 'iface'):
        seen = set()
        for name, typ in dump[kind]:
            name = name.split(':')[0]
            if name in seen or name in ('path', 'phy', 'type', 'device'): continue
            seen.add(name)
            for bn, ifc in IFS.items():
                for n, v in enumerate(SPECIAL.get(name, SW.GENERIC[typ])):
                    cn = 'sw_%s_%s_%s_%d' % (bn, kind[0], name, n)
                    d = dict(DEV); i = dict(ifc)
                    (d if kind == 'device' else i)[name] = v
                    open(os.path.join(cases, cn + '.uci'), 'w').write(uci(d, i)); lst.append('%s he5 morse' % cn)
    for bn, ifc in IFS.items():
        cn = 'sw_%s_BASE' % bn; open(os.path.join(cases, cn + '.uci'), 'w').write(uci(DEV, ifc)); lst.append('%s he5 morse' % cn)
    open(os.path.join(cases, 'SWEEP'), 'w').write('\n'.join(lst) + '\n'); print(len(lst), 'sweep cases')
if __name__ == '__main__':
    SW.BASES = {k: None for k in IFS}
    if sys.argv[1] == 'gen': gen(sys.argv[2], sys.argv[3])
    else: SW.report(sys.argv[2], sys.argv[3])
