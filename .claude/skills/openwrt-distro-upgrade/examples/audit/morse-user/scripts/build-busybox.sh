#!/bin/bash
# Build a host busybox with the OpenWrt applet/ash configuration of one side.
# usage: build-busybox.sh 19|110
set -e
. "$(dirname "$0")/../env.sh"
V=$1
case $V in 19) VER=1.36.1; CFG=$B19/ekh-bcm2711/config; DL=/home/corey/firmware/dl;; 110) VER=1.37.0; CFG=$B110/ekh-bcm2711/config; DL=/home/corey/dl-25.12;; esac
D=$W/hb/bb$V
rm -rf "${D:?}"; mkdir -p $D; cd $D
tar -xjf $DL/busybox-$VER.tar.bz2
cd busybox-$VER
for p in $(ls $SRC/fw$V/package/utils/busybox/patches/*.patch | sort); do patch -p1 -s < $p || { echo "patch failed $p"; exit 1; }; done
# same transformation as package/utils/busybox/Makefile (BUSYBOX_SYM=DEFAULT)
grep 'CONFIG_BUSYBOX_DEFAULT_' $CFG | sed -e 's,\(# \)\?CONFIG_BUSYBOX_DEFAULT_\(.*\),\1CONFIG_\2,g' > .config
# harness deviations (documented): PATH lookup must win so stubs are used; no cross prefix
sed -i 's/^CONFIG_FEATURE_PREFER_APPLETS=y/# CONFIG_FEATURE_PREFER_APPLETS is not set/; s/^CONFIG_CROSS_COMPILER_PREFIX=.*/CONFIG_CROSS_COMPILER_PREFIX=""/; s/^CONFIG_SYSROOT=.*/CONFIG_SYSROOT=""/; s/^CONFIG_EXTRA_CFLAGS=.*/CONFIG_EXTRA_CFLAGS=""/; s/^CONFIG_EXTRA_LDFLAGS=.*/CONFIG_EXTRA_LDFLAGS=""/; s/^CONFIG_EXTRA_LDLIBS=.*/CONFIG_EXTRA_LDLIBS=""/' .config
yes n | make oldconfig > oldconfig.log 2>&1 || true
make -j8 busybox > make.log 2>&1 || { tail -n 30 make.log; exit 1; }
./busybox | head -1
grep -E 'CONFIG_ASH[_=]|CONFIG_FEATURE_PREFER_APPLETS|CONFIG_FEATURE_SH_STANDALONE|CONFIG_AWK|CONFIG_BC|CONFIG_HEXDUMP|CONFIG_XARGS|CONFIG_MD5SUM|CONFIG_MKTEMP|CONFIG_CMP|CONFIG_READLINK' .config
