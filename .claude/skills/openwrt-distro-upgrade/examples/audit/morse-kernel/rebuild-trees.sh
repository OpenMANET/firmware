#!/bin/bash
# Re-create the unpacked comparison trees that the report's commands use (they are deleted after the audit to save disk).
# usage: . ./env.sh; bash rebuild-trees.sh        (writes only under $W; needs about 0.5 GB)
set -e
: "${W:?}" "${SRC:?}" "${T110:?}"
O=${OUT:-$W}; mkdir -p "$O/logs"   # OUT=<dir> writes the trees somewhere else than $W
P=$T110/staging_dir/host/bin/patch
DL110=/home/corey/dl-25.12; DL19=/home/corey/omb19/dl
# 1. backports: pristine + patched in build order (order = "Applying" lines of build.log, first pass)
mkdir -p "$O/bp19" "$O/bp110"
tar -C "$O/bp19"  -xf $DL19/backports-6.12.61.tar.xz;   cp -a "$O/bp19/backports-6.12.61"  "$O/bp19/pristine"
tar -C "$O/bp110" -xf $DL110/backports-6.18.67.tar.zst; cp -a "$O/bp110/backports-6.18.67" "$O/bp110/pristine"
sh "$W/apply-series.sh" "$O/bp19/backports-6.12.61"  "$SRC/fw19/package/kernel/mac80211/patches"  "$W/logs/pass1-19-venice.txt"  "$P" "$O/logs/apply-19.log"
sh "$W/apply-series.sh" "$O/bp110/backports-6.18.67" "$SRC/fw110/package/kernel/mac80211/patches" "$W/logs/pass1-110-venice.txt" "$P" "$O/logs/apply-110.log"
find "$O/bp19" "$O/bp110" -name '*.orig' -delete
# 2. Morse driver trees: pristine + pk patches (sorted order = quilt order used by the build)
for side in 19 110; do for chip in mm6108 mm8108; do
  pk=$SRC/pk$side/morse-micro/$chip-driver
  rev=$(grep '^PKG_SOURCE_VERSION:=' $pk/Makefile | cut -d= -f2)
  ver=$(grep '^PKG_VERSION:=' $pk/Makefile | cut -d= -f2)
  d=$O/drv/$side-$chip; mkdir -p "$d/x"
  tar -C "$d/x" -xf $DL110/$chip-driver-$rev.tar.zst
  mv "$d/x"/* "$d/$chip-driver-$ver"; rmdir "$d/x"; cp -a "$d/$chip-driver-$ver" "$d/pristine"
  ls $pk/patches | sort > "$d/order.txt"
  sh "$W/apply-series.sh" "$d/$chip-driver-$ver" "$pk/patches" "$d/order.txt" "$P" "$O/logs/apply-drv-$side-$chip.log"
  find "$d" -name '*.orig' -delete
done; done
# 3. iwinfo (1.10 only): tarball + pk110 patches
d=$O/iwinfo/110; mkdir -p "$d"; tar -C "$d" -xf "$DL110/libiwinfo-2026.12.16~fddb8642.tar.zst"
for p in $(ls $SRC/pk110/utils/iwinfo/patches | sort); do "$P" -f -p1 -d "$d"/libiwinfo-* < $SRC/pk110/utils/iwinfo/patches/$p > "$O/logs/iwinfo-apply-$p.log" 2>&1; done
# 4. hostapd_s1g sources (headers only are used)
mkdir -p "$O/hap/19" "$O/hap/110"
tar -C "$O/hap/19"  -xf $DL110/hostapd_s1g-mm8108-2.0.0.tar.zst
tar -C "$O/hap/110" -xf $DL110/hostapd_s1g-mm8108-2.2.3.tar.zst
for v in 2.0.0 2.2.3; do mkdir -p "$O/hap/wpa-$v"; tar -C "$O/hap/wpa-$v" -xf $DL110/wpa_supplicant_s1g-mm8108-$v.tar.zst --wildcards "*/src/drivers/driver_nl80211.c" "*/src/drivers/driver_nl80211.h" "*/src/drivers/nl80211_copy.h"; done
echo done
