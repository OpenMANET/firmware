#!/bin/sh
# prepares both sandboxes for the harness (fake sysfs, interpreter and daemon stubs)
. "$(dirname "$0")/../env.sh"; H=$W/h
for SB in $W/sb19 $W/sb110; do
  R=$SB/root
  mkdir -p $R/sys/devices/platform/soc/wifi0 $R/sys/class/ieee80211 $R/usr/sbin $R/usr/bin $R/bin $R/var/run $R/tmp $R/etc/config
  rm -rf "${R:?}/sys/class/ieee80211/phy0"; mkdir -p $R/sys/devices/platform/soc/wifi0/ieee80211/phy0
  ln -sfn ../../devices/platform/soc/wifi0/ieee80211/phy0 $R/sys/class/ieee80211/phy0
  P=$R/sys/devices/platform/soc/wifi0/ieee80211/phy0
  echo 0 > $P/index; echo 00:11:22:33:44:50 > $P/macaddress; printf '00:11:22:33:44:50\n00:11:22:33:44:51\n00:11:22:33:44:52\n00:11:22:33:44:53\n' > $P/addresses; echo phy0 > $P/name
  ln -sfn ../.. $P/device
  ln -sf $H/stubs/featcheck $R/usr/sbin/hostapd; ln -sf $H/stubs/featcheck $R/usr/sbin/wpa_supplicant
  ln -sf $H/stubs/ucode $R/usr/bin/ucode; ln -sf /usr/bin/env $R/usr/bin/env; ln -sf /usr/bin/busybox $R/bin/sh
  [ -f $R/etc/board.json ] || echo '{}' > $R/etc/board.json
done
# --- additions for the Morse handler (morse.sh) ---
for v in 19 110; do
  [ $v = 19 ] && I=$IMG/19/venice-mm8108-usb/root || I=$IMG/110-build31/venice-mm8108-usb/root
  R=$W/sb$v/root
  mkdir -p $R/etc/modules.d $R/sys/class/net/eth0 $R/usr/share/morse-regdb $R/sbin $R/sys/module
  rm -rf "${R:?}/sys/module/morse"
  cp $I/etc/modules.d/mm8108 $R/etc/modules.d/mm8108
  cp $I/usr/share/morse-regdb/channels.csv $R/usr/share/morse-regdb/channels.csv
  echo 00:0d:b9:11:22:33 > $R/sys/class/net/eth0/address
  echo 00:00:00:00:00:00 > $R/sys/devices/platform/soc/wifi0/ieee80211/phy0/address_mask
  ln -sf $H/stubs/kmodloader $R/sbin/kmodloader
done
for v in 19 110; do R=$W/sb$v/root; ln -sf $H/stubs/s1gcheck $R/usr/sbin/hostapd_s1g; ln -sf $H/stubs/s1gcheck $R/usr/sbin/wpa_supplicant_s1g; done
for v in 19 110; do [ $v = 19 ] && I=$IMG/19/venice-mm8108-usb/root || I=$IMG/110-build31/venice-mm8108-usb/root; cp $I/etc/modules.d/mm8108 $W/sb$v/root/etc/modules.d/mm8108.orig; done
