#!/bin/bash
# usage: run-dbg.sh <review32>  -- every scenario once more with an instrumented copy of version 4
# (lanes4/src/wireless-device.uc.lanes4dbg: one debug line where the hook's condition is true), label v4dbg.
W=$1; NB=$W/fu/src/netifd; cd $W; L=lanes4
bash lanes/batch2.sh $W l4d1 110 v4dbg $NB old:thang:600 old:tcancel:140 new:v2d > $L/batch-dbg-l4d1.log 2>&1 &
bash lanes/batch2.sh $W l4d2 110 v4dbg $NB old:t130:430 old:d1:170 old:d2:170 old:d3:200 new:v2w2 > $L/batch-dbg-l4d2.log 2>&1 &
bash lanes/batch2.sh $W l4d3 110 v4dbg $NB old:t100:260 old:t20:45 new:m6 new:v2c new:m8 new:v2u new:r2 new:r1 new:r4 > $L/batch-dbg-l4d3.log 2>&1 &
bash lanes/batch2.sh $W l4d4 110 v4dbg $NB new:m1 new:m2 new:m2m new:m3 new:m4a new:m4b new:m5b new:m7a new:v2a new:v2a2 new:v2b new:v2f new:v2g new:v2h new:x1 new:r3 new:r6 new:u2 new:u3 > $L/batch-dbg-l4d4.log 2>&1 &
bash lanes/batch2.sh $W l4d5 110 v4dbg $NB new:m7b new:v2w new:r5 old:t35:230 old:tdown:160 new:r7 > $L/batch-dbg-l4d5.log 2>&1 &
bash lanes/batch2.sh $W l4d6 110 v4dbg $NB new:e1 new:e2 new:e2b new:e3 new:e4 new:e5 new:e5b new:e6 new:e7 new:e9h new:e9bh new:e10 > $L/batch-dbg-l4d6.log 2>&1 &
bash lanes/batch2.sh $W l4d7 110 v4dbg $NB new:e11 new:e12 new:e13 new:e14 new:e15 new:e16 new:e17 new:e18 new:e18b new:e19 new:e9 new:e9b > $L/batch-dbg-l4d7.log 2>&1 &
for set in "c5/sc:$L/dbg-b" "c5/sc-p:$L/dbg-p" "c5/sc-n:$L/dbg-n" "lanes/sc-life:$L/dbg-life"; do
	bash lanes/run-set.sh $W l4ds v4dbg $W/${set%%:*} $W/${set##*:}
done > $L/run-sets-l4ds.log 2>&1
wait
echo "RUN-DBG DONE $(date +%T)"
