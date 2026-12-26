#!/bin/bash
# t-m7.sh <94_openmanet_setup_wifi> : real uci, 25.12 mac80211.uc template, stub sysfs + iwinfo
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
SCRIPT="$1"; R=$S/regmig/m7root; pass=0; fail=0
bash $S/regmig/mkroot.sh "$R" $S/pkgs-1.10/morse-micro/netifd-morse >/dev/null
P=platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1
mkdir -p "$R/sys/bus/sdio/drivers/brcmfmac" "$R/sys/class/ieee80211/phy0/device"
ln -s "$R/sys/bus/sdio/drivers/brcmfmac" "$R/sys/class/ieee80211/phy0/device/driver"
printf '#!/bin/sh\n[ "$1 $2 $3" = "nl80211 phyname path=%s" ] && echo phy0\n' "$P" > "$R/bin/iwinfo"; chmod +x "$R/bin/iwinfo"
sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/sys/#$R/sys/#g" \
    -e "s#/sysupgrade.tgz#$R/sysupgrade.tgz#g" -e "s#/tmp/openmanet-restored-wireless#$R/marker#g" \
    -e "s#\$(board_name)#\$(cat $R/board_name)#" "$SCRIPT" > "$R/etc/uci-defaults/94t"
U() { "$R/bin/uci" "$@"; }
run() { PATH="$R/bin:$PATH" busybox ash -c '( . "$1" ); echo $?' sh "$R/etc/uci-defaults/94t"; }
ok() { if [ "$2" = "$3" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1: got '$2' want '$3'"; fi; }
template() { # exactly the lines v25.12.7 mac80211.uc prints for one 2g radio, through uci batch
	: > "$R/etc/config/wireless"
	U batch <<B
set wireless.radio0=wifi-device
set wireless.radio0.type='mac80211'
set wireless.radio0.path='$P'
set wireless.radio0.band='2g'
set wireless.radio0.channel='1'
set wireless.radio0.htmode='HE20'
set wireless.radio0.country=''
set wireless.radio0.num_global_macaddr=''

set wireless.default_radio0=wifi-iface
set wireless.default_radio0.device='radio0'
set wireless.default_radio0.network='lan'
set wireless.default_radio0.mode='ap'
set wireless.default_radio0.ssid='OpenWrt'
set wireless.default_radio0.encryption='none'
set wireless.default_radio0.key=''
set wireless.default_radio0.disabled='1'

commit wireless
B
}
g() { U -q get "wireless.$1"; }
echo bcm2711,mm8108-usb > "$R/board_name"; rm -f "$R/marker" "$R/sysupgrade.tgz"
# 1. fresh install
template; ok "1 rc" "$(run)" 0
ok "1 iface renamed" "$(g openmanet_setup.device)" radio0
ok "1 iface enabled" "$(g openmanet_setup.disabled)" 0
ok "1 ssid" "$(g openmanet_setup.ssid)" OpenMANETSetup
ok "1 enc" "$(g openmanet_setup.encryption)" psk2
ok "1 key" "$(g openmanet_setup.key)" Password1
ok "1 channel" "$(g radio0.channel)" 6
ok "1 htmode" "$(g radio0.htmode)" HT20
ok "1 device disabled" "$(g radio0.disabled)" 0
ok "1 old name gone" "$(g default_radio0 || echo none)" none
# 2. second run (renamed): unchanged
before=$(U show wireless); ok "2 rc" "$(run)" 0; ok "2 unchanged" "$(U show wireless)" "$before"
# 3. restored marker
template; touch "$R/marker"; run >/dev/null; ok "3 marker" "$(g default_radio0.ssid)" OpenWrt; rm -f "$R/marker"
# 4. sysupgrade archive present
template; touch "$R/sysupgrade.tgz"; run >/dev/null; ok "4 archive" "$(g default_radio0.ssid)" OpenWrt; rm -f "$R/sysupgrade.tgz"
# 5. other board
template; echo bcm2711,raven > "$R/board_name"; run >/dev/null; ok "5 board" "$(g default_radio0.ssid)" OpenWrt; echo bcm2711,mm8108-usb > "$R/board_name"
# 6. template already enabled by the user (iface disabled=0)
template; U set wireless.default_radio0.disabled=0; U commit wireless; run >/dev/null; ok "6 user-enabled" "$(g default_radio0.ssid)" OpenWrt
echo "pass=$pass fail=$fail"; [ "$fail" = 0 ]
