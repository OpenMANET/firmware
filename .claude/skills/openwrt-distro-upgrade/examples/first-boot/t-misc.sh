#!/bin/bash
# Tests for 99-migrate-beacon-int-config (S10), 99-23.05-reconf and
# 99-migrate-thin_lmac (S12). PKG selects the netifd-morse tree to test.
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
PKG=${PKG:-$S/pkgs-1.10/morse-micro/netifd-morse}
ROOT=$S/regmig/root-misc
pass=0; fail=0
run() { (cd "$ROOT/etc/uci-defaults" && PATH="$ROOT/bin:$PATH" busybox ash -c 'L="$2"; logger() { echo "logger: $*" >> "$L"; }; ( . "./$1" ); echo $?' sh "$1" "$ROOT/tmp/logger.log"); }
setup() { bash $S/regmig/mkroot.sh "$ROOT" "$PKG"; cat > "$ROOT/etc/config/wireless"; }
get() { "$ROOT/bin/uci" -q get "$1"; }
expect() { local v; v="$(get "$2")" || v=ABSENT
	if [ "$v" = "$3" ]; then pass=$((pass+1)); echo "  ok   $1: $2=$v"; else fail=$((fail+1)); echo "  FAIL $1: $2=$v (want $3)"; fi; }
expect_rc() { if [ "$2" = "${3:-0}" ]; then pass=$((pass+1)); echo "  ok   $1: rc=$2"; else fail=$((fail+1)); echo "  FAIL $1: rc=$2 (want ${3:-0})"; fi; }

cfg_beacon() { cat <<'EOF'
config wifi-device 'radio0'
	option type 'morse'
	option beacon_int '200'

config wifi-iface 'halow_ap'
	option device 'radio0'
	option mode 'ap'

config wifi-iface 'halow_mesh'
	option device 'radio0'
	option mode 'mesh'
	option beacon_int '500'

config wifi-device 'radio1'
	option type 'mac80211'

config wifi-iface 'wifi_ap'
	option device 'radio1'
	option mode 'ap'
	option beacon_int '150'

config wifi-iface 'wifi_ap2'
	option device 'radio1'
	option mode 'ap'
	option beacon_int '300'

config wifi-device 'radio2'
	option type 'mac80211'
	option beacon_int '100'

config wifi-iface 'wifi2_ap'
	option device 'radio2'
	option mode 'ap'
	option beacon_int '250'

config wifi-device 'radio3'
	option type 'mac80211'
EOF
}

echo "B1 beacon_int: Morse device to interfaces; mac80211 interfaces back to device"
cfg_beacon | setup
rc=$(run 99-migrate-beacon-int-config); expect_rc B1 "$rc"
expect B1 wireless.radio0.beacon_int ABSENT
expect B1 wireless.halow_ap.beacon_int 200
expect B1 wireless.halow_mesh.beacon_int 500
expect B1 wireless.radio1.beacon_int 150
expect B1 wireless.wifi_ap.beacon_int ABSENT
expect B1 wireless.wifi_ap2.beacon_int ABSENT
expect B1 wireless.radio2.beacon_int 100
expect B1 wireless.wifi2_ap.beacon_int 250
expect B1 wireless.radio3.beacon_int ABSENT
cat "$ROOT/tmp/logger.log" 2>/dev/null
echo "B2 second run changes nothing"
rc=$(run 99-migrate-beacon-int-config); expect_rc B2 "$rc"
expect B2 wireless.radio1.beacon_int 150; expect B2 wireless.halow_ap.beacon_int 200

cfg_last_nonmorse() { cat <<'EOF'
config wifi-device 'radio0'
	option type 'morse'

config wifi-iface 'halow'
	option device 'radio0'
	option mode 'mesh'

config wifi-device 'radio1'
	option type 'mac80211'
EOF
}
for s in 99-23.05-reconf 99-migrate-thin_lmac 99-migrate-beacon-int-config; do
	echo "R $s: last section is a non-Morse wifi-device"
	cfg_last_nonmorse | setup
	rc=$(run $s); expect_rc "R $s" "$rc" "${WANT_RC:-0}"
done
cfg_last_nonmorse | setup; run 99-23.05-reconf > /dev/null; expect "R reconf" wireless.radio0.reconf 0; expect "R reconf" wireless.radio1.reconf ABSENT
printf "config wifi-device 'radio0'\n\toption type 'morse'\n\toption thin_lmac '1'\n" | setup
run 99-migrate-thin_lmac > /dev/null; expect "R thin_lmac" wireless.radio0.firmware_type thin_lmac; expect "R thin_lmac" wireless.radio0.thin_lmac ABSENT
echo "RESULT pass=$pass fail=$fail"
