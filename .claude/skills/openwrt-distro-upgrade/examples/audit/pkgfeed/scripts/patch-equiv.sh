#!/bin/sh
# Applies the 1.9 and the 1.10 patch sets of a package to the same upstream tarball and diffs the two patched trees.
W=$(cd "$(dirname "$0")/.." && pwd); . "$W/env.sh"; D19=/home/corey/firmware/dl; D110=/home/corey/dl-25.12; X=$W/srcs/pe; mkdir -p "$X"
pe() { name=$1; tb=$2; pd=$3; rm -rf "${X:?}/$name"; mkdir -p $X/$name/a $X/$name/b
  for side in a b; do case $side in a) src=$D19/$tb; pdir=$P19/$pd/patches;; b) src=$D110/$tb; pdir=$P110/$pd/patches;; esac
    case $tb in *.zst) zstd -dc $src | tar -x -C $X/$name/$side --strip-components=1;; *) tar -xf $src -C $X/$name/$side --strip-components=1;; esac
    for p in $(ls $pdir | sort); do ( cd $X/$name/$side && patch -p1 -s --no-backup-if-mismatch < $pdir/$p ) || echo "PATCH FAIL $side $p"; done; done
  echo "== $name: tarball sha256 1.9=$(sha256sum < $D19/$tb | cut -c1-16) 1.10=$(sha256sum < $D110/$tb | cut -c1-16); differing files after patching:"; diff -rq $X/$name/a $X/$name/b | sed "s|$X/||g"; }
pe libcamera libcamera-v0.1.0.tar.zst multimedia/libcamera
pe mediamtx mediamtx-1.4.0.tar.gz multimedia/mediamtx
pe pyrtlsdr pyrtlsdr-0.3.0.tar.gz lang/python/python-pyrtlsdr
rm -rf "${X:?}/omd"; mkdir -p $X/omd/a $X/omd/b
zstd -dc $D19/openmanetd-main-r22.tar.zst | tar -x -C $X/omd/a --strip-components=1
zstd -dc "$D110/openmanetd-2026.12.20~0ef9c17a.tar.zst" | tar -x -C $X/omd/b --strip-components=1
echo "== openmanetd: source tarball of the 1.9 build (main-r22) vs 1.10 (0ef9c17a): $(diff -r $X/omd/a $X/omd/b | wc -l) diff lines, $(find $X/omd/b -type f | wc -l) files"
