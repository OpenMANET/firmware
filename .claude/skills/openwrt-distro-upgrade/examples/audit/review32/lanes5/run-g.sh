#!/bin/bash
# usage: run-g.sh <review32>  -- the scenarios of lanes5/gen-g.sh on 1.9, version 4 and version 5 (sandboxes g19a-c, g4a-c, g5a-c
# made by lanes5/mk-l5.sh: dummy handler that can fail)
W=$1; NB=$W/fu/src/netifd; cd $W; L=lanes5
A="new:g1 new:g2 new:g4 new:g5"; B="new:g3 new:g6 new:g6d"; C="new:g7 new:g9"
i=0
for g in "$A" "$B" "$C"; do
	i=$((i+1)); x=$(echo abc | cut -c$i)
	bash lanes/batch2.sh $W g19$x 19 19 - $g > $L/batch-g-g19$x.log 2>&1 &
	bash lanes/batch2.sh $W g4$x 110 v4 $NB $g > $L/batch-g-g4$x.log 2>&1 &
	bash lanes/batch2.sh $W g5$x 110 v5 $NB $g > $L/batch-g-g5$x.log 2>&1 &
done
wait
echo "RUN-G DONE $(date +%T)"
