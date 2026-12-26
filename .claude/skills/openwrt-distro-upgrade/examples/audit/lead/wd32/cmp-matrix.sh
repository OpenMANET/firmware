#!/bin/bash
# usage: cmp-matrix.sh <base dir> <new dir>
# Compares every scenario result folder, leaving out netifd.log (timing text).
b=$1; n=$2; same=0; diffc=0; miss=0
for d in "$b"/*/; do
	s=$(basename "$d")
	if [ ! -d "$n/$s" ]; then echo "MISSING $s"; miss=$((miss+1)); continue; fi
	if out=$(diff -r -q -x netifd.log "$b/$s" "$n/$s" 2>&1); then same=$((same+1)); else diffc=$((diffc+1)); echo "DIFF $s: $(echo "$out" | sed 's|.*/||' | tr '\n' ' ' | cut -c1-200)"; fi
done
extra=0; for d in "$n"/*/; do s=$(basename "$d"); [ -d "$b/$s" ] || { echo "EXTRA $s"; extra=$((extra+1)); }; done
echo "same=$same diff=$diffc missing=$miss extra=$extra"
