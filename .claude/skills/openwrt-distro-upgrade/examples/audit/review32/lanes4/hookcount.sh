#!/bin/bash
# usage: hookcount.sh <review32>  -- results of the instrumented copy (label v4dbg): in which scenarios was the hook's
# condition true, how often, and how often was a setup run of the radio in its lane at that moment?
W=$1; cd $W; tot=0; with=0
for d in lanes/res/v4dbg/*/ lanes4/dbg-b/v4dbg/*/ lanes4/dbg-p/v4dbg/*/ lanes4/dbg-n/v4dbg/*/ lanes4/dbg-life/v4dbg/*/; do
  f=$d/netifd.log; [ -f $f ] || continue
  tot=$((tot+1))
  n=$(grep -c 'review32 hook' $f); [ "$n" = 0 ] && continue
  with=$((with+1))
  e=$(grep -c 'review32 hook.*own setup run in lane=true' $f)
  st=$(grep -o 'review32 hook.*' $f | sed 's/.*state=\([a-z]*\), own setup run in lane=\([a-z]*\)/\1:\2/' | sort | uniq -c | tr -s ' ' | tr '\n' ',')
  echo "$(echo $d | sed 's#/$##; s#lanes/res/v4dbg/#timed #; s#lanes4/dbg-\([a-z]*\)/v4dbg/#set-\1 #'): condition true $n time(s), with a setup run in the lane $e;$st"
done
echo "results: $tot, with the condition true at least once: $with"
