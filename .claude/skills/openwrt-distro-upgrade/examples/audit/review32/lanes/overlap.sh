#!/bin/bash
# usage: overlap.sh <result dir with one folder per scenario>
# For every radio of every scenario: the "run" and "complete" debug lines of the handler queue must alternate
# (a second "run" before the "complete" of the first = two runs for one radio at once).
D=$1; n=0
for d in $D/*/; do
  s=$(basename $d); f=$d/netifd.log; [ -f $f ] || continue
  for r in $(grep -o "^wireless: radio[0-9]*" $f | sort -u | sed 's/wireless: //'); do
    n=$((n+1))
    seq=$(grep "^wireless: $r: \(run\|complete\) " $f | awk '{print $3}' | tr '\n' ' ')
    echo "$seq" | grep -q "run run\|complete complete" && echo "OVERLAP $s $r: $seq"
  done
done
echo "radios checked: $n"
