#!/bin/bash
# t-s5.sh <script> <board> <bcf> <morse-radio-name> : halowlink2/ht-hd01-v2 defaults, real uci
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
SCRIPT="$1"; BOARD="$2"; BCF="$3"; R=$S/regmig/s5root; pass=0; fail=0
bash $S/regmig/mkroot.sh "$R" $S/pkgs-1.10/morse-micro/netifd-morse >/dev/null
sed -e "s#/lib/functions.sh#$R/lib/functions.sh#g" -e "s#/tmp/openmanet-restored-wireless#$R/marker#g" \
    -e "s#\$(board_name)#\$(cat $R/board_name)#" "$SCRIPT" > "$R/t"
U() { "$R/bin/uci" "$@"; }
run() { PATH="$R/bin:$PATH" busybox ash -c '( . "$1" ) >/dev/null; echo $?' sh "$R/t"; }
ok() { if [ "$2" = "$3" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL $1: got '$2' want '$3'"; fi; }
fresh() { : > "$R/etc/config/wireless"; U batch <<B
set wireless.radio0=wifi-device
set wireless.radio0.type='mac80211'
set wireless.radio0.path='p0'
set wireless.radio0.band='2g'
set wireless.radio0.channel='1'
set wireless.radio0.country=''
set wireless.default_radio0=wifi-iface
set wireless.default_radio0.device='radio0'
set wireless.default_radio0.network='lan'
set wireless.default_radio0.mode='ap'
set wireless.default_radio0.ssid='OpenWrt'
set wireless.default_radio0.encryption='none'
set wireless.default_radio0.key=''
set wireless.default_radio0.disabled='1'
set wireless.radio1=wifi-device
set wireless.radio1.type=morse
set wireless.radio1.path='p1'
set wireless.radio1.channel=27
set wireless.radio1.disabled=1
set wireless.default_radio1=wifi-iface
set wireless.default_radio1.device=radio1
set wireless.default_radio1.network=lan
set wireless.default_radio1.mode=ap
set wireless.default_radio1.ssid=MorseMicro
set wireless.default_radio1.encryption=sae
set wireless.default_radio1.key=12345678
commit wireless
B
}
g() { U -q get "$1"; }
echo "$BOARD" > "$R/board_name"; rm -f "$R/marker"
# 1. fresh install
fresh; ok "1 rc" "$(run)" 0
ok "1 bcf" "$(g wireless.radio1.bcf)" "$BCF"
ok "1 2g if on" "$(g wireless.default_radio0.disabled)" 0
ok "1 2g ssid" "$(g wireless.default_radio0.ssid)" openmanet
ok "1 2g enc" "$(g wireless.default_radio0.encryption)" psk2
ok "1 2g key" "$(g wireless.default_radio0.key)" openmanet
ok "1 halow enc kept" "$(g wireless.default_radio1.encryption)" sae
# 2. restored Wi-Fi with a BCF: nothing changes in wireless
fresh; U set wireless.radio1.bcf=custom.bin; U commit wireless; before=$(U show wireless); touch "$R/marker"
ok "2 rc" "$(run)" 0; ok "2 wireless unchanged" "$(U show wireless)" "$before"
# 3. restored Wi-Fi without a BCF: only the BCF is added
fresh; before=$(U show wireless); run >/dev/null
ok "3 bcf added" "$(g wireless.radio1.bcf)" "$BCF"
ok "3 rest unchanged" "$(U show wireless | grep -v "^wireless.radio1.bcf=")" "$before"
rm -f "$R/marker"
# 4. other board
fresh; echo other,board > "$R/board_name"; before=$(U show wireless); ok "4 rc" "$(run)" 0; ok "4 unchanged" "$(U show wireless)" "$before"
echo "pass=$pass fail=$fail"; [ "$fail" = 0 ]
