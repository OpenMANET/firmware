#!/bin/sh
# usage: runall.sh <list-file>   runs every case of the list and stores cmp output in out/<case>/cmp.txt
. "$(dirname "$0")/../env.sh"; H=$W/h
while read -r c p d; do [ -n "$c" ] || continue; sh $H/runcase.sh "$c" "$p" $d; bash $H/cmp.sh "$c" > ${OUTB:-$H/out}/$c/cmp.txt 2>&1; done < "$1"
