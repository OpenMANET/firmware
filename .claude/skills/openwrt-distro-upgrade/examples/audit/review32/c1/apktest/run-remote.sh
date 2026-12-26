#!/bin/bash
# usage: run-remote.sh <apk> <testdir>
APK=$1; T=$2
cd "$T" || exit 1
rm -rf "$T/root"; mkdir -p root/etc/apk/repositories.d root/var/cache/apk
echo noarch > root/etc/apk/arch
A="$APK --root $T/root --allow-untrusted --no-logfile --no-interactive"
show() { sed "s|$T|<T>|g"; }
echo "test:/$T/repo-a/packages.adb" > root/etc/apk/repositories.d/distfeeds.list
$A --usermode add --initdb 2>&1 | show | tail -2
$A update 2>&1 | show | tail -2
$A add demo 2>&1 | show | tail -2
echo "installed: $(cat root/usr/share/demo/file)"
echo "### case 1: three remote-type repos listed, one does not exist (like openmanet/morse/gateworks at downloads.openwrt.org)"
printf 'test:/%s\n' "$T/repo-a/packages.adb" "$T/repo-b/packages.adb" "$T/repo-missing/packages.adb" > root/etc/apk/repositories.d/distfeeds.list
$A update 2>&1 | show; echo "apk update rc=${PIPESTATUS[0]}"
$A upgrade 2>&1 | show; echo "apk upgrade rc=${PIPESTATUS[0]}"
$A upgrade demo 2>&1 | show; echo "apk upgrade demo rc=${PIPESTATUS[0]}"
echo "installed: $(cat root/usr/share/demo/file)"
$A add demo 2>&1 | show; echo "apk add demo rc=${PIPESTATUS[0]}"
$A add --upgrade demo 2>&1 | show; echo "apk add --upgrade demo rc=${PIPESTATUS[0]}"
echo "installed: $(cat root/usr/share/demo/file)"
echo "### case 2: back to r1, then the missing repo is not listed"
printf 'test:/%s\n' "$T/repo-a/packages.adb" > root/etc/apk/repositories.d/distfeeds.list
$A del demo 2>&1 | show | tail -1; $A update 2>&1 | show | tail -1; $A add demo 2>&1 | show | tail -1
echo "installed: $(cat root/usr/share/demo/file)"
printf 'test:/%s\n' "$T/repo-a/packages.adb" "$T/repo-b/packages.adb" > root/etc/apk/repositories.d/distfeeds.list
$A update 2>&1 | show; echo "apk update rc=${PIPESTATUS[0]}"
$A upgrade demo 2>&1 | show; echo "apk upgrade demo rc=${PIPESTATUS[0]}"
echo "installed: $(cat root/usr/share/demo/file)"
