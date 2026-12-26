#!/bin/bash
# usage: run-dbg5.sh <review32>  -- the switch scenarios, the scenarios of gen-g.sh and the four sets once more with an
# instrumented copy of version 5 (lanes5/src/wireless-device.uc.lanes5dbg: one debug line where the reset happens), label v5dbg.
W=$1; NB=$W/fu/src/netifd; cd $W; L=lanes5
bash lanes/batch2.sh $W d5a 110 v5dbg $NB new:e1 new:e2 new:e2b new:e3 new:e4 new:e5 new:e5b > $L/batch-dbg-d5a.log 2>&1 &
bash lanes/batch2.sh $W d5b 110 v5dbg $NB new:e6 new:e7 new:e8 new:e9 new:e9b new:e10 > $L/batch-dbg-d5b.log 2>&1 &
bash lanes/batch2.sh $W d5c 110 v5dbg $NB new:e11 new:e12 new:e13 new:e14 new:e15 new:e16 > $L/batch-dbg-d5c.log 2>&1 &
bash lanes/batch2.sh $W d5d 110 v5dbg $NB new:e17 new:e18 new:e18b new:e19 new:e9h new:e9bh new:e9hr > $L/batch-dbg-d5d.log 2>&1 &
bash lanes/batch2.sh $W d5e 110 v5dbg $NB new:g1 new:g2 new:g3 new:g4 new:g5 new:g6 new:g6d new:g7 new:g9 > $L/batch-dbg-d5e.log 2>&1 &
for set in "c5/sc:$L/dbg-b" "c5/sc-p:$L/dbg-p" "c5/sc-n:$L/dbg-n" "lanes/sc-life:$L/dbg-life"; do
	bash lanes/run-set.sh $W d5s v5dbg $W/${set%%:*} $W/${set##*:}
done > $L/run-sets-d5s.log 2>&1
wait
echo "RUN-DBG5 DONE $(date +%T)"
