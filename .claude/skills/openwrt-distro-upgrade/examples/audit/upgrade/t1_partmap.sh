#!/bin/bash
# usage: t1_partmap.sh
# Runs the 1.9 image's own get_partitions (/lib/upgrade/common.sh) in the sandbox on the boot sector
# of the 1.9 disk image ("bootdisk": what a device installed from the 1.9 image has) and of the 1.10
# disk image ("image"), then the same grep the 1.9 bcm27xx platform_check_image / platform_do_upgrade use.
. "$(dirname "$0")/env.sh"
out=$W/t1/partmap.txt; : > $out
for img in rpi3-mm6108-sdio rpi3-mm6108-spi rpi4-mm6108-sdio rpi4-mm6108-spi rpi4-mm8108-usb raven-mm8108-usb venice-mm8108-usb; do
	SB=$W/sb/t1-19-$img
	new=$(ls $S/build31/out/*/bin/targets/*/openmanet-1.10.0-$img-squashfs-sysupgrade.img.gz)
	old=$(ls $S/b19/out/*/bin/targets/*/openmanet-1.9.0-$img-squashfs-sysupgrade.img.gz)
	mkdir -p $SB/tmp
	zcat "$old" 2>/dev/null | dd of=$SB/tmp/disk19.bs count=1 bs=512b 2>/dev/null
	zcat "$new" 2>/dev/null | dd of=$SB/tmp/image.bs count=1 bs=512b 2>/dev/null
	cat > $SB/_pm.sh <<T
. $SB/lib/functions.sh
. $SB/lib/upgrade/common.sh
get_partitions $SB/tmp/disk19.bs bootdisk
get_partitions $SB/tmp/image.bs image
echo "partmap.bootdisk:"; cat $SB/tmp/partmap.bootdisk
echo "partmap.image:"; cat $SB/tmp/partmap.image
diff="\$(grep -F -x -v -f $SB/tmp/partmap.bootdisk $SB/tmp/partmap.image)"
echo "diff=[\$diff]"
T
	echo "== $img" >> $out
	$W/sbx/run.sh $SB $SB/_pm.sh >> $out 2>&1
done
cat $out
