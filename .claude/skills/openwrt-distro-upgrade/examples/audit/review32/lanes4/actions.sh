#!/bin/bash
# usage: actions.sh <review32> <side>...  -- every result: as many ACTION lines as the scenario's timeline has lines?
W=$1; shift; cd $W; n=0; bad=0
for side in "$@"; do
  for d in lanes/res/$side/*/; do
    s=$(basename $d); tl=lanes/sc/$s/timeline; [ -d lanes/sc/$s ] || tl=c5/sc-t/$s/timeline
    want=0; [ -f $tl ] && want=$(grep -c . $tl)
    got=$(grep -c ' ACTION ' $d/handler-times.log 2>/dev/null)
    n=$((n+1)); [ "$want" = "$got" ] || { bad=$((bad+1)); echo "MISMATCH $side $s: timeline $want, actions run $got"; }
  done
done
echo "results checked: $n, with a different number of actions than the timeline: $bad"
