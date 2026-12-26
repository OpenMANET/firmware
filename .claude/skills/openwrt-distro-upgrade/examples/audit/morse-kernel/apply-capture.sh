#!/bin/bash
# Re-apply a series on a fresh copy and capture each patch's effective diff (diff -up with function names).
# usage: apply-capture.sh <pristine dir> <work dir> <patches dir> <order file> <patch bin> <out dir> <filter regex>
pr=$1; wd=$2; pd=$3; order=$4; P=$5; out=$6; filt=$7
rm -rf "${wd:?}"; cp -a "$pr" "$wd"; mkdir -p "$out"
while read -r p; do
  if echo "$p" | grep -qE "$filt"; then
    files=$(grep -E '^(\+\+\+|---) ' "$pd/$p" | awk '{print $2}' | sed -E 's#^[^/]+/##' | grep -v '^/dev/null' | sort -u)
    tmp=$(mktemp -d -p "$out"); 
    for f in $files; do mkdir -p "$tmp/$(dirname $f)"; [ -f "$wd/$f" ] && cp "$wd/$f" "$tmp/$f"; done
    "$P" -f -p1 -d "$wd" < "$pd/$p" > /dev/null 2>&1 || echo "FAILED $p"
    n=$(basename "$p" .patch); : > "$out/$n.effdiff"
    for f in $files; do diff -up "$tmp/$f" "$wd/$f" | sed -E "1,2s#^(---|\+\+\+) .*#\1 $f#" >> "$out/$n.effdiff"; done
    rm -rf "${tmp:?}"
  else
    "$P" -f -p1 -d "$wd" < "$pd/$p" > /dev/null 2>&1 || echo "FAILED $p"
  fi
done < "$order"
find "$wd" -name '*.orig' -delete
