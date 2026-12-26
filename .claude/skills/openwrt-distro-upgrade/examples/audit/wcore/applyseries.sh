#!/bin/sh
# usage: applyseries.sh <srcdir> <patchdir> <buildlog> <grep-pattern-for-Applying>
# applies patches in the order recorded in the build log
src=$1; pdir=$2; log=$3; pat=$4
cd "$src" || exit 1
grep -a "^Applying .*$pat" "$log" | sed -E 's/^Applying (.*) using .*$/\1/' | while read -r p; do
  b=$(basename "$p")
  if [ ! -f "$pdir/$b" ]; then echo "MISSING $b"; continue; fi
  out=$(patch -p1 --no-backup-if-mismatch -i "$pdir/$b" 2>&1); rc=$?
  if [ $rc -ne 0 ] || echo "$out" | grep -qiE 'fuzz|offset|FAILED|reject'; then echo "== $b rc=$rc"; echo "$out" | grep -iE 'fuzz|FAILED|reject' | head -5; fi
done
echo "done: $(grep -ac "^Applying .*$pat" "$log") patches listed in log"
