#!/bin/bash
# usage: resetcount.sh <review32>  -- results of the instrumented copy (label v5dbg): in which scenarios did the reset in
# wdev_update_disabled_vifs() run, in which state, and what were the counter and the "given up" flag before it?
# "changed nothing" = the counter was 3 (or not yet set: first call from new()) and the flag was not set.
W=$1; cd $W; tot=0; with=0; ev=0; noeff=0
for d in lanes/res/v5dbg/*/ lanes5/dbg-b/v5dbg/*/ lanes5/dbg-p/v5dbg/*/ lanes5/dbg-n/v5dbg/*/ lanes5/dbg-life/v5dbg/*/; do
  f=$d/netifd.log; [ -f $f ] || continue
  tot=$((tot+1))
  n=$(grep -c 'review32 reset' $f); [ "$n" = 0 ] && continue
  with=$((with+1)); ev=$((ev+n))
  k=$(grep -cE 'review32 reset.*retry before=(3|null|), failed before=false' $f); noeff=$((noeff+k))
  st=$(grep -o 'review32 reset.*' $f | sed -E 's/.*state=([a-z]*), retry before=([^,]*), failed before=([a-z]*), autostart=([a-z]*), own setup run in lane=([a-z]*)/\1 retry=\2 failed=\3 run=\5/' | sort | uniq -c | sed -E 's/^ +//' | tr '\n' ';')
  echo "$(echo $d | sed 's#/$##; s#lanes/res/v5dbg/#timed #; s#lanes5/dbg-\([a-z]*\)/v5dbg/#set-\1 #'): $n reset(s), $k changed nothing; $st"
done
echo "results: $tot, with at least one reset: $with, resets: $ev, of these changed nothing: $noeff"
