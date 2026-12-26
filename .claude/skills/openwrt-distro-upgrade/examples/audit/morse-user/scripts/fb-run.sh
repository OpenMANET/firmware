#!/bin/bash
# First-boot / upgrade simulation of the wireless-related uci-defaults for one image of one side.
# usage: fb-run.sh 19|110 <image> <result-dir>
# env:   FB_WIRELESS=<file>   pre-existing /etc/config/wireless (upgrade case); default: none
#        FB_SYSTEM=<file>     pre-existing /etc/config/system; default: one system section with hostname OpenMANET
#        FB_UPGRADE=1         create /sysupgrade.tgz (with etc/config/wireless) and run the restored-wireless preinit hook
#        FB_ONBOARD=1         add the mac80211 template radio0 that this side's "wifi config" creates (brcmfmac on SDIO)
#        FB_NO_MORSE_PHY=1    no Morse phy present at first boot
#        STUB_PVS_mm_region=.. STUB_PVS_default_wifi_key=..  persistent vars (only used when the image ships persistent_vars_storage.sh)
#        FB_BOARD_TYPE=<n>    value of /sys/class/ieee80211/phyN/device/board_type (default 0)
#        FB_BOARD=<name>      override the board name (default: per image)
set -e
. "$(dirname "$0")/../env.sh"
V=$1; IMG=$2; RES=$3
case $V in 19) IR=$I19/$IMG/root;; 110) IR=$I110/$IMG/root;; esac
SBX=$W/fb/sbx/$V.$IMG
[ -d $SBX/root ] || SBX_DIR=$SBX $W/scripts/mk-sandbox.sh $V $IMG > /dev/null
R=$SBX/root
rm -rf "${RES:?}"; mkdir -p $RES
case $IMG in
  rpi3-mm6108-sdio) BOARD=bcm2710,mm6108-sdio; BUS=sdio; MPATH=platform/soc/3f300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1;;
  rpi3-mm6108-spi)  BOARD=bcm2710,mm6108-spi;  BUS=spi;  MPATH=platform/soc/3f204000.spi/spi_master/spi0/spi0.0;;
  rpi4-mm6108-sdio) BOARD=bcm2711,mm6108-sdio; BUS=sdio; MPATH=platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1;;
  rpi4-mm6108-spi)  BOARD=bcm2711,mm6108-spi;  BUS=spi;  MPATH=platform/soc/fe204000.spi/spi_master/spi0/spi0.0;;
  rpi4-mm8108-usb)  BOARD=bcm2711,mm8108-usb;  BUS=usb;  MPATH=platform/scb/fd500000.pcie/pci0000:00/0000:00:00.0/0000:01:00.0/usb1/1-1/1-1.2/1-1.2:1.0;;
  raven-mm8108-usb) BOARD=bcm2711,raven;       BUS=usb;  MPATH=platform/scb/fd500000.pcie/pci0000:00/0000:00:00.0/0000:01:00.0/usb1/1-1/1-1.2/1-1.2:1.0;;
  venice-mm8108-usb) BOARD=gw,imx8mm-gw72xx-0x; BUS=usb; MPATH=platform/soc@0/32c00000.bus/32e50000.usb/ci_hdrc.1/usb1/1-1/1-1:1.0;;
  halowlink2-mm8108) BOARD=morse,halowlink2;   BUS=sdio; MPATH=platform/10130000.sdhci/mmc_host/mmc0/mmc0:0001/mmc0:0001:1;;
  heltec_ht-hd01-v2-mm6108) BOARD=heltec,ht-hd01-v2; BUS=sdio; MPATH=platform/10130000.sdhci/mmc_host/mmc0/mmc0:0001/mmc0:0001:1;;
esac
# ---- reset the mutable state of the sandbox
rm -rf "${R:?}/etc/config" "${R:?}/etc/uci-defaults" "${R:?}/tmp" "${R:?}/sys" "${R:?}/sysupgrade.tgz" "${R:?}/lib/preinit" $SBX/log/*
mkdir -p $R/etc/config $R/tmp/.uci $R/tmp/sysinfo $R/sys/class/ieee80211 $R/sys/class/net $R/sys/bus/$BUS/drivers/morse_$BUS $R/sys/bus/sdio/drivers/brcmfmac $SBX/log
for d in etc/config etc/uci-defaults lib/preinit; do cp -a $IR/$d/. $R/$d/ 2>/dev/null || true; mkdir -p $R/$d; done
chmod -R u+w $R/etc $R/lib/preinit
find $R/etc/config $R/etc/uci-defaults $R/lib/preinit -type f | while read f; do
  sed -i -E "s#(^|[][ \t\"'=(\`<>:;|&,{!])/(lib|usr|var|etc|sys|tmp|sbin|proc|bin|morse|www|rom|overlay)(/|\$|[ \t\"';)])#\1${R}/\2\3#g; s#(^|[ \t\"'=(<>])/sysupgrade\.tgz#\1${R}/sysupgrade.tgz#g; s#/dev/kmsg#${SBX}/log/kmsg#g" "$f"
done
[ -n "$FB_BOARD" ] && BOARD=$FB_BOARD
echo "$BOARD" > $R/tmp/sysinfo/board_name
if [ -n "$FB_SYSTEM" ]; then cp "$FB_SYSTEM" $R/etc/config/system; else printf "config system\n\toption hostname 'OpenMANET'\n" > $R/etc/config/system; fi
: > $R/etc/config/wireless
[ -f $R/etc/config/network ] || printf "config interface 'lan'\n\toption device 'br-lan'\n\toption proto 'static'\n\toption ipaddr '10.41.0.1'\nconfig device\n\toption name 'br-lan'\n\toption type 'bridge'\n" > $R/etc/config/network
[ -n "$FB_WIRELESS" ] && cp "$FB_WIRELESS" $R/etc/config/wireless
# persistent_vars_storage.sh is only on PATH when the image ships it
if [ -e $IR/sbin/persistent_vars_storage.sh ]; then HAVE_PVS=1; else HAVE_PVS=; fi
NOPVS=$SBX/stubbin-nopvs; rm -rf "${NOPVS:?}"; mkdir -p $NOPVS
for f in $SBX/stubbin/*; do [ "$(basename $f)" = persistent_vars_storage.sh ] && [ -z "$HAVE_PVS" ] && continue; ln -s $f $NOPVS/; done
# ---- fake sysfs
MPHY=phy0
if [ -n "$FB_ONBOARD" ]; then
  MPHY=phy1
  mkdir -p $R/sys/class/ieee80211/phy0/device; ln -s $R/sys/bus/sdio/drivers/brcmfmac $R/sys/class/ieee80211/phy0/device/driver
  if [ -z "$FB_WIRELESS" ]; then
    if [ $V = 19 ]; then DEVDIS="	option disabled '1'"; IFDIS=""; else DEVDIS=""; IFDIS="	option disabled '1'"; fi
    printf "config wifi-device 'radio0'\n\toption type 'mac80211'\n\toption path 'platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1'\n\toption band '2g'\n\toption channel '1'\n\toption htmode 'HT20'\n%s\nconfig wifi-iface 'default_radio0'\n\toption device 'radio0'\n\toption network 'lan'\n\toption mode 'ap'\n\toption ssid 'OpenWrt'\n\toption encryption 'none'\n%s\n" "$DEVDIS" "$IFDIS" > $R/etc/config/wireless
  fi
fi
if [ -z "$FB_NO_MORSE_PHY" ]; then
  mkdir -p $R/sys/class/ieee80211/$MPHY/device
  ln -s $R/sys/bus/$BUS/drivers/morse_$BUS $R/sys/class/ieee80211/$MPHY/device/driver
  echo 0c:bf:74:00:11:22 > $R/sys/class/ieee80211/$MPHY/macaddress
  echo "${FB_BOARD_TYPE:-0}" > $R/sys/class/ieee80211/$MPHY/device/board_type
fi
export STUB_PATH="$MPATH" STUB_PHY=$MPHY
cp $R/etc/config/wireless $RES/wireless.before
run() { env -i PATH=$NOPVS:$SBX/bbbin HOME=$SBX STUB_PATH="$STUB_PATH" STUB_PHY="$STUB_PHY" STUB_PVS_mm_region="$STUB_PVS_mm_region" STUB_PVS_default_wifi_key="$STUB_PVS_default_wifi_key" STUB_PVS_mm_region_unlocked="$STUB_PVS_mm_region_unlocked" "$@"; }
# ---- upgrade: settings archive present + preinit hook of this side
if [ -n "$FB_UPGRADE" ]; then
  ( cd $R && tar -czf sysupgrade.tgz etc/config/wireless etc/config/system )
  # the hook lists the archive with tar; the harness busybox has no tar applet, so the host tar (and gzip) is used for this step
  ln -sf /usr/bin/tar $NOPVS/tar; ln -sf /usr/bin/gzip $NOPVS/gzip
  hook=$(ls $R/lib/preinit/*openmanet_restored_wireless)
  run $SBX/bbbin/ash -c "boot_hook_add() { :; }; INITRAMFS=; . $hook; openmanet_check_restored_wireless" > $RES/preinit.out 2>&1 || echo "preinit rc=$?" >> $RES/preinit.out
  rm -f $NOPVS/tar $NOPVS/gzip
  # /etc/board.json is not kept by sysupgrade, so config_generate runs board_detect on the first boot after the upgrade,
  # with the restored wireless config in place. Run this image's board.d scripts that edit the wireless config, as board_detect does.
  rm -rf "${R:?}/etc/board.d"; mkdir -p $R/etc/board.d
  for b in $IR/etc/board.d/*openmanet_wifi; do
    [ -f "$b" ] || continue
    cp "$b" $R/etc/board.d/; f=$R/etc/board.d/$(basename $b); chmod u+w $f
    sed -i -E "s#(^|[][ \t\"'=(\`<>:;|&,{!])/(lib|usr|var|etc|sys|tmp|sbin|proc|bin|morse|www|rom|overlay)(/|\$|[ \t\"';)])#\1${R}/\2\3#g" "$f"
    run $SBX/bbbin/ash -c "CFG=$R/tmp/.board.json.tmp; ( . $f )" > $RES/boardd.$(basename $b).out 2>&1 || echo "board.d rc=$?" >> $RES/boardd.$(basename $b).out
  done
  cp $R/etc/config/wireless $RES/wireless.after-boardd
fi
# ---- /sbin/wifi config, Morse part (detect_morse), as /sbin/wifi does it
run $SBX/bbbin/ash -c ". $R/lib/functions.sh; DRIVERS=; . $R/lib/wifi/morse.sh; detect_morse" > $RES/detect.out 2>&1 || echo "detect rc=$?" >> $RES/detect.out
cp $R/etc/config/wireless $RES/wireless.after-detect
# ---- uci-defaults in boot order (same loop as /etc/init.d/boot uci_apply_defaults), wireless-related scripts only
: > $RES/uci-defaults.log
for f in $(cd $R/etc/uci-defaults && LC_ALL=C ls); do
  grep -qE 'wireless|mesh11sd|smart_manager|morse-regdb' $R/etc/uci-defaults/$f || continue
  case $f in 01_*|16_*|31_*|32_*|99-migrate-led-configs|luci-*) continue;; esac
  set +e
  run $SBX/bbbin/ash -c "cd $R/etc/uci-defaults; ( . ./$f )" > $RES/ud.$f.out 2>&1; rc=$?
  set -e
  echo "$f rc=$rc" >> $RES/uci-defaults.log
  [ -s $RES/ud.$f.out ] || rm -f $RES/ud.$f.out
done
run uci commit
# 1.10 only: boot-time init script (START=19) runs after uci-defaults
if [ -f $R/etc/init.d/morse-regdb-migrate ] && [ -n "$FB_RUN_INIT" ]; then
  run $SBX/bbbin/ash -c ". $R/lib/functions.sh; . $R/etc/init.d/morse-regdb-migrate; boot" > $RES/init-migrate.out 2>&1 || true
fi
cp $R/etc/config/wireless $RES/wireless.final
run uci show wireless | sort > $RES/wireless.show
run uci show system 2>/dev/null | grep -E 'default_wifi_key|morse_regdb|hostname' | sort > $RES/system.show || true
run uci show mesh11sd 2>/dev/null | sort > $RES/mesh11sd.show || true
run uci show smart_manager 2>/dev/null | sort > $RES/smart_manager.show || true
[ -f $SBX/log/cmds.log ] && cp $SBX/log/cmds.log $RES/cmds.log
[ -f $SBX/log/kmsg ] && cp $SBX/log/kmsg $RES/kmsg.log
ls $R/tmp/openmanet-restored-wireless > /dev/null 2>&1 && echo restored-marker > $RES/marker || true
echo "$BOARD" > $RES/board
