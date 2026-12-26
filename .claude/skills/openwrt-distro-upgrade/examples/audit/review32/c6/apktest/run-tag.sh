#!/bin/bash
# usage: run-tag.sh <apk> <testdir>  -- does apk take a dependency from a tagged feed?
APK=$1; T=$2; cd "$T" || exit 1
show() { sed "s|$T|<T>|g"; }
for mode in tagged untagged; do
  rm -rf "$T/root"; mkdir -p root/etc/apk/repositories.d root/var/cache/apk; echo noarch > root/etc/apk/arch
  A="$APK --root $T/root --allow-untrusted --no-logfile --no-interactive"
  $A --usermode add --initdb >/dev/null 2>&1
  echo "test:/$T/own/packages.adb" > root/etc/apk/repositories.d/customfeeds.list
  if [ $mode = tagged ]; then echo "@openwrt test:/$T/up/packages.adb" > root/etc/apk/repositories.d/distfeeds.list
  else echo "test:/$T/up/packages.adb" > root/etc/apk/repositories.d/distfeeds.list; fi
  echo "### upstream feed $mode"
  $A update 2>&1 | show | tail -1
  $A add app 2>&1 | show; echo "apk add app rc=${PIPESTATUS[0]}"
done
