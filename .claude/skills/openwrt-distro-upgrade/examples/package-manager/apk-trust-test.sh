#!/bin/sh
# apk trust and repo-file test. Usage: apk-trust-test.sh <host apk> <dir of built .apk files> <arch>
# Makes a throwaway test key (never printed), signs an index of the given
# packages, and checks how a root sees it. Not a production key.
APK=$1; PKGS=$2; ARCH=$3
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/keys" "$T/repo"
openssl ecparam -name prime256v1 -genkey -noout -out "$T/keys/priv.pem" 2>/dev/null
openssl ec -in "$T/keys/priv.pem" -pubout -out "$T/keys/pub.pem" 2>/dev/null
cp "$PKGS"/*.apk "$T/repo/"
(cd "$T/repo" && $APK mkndx --allow-untrusted --sign "$T/keys/priv.pem" -o packages.adb *.apk)
R=$T/root; mkdir -p "$R/etc/apk/keys" "$R/etc/apk/repositories.d"; echo "$ARCH" > "$R/etc/apk/arch"
$APK --usermode --root "$R" add --initdb --no-scripts --no-cache --repositories-file /dev/null >/dev/null
cp "$T/keys/pub.pem" "$R/etc/apk/keys/openmanet-packages.pem"
printf '# add your custom package feeds here\n#\n# http://www.example.com/path/to/files/packages.adb\nfile://%s/repo/packages.adb\n' "$T" > "$R/etc/apk/repositories.d/customfeeds.list"
u() { $APK --root "$R" --no-cache update 2>&1 | sed "s|$T|<tmp>|g" | tail -2; }
echo "== 1. key named openmanet-packages.pem, repo line in customfeeds.list"; u
echo "== 1b. fetch a package listed in the signed index"; $APK --root "$R" --no-cache fetch -o "$T" bsp-common 2>&1 | tail -1
mv "$R/etc/apk/keys/openmanet-packages.pem" "$T/k.pem"
echo "== 2. no key"; u
mkdir -p "$R/lib/apk/keys"; cp "$T/k.pem" "$R/lib/apk/keys/openmanet-packages.pem"
echo "== 3. key only in /lib/apk/keys"; u
rm -rf "$R/lib/apk/keys"; mv "$T/k.pem" "$R/etc/apk/keys/openmanet-packages.pem"
mv "$R/etc/apk/repositories.d/customfeeds.list" "$T/cf"; grep -v '^#' "$T/cf" > "$R/etc/apk/repositories.d/openmanet.conf"
echo "== 4. repo line only in a .conf file"; u
rm "$R/etc/apk/repositories.d/openmanet.conf"; mv "$T/cf" "$R/etc/apk/repositories.d/customfeeds.list"
echo "file://$T/repo/missing/packages.adb" > "$R/etc/apk/repositories.d/distfeeds.list"
echo "== 5. a missing repo next to the good one"; $APK --root "$R" --no-cache update 2>&1 | sed "s|$T|<tmp>|g"
