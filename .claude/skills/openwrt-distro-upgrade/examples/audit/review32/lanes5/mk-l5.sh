#!/bin/bash
# usage: mk-l5.sh <review32> <sandbox name> <side 19|110> [<wireless-device.uc>]
# lanes3/mk-l3.sh, then the dummy test handler is replaced by one that can also fail:
#   DUMMY_FAIL=1          every setup ends without wireless_set_up (a failed attempt, which netifd counts)
#   DUMMY_FAIL_FILE=<f>   the setup fails while the file <f> holds "1"
# Without these variables it is the handler of lanes/mk-l.sh.
set -e
W=$1; N=$2; V=$3; WD=$4
bash $W/lanes3/mk-l3.sh $W $N $V $WD
SBX=$W/sbx/$N; R=$SBX/root
cat > $R/lib/netifd/wireless/dummy.sh <<EOS
#!$SBX/bbbin/sh
# review32 test handler: a second radio type with no hardware access (lanes5: can fail)
. $R/lib/netifd/netifd-wireless.sh
init_wireless_driver "\$@"
drv_dummy_init_device_config() { config_add_string channel; }
drv_dummy_init_iface_config() { config_add_string mode ssid; }
drv_dummy_setup() {
	[ -n "\$DUMMY_SETUP_DELAY" ] && /usr/bin/sleep \$DUMMY_SETUP_DELAY
	if [ "\$DUMMY_FAIL" = 1 ] || { [ -n "\$DUMMY_FAIL_FILE" ] && [ "\$(/usr/bin/cat \$DUMMY_FAIL_FILE)" = 1 ]; }; then
		echo "\$(/usr/bin/date +%s.%N) dummy setup body FAILED \$1" >> $SBX/log/handler-times.log
		return 1
	fi
	echo "\$(/usr/bin/date +%s.%N) dummy setup body done \$1" >> $SBX/log/handler-times.log
	wireless_set_up
}
drv_dummy_teardown() {
	[ -n "\$DUMMY_TEARDOWN_DELAY" ] && /usr/bin/sleep \$DUMMY_TEARDOWN_DELAY
	echo "\$(/usr/bin/date +%s.%N) dummy teardown body done \$1" >> $SBX/log/handler-times.log
}
add_driver dummy
EOS
chmod +x $R/lib/netifd/wireless/dummy.sh
echo "sandbox $N: dummy handler with DUMMY_FAIL / DUMMY_FAIL_FILE"
