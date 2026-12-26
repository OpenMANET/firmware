#!/usr/bin/python3 -I
# gen-opt-scenarios.py <work-dir>
# One scenario per declared handler option (t3/options-table.txt) that no scenario in sc/ (other than sc/o-*) sets.
# Writes only sc/o-* directories. Value chosen by declared type; some options also run inside a context that makes
# the scripts read them (hs20, interworking, 802.11r, WEP, WPS, RAW, enterprise).
import os, re, sys, glob, shutil
W = sys.argv[1]
SC = os.path.join(W, 'sc')
SDIO = 'platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1'
def q(v): return "'" + str(v).replace("'", "'\\''") + "'"
def sect(typ, name, opts):
    out = ["config %s %s" % (typ, q(name))]
    for k, v in opts:
        if isinstance(v, list):
            out += ["\tlist %s %s" % (k, q(x)) for x in v]
        else:
            out.append("\toption %s %s" % (k, q(v)))
    return "\n".join(out) + "\n"
def radio(**kw):
    d = dict(type='morse', path=SDIO, band='s1g', hwmode='11ah', reconf='0', country='US', channel='28', disabled='0'); d.update(kw)
    return [(k, v) for k, v in d.items() if v is not None]
def iface(mode, **kw):
    if mode == 'ap':   d = dict(device='radio1', mode='ap', encryption='sae', ssid='OpenMANET', key='openmanet1234', network='ahwlan'); n = 'default_radio1'
    if mode == 'sta':  d = dict(device='radio1', mode='sta', encryption='sae', ssid='OpenMANET', key='openmanet1234', network='wwan'); n = 'sta_radio1'
    if mode == 'mesh': d = dict(device='radio1', mode='mesh', encryption='sae', key='openmanet1234', network='ahwlan', mesh_id='openmanet'); n = 'mesh_radio1'
    d.update(kw)
    return n, [(k, v) for k, v in d.items() if v is not None]
# declared options
decl = {'device': {}, 'interface': {}}
sec = None
for l in open(os.path.join(W, 't3/options-table.txt')):
    if l.startswith('## '): sec = l.split()[1]; continue
    f = l.split()
    if len(f) >= 2 and sec in decl:
        t = [x.split('=', 1)[1] for x in f[1:] if '=' in x and not x.endswith('=')]
        decl[sec][f[0]] = t[-1] if t else 'string'
used = set()
for p in glob.glob(os.path.join(SC, '*/wireless')):
    if os.path.basename(os.path.dirname(p)).startswith('o-'): continue
    used |= set(re.findall(r'^\s+(?:option|list) (\w+)', open(p).read(), re.M))
STR = dict(beacon_rate='6000', country3='0x49', coredump_method='userspace', coredump_include='default', fw_bin_file='mm6108.bin',
           dhcpc_lease_update_script='/morse/scripts/dhcpc_update.sh', apup_peer_ifname_prefix='peer', civic='0000', lci='0000',
           fils_dhcp='*', ft_iface='br-ahwlan', iapp_interface='ahwlan', hs20_t_c_filename='tc.txt', hs20_t_c_server_url='https://example.org/tc',
           hs20_wan_metrics='01:8000:1000:80:240:3000', key2='1234567890', key3='1234567890', key4='1234567890', network_vlan='10',
           osu_ssid='osu', radio_macaddr='02:00:00:00:00:10', radius_server_clients='/etc/rsc', rxkh_file='/etc/rxkh',
           sae_password_file='/etc/saepw', tags='t1', wps_device_type='6-0050F204-1', wps_manufacturer='OpenMANET')
INT = dict(rts_threshold='500', spi_clock_speed='25000000', bss_load_update_period='60', chan_util_avg_period='600', eapol_version='2',
           hs20_operating_class='5173', hs20_t_c_timestamp='1700000000', r0_key_lifetime='10000', radius_server_auth_port='1812', wep_rekey='600')
def val(name, typ, alt=False):
    if typ.startswith('list'): return ['a1', 'b2']
    if typ == 'bool': return '0' if alt else '1'
    if typ in ('uinteger', 'int', 'integer'): return INT.get(name, '3')
    return STR.get(name, 'x1')
ENT = dict(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='radsecret')
def ctx(name):
    if name.startswith('hs20_') or name == 'osu_ssid': return dict(ENT, iw_enabled='1', hs20='1')
    if name.startswith('iw_'): return dict(ENT, iw_enabled='1')
    if name in ('key2', 'key3', 'key4'): return dict(encryption='wep-open', key=name[-1])
    if name in ('r0_key_lifetime', 'ft_iface', 'rxkh_file'): return dict(ieee80211r='1', mobility_domain='abcd', ft_psk_generate_local='0')
    if name.startswith('wps_') or name == 'ext_registrar': return dict(encryption='psk2', wps_pushbutton='1')
    m = re.match(r'raw(\d)_', name)
    if m: return {'raw': '1', 'raw%s_enabled' % m.group(1): '1'}
    if name in ('fils', 'fils_dhcp', 'radius_server_auth_port', 'radius_server_clients', 'wep_rekey', 'eapol_version'): return dict(ENT)
    if name in ('sae_password_file', 'sae_track_password'): return dict(key=None)
    if name in ('network_vlan', 'vlan_no_bridge', 'per_sta_vif'): return dict(dynamic_vlan='1', vlan_file='/etc/vlans')
    if name.startswith('wmm_ac_'): return dict(wmm='1')
    return None
out = {}
def add(n, r, i):
    w = sect('wifi-device', 'radio1', r) + "\n" + sect('wifi-iface', i[0], i[1])
    out[n] = w
for name, typ in sorted(decl['device'].items()):
    if name in used: continue
    for mode in ('ap', 'sta', 'mesh'):
        add('o-dev-%s-%s' % (name, mode), radio(**{name: val(name, typ)}), iface(mode))
    if typ == 'bool': add('o-dev-%s-0-ap' % name, radio(**{name: val(name, typ, True)}), iface('ap'))
for name, typ in sorted(decl['interface'].items()):
    if name in used: continue
    for mode in ('ap', 'sta', 'mesh'):
        add('o-if-%s-%s' % (name, mode), radio(), iface(mode, **{name: val(name, typ)}))
    if typ == 'bool': add('o-if-%s-0-ap' % name, radio(), iface('ap', **{name: val(name, typ, True)}))
    c = ctx(name)
    if c:
        kw = dict(c); kw.setdefault(name, val(name, typ))
        add('o-if-%s-ctx-ap' % name, radio(), iface('ap', **kw))
for d in glob.glob(os.path.join(SC, 'o-*')): shutil.rmtree(d)
for n, w in out.items():
    os.makedirs(os.path.join(SC, n)); open(os.path.join(SC, n, 'wireless'), 'w').write(w)
print(len(out), 'scenarios;', 'device options:', sum(1 for n in decl['device'] if n not in used), 'interface options:', sum(1 for n in decl['interface'] if n not in used))
