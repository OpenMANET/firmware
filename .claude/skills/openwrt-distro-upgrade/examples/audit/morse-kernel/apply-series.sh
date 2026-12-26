#!/bin/sh
# usage: apply-series.sh <target dir> <patches dir> <order file> <patch binary> <log>
t=$1; pd=$2; order=$3; P=$4; log=$5
: > "$log"
while read -r p; do
  echo "Applying $p" >> "$log"
  "$P" -f -p1 -d "$t" < "$pd/$p" >> "$log" 2>&1 || { echo "PATCH FAILED: $p" | tee -a "$log"; exit 1; }
done < "$order"
echo "rejects: $(find "$t" -name '*.rej' | wc -l)" | tee -a "$log"
echo "orig files: $(find "$t" -name '*.orig' | wc -l)" | tee -a "$log"
echo "fuzz lines: $(grep -c 'fuzz' "$log")  offset lines: $(grep -c 'offset' "$log")" | tee -a "$log"
