#!/bin/bash
# usage: t5_downgrade.sh
# Runs the 1.10 image's own fwtool_check_image in a sandbox for every 1.10 image, against the 1.9 image
# of the same name ("old") and the 1.10 image itself ("new"), for device compat 1.0, 1.1, unset, SAVE_CONFIG 1 and 0.
# compares the partition maps the way 1.9 platform_check_image does (bcm27xx).
. "$(dirname "$0")/env.sh"
mkdir -p $W/t5
out=$W/t5/downgrade.txt; : > $out
while IFS='|' read -r img var bn model devs; do
	SB=$W/sb/t5-110-$img; 
	[ -d $SB ] || $W/sbx/mk.sh $I110/$img/root $SB "$bn" "$model" > /dev/null
	echo "$bn" > $SB/tmp/sysinfo/board_name
	new=$(ls $S/build31/out/*/bin/targets/*/openmanet-1.10.0-$img-squashfs-sysupgrade.*)
	old=$(ls $S/b19/out/*/bin/targets/*/openmanet-1.9.0-$img-squashfs-sysupgrade.*)
	for compat in 1.0 1.1 unset; do
		printf '\nconfig system\n\toption hostname x\n' > $SB/etc/config/system
		[ $compat = unset ] || printf "\toption compat_version '%s'\n" $compat >> $SB/etc/config/system
		for target in new old; do
			for save in 1 0; do
				f=$new; [ $target = old ] && f=$old
				cat > $SB/_t5.sh <<T
. $SB/lib/functions.sh
. $SB/lib/functions/system.sh
. $SB/usr/share/libubox/jshn.sh
export VERBOSE=1 SAVE_CONFIG=$save FORCE=0 IGNORE_MINOR_COMPAT=0
. $SB/lib/upgrade/common.sh
. $SB/lib/upgrade/fwtool.sh
REQUIRE_IMAGE_METADATA=1
fwtool_check_image "$f"
echo "rc=\$?"
T
				res=$($W/sbx/run.sh $SB $SB/_t5.sh 2>&1 | sed 's/^[A-Z][a-z][a-z] [A-Z][a-z][a-z] .* upgrade: //' | tr '\n' ' ')
				echo "$img | board=$bn | device compat=$compat | image=$target($(basename $f | cut -d- -f2)) | SAVE_CONFIG=$save | $res" >> $out
			done
		done
	done
done < <(awk -F'|' '!s[$1 $3]++' $W/t6/hw.tsv)
wc -l $out
