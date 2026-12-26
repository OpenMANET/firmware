S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
R=$S/regmig/mwdroot; U() { "$R/bin/uci" "$@"; }
sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/lib/functions/morse.sh#$R/lib/functions/morse.sh#g" -e "s#/lib/functions/system.sh#$R/lib/functions/system.sh#g" "$1" > "$R/t"
: > "$R/etc/config/wireless"
for i in 0 2; do U batch <<B
set wireless.radio$i=wifi-device
set wireless.radio$i.type='mac80211'
set wireless.radio$i.band='2g'
set wireless.radio$i.channel='1'
set wireless.radio$i.disabled='1'
set wireless.default_radio$i=wifi-iface
set wireless.default_radio$i.device='radio$i'
set wireless.default_radio$i.mode='ap'
set wireless.default_radio$i.ssid='OpenWrt'
set wireless.default_radio$i.encryption='none'
commit wireless
B
done
PATH="$R/bin:$PATH" busybox ash "$R/t" >/dev/null 2>&1
for i in 0 2; do echo "radio$i disabled=$(U -q get wireless.radio$i.disabled) enc=$(U -q get wireless.default_radio$i.encryption) ssid=$(U -q get wireless.default_radio$i.ssid)"; done
