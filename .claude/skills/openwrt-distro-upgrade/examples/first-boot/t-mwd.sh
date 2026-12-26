#!/bin/bash
# t-mwd.sh <morse-wireless-defaults> : run Morse's script on 25.12 templates with real uci
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
W=/home/corey/firmware/.claude/worktrees/bridge-cse_01R2usXmLLLaVCAvC161JcXd
SCRIPT="$1"; R=$S/regmig/mwdroot; pass=0; fail=0
bash $S/regmig/mkroot.sh "$R" $S/pkgs-1.10/morse-micro/netifd-morse >/dev/null
mkdir -p "$R/usr/share/libubox"
cp $S/hostuci/inst/share/libubox/jshn.sh "$R/usr/share/libubox/jshn.sh"
sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/usr/share/libubox/jshn.sh#$R/usr/share/libubox/jshn.sh#" \
	$W/package/base-files/files/lib/functions/system.sh > "$R/lib/functions/system.sh"
# Morse's own morse.sh (c6d0267), as in the image
sed -e "s#/usr/share/morse-regdb/channels.csv#$R/usr/share/morse-regdb/channels.csv#g" -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/lib/netifd/morse/morse_utils.sh#$R/lib/netifd/morse/morse_utils.sh#g" \
	$S/morse-feed/essentials/netifd-morse/lib/functions/morse.sh > "$R/lib/functions/morse.sh" 2>/dev/null ||
	echo "no morse.sh in morse-feed netifd-morse"
sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/lib/functions/morse.sh#$R/lib/functions/morse.sh#g" \
	-e "s#/lib/functions/system.sh#$R/lib/functions/system.sh#g" "$SCRIPT" > "$R/t"
printf '#!/bin/sh\nexit 1\n' > "$R/bin/ubus"; chmod +x "$R/bin/ubus"
U() { "$R/bin/uci" "$@"; }
g() { U -q get "$1"; }
run() { PATH="$R/bin:$PATH" busybox ash "$R/t" > "$R/out" 2>&1; echo $?; }
ok() { if [ "$2" = "$3" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1: got '$2' want '$3'"; fi; }
sysreset() { printf "config system\n\toption hostname 'OpenMANET'\n\toption default_wifi_key 'Kq7Zp2Lm'\n" > "$R/etc/config/system"; }
mac() { # idx band channel : OpenWrt 25.12 mac80211.uc template
U batch <<B
set wireless.radio$1=wifi-device
set wireless.radio$1.type='mac80211'
set wireless.radio$1.path='p$1'
set wireless.radio$1.band='$2'
set wireless.radio$1.channel='$3'
set wireless.radio$1.htmode='HT20'
set wireless.default_radio$1=wifi-iface
set wireless.default_radio$1.device='radio$1'
set wireless.default_radio$1.network='lan'
set wireless.default_radio$1.mode='ap'
set wireless.default_radio$1.ssid='OpenWrt'
set wireless.default_radio$1.encryption='none'
set wireless.default_radio$1.key=''
set wireless.default_radio$1.disabled='1'
commit wireless
B
}
morse() { # idx country : netifd-morse detect_morse template
U batch <<B
set wireless.radio$1=wifi-device
set wireless.radio$1.type=morse
set wireless.radio$1.path='m$1'
set wireless.radio$1.band=s1g
set wireless.radio$1.hwmode=11ah
set wireless.radio$1.reconf=0
set wireless.radio$1.disabled=1
set wireless.default_radio$1=wifi-iface
set wireless.default_radio$1.mode=ap
set wireless.default_radio$1.wds=1
set wireless.default_radio$1.device=radio$1
set wireless.default_radio$1.network=lan
set wireless.default_radio$1.ssid=MorseMicro
set wireless.default_radio$1.encryption=sae
set wireless.default_radio$1.key=12345678
commit wireless
B
[ -n "$2" ] && { U set wireless.radio$1.country=$2; U commit wireless; }
}
new() { : > "$R/etc/config/wireless"; sysreset; }
morseshow() { U show wireless | grep "^wireless\.\(radio\|default_radio\)$1[.=]"; }

# A: halowlink2-like fresh install, HaLow with country US
new; mac 0 2g 1; morse 1 US
ok "A rc" "$(run)" 0
ok "A 2g iface on" "$(g wireless.default_radio0.disabled)" ""
ok "A 2g dev" "$(g wireless.radio0.disabled)" ""
ok "A 2g enc" "$(g wireless.default_radio0.encryption)" psk2
ok "A 2g chan" "$(g wireless.radio0.channel)" 6
ok "A 2g ssid" "$(g wireless.default_radio0.ssid)" OpenMANET
ok "A 2g key" "$(g wireless.default_radio0.key)" Kq7Zp2Lm
ok "A halow dev on" "$(g wireless.radio1.disabled)" ""
ok "A halow ssid" "$(g wireless.default_radio1.ssid)" OpenMANET
ok "A halow enc" "$(g wireless.default_radio1.encryption)" sae
ok "A halow country" "$(g wireless.radio1.country)" US
ok "A no uci errors" "$(grep -c 'Entry not found' "$R/out")" 0
morseshow 1 > "$R/A-morse"; echo "A halow channel: $(g wireless.radio1.channel)"
# B: HaLow without country, and a 5g radio
new; mac 0 5g 36; morse 1
run >/dev/null
ok "B 5g enc" "$(g wireless.default_radio0.encryption)" psk2
ok "B 5g chan kept" "$(g wireless.radio0.channel)" 36
ok "B 5g iface on" "$(g wireless.default_radio0.disabled)" ""
morseshow 1 > "$R/B-morse"
# C: ekh-like: 94_openmanet_setup_wifi renamed default_radio0 and enabled it
new; mac 0 2g 1; morse 1; U rename wireless.default_radio0=openmanet_setup; U set wireless.openmanet_setup.disabled=0; U set wireless.openmanet_setup.ssid=OpenMANET-Setup; U commit wireless
before=$(U show wireless | grep -v 'radio1\b\|radio1\.'); run >/dev/null
ok "C setup AP untouched" "$(U show wireless | grep -v 'radio1\b\|radio1\.')" "$before"
# D: raven/venice-like: 91_openmanet_board_wifi enabled both
new; mac 0 2g 1; U set wireless.radio0.disabled=0; U set wireless.default_radio0.disabled=0; U set wireless.default_radio0.ssid=openmanet; U commit wireless
before=$(U show wireless); run >/dev/null
ok "D enabled radio untouched" "$(U show wireless)" "$before"
# E: restored 1.9 config: no disabled anywhere, user SSID
new; mac 0 2g 11; U delete wireless.default_radio0.disabled; U set wireless.default_radio0.ssid=mynet; U set wireless.default_radio0.encryption=psk2; U commit wireless
before=$(U show wireless); run >/dev/null
ok "E restored untouched" "$(U show wireless)" "$before"
# F: 1.9 template (disabled on the device) still handled
new; mac 0 2g 1; U delete wireless.default_radio0.disabled; U set wireless.radio0.disabled=1; U commit wireless
run >/dev/null
ok "F dev on" "$(g wireless.radio0.disabled)" ""
ok "F enc" "$(g wireless.default_radio0.encryption)" psk2
ok "F iface" "$(g wireless.default_radio0.disabled)" ""
# G: two 2g radios: both are set up, as on 1.9 (Morse's "one device per
# band" test compares the literal variable name and never matches)
new; mac 0 2g 1; mac 2 2g 1
run >/dev/null
ok "G first on" "$(g wireless.default_radio0.disabled)" ""
ok "G second on" "$(g wireless.default_radio2.disabled)" ""
ok "G second enc" "$(g wireless.default_radio2.encryption)" psk2
# H: disabled template iface the user already changed is left alone
new; mac 0 2g 1; U set wireless.default_radio0.ssid=mine; U commit wireless
before=$(U show wireless); run >/dev/null
ok "H changed iface untouched" "$(U show wireless)" "$before"
# I: the 25.12 template gives the same result as the 1.9 template did
# (OLD19 names the unpatched script, run on the 1.9 template)
if [ -n "$OLD19" ]; then
	new; mac 0 2g 1; morse 1 US; mac 2 5g 36
	run >/dev/null; after2512=$(U show wireless)
	new; mac 0 2g 1; morse 1 US; mac 2 5g 36
	for i in 0 2; do U delete wireless.default_radio$i.disabled; U set wireless.radio$i.disabled=1; done; U commit wireless
	cp "$R/t" "$R/t.keep"
	sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/lib/functions/morse.sh#$R/lib/functions/morse.sh#g" \
		-e "s#/lib/functions/system.sh#$R/lib/functions/system.sh#g" "$OLD19" > "$R/t"
	run >/dev/null; after19=$(U show wireless); mv "$R/t.keep" "$R/t"
	ok "I 25.12 template == 1.9 template result" "$after2512" "$after19"
fi
echo "pass=$pass fail=$fail"; [ "$fail" = 0 ]
