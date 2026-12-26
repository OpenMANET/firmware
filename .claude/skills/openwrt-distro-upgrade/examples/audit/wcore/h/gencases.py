#!/usr/bin/python3 -I
# usage: gencases.py <cases-dir>   -> writes the case matrix (UCI files) and cases/LIST ("name profile")
import sys, os
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
DEV = {
 'g20':   ('ht24', dict(band='2g', channel='6', htmode='HT20', country='US')),
 'g40':   ('ht24', dict(band='2g', channel='1', htmode='HT40', country='US')),
 'gnoht': ('ht24', dict(band='2g', channel='11', htmode='NOHT', country='US')),
 'ghe20': ('he24', dict(band='2g', channel='6', htmode='HE20', country='US')),
 'a80':   ('he5',  dict(band='5g', channel='36', htmode='VHT80', country='US')),
 'ahe80': ('he5',  dict(band='5g', channel='149', htmode='HE80', country='US')),
 'adfs':  ('he5',  dict(band='5g', channel='52', htmode='VHT80', country='US')),
 'a40':   ('he5',  dict(band='5g', channel='44', htmode='HT40', country='US')),
 'aauto': ('he5',  dict(band='5g', channel='auto', htmode='VHT80', country='US', channels=['36', '44', '149'])),
 'dual2': ('dual', dict(band='2g', channel='6', htmode='HT40', country='US')),
 'dual5': ('dual', dict(band='5g', channel='36', htmode='VHT80', country='US')),
 'legacy':('ht24', dict(hwmode='11g', channel='6', htmode='HT20', country='US')),      # 1.9-style config without "band"
}
IF = {
 'ap-none':  [dict(mode='ap', ssid='OpenMANET', encryption='none', network='lan')],
 'ap-psk2':  [dict(mode='ap', ssid='OpenMANET', encryption='psk2', key='secretpassword', network='lan')],
 'ap-pskmixed': [dict(mode='ap', ssid='OpenMANET', encryption='psk-mixed', key='secretpassword', network='lan')],
 'ap-psk2ccmp': [dict(mode='ap', ssid='OpenMANET', encryption='psk2+ccmp', key='secretpassword', network='lan')],
 'ap-sae':   [dict(mode='ap', ssid='OpenMANET', encryption='sae', key='secretpassword', network='lan')],
 'ap-saemixed': [dict(mode='ap', ssid='OpenMANET', encryption='sae-mixed', key='secretpassword', network='lan')],
 'ap-owe':   [dict(mode='ap', ssid='OpenMANET', encryption='owe', network='lan')],
 'ap-wds':   [dict(mode='ap', ssid='OpenMANET', encryption='psk2', key='secretpassword', network='lan', wds='1')],
 'ap-hexkey':[dict(mode='ap', ssid='OpenMANET', encryption='psk2', key='0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef', network='lan')],
 'ap-nonet': [dict(mode='ap', ssid='Open MANET "x" #1', encryption='psk2', key='secret password')],
 'ap-11r':   [dict(mode='ap', ssid='OpenMANET', encryption='psk2', key='secretpassword', network='lan', ieee80211r='1')],
 'ap-11w':   [dict(mode='ap', ssid='OpenMANET', encryption='psk2', key='secretpassword', network='lan', ieee80211w='2')],
 'ap-x2':    [dict(mode='ap', ssid='One', encryption='psk2', key='secretpassword', network='lan'), dict(mode='ap', ssid='Two', encryption='none', network='guest')],
 'ap-disabled': [dict(mode='ap', ssid='One', encryption='psk2', key='secretpassword', network='lan', disabled='1'), dict(mode='ap', ssid='Two', encryption='none', network='lan')],
 'sta-none': [dict(mode='sta', ssid='Uplink', encryption='none', network='wwan')],
 'sta-psk2': [dict(mode='sta', ssid='Uplink', encryption='psk2', key='secretpassword', network='wwan')],
 'sta-sae':  [dict(mode='sta', ssid='Uplink', encryption='sae', key='secretpassword', network='wwan')],
 'sta-owe':  [dict(mode='sta', ssid='Uplink', encryption='owe', network='wwan')],
 'sta-wds':  [dict(mode='sta', ssid='Uplink', encryption='psk2', key='secretpassword', network='lan', wds='1')],
 'sta-bssid':[dict(mode='sta', ssid='Uplink', encryption='psk2', key='secretpassword', network='wwan', bssid='00:11:22:AA:BB:CC')],
 'mesh-none':[dict(mode='mesh', mesh_id='omesh', encryption='none', network='lan')],
 'mesh-sae': [dict(mode='mesh', mesh_id='omesh', encryption='sae', key='meshsecret', network='lan')],
 'mesh-params': [dict(mode='mesh', mesh_id='omesh', encryption='sae', key='meshsecret', network='lan', mesh_fwding='0', mesh_rssi_threshold='-80', mesh_gate_announcements='1')],
 'adhoc-none': [dict(mode='adhoc', ssid='ibss', encryption='none', network='lan')],
 'adhoc-psk2': [dict(mode='adhoc', ssid='ibss', encryption='psk2', key='secretpassword', network='lan', bssid='02:CA:FF:EE:BA:BE')],
 'monitor':  [dict(mode='monitor')],
 'ap+sta':   [dict(mode='ap', ssid='OpenMANET', encryption='psk2', key='secretpassword', network='lan'), dict(mode='sta', ssid='Uplink', encryption='psk2', key='uplinksecret', network='wwan')],
 'ap+mesh':  [dict(mode='ap', ssid='OpenMANET', encryption='sae-mixed', key='secretpassword', network='lan'), dict(mode='mesh', mesh_id='omesh', encryption='sae', key='meshsecret', network='lan')],
}
def uci(dev, ifs, extra_dev=None, extra_if=None):
    L = ["config wifi-device 'radio0'", "\toption type 'mac80211'", "\toption path 'platform/soc/wifi0'"]
    d = dict(dev); d.update(extra_dev or {})
    for k, v in d.items():
        if isinstance(v, list): L += ["\tlist %s '%s'" % (k, x) for x in v]
        else: L.append("\toption %s '%s'" % (k, v))
    for i, f in enumerate(ifs):
        L += ["", "config wifi-iface 'wifinet%d'" % i, "\toption device 'radio0'"]
        f = dict(f)
        if i == 0: f.update(extra_if or {})
        for k, v in f.items():
            if isinstance(v, list): L += ["\tlist %s '%s'" % (k, x) for x in v]
            else: L.append("\toption %s \"%s\"" % (k, v.replace('"', '\\"')) if "'" in v else "\toption %s '%s'" % (k, v))
    return '\n'.join(L) + '\n'
if __name__ == '__main__':
    lst = []
    full = ['g20', 'a80', 'ahe80']                      # every iface variant on these radios
    for dn, (prof, dev) in DEV.items():
        for fn, ifs in IF.items():
            if dn not in full and fn not in ('ap-psk2', 'sta-psk2', 'mesh-sae', 'ap-sae'): continue
            name = '%s_%s' % (dn, fn)
            open(os.path.join(out, name + '.uci'), 'w').write(uci(dev, ifs)); lst.append('%s %s' % (name, prof))
    open(os.path.join(out, 'LIST'), 'w').write('\n'.join(lst) + '\n'); print(len(lst), 'cases')
