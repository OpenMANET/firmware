#!/bin/bash
# usage: applycheck.sh <base tree> <ver> <board>   (run from applycheck dir)
base=$1; ver=$2; b=$3
t=t-$ver-$b
rm -rf "${t:?}"
cp -al "$base" "$t"
cd "$t" || exit 1
rc_all=0
for p in patches/$b/*.patch; do
  [ -e "$p" ] || continue
  echo "Applying patch: $p"
  if [ "$ver" = 110 ]; then
    LC_ALL=C patch -N -p1 --no-backup-if-mismatch < "$p"; rc=$?
  else
    LC_ALL=C patch -N -p1 < "$p"; rc=$?
  fi
  echo "rc=$rc"
  [ $rc -eq 0 ] || rc_all=1
done
echo "SERIES rc_all=$rc_all"
echo "leftovers:"; find . \( -name '*.orig' -o -name '*.rej' \) | sort
