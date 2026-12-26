#!/bin/sh
# usage: fwcheck.sh <root of the RUNNING system (1.9)> <metadata json of the image to flash> <device board_name> <device compat_version or ""> <SAVE_CONFIG 0|1>
# Runs fwtool_check_image() of the running system's /lib/upgrade/fwtool.sh in a sandbox:
# paths under /tmp and /usr/share are redirected into the sandbox, fwtool and uci are stubs.
ROOT=$1; META=$2; BOARD=$3; DEVCOMPAT=$4; SAVE_CONFIG=$5
HERE=$(cd "$(dirname "$0")" && pwd); . "$HERE/../env.sh"
SB=$(mktemp -d "$HERE/sb.XXXXXX"); mkdir -p "$SB/bin"
cp "$ROOT/lib/upgrade/fwtool.sh" "$SB/fwtool.sh"; cp "$ROOT/usr/share/libubox/jshn.sh" "$SB/jshn.sh"
sed -i "s#/tmp/sysupgrade.meta#$SB/sysupgrade.meta#g; s#/tmp/sysinfo/board_name#$SB/board_name#g; s#/tmp/sysinfo/oem_name#$SB/oem_name#g; s#/usr/share/libubox/jshn.sh#$SB/jshn.sh#g" "$SB/fwtool.sh"
grep -n '/tmp/\|/usr/\|/etc/' "$SB/fwtool.sh" | grep -v "$SB" | grep -v 'ucert\|opkg/keys\|apk/keys' && { echo "UNREDIRECTED PATH"; exit 9; }
printf '%s\n' "$BOARD" > "$SB/board_name"
ln -s "$S/hostuci/b-ubox/jshn" "$SB/bin/jshn"
cat > "$SB/run.sh" <<EOT
PATH=$SB/bin:/usr/bin:/bin
fwtool() { cp "$META" "$SB/sysupgrade.meta"; }
uci() { [ -n "$DEVCOMPAT" ] && echo "$DEVCOMPAT"; }
v() { echo "   msg: \$*"; }
REQUIRE_IMAGE_METADATA=1; FORCE=0; SAVE_CONFIG=$SAVE_CONFIG; IGNORE_MINOR_COMPAT=0
. $SB/fwtool.sh
fwtool_check_image dummy.img
echo "   fwtool_check_image rc=\$?"
EOT
/usr/bin/busybox ash "$SB/run.sh"
rm -rf "${SB:?}"
