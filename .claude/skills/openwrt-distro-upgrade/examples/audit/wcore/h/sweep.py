#!/usr/bin/python3 -I
# usage: sweep.py gen <cases-dir> <dump19.json>     -> writes sweep cases (one option changed per case) and <cases-dir>/SWEEP
#        sweep.py report <out-dir> <cases-dir>      -> for each option: differing lines that the base case does not have
import sys, os, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gencases as G
BASES = {   # name: (device key, iface key)
 'apA': ('ahe80', 'ap-psk2'), 'apG': ('g20', 'ap-psk2'), 'sta': ('a80', 'sta-psk2'), 'mesh': ('a80', 'mesh-sae'),
}
SPECIAL = {  # option -> list of values (instead of the generic value for its type)
 'encryption': ['psk2+tkip+ccmp', 'sae', 'owe', 'wpa2', 'psk', 'none', 'wep-open', 'psk2+gcmp', 'eap-sae', 'wpa3', 'wpa3-mixed', 'sae-ext', 'psk3'],
 'key': ['short', 'a' * 63, 'f' * 64], 'ssid': ['a b', 'ü-ssid', 'x' * 32], 'macfilter': ['deny', 'allow'], 'maclist': [['00:11:22:33:44:55', '00:11:22:33:44:66']],
 'ieee80211w': ['0', '1', '2'], 'wpa_group_rekey': ['600'], 'country': ['DE', 'GB'], 'htmode': ['HT20', 'HT40', 'VHT20', 'VHT40', 'VHT160', 'HE20', 'HE40', 'HE160', 'NOHT', 'HT40+', 'HT40-', 'EHT80', 'NONE'],
 'channel': ['1', '11', '40', '100', '165', 'auto', '0'], 'band': ['2g', '6g'], 'hwmode': ['11a', '11g', '11b'], 'txpower': ['10', '0'], 'distance': ['1000', 'auto'],
 'basic_rate': [['6000', '12000']], 'supported_rates': [['6000', '9000', '12000']], 'beacon_int': ['200', '50'], 'cell_density': ['0', '1', '2', '3'],
 'legacy_rates': ['0', '1'], 'require_mode': ['n', 'ac', 'ax', 'g'], 'mode': ['ap', 'sta', 'mesh', 'adhoc', 'monitor', 'wds'], 'bssid': ['00:11:22:AA:BB:CC'], 'macaddr': ['02:11:22:33:44:55'],
 'ifname': ['wl-test'], 'wds': ['1'], 'hidden': ['1'], 'isolate': ['1'], 'maxassoc': ['10'], 'dtim_period': ['3'], 'wmm': ['0'], 'short_preamble': ['0'],
 'mesh_id': ['other'], 'mesh_fwding': ['0'], 'mesh_rssi_threshold': ['-70'], 'mcast_rate': ['6000'], 'mesh_hwmp_rootmode': ['4'], 'mesh_gate_announcements': ['1'],
 'sae_password': ['otherpassword'], 'wpa_psk_file': ['/etc/psk.txt'], 'tx_burst': ['0', '5.9'], 'rts': ['500'], 'frag': ['1000'], 'antenna_gain': ['3'], 'rxantenna': ['1'], 'txantenna': ['3'],
 'ieee80211r': ['1'], 'ieee80211k': ['1'], 'bss_transition': ['1'], 'wps_pushbutton': ['1'], 'auth_cache': ['1'], 'rsn_preauth': ['1'], 'ieee80211v': ['1'],
 'network': ['wwan'], 'disassoc_low_ack': ['0'], 'skip_inactivity_poll': ['1'], 'max_inactivity': ['100'], 'sae_pwe': ['0', '1', '2'], 'ocv': ['1', '2'], 'multi_ap': ['1', '2', '3'],
 'owe_transition': ['1'], 'ppsk': ['1'], 'dynamic_vlan': ['1', '2'], 'eap_type': ['tls', 'peap', 'ttls'], 'auth_server': ['10.0.0.1'], 'server': ['10.0.0.1'], 'eapol_version': ['1', '2'],
 'he_bss_color': ['5'], 'he_bss_color_enabled': ['0'], 'vht160': ['0', '1', '2'], 'noscan': ['1'], 'ht_coex': ['1'], 'country_ie': ['0'], 'doth': ['0', '1'],
 'default_disabled': ['1'], 'start_disabled': ['1'], 'disabled': ['1'], 'acs_exclude_dfs': ['1'], 'channels': [['36', '40'], ['36-48']], 'log_level': ['0', '4'],
}
GENERIC = {7: ['1', '0'], 5: ['5'], 3: ['test'], 1: [['a', 'b']]}
def gen(cases, dumpfile):
    dump = json.load(open(dumpfile)); lst = []
    for kind in ('device', 'iface'):
        seen = set()
        for name, typ in dump[kind]:
            name = name.split(':')[0]
            if name in seen: continue
            seen.add(name)
            vals = SPECIAL.get(name, GENERIC[typ])
            for bn, (dk, fk) in BASES.items():
                prof, dev = G.DEV[dk]; ifs = G.IF[fk]
                for n, v in enumerate(vals):
                    cn = 'sw_%s_%s_%s_%d' % (bn, kind[0], name, n)
                    if kind == 'device': txt = G.uci(dev, ifs, extra_dev={name: v})
                    else: txt = G.uci(dev, ifs, extra_if={name: v})
                    open(os.path.join(cases, cn + '.uci'), 'w').write(txt); lst.append('%s %s' % (cn, prof))
    for bn, (dk, fk) in BASES.items():
        cn = 'sw_%s_BASE' % bn; open(os.path.join(cases, cn + '.uci'), 'w').write(G.uci(G.DEV[dk][1], G.IF[fk])); lst.append('%s %s' % (cn, G.DEV[dk][0]))
    open(os.path.join(cases, 'SWEEP'), 'w').write('\n'.join(lst) + '\n'); print(len(lst), 'sweep cases')
def difflines(out, c):
    p = os.path.join(out, c, 'cmp.txt'); r = set(); kind = '?'
    if not os.path.exists(p): return {('?', 'no cmp.txt')}
    for l in open(p).read().split('\n'):
        if l.startswith('## handler rc'):
            if 'rc=0  1.10 rc=0' not in l: r.add(('rc', l[3:]))
        elif l.startswith('## '):
            f = l[3:].split(':')[0]; kind = 'H' if f.startswith('hostapd-phy0.conf') else ('S' if 'supplicant' in f else f.split('.')[-1])
            if 'only in' in l: r.add((kind, l[3:]))
        elif l[:1] and l[:1] in '<>': r.add((kind, ('1.9  ' if l[0] == '<' else '1.10 ') + l[2:].strip()))
    return r
def report(out, cases):
    base = {bn: difflines(out, 'sw_%s_BASE' % bn) for bn in BASES}
    res = collections.OrderedDict()
    for l in open(os.path.join(cases, 'SWEEP')):
        c = l.split()[0]
        if c.endswith('_BASE'): continue
        m = re.match(r'sw_([A-Za-z]+)_([di])_(.+)_(\d+)$', c); bn, kind, opt, n = m.groups()
        d = difflines(out, c) - base[bn]
        if d: res.setdefault((kind, opt), []).append((bn, n, sorted(d)))
    for (kind, opt), items in res.items():
        print("== %s %s" % ({'d': 'wifi-device', 'i': 'wifi-iface'}[kind], opt))
        seen = set()
        for bn, n, d in items:
            for k, line in d:
                key = (k, line)
                if key in seen: continue
                seen.add(key); print("   [%s#%s] %s: %s" % (bn, n, k, line[:150]))
if __name__ == '__main__':
    if sys.argv[1] == 'gen': gen(sys.argv[2], sys.argv[3])
    else: report(sys.argv[2], sys.argv[3])
