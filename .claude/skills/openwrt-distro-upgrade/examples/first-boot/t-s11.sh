#!/bin/bash
# t-s11.sh <98-disable-duplicate-morse-wifi> : real uci + 25.12 functions.sh
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
SCRIPT="$1"; R=$S/regmig/s11root; pass=0; fail=0
bash $S/regmig/mkroot.sh "$R" $S/pkgs-1.10/morse-micro/netifd-morse >/dev/null
sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" "$SCRIPT" > "$R/etc/uci-defaults/98t"
U() { "$R/bin/uci" "$@"; }
run() { PATH="$R/bin:$PATH" busybox ash -c '( . "$1" ); echo $?' sh "$R/etc/uci-defaults/98t"; }
ok() { if [ "$2" = "$3" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1: got '$2' want '$3'"; fi; }
devs() { U show wireless 2>/dev/null | sed -n 's/^wireless\.\([^.=]*\)=\(wifi-device\|wifi-iface\)$/\1/p' | tr '\n' ' '; }
# Case 1: Morse radio1 and mac80211 radio0 share a path; radio2 elsewhere
cat > "$R/etc/config/wireless" <<W
config wifi-device 'radio0'
	option type 'mac80211'
	option path 'platform/soc/X'
config wifi-iface 'default_radio0'
	option device 'radio0'
config wifi-device 'radio1'
	option type 'morse'
	option path 'platform/soc/X'
config wifi-iface 'default_radio1'
	option device 'radio1'
config wifi-device 'radio2'
	option type 'mac80211'
	option path 'platform/soc/Y'
config wifi-iface 'default_radio2'
	option device 'radio2'
W
ok "case1 rc" "$(run)" 0
ok "case1 left" "$(devs)" "radio1 default_radio1 radio2 default_radio2 "
# Case 2: 25.12 multi-radio phy, no Morse: two mac80211 devices, same path
cat > "$R/etc/config/wireless" <<W
config wifi-device 'radio0'
	option type 'mac80211'
	option path 'platform/soc/Z'
	option radio '0'
config wifi-iface 'default_radio0'
	option device 'radio0'
config wifi-device 'radio1'
	option type 'mac80211'
	option path 'platform/soc/Z'
	option radio '1'
config wifi-iface 'default_radio1'
	option device 'radio1'
W
ok "case2 rc" "$(run)" 0
ok "case2 left" "$(devs)" "radio0 default_radio0 radio1 default_radio1 "
# Case 3: Morse plus two mac80211 devices on its path, plus a pair elsewhere
cat > "$R/etc/config/wireless" <<W
config wifi-device 'radio0'
	option type 'mac80211'
	option path 'P'
config wifi-device 'radio1'
	option type 'mac80211'
	option path 'P'
config wifi-device 'radio2'
	option type 'morse'
	option path 'P'
config wifi-device 'radio3'
	option type 'mac80211'
	option path 'Q'
config wifi-device 'radio4'
	option type 'mac80211'
	option path 'Q'
W
ok "case3 rc" "$(run)" 0
ok "case3 left" "$(devs)" "radio2 radio3 radio4 "
# Case 4: empty wireless config
: > "$R/etc/config/wireless"
ok "case4 rc" "$(run)" 0
echo "pass=$pass fail=$fail"
[ "$fail" = 0 ]
