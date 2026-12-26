#!/bin/sh
# mksb.sh <image-root> <sandbox-dir>
# Copies the script parts of an image root into a sandbox and rewrites absolute paths
# (/lib/ /usr/ /var/ /etc/ /sys/ /tmp/ /proc/ /sbin/ /bin/) so that they point into the sandbox.
set -e
R=$1; SB=$2
[ -n "$SB" ] || exit 1
mkdir -p "$SB/root" "$SB/stubs" "$SB/log"
for d in lib/functions.sh lib/functions lib/netifd lib/wifi lib/config usr/share/libubox usr/share/hostap usr/share/ucode usr/share/schema usr/share/wifi_devices.json usr/share/iso3166.json sbin/wifi etc/hotplug.d/ieee80211 etc/board.d; do
  [ -e "$R/$d" ] || continue
  mkdir -p "$SB/root/$(dirname $d)"
  cp -a "$R/$d" "$SB/root/$(dirname $d)/"
done
mkdir -p "$SB/root/var/run" "$SB/root/tmp" "$SB/root/etc/config" "$SB/root/sys/class/ieee80211" "$SB/root/var/lock" "$SB/root/usr/sbin" "$SB/root/usr/bin" "$SB/root/bin" "$SB/root/proc"
chmod -R u+w "$SB/root"
find "$SB/root" -type f | while read -r f; do
  if grep -Iq . "$f" 2>/dev/null; then
    sed -E -i -e 's#(^|[^A-Za-z0-9_.$/{}*-])/(lib|usr|var|etc|sys|tmp|proc|sbin|bin)/#\1'"$SB/root"'/\2/#g' \
              -e 's#:-/(lib|usr|var|etc|sys|tmp|proc|sbin|bin)/#:-'"$SB/root"'/\1/#g' "$f"
  fi
done
echo "sandbox at $SB"
