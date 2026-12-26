#!/bin/sh
# Unpacks the upstream sources cited in report.md into $W/srcs (about 100 MB). Delete $W/srcs afterwards.
W=$(cd "$(dirname "$0")/.." && pwd); . "$W/env.sh"; D19=/home/corey/firmware/dl; D110=/home/corey/dl-25.12; X=$W/srcs; mkdir -p "$X"
un() { d=$X/$1; rm -rf "${X:?}/$1"; mkdir -p "$d"; case $2 in *.zst) zstd -dc "$2" | tar -x -C "$d" --strip-components=1;; *) tar -xf "$2" -C "$d" --strip-components=1;; esac; }
un apk-3.0.5 $D110/apk-3.0.5.tar.zst
for p in $(ls $A/src/fw110/package/system/apk/patches | sort); do (cd $X/apk-3.0.5 && patch -p1 -s < $A/src/fw110/package/system/apk/patches/$p); done
un opkg "$(ls $D19/opkg-2024.10.16~38eccbb1*.tar.* | head -1)"
un gpsd-3.25 $D19/gpsd-3.25.tar.xz; un gpsd-3.26.1 $D110/gpsd-3.26.1.tar.xz
un avahi08 $D19/avahi-0.8.tar.gz; un avahi09 $D110/avahi-0.9-rc5.tar.gz
un iw-6.9 $D19/iw-6.9.tar.xz; un iw-6.17 $D110/iw-6.17.tar.xz
echo "unpacked into $X"
# netifd of the 1.9 image (wireless.c: keys of "network.wireless status") and openmanetd (external commands, ubus calls)
mkdir -p "$W/srcs/netifd19" "$W/srcs/omd"
tar --zstd -xf "/home/corey/firmware/dl/netifd-2025.05.23~7901e66c.tar.zst" -C "$W/srcs/netifd19" --wildcards '*/wireless.c'
tar --zstd -xf "/home/corey/dl-25.12/openmanetd-2026.12.20~0ef9c17a.tar.zst" -C "$W/srcs/omd"
