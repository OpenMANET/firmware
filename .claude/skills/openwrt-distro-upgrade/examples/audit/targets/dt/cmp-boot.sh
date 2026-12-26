#!/bin/bash
# usage: cmp-boot.sh <image name>   compares every file of the boot partition 1.9 vs 1.10
. "$(dirname "$0")/../env.sh"
i=$1; O=$W/dt/$i; mkdir -p "$O"
( cd $I19/$i/boot && find . -type f | sort ) > "$O/files19.txt"
( cd $I110/$i/boot && find . -type f | sort ) > "$O/files110.txt"
echo "## $i: files 1.9=$(wc -l < $O/files19.txt) 1.10=$(wc -l < $O/files110.txt)"
echo "# only in 1.9:"; comm -23 "$O/files19.txt" "$O/files110.txt"
echo "# only in 1.10:"; comm -13 "$O/files19.txt" "$O/files110.txt"
: > "$O/summary.txt"
comm -12 "$O/files19.txt" "$O/files110.txt" | while read f; do
  a=$I19/$i/boot/$f; b=$I110/$i/boot/$f
  if cmp -s "$a" "$b"; then echo "IDENT $f" >> "$O/summary.txt"; continue; fi
  case $f in
  *.dtb|*.dtbo)
     n=$(echo "$f" | sed 's#^\./##; s#/#_#g')
     python3 -I $T/dtdiff.py "$a" "$b" > "$O/$n.dtdiff" 2>&1
     s=$(tail -1 "$O/$n.dtdiff")
     nd=$(grep -vc '^# summary' "$O/$n.dtdiff")
     echo "DTDIFF($nd) $f  $s" >> "$O/summary.txt";;
  *) echo "DIFF $f  $(stat -c %s "$a") -> $(stat -c %s "$b") bytes" >> "$O/summary.txt";;
  esac
done
echo "# IDENT: $(grep -c '^IDENT' $O/summary.txt)  DTDIFF with 0 semantic lines: $(grep -c '^DTDIFF(0)' $O/summary.txt)  DTDIFF>0: $(grep '^DTDIFF' $O/summary.txt | grep -vc '^DTDIFF(0)')  other DIFF: $(grep -c '^DIFF' $O/summary.txt)"
