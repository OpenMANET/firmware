#!/bin/bash
# Extract the squashfs root of a sysupgrade .img.gz (MBR disk image) into <dir>/root.
# usage: img-root.sh <img.gz> <dir> <unsquashfs>
set -u
img=$1; d=$2; uns=$3
# <dir> is replaced. Refuse a non-empty directory this script did not make.
if [ -e "$d" ] && [ -n "$(ls -A "$d" 2>/dev/null)" ] && [ ! -e "$d/.img-root" ]; then
	echo "refusing to replace $d: it is not empty and was not made by this script" >&2; exit 3
fi
rm -rf "${d:?}"; mkdir -p "$d"; : > "$d/.img-root"
zcat "$img" > "$d/disk.img" 2>/dev/null
off=$(python3 -I - "$d/disk.img" <<'PY'
import struct, sys
f = open(sys.argv[1], 'rb'); m = f.read(512)
for i in range(4):
    e = m[446+16*i:462+16*i]; s, n = struct.unpack('<II', e[8:16])
    if n:
        f.seek(s*512)
        if f.read(4) == b'hsqs': print(s); break
PY
)
[ -n "$off" ] || { echo "no squashfs in $img" >&2; exit 1; }
dd if="$d/disk.img" of="$d/root.sqfs" bs=512 skip="$off" status=none
rm -f "${d:?}/disk.img"
"$uns" -d "$d/root" -no-xattrs "$d/root.sqfs" > "$d/unsquashfs.log" 2>&1
rc=$?
# As a normal user unsquashfs cannot create /dev/console and exits 2. Any
# other error line means the extraction is incomplete.
other=$(grep -iE 'error|fail|could not|cannot' "$d/unsquashfs.log" | grep -vc "/dev/console, because you're not superuser")
name=$(basename "$img")
echo "$name: squashfs at $off, unsquashfs rc=$rc, errors other than /dev/console: $other"
rm -f "${d:?}/root.sqfs"
[ "$other" -eq 0 ] && [ "$rc" -le 2 ]
