#!/bin/bash
# usage: mkkept.sh <image-variant, e.g. rpi4-mm6108-spi-def> <A|B1|B2> 
# Builds a "kept 1.9 config" set in $W/kept/<image-variant>-<set>/ from the result of the 1.9 fresh-install
# simulation (sandbox sb/sim-19f-<image-variant>, paths still pointing into that sandbox).
#  A  = default 1.9 device, nothing changed by the user
#  B1 = user settings: HaLow channel 28 / mesh mode / own ssid+key, 2.4/5 GHz ssid+key+channel (11 on 2g, 149 on 5g), lan address, hostname, ttyd enabled
#       (the wifi-iface sections are found by their "device" option)
#  B2 = like A but HaLow country DE, channel 2 (a 2 MHz channel that regdb 2.15.0 no longer has)
. "$(dirname "$0")/env.sh"
n=$1; set=$2; src=$W/sb/sim-19f-$n/etc/config; dst=$W/kept/$n-$set; rm -rf "${dst:?}"; mkdir -p $dst $dst.uci
cp -a $src/. $dst/
u() { $UCI -c $dst -t $dst.uci "$@"; }
m=$(u show wireless | sed -n "s/^wireless\.\([^.]*\)\.type='morse'$/\1/p" | head -1)
w=$(u show wireless | sed -n "s/^wireless\.\([^.]*\)\.type='mac80211'$/\1/p" | head -1)
mi=$(u show wireless | sed -n "s/^wireless\.\([^.]*\)\.device='$m'$/\1/p" | head -1)
wi=$(u show wireless | sed -n "s/^wireless\.\([^.]*\)\.device='$w'$/\1/p" | head -1)
case $set in
B1)
	u set wireless.$m.channel='28'; u set wireless.$mi.mode='mesh'; u set wireless.$mi.mesh_id='fieldmesh'
	u set wireless.$mi.ssid='field'; u set wireless.$mi.key='fieldkey1'
	[ -n "$w" ] && { [ "$(u -q get wireless.$w.band)" = 2g ] && wc=11 || wc=149; u set wireless.$w.channel="$wc"; u set wireless.$wi.ssid='fieldap'; u set wireless.$wi.key='fieldkey2'; }
	u set network.lan.ipaddr='10.41.7.1'; u set system.@system[0].hostname='node7'
	u -q get ttyd.@ttyd[0] >/dev/null && u set ttyd.@ttyd[0].enable='1'
	u commit;;
B2)	u set wireless.$m.country='DE'; u set wireless.$m.channel='2'; u commit;;
esac
rmdir $dst.uci 2>/dev/null; echo "$dst (morse=$m/$mi mac80211=$w/$wi)"
