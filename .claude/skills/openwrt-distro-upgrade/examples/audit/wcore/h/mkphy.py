#!/usr/bin/python3 -I
# usage: mkphy.py <profile> <outdir>
# Writes <outdir>/iw.txt (text in the format printed by "iw phy info": only the lines the 1.9 scripts parse)
# and <outdir>/nl.json (the same data as the ucode nl80211 module returns it for GET_WIPHY).
# Profiles are constructed test inputs, not measurements of real hardware.
import sys, json, os
def ch2g(): return [(2407+5*c, c, False) for c in range(1,14)]
def ch5g(): return [(5000+5*c, c, c in range(52,145)) for c in (36,40,44,48,52,56,60,64,100,104,108,112,116,120,124,128,132,136,140,144,149,153,157,161,165)]
HE_MAC=[0x0b,0x00,0x18,0x80,0x00,0x30]            # byte0 0x0b: +HTC-HE, TWT requester (0x2); byte1 = 0
HE_PHY=[0x02,0x00,0x40,0x80,0x03,0x00,0x00,0x01,0x00,0x00,0x00]   # byte3 0x80 SU beamformer, byte4 0x03, byte7 0x01
P={
 # single-band 2.4 GHz HT radio
 'ht24': {'2g': dict(ht=0x01fe, freqs=ch2g())},
 # single-band 5 GHz VHT+HE radio
 'he5':  {'5g': dict(ht=0x09ef, vht=0x339071b2, he_mac=HE_MAC, he_phy=HE_PHY, freqs=ch5g())},
 # single-band 2.4 GHz HT+HE radio
 'he24': {'2g': dict(ht=0x09ef, he_mac=HE_MAC, he_phy=HE_PHY, freqs=ch2g())},
 # one phy with two bands whose HT capabilities differ (5 GHz band has more bits)
 'dual': {'2g': dict(ht=0x1020, freqs=ch2g()), '5g': dict(ht=0x1062, vht=0x00001020, freqs=ch5g())},
}
prof=P[sys.argv[1]]; out=sys.argv[2]; os.makedirs(out, exist_ok=True)
L=["Wiphy phy0"]; bands=[None,None,None,None]
order=['2g','5g','60g','6g']
for i,b in enumerate(order):
    if b not in prof: continue
    d=prof[b]
    L.append("\tBand %d:" % (i+1))
    L.append("\t\tCapabilities: 0x%x" % d['ht'])
    if 'vht' in d: L.append("\t\tVHT Capabilities (0x%08x):" % d['vht'])
    nb=dict(ht_capa=d['ht'], freqs=[dict(freq=f, **({'radar':True} if r else {})) for f,c,r in d['freqs']])
    if 'vht' in d: nb['vht_capa']=d['vht']
    if 'he_mac' in d:
        m=d['he_mac']; p=d['he_phy']
        for ift in ('managed','AP'):
            L.append("\t\tHE Iftypes: %s" % ift)
            L.append("\t\t\tHE MAC Capabilities (0x%s):" % ''.join("%04x" % (m[k]|m[k+1]<<8) for k in (0,2,4)))
            L.append("\t\t\tHE PHY Capabilities: (0x%s):" % ''.join("%02x" % x for x in p))
        nb['iftype_data']=[dict(iftypes={'managed':True}, he_cap_mac=m, he_cap_phy=p), dict(iftypes={'ap':True}, he_cap_mac=m, he_cap_phy=p)]
    L.append("\t\tFrequencies:")
    for f,c,r in d['freqs']:
        L.append("\t\t\t* %d MHz [%d] (20.0 dBm)%s" % (f,c," (radar detection)" if r else ""))
    bands[i]=nb
L.append("\tSupported extended features:")
ext=[0]*9
open(os.path.join(out,'iw.txt'),'w').write('\n'.join(L)+'\n')
json.dump(dict(wiphy=0, wiphy_name='phy0', wiphy_bands=bands, extended_features=ext,
               cipher_suites=[0x000fac01,0x000fac05,0x000fac02,0x000fac04,0x000fac0a,0x000fac08,0x000fac09,0x000fac06,0x000fac0d,0x000fac0b,0x000fac0c]),
          open(os.path.join(out,'nl.json'),'w'))
