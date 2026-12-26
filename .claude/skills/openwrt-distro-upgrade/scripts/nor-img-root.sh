#!/bin/bash
# usage: nor-img-root.sh <sysupgrade.bin> <dir> <fwtool> <unsquashfs> <firmware partition bytes>
# For a ramips NOR sysupgrade image (uImage kernel | squashfs | padjffs2 pad
# + deadc0de | fwtool metadata): strips the metadata from a copy, splits
# kernel and squashfs at the uImage data size, extracts the root into
# <dir>/root, and reports the erase blocks (64 KiB) the payload takes and the
# blocks left for rootfs_data in the firmware partition.
img=$1; d=$2; fwt=$3; uns=$4; part=$5
# <dir> is replaced. Refuse a non-empty directory this script did not make.
if [ -e "$d" ] && [ -n "$(ls -A "$d" 2>/dev/null)" ] && [ ! -e "$d/.img-root" ]; then
	echo "refusing to replace $d: it is not empty and was not made by this script" >&2; exit 3
fi
rm -rf "${d:?}"; mkdir -p "$d"; : > "$d/.img-root"
cp "$img" "$d/img.bin"
"$fwt" -q -t -i "$d/meta.json" "$d/img.bin"; echo "fwtool -t -i rc=$?"
size=$(stat -c%s "$d/img.bin")
ksz=$(( $(od -An -tu4 --endian=big -j12 -N4 "$d/img.bin") + 64 ))
magic=$(od -An -tx1 -j"$ksz" -N4 "$d/img.bin" | tr -d ' ')
tail4=$(tail -c4 "$d/img.bin" | od -An -tx1 | tr -d ' ')
head -c "$ksz" "$d/img.bin" > "$d/img.kernel"
tail -c +"$((ksz+1))" "$d/img.bin" > "$d/img.sqfs"
used=$(od -An -tu8 -j40 -N8 "$d/img.sqfs" | tr -d ' ')
echo "payload $size B; uImage $ksz B; magic at uImage end: $magic (68737173 = hsqs); squashfs bytes_used $used; last 4 bytes $tail4 (deadc0de expected)"
blocks_part=$((part / 65536))
if [ "$tail4" = deadc0de ] && [ $(((size - 4) % 65536)) -eq 0 ]; then
	b=$(((size - 4) / 65536))
	echo "erase blocks: partition $blocks_part, payload $b, rootfs_data $((blocks_part - b)); squashfs ends $((ksz + used)) B, $(( b * 65536 - ksz - used )) B before the boundary"
else
	echo "UNEXPECTED payload layout"
fi
"$uns" -d "$d/root" -no-xattrs "$d/img.sqfs" > "$d/unsquashfs.log" 2>&1
rc=$?
other=$(grep -iE 'error|fail|could not|cannot' "$d/unsquashfs.log" | grep -vc "/dev/console, because you're not superuser")
echo "unsquashfs rc=$rc, errors other than /dev/console: $other"
[ "$other" -eq 0 ] && [ "$rc" -le 2 ]
