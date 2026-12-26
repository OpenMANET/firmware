#!/bin/bash
# usage: unpack-all.sh <ver label> <build out dir>   e.g. unpack-all.sh 19 $S/b19/out
# Fresh unpack of every sysupgrade image under <out>/<board>/bin/targets into
# $S/a32/img/<ver>/<image name>/{root,boot,...}; logs to unpack.log there.
set -u
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
H=$S/step20/tree/staging_dir/host/bin; A=$S/a32; v=$1; O=$2
for img in $(find "$O" -path '*bin/targets*' \( -name '*sysupgrade.img.gz' -o -name '*sysupgrade.bin' \) | sort); do
	n=$(basename "$img"); n=${n%%-squashfs*}; n=${n#openmanet-*.*.*-}
	D=$A/img/$v/$n; [ -e "$D" ] && { echo "exists $D"; continue; }
	mkdir -p "$D"; L=$D/unpack.log; echo "image $img sha256 $(sha256sum "$img" | cut -d' ' -f1)" > "$L"
	case $img in
	*.img.gz)
		python3 -I $A/tools/unpack-disk.py "$img" "$D/parts" >> "$L" 2>&1
		for p in "$D"/parts/p*.img; do
			k=$(grep "^$(basename "$p" .img) " "$L" | sed 's/.*kind //')
			case $k in
			squashfs) "$H/unsquashfs4" -d "$D/root" -no-xattrs "$p" > "$D/unsquashfs.log" 2>&1; echo "unsquashfs rc=$? other errors: $(grep -iE 'error|fail|could not|cannot' "$D/unsquashfs.log" | grep -vc "/dev/console, because you're not superuser")" >> "$L";;
			fat) mkdir -p "$D/boot"; "$H/mcopy" -s -n -i "$p" '::*' "$D/boot/" >> "$L" 2>&1; echo "mcopy rc=$?" >> "$L";;
			ext) mkdir -p "$D/boot"; /usr/sbin/debugfs -R "rdump / $D/boot" "$p" >> "$L" 2>&1; echo "debugfs rdump rc=$?" >> "$L";;
			esac
		done
		rm -f "$D"/parts/p*.img; rmdir "$D/parts" 2>/dev/null;;
	*.bin)
		case $n in *ht-hd01-v2*) part=33226752;; *halowlink2*) part=32899072;; *) part=0;; esac
		"$S/build23/tools/nor-img-root.sh" "$img" "$D/nor" "$H/fwtool" "$H/unsquashfs4" "$part" >> "$L" 2>&1
		mv "$D/nor/root" "$D/root"; mkdir -p "$D/boot"; mv "$D/nor/img.kernel" "$D/boot/uImage"; mv "$D/nor/meta.json" "$D/boot/fwtool-meta.json" 2>/dev/null
		rm -f "$D/nor/img.bin" "$D/nor/img.sqfs";;
	esac
	echo "$v $n: root files $(find "$D/root" | wc -l), boot files $(find "$D/boot" 2>/dev/null | wc -l)"
done
