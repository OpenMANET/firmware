#!/bin/bash
# usage: gen-g.sh <review32> [<target dir>]  -- the scenarios added for version 5 (report-lanes5.md): radios that fail
# or were given up, and a switch of their interface's network. Helper functions as in lanes/gen-sc.sh.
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
	printf '%s' "$3" > $D/$1/env; [ -n "$4" ] && printf '%s' "$4" > $D/$1/timeline
}
netfile() { # $1 = extra line for the lan section, $2 = extra line for the ahwlan section (or empty)
printf "config interface 'loopback'\n\toption device 'lo'\n\toption proto 'static'\n\toption ipaddr '127.0.0.1'\n\toption netmask '255.0.0.0'\n\nconfig device\n\toption name 'br-lan'\n\toption type 'bridge'\n\tlist ports 'eth0'\n\nconfig interface 'lan'\n\toption device 'br-lan'\n\toption proto 'static'\n\toption ipaddr '10.41.0.1'\n\toption netmask '255.255.0.0'\n%s\nconfig device\n\toption name 'br-ahwlan'\n\toption type 'bridge'\n\nconfig interface 'ahwlan'\n\toption device 'br-ahwlan'\n\toption proto 'static'\n\toption ipaddr '10.42.0.1'\n\toption netmask '255.255.0.0'\n%s\nconfig interface 'wwan'\n\toption proto 'static'\n\toption ipaddr '10.43.0.2'\n\toption netmask '255.255.0.0'\n" "$1" "$2"
}
LD='ubus call network.interface.lan down'; LU='ubus call network.interface.lan up'
AD='ubus call network.interface.ahwlan down'; AU='ubus call network.interface.ahwlan up'
# a radio that is not Morse and was given up (every setup fails): its network down at 10, up at 20; another network
# down at 30; "up" for the network that is already up at 34
{ dummy radio0; } | sc g1 45 "DUMMY_FAIL=1
" "10 $LD
20 $LU
30 ubus call network.interface.wwan down
34 $LU
"
# the same radio, but its setup would work from 8 s on: given up before that; network down at 12, up at 20
{ dummy radio0; } | sc g2 35 'DUMMY_FAIL_FILE=$SBX/dummy-fail
echo 1 > $SBX/dummy-fail
' 'sh echo 0 > $SBX/dummy-fail' 
printf '%s\n' '8 sh echo 0 > $SBX/dummy-fail' "12 $LD" "20 $LU" > $D/g2/timeline
# a radio that is not Morse whose setup needs 6 s and fails: network down at 14, during the third attempt
{ dummy radio0; } | sc g3 80 "DUMMY_FAIL=1
DUMMY_SETUP_DELAY=6
" "14 $LD
"
# a given-up radio that is not Morse; its network switched six times, 2 s apart
{ dummy radio0; } | sc g4 40 "DUMMY_FAIL=1
" "10 $LD
12 $LU
14 $LD
16 $LU
18 $LD
20 $LU
"
# a given-up radio that is not Morse, stopped at 8 (autostart off); network down at 12, up at 16; started at 20
{ dummy radio0; } | sc g5 30 "DUMMY_FAIL=1
" '8 ubus call network.wireless down {"device":"radio0"}
'"12 $LD
16 $LU
"'20 ubus call network.wireless up {"device":"radio0"}
'
# first call: the network is off (auto 0) when the radio is created, and the radio is given up at its first setup.
# Morse radio (no driver config): network up at 10, down at 16
{ morse radio1; } | sc g6 30 "NO_MODULESD=1
" "10 $AU
16 $AD
"
netfile "" "	option auto '0'
" > $D/g6/network
# the same for a radio that is not Morse: network up at 10
{ dummy radio0; } | sc g6d 25 "DUMMY_FAIL=1
" "10 $LU
"
netfile "	option auto '0'
" "" > $D/g6d/network
# a given-up Morse radio beside a working radio that is not Morse: the other radio's network down at 10, up at 14;
# the Morse radio's network down at 20, up at 24
{ morse radio1; dummy radio0; } | sc g7 35 "NO_MODULESD=1
" "10 $LD
14 $LU
20 $AD
24 $AU
"
# the switch arrives while the teardown after the last failed attempt is still running (teardown needs 5 s)
{ dummy radio0; } | sc g9 60 "DUMMY_FAIL=1
DUMMY_TEARDOWN_DELAY=5
" "17 $LD
"
# a Morse setup that never ends; its script is killed at 5, 10 and 15 (three counted failures, so the fourth attempt is the
# last one); network down at 20, during the fourth attempt; the script is killed again at 40, 45, 50, 55 and 60
KILL='sh for p in $(/usr/bin/pgrep -f "$SBX/bbbin/ash ./morse.sh"); do kill -9 $p; done'
{ morse radio1; } | sc gk 70 "MODULE_LOADED=0
STUB_KMOD_DELAY=98765
" "5 $KILL
10 $KILL
15 $KILL
20 $AD
40 $KILL
45 $KILL
50 $KILL
55 $KILL
60 $KILL
"
# a given-up radio and a plain reload (no switch, no config change)
{ dummy radio0; } | sc g10 25 "DUMMY_FAIL=1
" "10 ubus call network reload
"
{ morse radio1; } | sc g10m 25 "NO_MODULESD=1
" "10 ubus call network reload
"
# a given-up radio and /sbin/ifup of its network: reload, down, up back to back (R110/sbin/ifup)
{ dummy radio0; } | sc g11 25 "DUMMY_FAIL=1
" "10 ubus call network reload
10 $LD
10 $LU
"
{ morse radio1; } | sc g11m 25 "NO_MODULESD=1
" "10 ubus call network reload
10 $AD
10 $AU
"
# a given-up radio; down and up of its network back to back, without the reload
{ dummy radio0; } | sc g12 25 "DUMMY_FAIL=1
" "10 $LD
10 $LU
"
ls $D | grep '^g' | tr '\n' ' '; echo
