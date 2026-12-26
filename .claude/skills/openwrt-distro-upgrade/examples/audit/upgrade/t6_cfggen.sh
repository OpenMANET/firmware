#!/bin/bash
# usage: t6_cfggen.sh
# For every image and both versions: sandbox copy of the image scripts, fake net devices,
# run the image's own /bin/config_generate (which runs board_detect -> /etc/board.d/*).
# Result: $W/t6/<ver>-<image>-<variant>/{board.json,network,system}
. "$(dirname "$0")/env.sh"
mkdir -p $W/t6
# image | variant | board_name | model | net devices (name=mac ...)
cat > $W/t6/hw.tsv <<'T'
rpi3-mm6108-sdio|def|bcm2710,mm6108-sdio|RPI RPI3-MM6108 (SDIO)|eth0=b8:27:eb:01:02:03
rpi3-mm6108-spi|def|bcm2710,mm6108-spi|RPI RPI3-MM6108 (SPI)|eth0=b8:27:eb:01:02:03
rpi4-mm6108-sdio|def|bcm2711,mm6108-sdio|RPI RPI4-MM6108 (SDIO)|eth0=dc:a6:32:01:02:03
rpi4-mm6108-spi|def|bcm2711,mm6108-spi|RPI RPI4-MM6108 (SPI)|eth0=dc:a6:32:01:02:03
rpi4-mm6108-spi|usbeth|bcm2711,mm6108-spi|RPI RPI4-MM6108 (SPI)|eth0=dc:a6:32:01:02:03 eth1=00:e0:4c:01:02:03
rpi4-mm8108-usb|def|bcm2711,mm8108-usb|RPI RPI4-MM8108 (USB)|eth0=dc:a6:32:01:02:03
raven-mm8108-usb|def|bcm2711,raven|RPI RAVEN-MM8108 (USB)|eth0=dc:a6:32:01:02:03
raven-mm8108-usb|eth1|bcm2711,raven|RPI RAVEN-MM8108 (USB)|eth0=dc:a6:32:01:02:03 eth1=00:e0:4c:01:02:03
venice-mm8108-usb|gw73xx|gw,imx8mm-gw73xx-0x|Gateworks Venice GW73xx-0x i.MX8MM Development Kit|eth0=00:d0:12:01:02:03 eth1=00:d0:12:01:02:04
venice-mm8108-usb|gw75xx|gateworks,imx8mm-gw75xx-0x|Gateworks Venice GW75xx-0x i.MX8MM Development Kit|eth0=00:d0:12:01:02:03
venice-mm8108-usb|gw71xx|gw,imx8mm-gw71xx-0x|Gateworks Venice GW71xx-0x i.MX8MM Development Kit|eth0=00:d0:12:01:02:03
venice-mm8108-usb|gw74xx|gateworks,imx8mp-gw74xx|Gateworks Venice GW74xx i.MX8MP board|eth0=00:d0:12:01:02:03 eth1=00:d0:12:01:02:04 lan1=00:d0:12:01:02:05 lan2=00:d0:12:01:02:05 lan3=00:d0:12:01:02:05 lan4=00:d0:12:01:02:05
halowlink2-mm8108|def|morse,halowlink2|Morse Micro HaLowLink2|eth0=94:bb:ae:01:02:03 lan=94:bb:ae:01:02:03 wan=94:bb:ae:01:02:04 usblan=94:bb:ae:01:02:05
heltec_ht-hd01-v2-mm6108|def|heltec,ht-hd01-v2|Heltec HT-HD01 V2|eth0=18:fc:26:01:02:03
T
while IFS='|' read -r img var bn model devs; do
	for v in 19 110-build31; do
		SB=$W/sb/t6-$v-$img-$var; rm -rf "${SB:?}"
		$W/sbx/mk.sh $A/img/$v/$img/root $SB "$bn" "$model" > /dev/null || exit 1
		for d in $devs; do mkdir -p $SB/sys/class/net/${d%%=*}; echo "${d#*=}" > $SB/sys/class/net/${d%%=*}/address; done
		$W/sbx/run.sh $SB $SB/bin/config_generate > $SB/_log/config_generate.out 2>&1; rc=$?
		O=$W/t6/$v-$img-$var; mkdir -p $O
		cp $SB/etc/board.json $O/ 2>/dev/null; cp $SB/etc/config/network $SB/etc/config/system $O/ 2>/dev/null
		cp $SB/_log/config_generate.out $O/; [ -f $SB/_log/calls ] && cp $SB/_log/calls $O/calls.after-config_generate
		echo "$v $img $var: config_generate rc=$rc; stderr/stdout lines $(wc -l < $O/config_generate.out)"
	done
done < $W/t6/hw.tsv
