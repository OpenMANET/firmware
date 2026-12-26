#!/bin/bash
# t-g1.sh <script> <board> : raven/venice Wi-Fi defaults, real uci, 25.12 template
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
SCRIPT="$1"; BOARD="$2"; R=$S/regmig/g1root; pass=0; fail=0
bash $S/regmig/mkroot.sh "$R" $S/pkgs-1.10/morse-micro/netifd-morse >/dev/null
mkdir -p "$R/lib/functions"; printf 'board_config_update() { :; }\nboard_config_flush() { :; }\n' > "$R/lib/functions/uci-defaults.sh"
sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/lib/functions/uci-defaults.sh#$R/lib/functions/uci-defaults.sh#g" \
    -e "s#/tmp/openmanet-restored-wireless#$R/marker#g" -e "s#\$(board_name)#\$(cat $R/board_name)#" "$SCRIPT" > "$R/t"
U() { "$R/bin/uci" "$@"; }
run() { PATH="$R/bin:$PATH" busybox ash -c '( . "$1" ) >/dev/null; echo $?' sh "$R/t"; }
ok() { if [ "$2" = "$3" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1: got '$2' want '$3'"; fi; }
radio() { # idx band channel : lines v25.12.7 mac80211.uc prints
	U batch <<B
set wireless.radio$1=wifi-device
set wireless.radio$1.type='mac80211'
set wireless.radio$1.path='p$1'
set wireless.radio$1.band='$2'
set wireless.radio$1.channel='$3'
set wireless.radio$1.htmode='HE20'
set wireless.radio$1.country=''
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
g() { U -q get "wireless.$1"; }
echo "$BOARD" > "$R/board_name"; rm -f "$R/marker"
# 1. fresh: 2g + 5g
: > "$R/etc/config/wireless"; radio 0 2g 1; radio 1 5g 36
ok "1 rc" "$(run)" 0
ok "1 r0 ch" "$(g radio0.channel)" 6;  ok "1 r1 ch" "$(g radio1.channel)" 36
ok "1 r0 cc" "$(g radio0.country)" US; ok "1 r1 cc" "$(g radio1.country)" US
ok "1 r0 if on" "$(g default_radio0.disabled)" 0; ok "1 r1 if on" "$(g default_radio1.disabled)" 0
ok "1 r0 ssid" "$(g default_radio0.ssid)" openmanet; ok "1 r1 ssid" "$(g default_radio1.ssid)" openmanet_5g
ok "1 r0 enc" "$(g default_radio0.encryption)" psk2; ok "1 r0 key" "$(g default_radio0.key)" openmanet
# 2. channel not carried over: 5g then 6g
: > "$R/etc/config/wireless"; radio 0 5g 36; radio 1 6g auto
run >/dev/null; ok "2 6g ch kept" "$(g radio1.channel)" auto
# 3. restored marker
: > "$R/etc/config/wireless"; radio 0 2g 1; touch "$R/marker"; run >/dev/null
ok "3 marker" "$(g default_radio0.ssid)" OpenWrt; rm -f "$R/marker"
# 4. other board
: > "$R/etc/config/wireless"; radio 0 2g 1; echo other,board > "$R/board_name"; run >/dev/null
ok "4 other board" "$(g default_radio0.ssid)" OpenWrt; echo "$BOARD" > "$R/board_name"
# 5. no radios
: > "$R/etc/config/wireless"; ok "5 rc" "$(run)" 0
echo "pass=$pass fail=$fail"; [ "$fail" = 0 ]
