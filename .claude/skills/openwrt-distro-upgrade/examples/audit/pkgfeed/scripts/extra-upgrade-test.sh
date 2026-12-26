#!/bin/sh
# What "apk upgrade <pkg>" / "apk add -u <pkg>" select once the three dead feed lines no longer block (--force-missing-repositories).
# Same sandbox as rerun-pkgmgr-tests.sh (run that first: it creates nothing new, the roots already exist).
W=$(cd "$(dirname "$0")/.." && pwd); . "$W/env.sh"; T=$W/apktest; PORT=$(cat "$T/port")
python3 -I -m http.server --bind 127.0.0.1 "$PORT" --directory "$T/www" >"$T/http.log" 2>&1 &
echo $! > "$T/http.pid"; trap 'kill "$(cat "$T/http.pid")" 2>/dev/null' EXIT; sleep 1
KEYS=$I110/rpi4-mm6108-sdio/root/etc/apk/keys
run() { r=$1; shift; echo "\$ apk [root=$r] $*"; "$HB/apk" --root "$T/$r" --keys-dir "$KEYS" --no-interactive "$@" > "$T/run.out" 2>&1; rc=$?
  grep -v 'wget: exited\|opening from cache' "$T/run.out" | sed -e "s|http://127.0.0.1:[0-9]*/||g" | head -8; echo "exit=$rc"; rm -f "$T/run.out"; }
{
echo "##### E. single-package upgrades with the dead lines overridden"
run root upgrade --simulate --force-missing-repositories base-files
run root upgrade --simulate --force-missing-repositories netifd
run root upgrade --simulate --force-missing-repositories gpsd avahi-dbus-daemon tailscale
run root-lower upgrade --simulate --force-missing-repositories netifd
run root-lower add --simulate -u netifd
run root-lower upgrade --simulate netifd
echo "world pins:"; grep -n '^base-files\|^kernel=\|^libc=' "$T/root/etc/apk/world"
} > "$W/out/apk-extra-tests.txt" 2>&1
echo done
