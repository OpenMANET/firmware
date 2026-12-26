#!/bin/sh
# Re-runs the package-manager tests of the pkgfeed audit. Writes out/apk-tests.txt and out/opkg-tests.txt.
# Uses only: host apk (build tree staging_dir), host opkg (1.9 build tree), a local web server on 127.0.0.1
# serving copies of the upstream indexes and of the two builds' own feeds. Nothing is installed (--simulate / --noaction).
W=$(cd "$(dirname "$0")/.." && pwd); . "$W/env.sh"; T=$W/apktest; PORT=$(cat "$T/port")
python3 -I -m http.server --bind 127.0.0.1 "$PORT" --directory "$T/www" >"$T/http.log" 2>&1 &
echo $! > "$T/http.pid"; trap 'kill "$(cat "$T/http.pid")" 2>/dev/null' EXIT; sleep 1
KEYS=$I110/rpi4-mm6108-sdio/root/etc/apk/keys
f() { grep -v 'wget: exited\|opening from cache' | sed -e "s|http://127.0.0.1:[0-9]*/||g" -e "s|$W|\$W|g"; }
a() { r=$1; shift; echo "\$ apk [root=$r] $*"; "$HB/apk" --root "$T/$r" --keys-dir "$KEYS" --no-interactive "$@" 2>&1 | f | head -${LIM:-25}; }
x() { r=$1; shift; "$HB/apk" --root "$T/$r" --keys-dir "$KEYS" --no-interactive "$@" >/dev/null 2>&1; echo "exit=$?  (apk [root=$r] $*)"; }
{
echo "##### A. ROM state (customfeeds.list has no repository line; OpenMANET 25.12 repo is 404 today)"
a root-rom update; x root-rom update
a root-rom upgrade --simulate; x root-rom upgrade --simulate
a root-rom upgrade --simulate netifd; x root-rom upgrade --simulate netifd
a root-rom fetch --simulate --url alfred avahi-dbus-daemon batctl-full gpsd tailscale
a root-rom add --simulate mavp2p; x root-rom add --simulate mavp2p
a root-rom add --simulate socat; x root-rom add --simulate socat
echo; echo "##### B. after 15_openmanet_custom_feeds, OpenMANET repo reachable (local copy of the 1.10 build's feed)"
grep '^http' "$T/root/etc/apk/repositories.d/customfeeds.list" | f
a root update; x root update
a root upgrade --simulate; x root upgrade --simulate
a root upgrade --simulate --force-missing-repositories; x root upgrade --simulate --force-missing-repositories
echo "\$ apk [root=root] upgrade --available --simulate --force-missing-repositories  (summary)"
"$HB/apk" --root "$T/root" --keys-dir "$KEYS" --no-interactive upgrade --available --simulate --force-missing-repositories 2>&1 | f > "$W/out/apk-upgrade-available.txt"
echo "  changes: $(grep -cE "^\( *[0-9]+/[0-9]+\)" "$W/out/apk-upgrade-available.txt")  downgrading: $(grep -c ' Downgrading ' "$W/out/apk-upgrade-available.txt")  replacing: $(grep -c ' Replacing ' "$W/out/apk-upgrade-available.txt")  installing: $(grep -c ' Installing ' "$W/out/apk-upgrade-available.txt")  (full list: out/apk-upgrade-available.txt)"
grep -E ' (netifd|wifi-scripts|hostapd-common|wpad-openssl|iw-full|luci-base|rpcd|uhttpd) ' "$W/out/apk-upgrade-available.txt"
LIM=30 a root add --simulate -v mavp2p
a root add --simulate python3-aiosignal
a root fetch --simulate --url alfred avahi-dbus-daemon gpsd iwinfo python3-aiosignal tailscale
a root add --simulate base-files; a root add --simulate -u base-files
a root policy base-files gpsd luci-base
echo; echo "##### C. same as B, but installed netifd, wifi-scripts, iw-full given a lower version (V: line edited in a copy of the installed db)"
a root-lower upgrade --simulate; a root-lower upgrade --simulate --force-missing-repositories
echo; echo "##### D. negative control: no trusted key"
echo "\$ apk [root=root-nk, empty keys dir] update"; "$HB/apk" --root "$T/root-nk" --keys-dir "$T/emptykeys" --no-interactive update 2>&1 | f | head -14
} > "$W/out/apk-tests.txt" 2>&1
o() { echo "\$ opkg $*"; sh "$T/opkg.sh" "$@" 2>&1 | f | head -${LIM:-14}; }
{
echo "##### 1.9 baseline: host opkg 38eccbb1, package status of the 1.9 rpi4-mm6108-sdio image, feeds as written by the 1.9 uci-default"
o update; sh "$T/opkg.sh" update >/dev/null 2>&1; echo "exit=$?"
echo "\$ opkg list-upgradable | wc -l"; sh "$T/opkg.sh" list-upgradable 2>/dev/null | grep -c ' - '
sh "$T/opkg.sh" list-upgradable 2>/dev/null | grep -E '^(base-files|netifd|avahi-dbus-daemon|collectd|rpcd|uhttpd|busybox) '
o upgrade; sh "$T/opkg.sh" upgrade >/dev/null 2>&1; echo "exit=$?"
LIM=4 o --noaction install base-files
LIM=8 o --noaction upgrade base-files avahi-dbus-daemon collectd
LIM=4 o --noaction install mavp2p
LIM=4 o --noaction install socat
} > "$W/out/opkg-tests.txt" 2>&1
echo done
