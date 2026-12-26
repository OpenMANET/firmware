#!/bin/bash
# usage: mkbase.sh <a32/src dir> <ver: 19|110> <dest dir>
# Builds a pristine tree for the patch apply check: the parts of the firmware
# export that the board patches touch, plus the pinned packages and morse feeds.
set -eu
src=$1; ver=$2; dest=$3
mkdir -p "$dest/feeds"
for d in include package patches scripts target; do cp -a "$src/fw$ver/$d" "$dest/$d"; done
cp -a "$src/up-packages-$ver" "$dest/feeds/packages"
cp -a "$src/morse$ver" "$dest/feeds/morse"
