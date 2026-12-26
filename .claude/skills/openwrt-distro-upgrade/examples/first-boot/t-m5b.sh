#!/bin/sh
# t-m5b.sh <handler morse.sh>: first AP not created (failed or skipped), second AP created
H="$1"
eval "$(sed -n '/^morse_setup_ap() {/,/^}/p' "$H")"
json_select() { :; }
iw() { :; }
wireless_add_vif() { :; }
json_get_vars() { if [ "$cur" = "$failed" ]; then _created=0; else _created=1; fi; ifname="wlan$cur"; phy=phy0; macaddr=x; vif_txpower=; }
morse_hostapd_add_bss() { roles="$roles $cur:$5"; }
for n in 2410 2512; do
	interface_first=ap; roles=; morse_primary_ap_seen=0
	if [ $n = 2410 ]; then a=0; b=1; else a=01; b=02; fi
	failed=$a
	cur=$a; morse_setup_ap /tmp/x "$a"
	cur=$b; morse_setup_ap /tmp/x "$b"
	echo "  $n [ap(not created) ap]:$roles"
done
