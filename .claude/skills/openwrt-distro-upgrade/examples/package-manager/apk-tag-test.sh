#!/bin/sh
# apk repository tag test. Usage: apk-tag-test.sh <host apk>
# Two repos hold a package of the same name; the "upstream" one has the higher
# version. Throwaway test keys only.
APK=$1
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/f/usr/share/t" "$T/om" "$T/up" "$T/k"; echo x > "$T/f/usr/share/t/x"
mk() { $APK mkpkg -I name:$2 -I version:$3 -I arch:noarch -I description:t -I license:MIT -I origin:$2 ${4:+-I depends:$4} -F "$T/f" -o "$T/$1/$2-$3.apk"; }
mk om netifd-test '2026.02.26~cbb83a18-r2'; mk om om-extra 1.0-r1
mk up netifd-test '2026.02.26~cbb83a18-r3'; mk up upstream-only 1.0-r1
mk up upstream-lib 1.0-r1; mk up upstream-app 1.0-r1 upstream-lib
for r in om up; do
  openssl ecparam -name prime256v1 -genkey -noout -out "$T/k/$r.key" 2>/dev/null
  openssl ec -in "$T/k/$r.key" -pubout -out "$T/k/$r.pem" 2>/dev/null
  (cd "$T/$r" && $APK mkndx --allow-untrusted --sign "$T/k/$r.key" -o packages.adb *.apk >/dev/null)
done
R=$T/root; mkdir -p "$R/etc/apk/keys" "$R/etc/apk/repositories.d"; echo x86_64 > "$R/etc/apk/arch"
cp "$T/k/om.pem" "$R/etc/apk/keys/openmanet-packages.pem"; cp "$T/k/up.pem" "$R/etc/apk/keys/openwrt-test.pem"
$APK --usermode --root "$R" add --initdb --no-scripts --no-cache --repositories-file /dev/null >/dev/null
echo "file://$T/om/packages.adb" > "$R/etc/apk/repositories.d/customfeeds.list"
A() { $APK --root "$R" --no-cache --no-scripts "$@" 2>&1 | tail -4; }
echo "== image: patched netifd-test installed from the OpenMANET repo"; A add netifd-test
echo "file://$T/up/packages.adb" > "$R/etc/apk/repositories.d/distfeeds.list"
echo "== S1. upstream repo untagged: apk upgrade"; A upgrade --simulate
echo "@openwrt file://$T/up/packages.adb" > "$R/etc/apk/repositories.d/distfeeds.list"
echo "== S2. upstream repo tagged @openwrt: apk upgrade"; A upgrade --simulate
echo "== S2b. apk add upstream-only"; A add --simulate upstream-only
echo "== S2c. apk add upstream-only@openwrt"; A add --simulate upstream-only@openwrt
echo "== S2d. apk add om-extra"; A add --simulate om-extra
echo "== S2e. apk add upstream-app@openwrt (dependency only upstream)"; A add --simulate upstream-app@openwrt
