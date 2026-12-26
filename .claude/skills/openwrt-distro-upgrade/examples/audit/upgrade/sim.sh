#!/bin/bash
# usage: sim.sh <ver: 19|110-build31> <image> <variant from t6/hw.tsv> <fresh|upgrade> <out name> [dir with kept /etc/config] [sandbox prefix used inside the kept files]
# First-boot simulation with the image's own scripts in a sandbox (see sbx/mk.sh):
#   config_generate -> "wifi config" (image's mac80211.uc run by host ucode with a uci shim, image's detect_morse)
#   -> every /etc/uci-defaults script in ls order, each in a subshell (as /etc/init.d/boot does).
# upgrade: the kept config dir is put in place first, a /sysupgrade.tgz holding it is created and the image's
#   preinit hook *openmanet_restored_wireless is called (after 80_mount_root in the real boot).
# Fake hardware: net devices from hw.tsv; phy0 = mac80211 radio (2G+5G, VHT), phy1 = Morse radio.
. "$(dirname "$0")/env.sh"
v=$1; img=$2; var=$3; mode=$4; name=$5; kept=$6
row=$(awk -F'|' -v i="$img" -v v="$var" '$1==i && $2==v' $W/t6/hw.tsv); [ -n "$row" ] || { echo "no hw row"; exit 1; }
IFS='|' read -r _ _ bn model devs <<<"$row"
SB=$W/sb/sim-$name; rm -rf "${SB:?}"
$W/sbx/mk.sh $A/img/$v/$img/root $SB "$bn" "$model" > /dev/null || exit 1
# /sysupgrade.tgz is tested by preinit and uci-defaults scripts; the general path rewrite does not cover it
grep -rlE '(^|[^A-Za-z0-9_./$-])/sysupgrade\.tgz' $SB/etc $SB/lib $SB/usr/libexec 2>/dev/null | xargs -r sed -i -E "s#(^|[^A-Za-z0-9_./\$-])/sysupgrade\.tgz#\1$SB/sysupgrade.tgz#g"
for d in $devs; do mkdir -p $SB/sys/class/net/${d%%=*}; echo "${d#*=}" > $SB/sys/class/net/${d%%=*}/address; done
case $img in *spi*) mdrv=morse_spi; mpath='platform/soc/fe204000.spi/spi_master/spi0/spi0.0';; *usb*|halowlink2*) mdrv=morse_usb; mpath='platform/soc/fe980000.usb/usb1/1-1/1-1.3/1-1.3:1.0';; *) mdrv=morse_sdio; mpath='platform/soc/fe300000.mmcnr/mmc_host/mmc1/mmc1:0001/mmc1:0001:1';; esac
wpath='platform/soc/fe340000.mmc/mmc_host/mmc0/mmc0:0001/mmc0:0001:1'
mkdir -p $SB/sys/bus/sdio/drivers/brcmfmac $SB/_drv/$mdrv $SB/sys/class/ieee80211/phy0/device $SB/sys/class/ieee80211/phy1/device
ln -s $SB/sys/bus/sdio/drivers/brcmfmac $SB/sys/class/ieee80211/phy0/device/driver; ln -s $SB/_drv/$mdrv $SB/sys/class/ieee80211/phy1/device/driver
echo "dc:a6:32:aa:bb:01" > $SB/sys/class/ieee80211/phy0/macaddress; echo "0c:bf:74:aa:bb:02" > $SB/sys/class/ieee80211/phy1/macaddress
echo 0 > $SB/sys/class/ieee80211/phy1/device/board_type
cat > $SB/_stubs/iwinfo.impl <<T
#!/bin/sh
# iwinfo nl80211 path <phy> | iwinfo nl80211 phyname path=<path>
case "\$2" in
 path) [ "\$3" = phy0 ] && echo '$wpath'; [ "\$3" = phy1 ] && echo '$mpath';;
 phyname) case "\$3" in "path=$wpath") echo phy0;; "path=$mpath") echo phy1;; esac;;
esac
exit 0
T
chmod +x $SB/_stubs/iwinfo.impl
mkdir -p $SB/_ucmod
cat > $SB/_ucmod/uci.uc <<T
import { readfile } from 'fs';
export function cursor() { return { get_all: function(p) { return json(readfile('$SB/_uci_' + p + '.json') ?? '{}'); } }; };
T
if [ "$mode" = upgrade ]; then
	cp -a "$kept"/. $SB/etc/config/
	# kept configs come from another sandbox: point their path values at this sandbox
	[ -n "$7" ] && find $SB/etc/config -type f | xargs sed -i "s|$7|$SB|g"
	(cd $SB && tar -czf $SB/sysupgrade.tgz etc/config)
	cat > $SB/_pre.sh <<T
boot_hook_add() { :; }
INITRAMFS=
for f in $SB/lib/preinit/8*_openmanet_restored_wireless; do . \$f; done
openmanet_check_restored_wireless
T
	$W/sbx/run.sh $SB $SB/_pre.sh > $SB/_log/preinit.out 2>&1
fi
( [ -f $SB/etc/uci-defaults/30_uboot-envtools ] && $W/sbx/run.sh $SB -c ". $SB/etc/uci-defaults/30_uboot-envtools" ) > $SB/_log/30_uboot.out 2>&1
$W/sbx/run.sh $SB $SB/bin/config_generate > $SB/_log/config_generate.out 2>&1
# wifi config, step 1: wifi-detect.uc result is replaced by this wlan object in board.json
python3 -I - $SB/etc/board.json "$wpath" "$mpath" <<'P'
import json,sys
b=json.load(open(sys.argv[1]))
b['wlan']={'phy0':{'path':sys.argv[2],'info':{'antenna_rx':1,'antenna_tx':1,'bands':{'2G':{'ht':True,'max_width':40,'modes':['NOHT','HT20','HT40'],'default_channel':1},'5G':{'ht':True,'vht':True,'max_width':80,'modes':['NOHT','HT20','HT40','VHT20','VHT40','VHT80'],'default_channel':36}},'radios':[]}},
           'phy1':{'path':sys.argv[3],'info':{'antenna_rx':1,'antenna_tx':1,'bands':{},'radios':[]}}}
json.dump(b,open(sys.argv[1],'w'),indent=1)
P
touch $SB/etc/config/wireless
sed -i "s|match(resolved_path, $SB/morse/)|match(resolved_path, /morse/)|" $SB/lib/wifi/mac80211.uc
$UCI -c $SB/etc/config -t $SB/tmp/.uci show wireless 2>/dev/null | python3 -I -c "
import sys,json,re
o={}
for l in sys.stdin:
    m=re.match(r\"wireless\.([^.=]+)=(.*)\",l.strip())
    if m: o[m.group(1)]={'.type':m.group(2)}; continue
    m=re.match(r\"wireless\.([^.=]+)\.([^=]+)='?(.*?)'?\$\",l.strip())
    if m and m.group(1) in o: o[m.group(1)][m.group(2)]=m.group(3)
print(json.dumps(o))" > $SB/_uci_wireless.json
(cd $SB && env -i PATH=$SB/_stubs:$SB/_bb $UCODE -L $SB/_ucmod $SB/lib/wifi/mac80211.uc) > $SB/_log/mac80211.batch 2> $SB/_log/mac80211.err
$UCI -c $SB/etc/config -t $SB/tmp/.uci -q batch < $SB/_log/mac80211.batch
cat > $SB/_wifi.sh <<T
. $SB/lib/functions.sh
DRIVERS=
. $SB/lib/wifi/morse.sh
detect_morse
T
$W/sbx/run.sh $SB $SB/_wifi.sh > $SB/_log/detect_morse.out 2>&1
if [ "$mode" = fresh ] && [ -d $SB/usr/share/openmanet/board-defaults ]; then (cd $SB/usr/share/openmanet/board-defaults && find . -type f | while read f; do mkdir -p "$SB/$(dirname "$f")"; cat "$f" > "$SB/$f"; echo "emulated board default: $f"; done) > $SB/_log/board_defaults.out; fi
rm -f $SB/etc/uci-defaults/05_openmanet_board_defaults  # replaced by the emulation above: the script builds paths at run time, which the path rewrite cannot redirect
mkdir -p $SB/_cfg_before; cp -a $SB/etc/config/. $SB/_cfg_before/
cat > $SB/_defaults.sh <<T
. $SB/lib/functions.sh
. $SB/lib/functions/system.sh
cd $SB/etc/uci-defaults || exit 0
applied=""
for file in \$(ls); do
	echo "### \$file"
	( . "./\$(basename \$file)" ); rc=\$?
	echo "### rc=\$rc \$file"
	[ \$rc = 0 ] && applied="\$applied \$file"
done
uci commit
rm -f \$applied
echo "### left: \$(ls | tr '\n' ' ')"
T
$W/sbx/run.sh $SB $SB/_defaults.sh > $SB/_log/defaults.out 2>&1
O=$W/sim/$name; rm -rf "${O:?}"; mkdir -p $O/config $O/config_before
cp -a $SB/etc/config/. $O/config/; cp -a $SB/_cfg_before/. $O/config_before/; cp $SB/_log/*.out $SB/_log/mac80211.* $SB/_log/calls $O/ 2>/dev/null
for f in etc/apk/repositories.d etc/opkg etc/modules.conf etc/bluetooth/main.conf etc/board.json; do [ -e $SB/$f ] && { mkdir -p $O/files/$(dirname $f); cp -a $SB/$f $O/files/$(dirname $f)/; }; done
find $O -type f | xargs sed -i "s|$SB||g"
ls $SB/tmp > $O/tmp.ls
echo "$name: done; rc!=0 scripts: $(grep -c '### rc=[1-9]' $O/defaults.out); left: $(grep '### left' $O/defaults.out | cut -c1-300)"
