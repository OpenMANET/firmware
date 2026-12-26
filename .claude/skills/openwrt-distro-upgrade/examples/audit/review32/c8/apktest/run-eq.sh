#!/bin/bash
# usage: run-eq.sh <apk> <testdir> -- same package name in OpenMANET's and upstream's repo
APK=$1; T=$2; cd "$T" || exit 1
show() { sed "s|$T|<T>|g"; }
fresh() { rm -rf "$T/root"; mkdir -p root/etc/apk/repositories.d root/var/cache/apk; echo noarch > root/etc/apk/arch; $A --usermode add --initdb >/dev/null 2>&1; }
A="$APK --root $T/root --allow-untrusted --no-logfile --no-interactive"
repos() { : > root/etc/apk/repositories.d/distfeeds.list; for r in "$@"; do echo "test:/$T/$r/packages.adb" >> root/etc/apk/repositories.d/distfeeds.list; done; $A update >/dev/null 2>&1; }
what() { echo "   installed: $($A list --installed 2>/dev/null | grep -o '^demo[^ ]*') content=$(cat root/usr/share/demo/file 2>/dev/null)"; }
echo "### 1 equal versions (before b0c4369): OpenMANET r1 installed, upstream r1 offered"
fresh; repos om-r1; $A add demo >/dev/null 2>&1; what; repos up-r1; $A upgrade 2>&1 | show | tail -1; what
echo "### 2 equal versions, fresh install with both repos listed (OpenMANET first / upstream first)"
fresh; repos om-r1 up-r1; $A add demo 2>&1 | show | tail -1; what
fresh; repos up-r1 om-r1; $A add demo 2>&1 | show | tail -1; what
echo "### 3 OpenMANET r2 above upstream r1 (after b0c4369), fresh install, upstream listed first"
fresh; repos up-r1 om-r2; $A add demo 2>&1 | show | tail -1; what
echo "### 4 OpenMANET r2 installed, only upstream r1 offered"
fresh; repos om-r2; $A add demo >/dev/null 2>&1; repos up-r1; $A upgrade 2>&1 | show | tail -1; what
echo "### 5 (1.9 avahi case) OpenMANET r1 installed, upstream r2 offered"
fresh; repos om-r1; $A add demo >/dev/null 2>&1; repos om-r2; $A upgrade 2>&1 | show | tail -2; what
