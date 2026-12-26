#!/bin/bash
# usage: gen-sc.sh <outdir>   -- EU/GB rule scenarios (own inputs)
D=$1
dev() { # country channel extra
printf "config wifi-device 'radio1'\n\toption type 'morse'\n\toption path 'platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1'\n\toption band 's1g'\n\toption hwmode '11ah'\n\toption reconf '0'\n\toption country '%s'\n\toption channel '%s'\n\toption disabled '0'\n%s\n" "$1" "$2" "$3"; }
ifc() { # name mode extra
printf "config wifi-iface '%s'\n\toption device 'radio1'\n\toption mode '%s'\n\toption encryption 'sae'\n\toption key 'openmanet1234'\n\toption network 'ahwlan'\n%s\n" "$1" "$2" "$3"; }
sc() { mkdir -p $D/$1; cat > $D/$1/wireless; : > $D/$1/env; }
for c in EU GB DE US; do
  case $c in US) ch=28;; *) ch=5;; esac
  { dev $c $ch; ifc a ap "	option ssid 'x'"; } | sc $c-ap-fixed
  { dev $c auto; ifc a ap "	option ssid 'x'"; } | sc $c-ap-auto
  { dev $c auto; ifc a ap "	option ssid 'x'"; } | sc $c-ap-auto-nosm; echo "STUB_SMART_MANAGER_INFO_RC=1" > $D/$c-ap-auto-nosm/env
  { dev $c auto; ifc a ap "	option ssid 'x'"; } | sc $c-ap-auto-dcs0; printf "config dcs 'radio1_dcs'\n\toption enabled '0'\n" > $D/$c-ap-auto-dcs0/smart_manager
  { dev $c auto; ifc a ap "	option ssid 'x'"; } | sc $c-ap-auto-dcs1; printf "config dcs 'radio1_dcs'\n\toption enabled '1'\n" > $D/$c-ap-auto-dcs1/smart_manager
  { dev $c $ch; ifc a ap "	option ssid 'x'"; } | sc $c-ap-fixed-nosm; echo "STUB_SMART_MANAGER_INFO_RC=1" > $D/$c-ap-fixed-nosm/env
  { dev $c $ch; ifc m mesh "	option mesh_id 'm'"; } | sc $c-mesh-fixed
  { dev $c auto; ifc m mesh "	option mesh_id 'm'"; } | sc $c-mesh-auto
  { dev $c $ch; ifc i adhoc "	option ssid 'x'"; } | sc $c-adhoc-fixed
  { dev $c $ch; ifc s sta "	option ssid 'x'"; } | sc $c-sta-fixed
  { dev $c auto; ifc s sta "	option ssid 'x'"; } | sc $c-sta-auto
  { dev $c $ch; ifc a ap "	option ssid 'x'"; ifc m mesh "	option mesh_id 'm'"; } | sc $c-ap+mesh-fixed
  { dev $c $ch; ifc a ap "	option ssid 'x'"; ifc s sta "	option ssid 'y'"; } | sc $c-ap+sta-fixed
  { dev $c auto; ifc a ap "	option ssid 'x'"; ifc s sta "	option ssid 'y'"; } | sc $c-ap+sta-auto
  { dev $c $ch "	option svt_restricted_mode '1'"; ifc a ap "	option ssid 'x'"; } | sc $c-svt-ap-fixed
  { dev $c auto "	option svt_restricted_mode '1'"; ifc a ap "	option ssid 'x'"; } | sc $c-svt-ap-auto-nosm; echo "STUB_SMART_MANAGER_INFO_RC=1" > $D/$c-svt-ap-auto-nosm/env
  { dev $c $ch "	option svt_restricted_mode '1'"; ifc m mesh "	option mesh_id 'm'"; } | sc $c-svt-mesh-fixed
  { dev $c $ch "	option svt_restricted_mode '1'"; ifc i adhoc "	option ssid 'x'"; } | sc $c-svt-adhoc-fixed
done
