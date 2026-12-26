#!/bin/bash
# usage: gen-sc.sh <review32> [<target dir>]  -- writes the multi-radio and stop/cancel scenarios (default <review32>/lanes/sc)
W=$1; D=${2:-$W/lanes/sc}; mkdir -p $D
morse() { # name
cat <<EOS
config wifi-device '$1'
	option type 'morse'
	option path 'platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1'
	option band 's1g'
	option hwmode '11ah'
	option reconf '0'
	option country 'US'
	option channel '28'
	option disabled '0'

config wifi-iface 'default_$1'
	option device '$1'
	option mode 'ap'
	option encryption 'psk2'
	option ssid 'OpenMANET'
	option key 'openmanet1234'
	option network 'ahwlan'

EOS
}
dummy() { # name
cat <<EOS
config wifi-device '$1'
	option type 'dummy'
	option channel '1'

config wifi-iface 'default_$1'
	option device '$1'
	option mode 'ap'
	option ssid 'dummy'
	option network 'lan'

EOS
}
sc() { # name secs env-lines timeline-lines ; wireless on stdin
	mkdir -p $D/$1; cat > $D/$1/wireless; echo "$2" > $D/$1/secs
	printf '%s' "$3" > $D/$1/env; [ -n "$4" ] && printf '%s' "$4" > $D/$1/timeline; rm -f $D/$1/timeline.empty; [ -n "$4" ] || rm -f $D/$1/timeline
}
HANG=98765
# ---- two or more radios
{ morse radio1; dummy radio0; } | sc m1  40 "MODULE_LOADED=0
STUB_KMOD_DELAY=20
DUMMY_SETUP_DELAY=3
"
{ dummy radio0; dummy radio2; dummy radio4; } | sc m2 25 "DUMMY_SETUP_DELAY=4
"
{ dummy radio0; morse radio1; dummy radio2; dummy radio4; } | sc m2m 40 "MODULE_LOADED=0
STUB_KMOD_DELAY=20
DUMMY_SETUP_DELAY=4
"
{ morse radio1; morse radio3; } | sc m3 60 "MODULE_LOADED=0
STUB_KMOD_DELAY=20
"
{ morse radio1; dummy radio0; } | sc m4a 60 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" "10 sh uci set wireless.default_radio0.ssid=changed; uci commit wireless
10 ubus call network reload
"
{ morse radio1; dummy radio0; } | sc m4b 60 "DUMMY_SETUP_DELAY=25
" "8 sh uci set wireless.default_radio1.ssid=changed; uci commit wireless
8 ubus call network reload
"
{ morse radio1; dummy radio0; } | sc m5b 50 "DUMMY_SETUP_DELAY=25
" '8 ubus call network.wireless down {"device":"radio1"}
12 ubus call network.wireless up {"device":"radio1"}
'
{ dummy radio0; morse radio1; } | sc m6 135 "DUMMY_SETUP_DELAY=300
"
{ dummy radio0; dummy radio2; } | sc m7a 60 "DUMMY_SETUP_DELAY=20
" "5 sh uci delete wireless.default_radio2; uci delete wireless.radio2; uci commit wireless
5 ubus call network reload
"
{ morse radio1; } | sc m7b 140 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" "10 sh uci delete wireless.default_radio1; uci delete wireless.radio1; uci commit wireless
10 ubus call network reload
"
# ---- stop() while a setup run is in progress (version 2)
{ morse radio1; } | sc v2a 30 "MODULE_LOADED=0
STUB_KMOD_DELAY=6
" '2 ubus call network.wireless down {"device":"radio1"}
'
{ morse radio1; } | sc v2a2 45 "MODULE_LOADED=0
STUB_KMOD_DELAY=20
" '2 ubus call network.wireless down {"device":"radio1"}
'
{ dummy radio0; } | sc v2b 45 "DUMMY_SETUP_DELAY=25
" '5 ubus call network.wireless down {"device":"radio0"}
'
{ morse radio1; } | sc v2c 100 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" '10 ubus call network.wireless down {"device":"radio1"}
14 ubus call network.wireless up {"device":"radio1"}
'
{ morse radio1; } | sc v2d 140 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" '113 ubus call network.wireless down {"device":"radio1"}
'
{ morse radio1; } | sc v2f 60 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" '10 ubus call network.wireless down {"device":"radio1"}
40 ubus call network.wireless up {"device":"radio1"}
'
{ morse radio1; } | sc v2g 100 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" "10 sh uci set wireless.default_radio1.ssid=changed; uci commit wireless
10 ubus call network reload
"
{ morse radio1; } | sc v2h 30 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" '5 ubus call network.wireless down {"device":"radio1"}
9 ubus call network.wireless down {"device":"radio1"}
'
# ---- added later
{ morse radio1; } | sc v2w 100 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" '10 ubus call network.wireless down {"device":"radio1"}
10 ubus call network reload
10 ubus call network.wireless up {"device":"radio1"}
'
{ morse radio1; dummy radio0; } | sc v2w2 100 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" '10 ubus call network.wireless down
10 ubus call network reload
10 ubus call network.wireless up
'
{ morse radio1; } | sc x1 35 "MODULE_LOADED=0
STUB_KMOD_DELAY=20
" '5 sh uci set wireless.radio1.type=dummy; uci commit wireless
5 ubus call network reload
8 ubus call network.wireless down {"device":"radio1"}
'
{ morse radio1; dummy radio0; } | sed "s/option network 'lan'/option network 'ahwlan'/" | sc m8 45 "MODULE_LOADED=0
STUB_KMOD_DELAY=20
"
# ---- stop while the radio is already up but the setup run has not ended (service restarts after wireless_set_up)
{ morse radio1; } | sc v2u 80 "STUB_SVC_RESTART_DELAY=40
" '10 ubus call network.wireless down {"device":"radio1"}
'
# ---- added for version 3 (report-lanes3.md)
# reload without any config change while a Morse setup runs (plain reload at 10; same-value set + commit + reload at 20)
{ morse radio1; } | sc r1 70 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" '10 ubus call network reload
20 sh uci set wireless.default_radio1.ssid=OpenMANET; uci commit wireless
20 ubus call network reload
'
# two Morse radios in setup; config change of radio3 only
{ morse radio1; morse radio3; } | sc r2 90 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" "10 sh uci set wireless.default_radio3.ssid=changed; uci commit wireless
10 ubus call network reload
"
# config change while the Morse radio is up and its script has ended
{ morse radio1; } | sc r3 40 "" "10 sh uci set wireless.default_radio1.ssid=changed; uci commit wireless
10 ubus call network reload
"
# wifi reconf (= network reload + network.wireless reconf) during and after a Morse setup
{ morse radio1; } | sc r4 80 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" '10 ubus call network reload
10 ubus call network.wireless reconf
25 ubus call network.wireless reconf {"device":"radio1"}
55 ubus call network reload
55 ubus call network.wireless reconf
62 ubus call network.wireless reconf {"device":"radio1"}
'
# config change when less than 10 s of the limit are left; two config changes in a row
{ morse radio1; } | sc r5 140 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" "113 sh uci set wireless.default_radio1.ssid=changed; uci commit wireless
113 ubus call network reload
"
{ morse radio1; } | sc r6 40 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" "5 sh uci set wireless.default_radio1.ssid=changed; uci commit wireless
5 ubus call network reload
9 sh uci set wireless.default_radio1.ssid=changed2; uci commit wireless
9 ubus call network reload
"
# config change after the radio reported up while the setup script has not ended
{ morse radio1; } | sc u2 90 "STUB_SVC_RESTART_DELAY=40
" "10 sh uci set wireless.default_radio1.ssid=changed; uci commit wireless
10 ubus call network reload
"
# reconf after the radio reported up while the setup script has not ended
{ morse radio1; } | sc u3 60 "STUB_SVC_RESTART_DELAY=40
" '10 ubus call network reload
10 ubus call network.wireless reconf
'
# the vif's network is taken down (ifdown) while the Morse setup runs: 24.10 counted that as a reload trigger in every state
{ morse radio1; } | sc e1 90 "MODULE_LOADED=0
STUB_KMOD_DELAY=40
" '10 ubus call network.interface.ahwlan down
'
# config change during a Morse setup that ends inside the 10 s (setup needs 15 s, change at 10)
{ morse radio1; } | sc r7 60 "MODULE_LOADED=0
STUB_KMOD_DELAY=15
" "10 sh uci set wireless.default_radio1.ssid=changed; uci commit wireless
10 ubus call network reload
"
# two Morse radios, short setup: used many times over to see how the order of the two handlers' "up" varies
{ morse radio1; morse radio3; } | sc m3q 10 "MODULE_LOADED=0
STUB_KMOD_DELAY=3
"
# ---- added for version 4 (report-lanes4.md): the network of a radio's interface switched off or on
DOWN='ubus call network.interface.ahwlan down'; UP='ubus call network.interface.ahwlan up'
netfile() { # $1 = extra line for the ahwlan section (or empty)
printf "config interface 'loopback'\n\toption device 'lo'\n\toption proto 'static'\n\toption ipaddr '127.0.0.1'\n\toption netmask '255.0.0.0'\n\nconfig device\n\toption name 'br-lan'\n\toption type 'bridge'\n\tlist ports 'eth0'\n\nconfig interface 'lan'\n\toption device 'br-lan'\n\toption proto 'static'\n\toption ipaddr '10.41.0.1'\n\toption netmask '255.255.0.0'\n\nconfig device\n\toption name 'br-ahwlan'\n\toption type 'bridge'\n\nconfig interface 'ahwlan'\n\toption device 'br-ahwlan'\n\toption proto 'static'\n\toption ipaddr '10.42.0.1'\n\toption netmask '255.255.0.0'\n%s\nconfig interface 'wwan'\n\toption proto 'static'\n\toption ipaddr '10.43.0.2'\n\toption netmask '255.255.0.0'\n" "$1"
}
K40="MODULE_LOADED=0
STUB_KMOD_DELAY=40
"
# /sbin/ifup of the image: network reload, then down, then up (R110/sbin/ifup, same file in 1.9)
{ morse radio1; } | sc e2 90 "$K40" "10 ubus call network reload
10 $DOWN
10 $UP
"
# down and up back to back, without the reload
{ morse radio1; } | sc e2b 90 "$K40" "10 $DOWN
10 $UP
"
# another network is taken down
{ morse radio1; } | sc e3 60 "$K40" '10 ubus call network.interface.lan down
12 ubus call network.interface.wwan down
'
# the interface has two networks: one down at 10 (still enabled), the second at 20 (now disabled)
{ morse radio1; } | sed "s/option network 'ahwlan'/option network 'ahwlan lan'/" | sc e4 90 "$K40" "10 $DOWN
20 ubus call network.interface.lan down
"
# down at 10, up again 5 s later
{ morse radio1; } | sc e5 90 "$K40" "10 $DOWN
15 $UP
"
# down in the window after the handler reported up, while its script still runs
{ morse radio1; } | sc e6 90 "STUB_SVC_RESTART_DELAY=40
" "10 $DOWN
"
# the network of a radio that is not Morse, during its setup
{ dummy radio0; } | sc e7 60 "DUMMY_SETUP_DELAY=25
" '5 ubus call network.interface.lan down
'
# radio up and script ended: down at 10, up at 20
{ morse radio1; } | sc e8 40 "" "10 $DOWN
20 $UP
"
# four switches in a row by ubus only, each during a setup run (retry counter)
{ morse radio1; } | sc e9 135 "$K40" "5 $DOWN
20 $UP
35 $DOWN
50 $UP
"
# the same four switches, the two "up" ones as /sbin/ifup does them (reload first)
{ morse radio1; } | sc e9b 135 "$K40" "5 $DOWN
20 ubus call network reload
20 $DOWN
20 $UP
35 $DOWN
50 ubus call network reload
50 $DOWN
50 $UP
"
# the interface's network does not exist
{ morse radio1; } | sed "s/option network 'ahwlan'/option network 'nonet'/" | sc e10 60 "$K40" "10 $DOWN
12 ubus call network.interface.lan down
14 $UP
"
# the network has auto=0 from the start; plain reload at 10; switched on at 60 (radio up by then)
{ morse radio1; } | sc e11 90 "$K40" "10 ubus call network reload
60 $UP
"
netfile "	option auto '0'
" > $D/e11/network
# radio stopped at 5 (autostart off), network down at 8, radio started again at 30
{ morse radio1; } | sc e12 80 "$K40" '5 ubus call network.wireless down {"device":"radio1"}
'"8 $DOWN
"'30 ubus call network.wireless up {"device":"radio1"}
'
# a VLAN of the interface on another network; that network is taken down
{ morse radio1; cat <<EOS
config wifi-vlan 'vlan10'
	option iface 'default_radio1'
	option name 'v10'
	option vid '10'
	option network 'lan'

EOS
} | sc e13 90 "$K40" '10 ubus call network.interface.lan down
'
# two Morse radios on different networks; only radio1's network is taken down
{ morse radio1; morse radio3 | sed "s/option network 'ahwlan'/option network 'lan'/"; } | sc e14 90 "$K40" "10 $DOWN
"
# less than 10 s of the limit left
{ morse radio1; } | sc e15 140 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" "113 $DOWN
"
# the handler ends inside the 10 s (setup needs 15 s, down at 10)
{ morse radio1; } | sc e16 60 "MODULE_LOADED=0
STUB_KMOD_DELAY=15
" "10 $DOWN
"
# a radio whose setup failed for good (no driver config): network down at 10, up at 14
{ morse radio1; } | sc e17 40 "NO_MODULESD=1
" "10 $DOWN
14 $UP
"
# the network is switched off in the config (auto=0) and the config reloaded during the setup
{ morse radio1; } | sc e18 90 "$K40" "10 sh uci set network.ahwlan.auto=0; uci commit network
10 ubus call network reload
"
# network.interface down for all networks (ifdown -a), then up for all, 3 s later
{ morse radio1; } | sc e19 90 "$K40" '10 sh for i in loopback lan ahwlan wwan; do ubus call network.interface.$i down; done
13 sh for i in loopback lan ahwlan wwan; do ubus call network.interface.$i up; done
'
# e9 / e9b with a setup that never ends (in e9 the module stub "loads" 40 s after the first run, so the 4th switch finds the radio up)
{ morse radio1; } | sc e9h 100 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" "5 $DOWN
20 $UP
35 $DOWN
50 $UP
"
{ morse radio1; } | sc e9bh 100 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" "5 $DOWN
20 ubus call network reload
20 $DOWN
20 $UP
35 $DOWN
50 ubus call network reload
50 $DOWN
50 $UP
"
# down at 10, up at 15 (inside the 10 s), and another network's event at 30, during the next setup
{ morse radio1; } | sc e5b 100 "$K40" "10 $DOWN
15 $UP
30 ubus call network.interface.wwan down
"
# the network has auto=0 at start and is switched on in the config (reload) during the setup
{ morse radio1; } | sc e18b 90 "$K40" "10 sh uci delete network.ahwlan.auto; uci commit network
10 ubus call network reload
"
netfile "	option auto '0'
" > $D/e18b/network
# e9h, then a plain reload at 75 (what brings a given-up radio back)
{ morse radio1; } | sc e9hr 100 "MODULE_LOADED=0
STUB_KMOD_DELAY=$HANG
" "5 $DOWN
20 $UP
35 $DOWN
50 $UP
75 ubus call network reload
"
ls $D | tr '\n' ' '; echo
