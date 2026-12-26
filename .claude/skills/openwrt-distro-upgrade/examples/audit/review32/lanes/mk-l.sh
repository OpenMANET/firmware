#!/bin/bash
# usage: mk-l.sh <review32> <sandbox name> <side 19|110> [<wireless-device.uc to install>]
# Makes a sandbox of my own (image scripts + stubs), adds the dummy test handler and the
# service-stop delay hook, and (side 110) installs the given wireless-device.uc with the
# same path rewriting that mk-sandbox.sh applies to the image's files.
set -e
W=$1; N=$2; V=$3; WD=$4
SBX=$W/sbx/$N; R=$SBX/root
SBX_DIR=$SBX bash $W/h/scripts/mk-sandbox.sh $V > $W/sbx/mk-$N.log 2>&1
HP=$(sed -n 's/^SBX=.*; HP=\(.*\)$/\1/p' $SBX/stubbin/uci)
if [ -n "$WD" ]; then
  f=$R/lib/netifd/wireless-device.uc
  cp "$WD" $f
  sed -i -E "s#(^|[][ \t\"'=(\`<>:;|&,{!])/(lib|usr|var|etc|sys|tmp|sbin|proc|bin|morse|www|rom|overlay)(/|\$|[ \t\"';)])#\1${R}/\2\3#g" $f
  sed "s#$R##g" $f | cmp - "$WD" || { echo "un-rewritten file differs from source"; exit 1; }
  echo "installed $(sha256sum < "$WD" | cut -c1-16) as $f; rewritten lines:"; diff "$WD" $f | grep '^>' | sed "s#$R#<R>#g"
fi
# dummy handler (a second radio type without hardware access)
cat > $R/lib/netifd/wireless/dummy.sh <<EOS
#!$SBX/bbbin/sh
# review32 test handler: a second radio type with no hardware access
. $R/lib/netifd/netifd-wireless.sh
init_wireless_driver "\$@"
drv_dummy_init_device_config() { config_add_string channel; }
drv_dummy_init_iface_config() { config_add_string mode ssid; }
drv_dummy_setup() {
	[ -n "\$DUMMY_SETUP_DELAY" ] && /usr/bin/sleep \$DUMMY_SETUP_DELAY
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
# service stub: optional delay for "service smart_manager stop" (hung teardown)
sed -i 's#^log "service \$\*"; #log "service $*"; if [ "$1 $2" = "smart_manager stop" ] \&\& [ -s $SBX/svc-stop-delay ]; then /usr/bin/sleep $(/usr/bin/cat $SBX/svc-stop-delay); fi; #' $SBX/stubbin/service
echo "sandbox $N ready"
