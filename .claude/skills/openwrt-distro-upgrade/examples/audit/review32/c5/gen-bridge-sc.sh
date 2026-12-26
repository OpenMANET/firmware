#!/bin/bash
# usage: gen-bridge-sc.sh <dir>  -- writes one scenario dir per network-list case
D=$1
NET="config interface 'loopback'
	option device 'lo'
	option proto 'static'
	option ipaddr '127.0.0.1'
	option netmask '255.0.0.0'

config device
	option name 'br-lan'
	option type 'bridge'
	list ports 'eth0'

config interface 'lan'
	option device 'br-lan'
	option proto 'static'
	option ipaddr '10.41.0.1'
	option netmask '255.255.0.0'

config device
	option name 'br-ahwlan'
	option type 'bridge'

config interface 'ahwlan'
	option device 'br-ahwlan'
	option proto 'static'
	option ipaddr '10.42.0.1'
	option netmask '255.255.0.0'

config device
	option name 'br-empty'
	option type 'bridge'

config interface 'emptybr'
	option device 'br-empty'
	option proto 'static'
	option ipaddr '10.44.0.1'
	option netmask '255.255.0.0'

config interface 'wwan'
	option proto 'static'
	option ipaddr '10.43.0.2'
	option netmask '255.255.0.0'

config interface 'plain'
	option device 'eth1'
	option proto 'static'
	option ipaddr '10.45.0.2'
	option netmask '255.255.0.0'
"
radio="config wifi-device 'radio1'
	option type 'morse'
	option path 'platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1'
	option band 's1g'
	option hwmode '11ah'
	option reconf '0'
	option country 'US'
	option channel '28'
	option disabled '0'
"
mk() { # name mode network-option-line [extra wireless text]
	mkdir -p "$D/$1"
	printf '%s' "$NET" > "$D/$1/network"
	{
		printf '%s\n' "$radio"
		printf "config wifi-iface 'default_radio1'\n\toption device 'radio1'\n\toption mode '%s'\n\toption encryption 'sae'\n\toption key 'openmanet1234'\n" "$2"
		case "$2" in mesh) printf "\toption mesh_id 'openmanet'\n";; *) printf "\toption ssid 'OpenMANET'\n";; esac
		[ -n "$3" ] && printf "\t%s\n" "$3"
		[ -n "$4" ] && printf '\n%b\n' "$4"
	} > "$D/$1/wireless"
}
mk b01-lan_ahwlan ap "option network 'lan ahwlan'"
mk b02-ahwlan_lan ap "option network 'ahwlan lan'"
mk b03-ahwlan ap "option network 'ahwlan'"
mk b04-none ap ""
mk b05-lan_wwan ap "option network 'lan wwan'"
mk b06-wwan_lan ap "option network 'wwan lan'"
mk b07-missing_lan ap "option network 'nonexist lan'"
mk b08-lan_missing ap "option network 'lan nonexist'"
mk b09-lan_plain ap "option network 'lan plain'"
mk b10-plain_lan ap "option network 'plain lan'"
mk b11-plain ap "option network 'plain'"
mk b12-wwan ap "option network 'wwan'"
mk b13-lan_ahwlan_emptybr ap "option network 'lan ahwlan emptybr'"
mk b14-emptybr_lan ap "option network 'emptybr lan'"
mk b15-mesh-lan_ahwlan mesh "option network 'lan ahwlan'"
mk b16-sta-wwan sta "option network 'wwan'"
mk b17-sta-wds-lan_ahwlan sta "option network 'lan ahwlan'
	option wds '1'"
mk b18-ap-vlan ap "option network 'lan'" "config wifi-vlan 'v10'\n\toption iface 'default_radio1'\n\toption name 'v10'\n\toption vid '10'\n\toption network 'lan ahwlan'\n\nconfig wifi-vlan 'v20'\n\toption iface 'default_radio1'\n\toption name 'v20'\n\toption vid '20'\n\toption network 'ahwlan'\n\nconfig wifi-vlan 'v30'\n\toption iface 'default_radio1'\n\toption name 'v30'\n\toption vid '30'\n\toption network 'wwan lan'\n\nconfig wifi-station 's1'\n\toption iface 'default_radio1'\n\toption mac '00:11:22:33:44:55'\n\toption key 'stationkey12345'"
mk b19-lan_list ap "list network 'lan'
	list network 'ahwlan'"
mk b20-missing ap "option network 'nonexist'"
mk b21-ahwlan_missing_lan_wwan ap "option network 'ahwlan nonexist lan wwan'"
