#!/bin/sh
# t-m5.sh <handler morse.sh> : primary/secondary AP roles for interface lists
H="$1"
eval "$(sed -n '/^morse_setup_ap() {/,/^}/p' "$H")"
json_select() { :; }
iw() { :; }
json_get_vars() { _created=1; ifname="wlan$cur"; phy=phy0; macaddr=00:00:00:00:00:0$cur; vif_txpower=; }
morse_hostapd_add_bss() { roles="$roles $cur:$5"; }
wireless_add_vif() { :; }
# sim <numbering> <interface_first> <modes...>: run morse_setup_ap for the APs
sim() {
	local numbering="$1" first="$2"; shift 2
	local i=0 m idx
	interface_first="$first"; roles=; morse_primary_ap_seen=0
	for m in "$@"; do
		if [ "$numbering" = 2410 ]; then idx=$i; else idx=$(printf %02d $((i+1))); fi
		cur=$idx
		[ "$m" = ap ] && morse_setup_ap /tmp/x "$idx"
		i=$((i+1))
	done
	echo "  $numbering [$*]:$roles"
}
for n in 2410 2512; do
	sim $n ap ap
	sim $n ap ap ap
	sim $n ap ap sta
	sim $n ap ap mesh
	sim $n mesh mesh ap
	sim $n sta sta ap
done
