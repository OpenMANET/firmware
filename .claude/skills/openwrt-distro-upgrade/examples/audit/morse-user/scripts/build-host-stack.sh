#!/bin/bash
# Build host copies of libubox/uci/ubus/udebug/netifd (DUMMY_MODE) for both sides.
# usage: build-host-stack.sh 19|110
set -e
. "$(dirname "$0")/../env.sh"
V=$1
SRCD=$W/hb/src$V
P=$W/hb/host$V
CM=$T110/staging_dir/host/bin/cmake
HOSTSTG=$T110/staging_dir/host
export PKG_CONFIG_PATH=$HOSTSTG/lib/pkgconfig
mkdir -p $P
bld() { # name target-or-empty extra-cmake-args...
  local name=$1; shift
  local src=$(ls -d $SRCD/$name-* | head -1)
  local b=$W/hb/b$V-$name; [ "$name" = netifd ] && b=$src
  mkdir -p $b
  ( cd $b && $CM $src -DCMAKE_INSTALL_PREFIX=$P -DCMAKE_PREFIX_PATH="$P;$HOSTSTG" -DCMAKE_INSTALL_RPATH=$P/lib -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON -DPKG_CONFIG_EXECUTABLE=/usr/bin/pkg-config -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_C_FLAGS="-I$P/include -I$HOSTSTG/include -Wno-error" -DCMAKE_EXE_LINKER_FLAGS="-L$P/lib -L$HOSTSTG/lib" -DCMAKE_SHARED_LINKER_FLAGS="-L$P/lib -L$HOSTSTG/lib" -DCMAKE_MODULE_LINKER_FLAGS="-L$P/lib -L$HOSTSTG/lib" "$@" > cmake.log 2>&1 && make -j8 > make.log 2>&1 && make install > install.log 2>&1 ) || { echo "FAILED $name"; tail -n 30 $b/cmake.log; tail -n 30 $b/make.log; exit 1; }
  echo "built $name"
}
applyp() { # name patchdir
  local src=$(ls -d $SRCD/$1-* | head -1)
  [ -e $src/.patched ] && return 0
  for p in $(ls $2/*.patch 2>/dev/null | sort); do
    echo "Applying $p"; ( cd $src && patch -p1 --no-backup-if-mismatch < $p ) || exit 1
  done
  touch $src/.patched
}
FW=$SRC/fw$V
bld libubox -DBUILD_LUA=OFF -DBUILD_EXAMPLES=OFF
bld uci -DBUILD_LUA=OFF
bld ubus -DBUILD_LUA=OFF -DBUILD_EXAMPLES=OFF
if [ "$V" = 110 ]; then
  applyp ucode $FW/package/utils/ucode/patches
  bld ucode -DUBUS_SUPPORT=ON -DUCI_SUPPORT=ON -DULOOP_SUPPORT=ON -DNL80211_SUPPORT=OFF -DRTNL_SUPPORT=OFF -DZLIB_SUPPORT=OFF -DDIGEST_SUPPORT=OFF
fi
# udebug: only the library
src=$(ls -d $SRCD/udebug-* | head -1); b=$W/hb/b$V-udebug; mkdir -p $b
( cd $b && $CM $src -Ducode_include_dir=$T110/staging_dir/hostpkg/include -DCMAKE_INSTALL_PREFIX=$P -DCMAKE_PREFIX_PATH="$P;$HOSTSTG" -DCMAKE_C_FLAGS="-I$P/include -Wno-error" -DCMAKE_SHARED_LINKER_FLAGS="-L$P/lib" -DPKG_CONFIG_EXECUTABLE=/usr/bin/pkg-config -DCMAKE_POLICY_VERSION_MINIMUM=3.5 > cmake.log 2>&1 && make udebug > make.log 2>&1 && cp -a libudebug.so* $P/lib/ && cp $src/udebug.h $src/udebug-pcap.h $P/include/ ) || { echo FAILED udebug; tail -n 20 $b/make.log; exit 1; }
echo built udebug
applyp netifd $FW/package/network/config/netifd/patches
bld netifd -DDUMMY_MODE=1
ls -la $P/sbin $P/bin
