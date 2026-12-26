#!/bin/sh
# Package-manager behaviour of the build-31 images AS BUILT: they still contain
# /etc/uci-defaults/15_openmanet_tag_distfeeds (bsp-common 1.0-r10), which prefixes every distfeeds line with "@openwrt ".
# Same sandbox method as rerun-pkgmgr-tests.sh. The sed expression is the one in the image script (lines 17-18).
W=$(cd "$(dirname "$0")/.." && pwd); . "$W/env.sh"; T=$W/apktest; PORT=$(cat "$T/port")
python3 -I -m http.server --bind 127.0.0.1 "$PORT" --directory "$T/www" >"$T/http.log" 2>&1 &
echo $! > "$T/http.pid"; trap 'kill "$(cat "$T/http.pid")" 2>/dev/null' EXIT; sleep 1
KEYS=$I110/rpi4-mm6108-sdio/root/etc/apk/keys
for pair in root-rom:root-tag-rom root:root-tag root-lower:root-tag-lower; do
  src=${pair%%:*}; dst=${pair##*:}
  rm -rf "${T:?}/$dst"; cp -a "$T/$src" "$T/$dst"
  sed -i -e '/^[[:space:]]*$/b' -e '/^[[:space:]]*[#@]/b' -e 's/^[[:space:]]*/@openwrt /' "$T/$dst/etc/apk/repositories.d/distfeeds.list"
done
f() { grep -v 'wget: exited\|opening from cache' | sed -e "s|http://127.0.0.1:[0-9]*/||g" -e "s|$W|\$W|g"; }
a() { r=$1; shift; echo "\$ apk [root=$r] $*"; "$HB/apk" --root "$T/$r" --keys-dir "$KEYS" --no-interactive "$@" 2>&1 | f | head -${LIM:-25}; }
x() { r=$1; shift; "$HB/apk" --root "$T/$r" --keys-dir "$KEYS" --no-interactive "$@" >/dev/null 2>&1; echo "exit=$?  (apk [root=$r] $*)"; }
{
echo "##### T-A. images as built, ROM state + tag script applied (OpenMANET repo not reachable)"
head -3 "$T/root-tag-rom/etc/apk/repositories.d/distfeeds.list" | f
a root-tag-rom update; x root-tag-rom update
a root-tag-rom upgrade --simulate; x root-tag-rom upgrade --simulate
a root-tag-rom upgrade --simulate --force-missing-repositories; x root-tag-rom upgrade --simulate --force-missing-repositories
a root-tag-rom add --simulate socat; x root-tag-rom add --simulate socat
a root-tag-rom add --simulate socat@openwrt; x root-tag-rom add --simulate socat@openwrt
a root-tag-rom add --simulate mavp2p; x root-tag-rom add --simulate mavp2p
echo; echo "##### T-B. as T-A, OpenMANET repo reachable (local copy of the 1.10 build's feed)"
a root-tag update; x root-tag update
a root-tag upgrade --simulate --force-missing-repositories; x root-tag upgrade --simulate --force-missing-repositories
echo "\$ apk [root=root-tag] upgrade --available --simulate --force-missing-repositories (count of change lines)"
"$HB/apk" --root "$T/root-tag" --keys-dir "$KEYS" --no-interactive upgrade --available --simulate --force-missing-repositories 2>&1 | f | grep -cE '^\( *[0-9]+/[0-9]+\)'
a root-tag add --simulate mavp2p; x root-tag add --simulate mavp2p
a root-tag add --simulate socat; x root-tag add --simulate socat
a root-tag add --simulate -u base-files
echo; echo "##### T-C. as T-B, installed netifd, wifi-scripts, iw-full given a lower version (V: line edited in a copy of the installed db)"
a root-tag-lower upgrade --simulate --force-missing-repositories
} > "$W/out/apk-tagged-tests.txt" 2>&1
echo done
