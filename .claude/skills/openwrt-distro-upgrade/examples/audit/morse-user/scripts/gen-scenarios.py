#!/usr/bin/python3 -I
# Generate the scenario matrix for the two-sided HaLow handler test.
# usage: gen-scenarios.py <out-dir>
# Each scenario = a directory with uci files (wireless, optional others), optional env, optional actions.
import os, sys, shutil
OUT = sys.argv[1]
SDIO = 'platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1'
USB = 'scb/fd500000.pcie/pci0000:00/0000:00:00.0/0000:01:00.0/usb1/1-1/1-1.3/1-1.3:1.0'
SC = {}

def q(v):
    return "'" + str(v).replace("'", "'\\''") + "'"

def sect(typ, name, opts):
    out = ["config %s %s" % (typ, q(name) if name else '')]
    for k, v in opts:
        if isinstance(v, list):
            for x in v:
                out.append("\tlist %s %s" % (k, q(x)))
        else:
            out.append("\toption %s %s" % (k, q(v)))
    return "\n".join(out).rstrip() + "\n"

def radio(**kw):
    base = [('type', 'morse'), ('path', SDIO), ('band', 's1g'), ('hwmode', '11ah'), ('reconf', '0'),
            ('country', 'US'), ('channel', '28'), ('disabled', '0')]
    d = dict(base)
    order = [k for k, _ in base]
    for k, v in kw.items():
        if k not in d:
            order.append(k)
        d[k] = v
    return [(k, d[k]) for k in order if d[k] is not None]

def iface(name='default_radio1', **kw):
    base = [('device', 'radio1'), ('mode', 'ap'), ('encryption', 'sae'), ('ssid', 'OpenMANET'),
            ('key', 'openmanet1234'), ('network', 'ahwlan')]
    d = dict(base)
    order = [k for k, _ in base]
    for k, v in kw.items():
        if k not in d:
            order.append(k)
        d[k] = v
    return (name, [(k, d[k]) for k in order if d[k] is not None])

def add(name, r=None, ifs=None, extra=None, env=None, actions=None, files=None):
    assert name not in SC, name
    r = r if r is not None else radio()
    ifs = ifs if ifs is not None else [iface()]
    w = sect('wifi-device', 'radio1', r)
    for n, o in ifs:
        w += "\n" + sect('wifi-iface', n, o)
    if extra:
        w += "\n" + extra
    SC[name] = dict(wireless=w, env=env, actions=actions, files=files or {})

AP = dict(mode='ap')
def ap(**kw): return iface(**kw)
def sta(name='sta_radio1', **kw):
    d = dict(mode='sta', network='wwan'); d.update(kw); return iface(name, **d)
def mesh(name='mesh_radio1', **kw):
    d = dict(mode='mesh', mesh_id='openmanet', ssid=None); d.update(kw); return iface(name, **d)
def adhoc(name='adhoc_radio1', **kw):
    d = dict(mode='adhoc', network='wwan'); d.update(kw); return iface(name, **d)

# ---------- A. mode x encryption (US, channel 28 = 8 MHz)
for enc, kw in [('none', dict(key=None)), ('sae', {}), ('owe', dict(key=None)), ('psk2', {}), ('psk2+ccmp', {}),
                ('sae-mixed', {}), ('psk-mixed', {}), ('psk', {}), ('psk2+tkip+ccmp', {}),
                ('wpa3', dict(key=None, auth_server='10.0.0.5', auth_secret='radsecret', auth_port='1812')),
                ('wpa2', dict(key=None, auth_server='10.0.0.5', auth_secret='radsecret')),
                ('wpa3-mixed', dict(key=None, auth_server='10.0.0.5', auth_secret='radsecret')),
                ('wpa3-192', dict(key=None, auth_server='10.0.0.5', auth_secret='radsecret')),
                ('wep-open', dict(key='1', key1='1234567890')),
                ('owe-transition', dict(key=None))]:
    n = enc.replace('+', '_')
    add('ap-%s' % n, ifs=[ap(encryption=enc, **kw)])
for enc, kw in [('none', dict(key=None)), ('sae', {}), ('owe', dict(key=None)), ('psk2', {}), ('sae-mixed', {}),
                ('wpa2', dict(key=None, eap_type='peap', auth='MSCHAPV2', identity='user', password='pw1234', ca_cert='/etc/ca.pem')),
                ('wpa3', dict(key=None, eap_type='tls', identity='user', client_cert='/etc/c.pem', priv_key='/etc/k.pem', priv_key_pwd='kp')),
                ('wpa2+ccmp', dict(key=None, eap_type='ttls', auth='PAP', identity='user', password='pw1234', anonymous_identity='anon'))]:
    n = enc.replace('+', '_')
    add('sta-%s' % n, ifs=[sta(encryption=enc, **kw)])
    add('sta-%s-wds' % n, ifs=[sta(encryption=enc, wds='1', network='ahwlan', **kw)])
    add('sta-%s-bridge' % n, ifs=[sta(encryption=enc, network='ahwlan', **kw)])
for enc, kw in [('none', dict(key=None)), ('sae', {}), ('psk2', {}), ('owe', dict(key=None))]:
    add('mesh-%s' % enc, ifs=[mesh(encryption=enc, **kw)])
for enc, kw in [('none', dict(key=None)), ('psk2', {}), ('sae', {}), ('wep-open', dict(key='1', key1='1234567890'))]:
    add('adhoc-%s' % enc.replace('+', '_'), ifs=[adhoc(encryption=enc, **kw)])
add('adhoc-psk2-bridge', ifs=[adhoc(encryption='psk2', network='ahwlan')])
add('monitor', ifs=[iface('mon_radio1', mode='monitor', encryption=None, ssid=None, key=None)])
add('monitor-bw', r=radio(channel='44', s1g_chanbw='8', s1g_prim_chwidth='2', s1g_prim_1mhz_chan_index='3'),
    ifs=[iface('mon_radio1', mode='monitor', encryption=None, ssid=None, key=None)])
add('mode-none', ifs=[iface('none_radio1', mode='none', encryption=None, ssid=None, key=None)])
add('mode-unset', ifs=[iface('x_radio1', mode=None)])
add('no-iface', ifs=[])

# ---------- B. multi interface
add('ap+mesh', ifs=[ap(), mesh()])
add('mesh+ap', ifs=[mesh(), ap()])
add('ap+sta', ifs=[ap(), sta()])
add('sta+ap', ifs=[sta(), ap()])
add('ap+ap', ifs=[ap(), ap(name='ap2', ssid='Second', encryption='psk2', key='secondkey1')])
add('ap+ap-raw', ifs=[ap(raw='1', raw0_enabled='1', raw0_slots='4', raw0_duration_us='20000'),
                      ap(name='ap2', ssid='Second', raw='1', raw0_enabled='1', raw0_slots='2')])
add('ap+ap+ap', ifs=[ap(), ap(name='ap2', ssid='Second'), ap(name='ap3', ssid='Third')])
add('mesh+ap+ap', ifs=[mesh(), ap(), ap(name='ap2', ssid='Second')])
add('mesh+ap-raw', ifs=[mesh(), ap(raw='1', raw0_enabled='1', raw0_slots='4')])
add('sta+ap-raw', ifs=[sta(), ap(raw='1', raw0_enabled='1', raw0_slots='4')])
add('adhoc+ap', ifs=[adhoc(), ap()])
add('ap+adhoc', ifs=[ap(), adhoc()])
add('mesh+sta', ifs=[mesh(), sta()])
add('sta+mesh', ifs=[sta(), mesh()])
add('mesh+mesh', ifs=[mesh(), mesh(name='mesh2', mesh_id='other')])
add('sta+sta', ifs=[sta(), sta(name='sta2', ssid='Other')])
add('ap+monitor', ifs=[ap(), iface('mon_radio1', mode='monitor', encryption=None, ssid=None, key=None)])
add('disabled-ap+ap', ifs=[ap(name='ap0', ssid='Off', disabled='1'), ap()])
add('disabled-ap+ap-raw', ifs=[ap(name='ap0', ssid='Off', disabled='1'), ap(raw='1', raw0_enabled='1', raw0_slots='4')])
add('disabled-mesh+ap', ifs=[mesh(disabled='1'), ap()])
add('ap+disabled-mesh', ifs=[ap(), mesh(disabled='1')])
add('all-disabled', ifs=[ap(disabled='1')])
add('ap+mesh-wds', ifs=[ap(wds='1'), mesh()])
add('ap+mesh-two-networks', ifs=[ap(network='lan'), mesh(network='ahwlan')])
add('ap-auto+mesh', r=radio(channel='auto'), ifs=[ap(), mesh()])
add('ap-ifnames', ifs=[ap(ifname='wlan-halow'), mesh(ifname='mesh0')])

# ---------- C. country / channel / bandwidth
CH = {
  'US': [('1', 1), ('2', 2), ('8', 4), ('12', 8), ('28', 8), ('44', 8), ('27', 1), ('51', 1), ('50', 2), ('48', 4), ('40', 4)],
  'AU': [('27', 1), ('28', 2), ('29', 1), ('30', 4), ('32', 2), ('36', 2), ('38', 4), ('40', 2), ('44', 8), ('46', 4), ('51', 1)],
  'JP': [('9', 1), ('13', 1), ('21', 1), ('2', 2), ('4', 2), ('6', 2), ('8', 2), ('36', 4), ('38', 4)],
  'CA': [('1', 1), ('12', 8), ('28', 8)],
  'NZ': [('27', 1), ('44', 8)],
  'KR': [('1', 1), ('3', 1), ('11', 1), ('2', 2), ('8', 4), ('18', 1)],
  'SG': [('7', 1), ('37', 1), ('38', 2), ('40', 4), ('10', 2)],
  'IN': [('5', 1), ('7', 1)],
  'AR': [('27', 1), ('44', 8), ('28', 1)],
  'BR': [('1', 1), ('28', 8)],
}
for cc, lst in CH.items():
    for ch, bw in lst:
        add('ch-%s-%s-ap' % (cc, ch), r=radio(country=cc, channel=ch))
        add('ch-%s-%s-bw%d-ap' % (cc, ch, bw), r=radio(country=cc, channel=ch, s1g_chanbw=str(bw)))
    ch, bw = lst[0]
    add('ch-%s-%s-mesh' % (cc, ch), r=radio(country=cc, channel=ch), ifs=[mesh()])
    add('ch-%s-%s-sta' % (cc, ch), r=radio(country=cc, channel=ch), ifs=[sta()])
    add('ch-%s-auto-ap' % cc, r=radio(country=cc, channel='auto'))
    add('ch-%s-auto-sta' % cc, r=radio(country=cc, channel='auto'), ifs=[sta()])
    for bw in (1, 2, 4, 8):
        add('ch-%s-auto-bw%d-ap' % (cc, bw), r=radio(country=cc, channel='auto', s1g_chanbw=str(bw)))
# wrong bandwidth / invalid channels
add('ch-US-28-bw2-ap', r=radio(channel='28', s1g_chanbw='2'))
add('ch-US-99-ap', r=radio(channel='99'))
add('ch-US-0-ap', r=radio(channel='0'))
add('ch-US-unset-ap', r=radio(channel=None))
add('ch-US-unset-mesh', r=radio(channel=None), ifs=[mesh()])
add('ch-nocountry-ap', r=radio(country=None))
add('ch-nocountry-sta', r=radio(country=None), ifs=[sta()])
add('ch-XX-ap', r=radio(country='XX'))
add('ch-lowercase-us-ap', r=radio(country='us'))
add('ch-US-28-opclass-ap', r=radio(op_class='4'))
add('ch-US-28-gopclass-ap', r=radio(op_class='71'))
add('ch-US-28-badopclass-ap', r=radio(op_class='1'))
for pw, idx in [('1', '0'), ('1', '7'), ('2', '3'), ('2', 'auto'), ('8', '0'), ('1', '8'), (None, '2')]:
    add('ch-US-28-prim-%s-%s-ap' % (pw, idx), r=radio(s1g_prim_chwidth=pw, s1g_prim_1mhz_chan_index=idx, s1g_chanbw='8'))
add('ch-US-8-prim-2-1-mesh', r=radio(channel='8', s1g_prim_chwidth='2', s1g_prim_1mhz_chan_index='1'), ifs=[mesh()])
for z in ('80211_2020', '80211_2024', '80211_revmf', 'bogus'):
    add('chzn-US-%s' % z, r=radio(s1g_chzn=z))
    add('chzn-JP-%s' % z, r=radio(country='JP', channel='9', s1g_chzn=z))
# EU / GB rules
for cc in ('EU', 'GB', 'DE', 'FR'):
    add('eu-%s-auto-ap' % cc, r=radio(country=cc, channel='auto'))
    add('eu-%s-auto-ap-nosm' % cc, r=radio(country=cc, channel='auto'), env='STUB_SMART_MANAGER_INFO_RC=1\n')
    add('eu-%s-ch1-ap' % cc, r=radio(country=cc, channel='1'))
    add('eu-%s-ch2-ap' % cc, r=radio(country=cc, channel='2'))
    add('eu-%s-ch2-bw2-ap' % cc, r=radio(country=cc, channel='2', s1g_chanbw='2'))
    add('eu-%s-ch6-sta' % cc, r=radio(country=cc, channel='6'), ifs=[sta()])
    add('eu-%s-ch1-svt-ap' % cc, r=radio(country=cc, channel='1', svt_restricted_mode='1'))
    add('eu-%s-ch2-svt-ap' % cc, r=radio(country=cc, channel='2', svt_restricted_mode='1'))
    add('eu-%s-ch2-svt-mesh' % cc, r=radio(country=cc, channel='2', svt_restricted_mode='1'), ifs=[mesh()])
    add('eu-%s-ch3-svt-mesh' % cc, r=radio(country=cc, channel='3', svt_restricted_mode='1'), ifs=[mesh()])
    add('eu-%s-auto-mesh' % cc, r=radio(country=cc, channel='auto'), ifs=[mesh()])
    add('eu-%s-auto-sta' % cc, r=radio(country=cc, channel='auto'), ifs=[sta()])
    add('eu-%s-auto-bw2-ap' % cc, r=radio(country=cc, channel='auto', s1g_chanbw='2'))
    add('eu-%s-auto-bw1-ap' % cc, r=radio(country=cc, channel='auto', s1g_chanbw='1'))
add('eu-EU-auto-ap-dcs-on', r=radio(country='EU', channel='auto'),
    files={'smart_manager': "config dcs 'radio1_dcs'\n\toption enabled '1'\n"})
add('eu-EU-auto-ap-dcs-off', r=radio(country='EU', channel='auto'),
    files={'smart_manager': "config dcs 'radio1_dcs'\n\toption enabled '0'\n"})
add('ch-FL-1-ap', r=radio(country='FL', channel='1', svt_restricted_mode='1'))
add('ch-LI-1-ap', r=radio(country='LI', channel='1', svt_restricted_mode='1'))
add('ch-MX-28-ap', r=radio(country='MX', channel='28'))

# ---------- D. device options
D = {
 'txpower': dict(txpower='21'), 'txpower-frac': dict(txpower='15.5'), 'txpower-0': dict(txpower='0'),
 'frag': dict(frag='1024'), 'rts': dict(rts='500'), 'rts-off': dict(rts='off'),
 'noscan-1': dict(noscan='1'), 'noscan-0': dict(noscan='0'), 'noscan-true': dict(noscan='true'), 'noscan-on': dict(noscan='on'),
 's1g_capab': dict(s1g_capab=['[SHORT-GI-NONE]']), 's1g_capab2': dict(s1g_capab=['[SHORT-GI-1MHZ]', '[SHORT-GI-2MHZ]']),
 's1g_capab-option': dict(s1g_capab='[SHORT-GI-NONE]'),
 'channels': dict(channel='auto', channels=['12', '28']), 'channels-opt': dict(channel='auto', channels='12 28'),
 'tx_burst': dict(tx_burst='2.0'), 'tx_burst-0': dict(tx_burst='0'),
 'ampdu-0': dict(ampdu='0'), 'ampdu-1': dict(ampdu='1'), 'ack_timeout': dict(ack_timeout_adjust='250'),
 'fli-100': dict(forced_listen_interval='100'), 'fli-20000': dict(forced_listen_interval='20000'),
 'fli-200000': dict(forced_listen_interval='200000'), 'fli-20000000': dict(forced_listen_interval='20000000'),
 'bcf': dict(bcf='bcf_mf08651_us.bin'), 'bcf-4v3': dict(bcf='bcf_mf08651_us_4v3.bin'),
 'vfem': dict(bcf='bcf_mf08651_us.bin', vfem_4v3='1'),
 'fw-thin': dict(firmware_type='thin_lmac'), 'fw-full': dict(firmware_type='fullmac'), 'fw-soft': dict(firmware_type='softmac'),
 'fw-bogus': dict(firmware_type='bogus'),
 'chan-test': dict(chan_test_mode='1', chan_test_freq='915500', chan_test_bw='2', chan_test_prim_chwidth='1', chan_test_prim_chan_index='1'),
 'chan-test-nofreq': dict(chan_test_mode='1'),
 'modp-int': dict(max_txq_len='64', fixed_mcs='7', tx_max_power_mbm='2200', mcs10_mode='1', watchdog_interval_secs='30'),
 'modp-bool': dict(enable_ps='1', enable_survey='0', enable_twt='1', enable_sgi_rc='1', enable_watchdog='true', no_hwcrypt='on'),
 'modp-str': dict(debug_mask='0x10', macaddr_octet='ab', mcs_mask='0xff', serial='x1', test_mode='rx'),
 'modp-int-hex': dict(max_txq_len='0x40', fixed_mcs=' 7'),
 'modp-int-bad': dict(max_txq_len='abc', fixed_mcs='7.5', fixed_bw='', fixed_ss='1e2', duty_cycle_mode='-1'),
 'modp-bool-odd': dict(enable_ps='yes', enable_survey='no', enable_twt='enabled', enable_raw='2', enable_cts_to_self='abc', enable_hw_scan='off', enable_pv1='disabled', enable_coredump='TRUE'),
 'usb-path': dict(path=USB), 'macaddr-dev': dict(path=None, macaddr='0c:bf:74:00:11:22'), 'phy-opt': dict(phy='phy0'),
 'svt': dict(svt_restricted_mode='1'),
 'basic_rate': dict(basic_rate=['6000', '12000']), 'beacon_int-dev': dict(beacon_int='200'),
 'country_ie': dict(country_ie='1', doth='1'), 'country_ie-0': dict(country_ie='0', doth='0'),
 'legacy_rates': dict(legacy_rates='1'), 'cell_density': dict(cell_density='2'), 'log_level': dict(log_level='1'),
 'htmode': dict(htmode='HT20'), 'htmode-none': dict(htmode='NOHT'), 'distance': dict(distance='5000'),
 'hostapd_options': dict(hostapd_options=['dtim_period=3', 'max_num_sta=50']),
 'rts-frag-float': dict(rts='500.7', frag='1024.2'),
 'supported_rates': dict(supported_rates=['6000', '9000']), 'require_mode': dict(require_mode='n'),
 'acs_exclude_dfs': dict(channel='auto', acs_exclude_dfs='1'), 'acs_chan_bias': dict(channel='auto', acs_chan_bias='1:0.8'),
 'rssi_reject': dict(rssi_reject_assoc_rssi='-80', rssi_ignore_probe_request='-85'),
 'maxassoc-dev': dict(maxassoc='10'), 'num_global_macaddr': dict(num_global_macaddr='2'),
 'airtime_mode': dict(airtime_mode='1'), 'multiple_bssid': dict(multiple_bssid='1'), 'mbssid': dict(mbssid='1'),
 'he-stuff': dict(he_bss_color='5', he_spr_sr_control='3'), 'min_tx_power': dict(min_tx_power='5'),
 'dev-disabled': dict(disabled='1'), 'reconf-1': dict(reconf='1'), 'reconf-unset': dict(reconf=None),
 'unknown-opt': dict(bogus_option='1', cell_density='abc'), 'empty-country-list': dict(country=['US']),
 'band-2g': dict(band='2g'), 'band-unset': dict(band=None), 'hwmode-unset': dict(hwmode=None),
 'stationary_ap': dict(stationary_ap='1'), 'dfs': dict(doth='1', dfs_debug_chan='1'),
 'vendor_ka': dict(vendor_keep_alive_offload='1'),
}
for n, kw in D.items():
    add('dev-%s-ap' % n, r=radio(**kw))
for n in ('usb-path', 'noscan-1', 's1g_capab', 's1g_capab2', 'basic_rate', 'vendor_ka', 'fw-thin', 'fw-full', 'htmode', 'fli-20000',
          'chan-test', 'txpower', 'beacon_int-dev', 'ampdu-0', 'modp-bool-odd', 'svt', 'cell_density', 'macaddr-dev'):
    add('dev-%s-sta' % n, r=radio(**D[n]), ifs=[sta()])
    add('dev-%s-mesh' % n, r=radio(**D[n]), ifs=[mesh()])
add('dev-usb-path-sta-ps1', r=radio(path=USB), ifs=[sta(powersave='1')])
add('dev-usb-path-sta-ps0', r=radio(path=USB), ifs=[sta(powersave='0')])
add('dev-usb-path-ap+sta-ps1', r=radio(path=USB), ifs=[ap(), sta(powersave='1')])

# ---------- E. interface options
E_AP = {
 'ifname': dict(ifname='halow0'), 'macaddr': dict(macaddr='02:11:22:33:44:55'),
 'wds': dict(wds='1'), 'wds-bridge': dict(wds='1', wds_bridge='br-ahwlan'), 'hidden': dict(hidden='1'), 'isolate': dict(isolate='1'),
 'maxassoc': dict(maxassoc='20'), 'max_listen_int': dict(max_listen_int='1000'), 'dtim': dict(dtim_period='3'),
 'bss_color': dict(s1g_bss_color='3'), 'start_disabled': dict(start_disabled='1'), 'sae_pwe-0': dict(sae_pwe='0'), 'sae_pwe-2': dict(sae_pwe='2'),
 'sae_group': dict(sae_group=['19', '20']), 'sae_group-opt': dict(sae_group='19 21'), 'owe_group': dict(encryption='owe', key=None, owe_group=['19', '20']),
 'dpp': dict(dpp='1'), 'dpp-sae': dict(dpp='1', encryption='sae'), 'dpp-psk2': dict(dpp='1', encryption='psk2'), 'dpp-none': dict(dpp='1', encryption='none', key=None),
 'dpp_cc-0': dict(dpp_configurator_connectivity='0'), 'multi_ap': dict(multi_ap='2', wds='1'), 'multi_ap-3': dict(multi_ap='3', wds='1', multi_ap_backhaul_ssid='bh', multi_ap_backhaul_key='bhkey1234'),
 'wps': dict(encryption='psk2', wps_pushbutton='1'), 'wps-sae': dict(wps_pushbutton='1'), 'wps-vpb': dict(encryption='psk2', wps_pushbutton='1', wps_virtual_push_button='1'),
 'wps-label': dict(encryption='psk2', wps_label='1', wps_pin='12345670', wps_device_name='x'),
 'raw': dict(raw='1', raw0_enabled='1', raw0_start_time_us='0', raw0_duration_us='20000', raw0_slots='4', raw0_cross_slot='0',
             raw0_max_beacon_spread='2', raw0_nominal_stas_per_beacon='10', raw3_enabled='1', raw3_slots='2', raw3_period='4', raw3_start_offset='1', raw5_enabled='0'),
 'raw-0': dict(raw='0', raw0_enabled='1'), 'cac': dict(cac='1'), 'cac-0': dict(cac='0'),
 'ieee80211w-0': dict(ieee80211w='0'), 'ieee80211w-1': dict(ieee80211w='1'), 'ieee80211w-2': dict(ieee80211w='2'),
 'ieee80211w-psk2-2': dict(encryption='psk2', ieee80211w='2', ieee80211w_mgmt_cipher='AES-128-CMAC', ieee80211w_max_timeout='1000', ieee80211w_retry_timeout='201'),
 'ieee80211w-psk2-1': dict(encryption='psk2', ieee80211w='1'),
 '11r': dict(ieee80211r='1', mobility_domain='abcd', ft_over_ds='0', ft_psk_generate_local='1', reassociation_deadline='20000'),
 '11r-psk2': dict(encryption='psk2', ieee80211r='1'), '11r-psk2-full': dict(encryption='psk2', ieee80211r='1', ft_psk_generate_local='0', nasid='ap1', r1_key_holder='00004f577274', r0kh=['02:00:00:00:00:01,ap1,000102030405060708090a0b0c0d0e0f'], r1kh=['02:00:00:00:00:01,02:00:00:00:00:01,000102030405060708090a0b0c0d0e0f'], pmk_r1_push='1'),
 '11r-saemixed': dict(encryption='sae-mixed', ieee80211r='1'),
 '11k': dict(ieee80211k='1', rrm_neighbor_report='1', rrm_beacon_report='1'), 'bss_transition': dict(bss_transition='1', wnm_sleep_mode='1', wnm_sleep_mode_no_keys='1', time_advertisement='2', time_zone='UTC0'),
 'wmm-0': dict(wmm='0'), 'wmm-1': dict(wmm='1'), 'uapsd-0': dict(uapsd='0'),
 'txq': dict(tx_queue_data2_aifs='3', tx_queue_data2_cwmin='15', tx_queue_data2_cwmax='63', tx_queue_data2_burst='0', tx_queue_data0_aifs='1'),
 'wmm_ac': dict(wmm_ac_be_aifs='3', wmm_ac_be_cwmin='4', wmm_ac_be_cwmax='10', wmm_ac_be_txop_limit='0', wmm_ac_be_acm='0', wmm_ac_vo_aifs='2'),
 'macfilter-allow': dict(macfilter='allow', maclist=['02:00:00:00:00:01', '02:00:00:00:00:02']), 'macfilter-deny': dict(macfilter='deny', maclist=['02:00:00:00:00:01']),
 'macfilter-deny-opt': dict(macfilter='deny', maclist='02:00:00:00:00:01 02:00:00:00:00:02'), 'macfile': dict(macfilter='deny', macfile='/etc/macs'),
 'hs20': dict(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='radsecret', iw_enabled='1', hs20='1', hs20_oper_friendly_name=['eng:Example'], osu_provider=['p1'], operator_icon=['icon1'], hs20_conn_capab=['1:0:2'], disable_dgaf='1', anqp_domain_id='5', hs20_deauth_req_timeout='60', osen='1'),
 'hs20-plain': dict(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='radsecret', iw_enabled='1', hs20='1'),
 'iw': dict(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='radsecret', iw_enabled='1', iw_internet='1', iw_access_network_type='2', iw_hessid='02:00:00:00:00:09', iw_venue_group='2', iw_venue_type='8', iw_network_auth_type='00', iw_roaming_consortium=['506f9a'], iw_domain_name=['example.org'], iw_nai_realm=['0,example.org,13[5:6],21[2:4][5:7]'], iw_venue_name=['eng:Venue'], iw_venue_url=['1:http://x'], iw_anqp_3gpp_cell_net=['310,410'], iw_qos_map_set='0', iw_ipaddr_type_availability='0c', iw_gas_address3='1', iw_anqp_elem=['265:0000']),
 'bss_options': dict(hostapd_bss_options=['ap_max_inactivity=120', 'max_num_sta=30']),
 'vif_txpower': dict(vif_txpower='10'), 'beacon_int': dict(beacon_int='250'), 'beacon_int-float': dict(beacon_int='100.5'),
 'ssid-space': dict(ssid='Open MANET net'), 'ssid-special': dict(ssid='a"b$c\\d`e#f'), 'ssid-utf8': dict(ssid='caf\u00e9-\u7db2'), 'ssid-32': dict(ssid='x' * 32),
 'key-special': dict(key='p@ss "w$rd\\ `x#'), 'key-64hex': dict(encryption='psk2', key='0123456789abcdef' * 4), 'key-short': dict(encryption='psk2', key='short'),
 'sae_password': dict(sae_password='saepass1234', key=None), 'sae-psk-file': dict(encryption='psk2', wpa_psk_file='/etc/psk.txt'),
 'two-networks': dict(network='lan ahwlan'), 'network-list': dict(network=['ahwlan']), 'no-network': dict(network=None),
 'radius-acct': dict(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='s1', acct_server='10.0.0.6', acct_secret='s2', acct_port='1813', nasid='nas1', ownip='10.0.0.1', radius_client_addr='10.0.0.1', dae_client='10.0.0.7', dae_secret='d1', dae_port='3799', dynamic_vlan='1', vlan_naming='0', vlan_tagged_interface='eth0', vlan_bridge='br-vlan', acct_interval='300', request_cui='1', eap_reauth_period='7200'),
 'radius-server-key': dict(encryption='wpa2', key='radkey', server='10.0.0.8', port='1645'),
 'radius-list': dict(encryption='wpa2', key=None, auth_server=['10.0.0.5', '10.0.0.6'], auth_secret='s1', radius_auth_req_attr=['126:s:Operator'], radius_acct_req_attr=['126:s:Operator'], acct_server=['10.0.0.6']),
 'eap-server': dict(encryption='wpa2', key=None, eap_server='1', eap_user_file='/etc/eapu', ca_cert='/etc/ca.pem', server_cert='/etc/s.pem', private_key='/etc/k.pem', private_key_passwd='x', server_id='srv'),
 'disassoc_low_ack': dict(disassoc_low_ack='0', skip_inactivity_poll='1', max_inactivity='100'),
 'short_preamble': dict(short_preamble='0'), 'airtime': dict(airtime_bss_weight='2', airtime_bss_limit='1', airtime_sta_weight=['02:00:00:00:00:01 5']),
 'bridge_isolate': dict(bridge_isolate='1'), 'proxy_arp': dict(proxy_arp='1'), 'multicast_to_unicast': dict(multicast_to_unicast='1', multicast_to_unicast_all='1'),
 'ft-fils': dict(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='s', ieee80211r='1', fils_realm='example.org'),
 'wpa_group_rekey': dict(wpa_group_rekey='600', wpa_pair_rekey='1200', wpa_master_rekey='3600', wpa_strict_rekey='1'),
 'wpa_disable_eapol_key_retries': dict(wpa_disable_eapol_key_retries='1', tdls_prohibit='1'),
 'ppsk': dict(encryption='psk2', ppsk='1', key=None, auth_server='10.0.0.5', auth_secret='s'),
 'utf8_ssid-0': dict(utf8_ssid='0'), 'ap-enable-0': dict(enable='0'), 'iface-disabled-0': dict(disabled='0'),
 'ocv': dict(ocv='1'), 'beacon_prot': dict(beacon_prot='1'), 'sae_require_mfp': dict(encryption='sae-mixed', sae_require_mfp='1'),
 'rsn_override-0': dict(rsn_override='0'), 'rsn_override-1': dict(rsn_override='1'), 'rsn_override-2': dict(rsn_override='2'),
 'vlan_file': dict(vlan_file='/etc/vlans', dynamic_vlan='1'), 'bool-odd': dict(hidden='on', isolate='yes', wds='true', wmm='off', dpp='enabled'),
 'int-odd': dict(maxassoc='abc', dtim_period='0x3', max_listen_int='10.5', s1g_bss_color='', beacon_int=' 150'),
 'mcast_rate': dict(mcast_rate='6000'), 'multicast_rate': dict(multicast_rate='6000'),
 'owe-trans': dict(encryption='owe', key=None, owe_transition_ssid='Open', owe_transition_bssid='02:00:00:00:00:05', owe_transition_ifname='wlh1'),
 'sae-ext': dict(encryption='sae-ext'), 'psk-sae-11r': dict(encryption='sae-mixed', ieee80211r='1', ieee80211w='1'),
 'auth_cache': dict(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='s', auth_cache='1', rsn_preauth='1'),
 'device-list': dict(device=['radio1']),
}
for n, kw in E_AP.items():
    add('ifo-%s-ap' % n, ifs=[ap(**kw)])
E_STA = {
 'ifname': dict(ifname='halow0'), 'macaddr': dict(macaddr='02:11:22:33:44:55'), 'bssid': dict(bssid='02:00:00:00:00:aa'),
 'powersave-1': dict(powersave='1'), 'powersave-0': dict(powersave='0'), 'sae_pwe-0': dict(sae_pwe='0'), 'sae_group': dict(sae_group=['19', '20']),
 'owe_group': dict(encryption='owe', key=None, owe_group=['20']), 'dpp': dict(dpp='1'), 'dpp-none': dict(dpp='1', encryption='none', key=None),
 'multi_ap': dict(multi_ap='1', wds='1'), 'twt': dict(twt='1', wake_interval='300000000', min_wake_duration='65280', setup_command='0'),
 'twt-min': dict(twt='1'), 'cac': dict(cac='1'), 'auth_retry_backoff': dict(auth_retry_backoff='exponential'), 'auth_retry_backoff-lin': dict(auth_retry_backoff='linear'),
 'auth_retry_backoff-x': dict(auth_retry_backoff='bogus'), 'raw_sta_priority': dict(raw_sta_priority='3'),
 'ieee80211w-0': dict(ieee80211w='0'), 'ieee80211w-2': dict(encryption='psk2', ieee80211w='2'), 'ieee80211w-1': dict(encryption='psk2', ieee80211w='1'),
 'bssid_lists': dict(bssid_blacklist=['02:00:00:00:00:01'], bssid_whitelist=['02:00:00:00:00:02']),
 'basic_rate': dict(basic_rate=['6000'], mcast_rate='6000'), 'ssid-special': dict(ssid='a"b$c\\d`e#f'), 'ssid-utf8': dict(ssid='caf\u00e9-\u7db2'),
 'key-special': dict(key='p@ss "w$rd\\ `x#'), 'key-64hex': dict(encryption='psk2', key='0123456789abcdef' * 4), 'sae_password': dict(sae_password='saepass1234', key=None),
 'no-network': dict(network=None), 'default_disabled': dict(default_disabled='1'), 'wps': dict(encryption='psk2', wps_pushbutton='1'),
 'max_listen_int': dict(max_listen_int='1000'), 'dtim': dict(dtim_period='3'), 'beacon_int': dict(beacon_int='250'),
 'ieee80211r': dict(ieee80211r='1'), 'bool-odd': dict(wds='true', powersave='on', dpp='yes'), 'vendor_elems': dict(vendor_elements='dd0411223344'),
 'eap-tls-full': dict(encryption='wpa2', key=None, eap_type='tls', identity='user', ca_cert='/etc/ca.pem', client_cert='/etc/c.pem', priv_key='/etc/k.p12', priv_key_pwd='kp', subject_match='/CN=x', altsubject_match=['DNS:x'], domain_match=['x.org'], domain_suffix_match=['org']),
 'eap-peap-full': dict(encryption='wpa2', key=None, eap_type='peap', auth='EAP-MSCHAPV2', identity='user', password='pw', ca_cert_usesystem='1', ca_cert2='/etc/ca2.pem', client_cert2='/etc/c2.pem', priv_key2='/etc/k2.pem', priv_key2_pwd='kp2', subject_match2='/CN=y', altsubject_match2=['DNS:y'], domain_match2=['y.org'], domain_suffix_match2=['org']),
 'eap-ttls-tls': dict(encryption='wpa2', key=None, eap_type='ttls', auth='EAP-TLS', identity='user', ca_cert='/etc/ca.pem', client_cert2='/etc/c2.pem', priv_key2='/etc/k2.pem', priv_key2_pwd='kp2'),
 'eap-fast': dict(encryption='wpa2', key=None, eap_type='fast', auth='MSCHAPV2', identity='user', password='pw'),
}
for n, kw in E_STA.items():
    add('ifo-%s-sta' % n, ifs=[sta(**kw)])
E_MESH = {
 'ifname': dict(ifname='mesh0'), 'macaddr': dict(macaddr='02:11:22:33:44:55'), 'no-meshid': dict(mesh_id=None), 'meshid-ssid': dict(mesh_id=None, ssid='viassid'),
 'sae_pwe-0': dict(sae_pwe='0'), 'sae_group': dict(sae_group=['19']), 'beacon_int': dict(beacon_int='250'), 'dtim': dict(dtim_period='3'),
 'mesh-opts': dict(mesh_fwding='1', mesh_rssi_threshold='-70', mesh_max_peer_links='5'), 'mcast_rate': dict(mcast_rate='6000'), 'basic_rate': dict(basic_rate=['6000']),
 'wds': dict(wds='1'), 'key-special': dict(key='p@ss "w$rd\\ `x#'), 'meshid-special': dict(mesh_id='a"b$c d'), 'powersave': dict(powersave='1'),
 'ieee80211w-0': dict(ieee80211w='0'), 'ieee80211w-2': dict(ieee80211w='2'), 'no-network': dict(network=None), 'network-lan': dict(network='lan'),
 'dpp': dict(dpp='1'), 'cac': dict(cac='1'), 'twt': dict(twt='1'), 'raw': dict(raw='1', raw0_enabled='1'), 'bssid': dict(bssid='02:00:00:00:00:aa'),
 'mesh-noroot': dict(mesh_hwmp_rootmode='2', mesh_gate_announcements='1'), 'max_listen_int': dict(max_listen_int='100'),
}
for n, kw in E_MESH.items():
    add('ifo-%s-mesh' % n, ifs=[mesh(**kw)])
# mesh11sd config variants
M11 = """config mesh11sd 'setup'
	option debuglevel '1'
	option checkinterval '10'
	option interface_timeout '10'
	option enabled '%(en)s'

config mesh11sd 'mesh_params'
	option mesh_fwding '%(fw)s'
	option mesh_max_peer_links '%(pl)s'
	option mesh_rssi_threshold '%(rssi)s'
	option mesh_ttl '31'
	option mesh_hwmp_rootmode '%(root)s'
	option mesh_gate_announcements '%(gate)s'
	option mesh_nolearn '0'
%(extra)s
config mesh11sd 'mbca'
	option mbca_config '%(mbca)s'
	option mesh_beacon_timing_report_int '10'
	option mbss_start_scan_duration_ms '2048'
	option mbca_min_beacon_gap_ms '25'
	option mbca_tbtt_adj_interval_sec '60'

config mesh11sd 'mesh_beaconless'
	option mesh_beacon_less_mode '%(bl)s'

config mesh11sd 'mesh_dynamic_peering'
	option enabled '%(dyn)s'
%(dynextra)s"""
def m11(**kw):
    d = dict(en='0', fw='0', pl='20', rssi='-80', root='0', gate='0', mbca='1', bl='0', dyn='0', extra='', dynextra='')
    d.update(kw); return M11 % d
MV = {
 'fwding1': m11(fw='1'), 'root4-gate': m11(root='4', gate='1'), 'peers5': m11(pl='5', rssi='-65'), 'mbca3': m11(mbca='3'),
 'beaconless': m11(bl='1'), 'dynpeer': m11(dyn='1', dynextra="\toption mesh_rssi_margin '5'\n\toption mesh_blacklist_timeout '60000'\n"),
 'plink-timeout': m11(extra="\toption mesh_plink_timeout '300'\n"), 'enabled1': m11(en='1'),
}
for n, txt in MV.items():
    add('m11-%s-mesh' % n, ifs=[mesh()], files={'mesh11sd': txt})
    add('m11-%s-ap+mesh' % n, ifs=[ap(), mesh()], files={'mesh11sd': txt})
add('m11-missing-mesh', ifs=[mesh()], env='NO_MESH11SD=1\n')
# matter config (sta)
add('matter-sta', ifs=[sta()], files={'matter': "config matter 'config'\n\toption enable '1'\n\toption ble_proto 'hci'\n\toption ble_uart_port '/dev/ttyS0'\n"})
add('matter-off-sta', ifs=[sta()], files={'matter': "config matter 'config'\n\toption enable '0'\n"})
# wifi-vlan / wifi-station sections
add('vlan-station-ap', ifs=[ap(encryption='psk2')],
    extra=sect('wifi-vlan', 'v10', [('iface', 'default_radio1'), ('name', 'guest'), ('vid', '10'), ('network', 'lan')]) + "\n" +
          sect('wifi-station', 's1', [('iface', 'default_radio1'), ('mac', '02:00:00:00:00:01'), ('key', 'stationkey1'), ('vid', '10')]) + "\n" +
          sect('wifi-station', 's2', [('iface', 'default_radio1'), ('key', 'anykey12345')]))
add('station-sae-ap', ifs=[ap()],
    extra=sect('wifi-station', 's1', [('iface', 'default_radio1'), ('mac', '02:00:00:00:00:01'), ('key', 'stationkey1')]))

# ---------- G. environment: region lock, module state, failures
add('env-region-lock-match', env='STUB_PVS_mm_region=US\n')
add('env-region-lock-mismatch', env='STUB_PVS_mm_region=JP\n')
add('env-region-unlocked', env='STUB_PVS_mm_region=JP\nSTUB_PVS_mm_region_unlocked=1\n')
add('env-sku-bcf', env='STUB_PVS_mm_sku=MF08651-US\nMAKE_BCF=bcf_mf08651_us.bin\n')
add('env-sku-nobcf', env='STUB_PVS_mm_sku=MF99999-XX\n')
add('env-vfem-ok', r=radio(bcf='bcf_mf08651_us.bin', vfem_4v3='1'), env='STUB_GPIOINFO_RC=0\nMAKE_BCF=bcf_mf08651_us_4v3.bin\n')
add('env-module-not-loaded', env='MODULE_LOADED=0\n')
add('env-no-phy', env='STUB_PHY=\n')
add('env-iw-add-fail', env='STUB_IW_ADD_RC=1\n')
add('env-iw-add-busy', env='STUB_IW_ADD_RC=233\n')
add('env-morse-cli-fail', env='STUB_MORSE_CLI_RC=1\n')
add('env-fils', env='STUB_HOSTAPD_FILS_RC=0\n')
add('env-fils-wpa2', ifs=[ap(encryption='wpa2', key=None, auth_server='10.0.0.5', auth_secret='s', fils_realm='example.org')], env='STUB_HOSTAPD_FILS_RC=0\n')
add('env-bridge-addr', env='BRIDGE_ADDR_ASSIGN=0\n')
add('env-no-modulesd', env='NO_MODULESD=1\n')
add('env-test-driver', env='TEST_DRIVER=1\n')
add('env-mm8108', env='MODULESD=mm8108\n')

# ---------- H. lifecycle (actions are run in order; state is recorded after each)
add('life-down-up', actions=['ubus call network.wireless down', 'ubus call network.wireless up'])
add('life-down-up-dev', actions=['ubus call network.wireless down {"device":"radio1"}', 'ubus call network.wireless up {"device":"radio1"}'])
add('life-reconf', actions=['ubus call network.wireless reconf', 'ubus call network.wireless reconf {"device":"radio1"}'])
add('life-reload-nochange', actions=['ubus call network reload'])
add('life-reload-ssid', actions=['uci set wireless.default_radio1.ssid=Changed', 'uci commit wireless', 'ubus call network reload'])
add('life-reload-channel', actions=['uci set wireless.radio1.channel=12', 'uci commit wireless', 'ubus call network reload'])
add('life-reload-add-mesh', actions=['uci set wireless.m=wifi-iface', 'uci set wireless.m.device=radio1', 'uci set wireless.m.mode=mesh',
                                    'uci set wireless.m.mesh_id=om', 'uci set wireless.m.encryption=sae', 'uci set wireless.m.key=meshkey1234',
                                    'uci set wireless.m.network=ahwlan', 'uci commit wireless', 'ubus call network reload'])
add('life-reload-iface-disable', actions=['uci set wireless.default_radio1.disabled=1', 'uci commit wireless', 'ubus call network reload'])
add('life-reload-dev-disable', actions=['uci set wireless.radio1.disabled=1', 'uci commit wireless', 'ubus call network reload',
                                       'uci set wireless.radio1.disabled=0', 'uci commit wireless', 'ubus call network reload'])
add('life-reload-dev-delete', actions=['uci delete wireless.default_radio1', 'uci delete wireless.radio1', 'uci commit wireless', 'ubus call network reload'])
add('life-reload-reconf1-ssid', r=radio(reconf='1'), actions=['uci set wireless.default_radio1.ssid=Changed', 'uci commit wireless', 'ubus call network reload'])
add('life-reload-noreconfopt-ssid', r=radio(reconf=None), actions=['uci set wireless.default_radio1.ssid=Changed', 'uci commit wireless', 'ubus call network reload'])
add('life-mesh-down-up', ifs=[mesh()], actions=['ubus call network.wireless down', 'ubus call network.wireless up'])
add('life-mesh-reload-key', ifs=[mesh()], actions=['uci set wireless.mesh_radio1.key=newmeshkey1', 'uci commit wireless', 'ubus call network reload'])
add('life-fail-then-fix', r=radio(country='XX'), actions=['uci set wireless.radio1.country=US', 'uci commit wireless', 'ubus call network reload'])
add('life-start-disabled-then-enable', r=radio(disabled='1'), actions=['uci set wireless.radio1.disabled=0', 'uci commit wireless', 'ubus call network reload'])
add('life-notify-bad', actions=['ubus call network.wireless notify {"command":0,"device":"radio1"}'])
add('life-status-dev', actions=['ubus call network.wireless status {"device":"radio1"}', 'ubus -v list network.wireless'])
add('life-network-restart-iface', actions=['ubus call network.interface.ahwlan down', 'ubus call network.interface.ahwlan up'])
add('life-apsta-down-up', ifs=[ap(), sta()], actions=['ubus call network.wireless down', 'ubus call network.wireless up'])
add('life-no-phy-retry', env='STUB_PHY=\n', actions=['ubus call network.wireless up'])

shutil.rmtree(OUT, ignore_errors=True)
for n, s in SC.items():
    d = os.path.join(OUT, n); os.makedirs(d)
    open(os.path.join(d, 'wireless'), 'w').write(s['wireless'])
    if s['env']: open(os.path.join(d, 'env'), 'w').write(s['env'])
    if s['actions']: open(os.path.join(d, 'actions'), 'w').write("\n".join(s['actions']) + "\n")
    for fn, txt in s['files'].items(): open(os.path.join(d, fn), 'w').write(txt)
print(len(SC), "scenarios")
