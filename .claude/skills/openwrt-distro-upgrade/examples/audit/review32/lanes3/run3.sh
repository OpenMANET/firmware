#!/bin/bash
# usage: run3.sh <review32>   -- all version 3 runs side by side (sandboxes l3a..l3e, l3s must exist: lanes3/mk-l3.sh),
# plus the new scenarios on 1.9 (19b, u19) and on version 2 (l2a, uv2). About 20 minutes.
W=$1; NB=$W/fu/src/netifd; cd $W; L=lanes3
bash lanes/batch2.sh $W l3a 110 v3 $NB old:thang:600 old:tcancel:140 new:v2d > $L/batch-l3a.log 2>&1 &
bash lanes/batch2.sh $W l3b 110 v3 $NB old:t130:430 old:d1:170 old:d2:170 old:d3:200 new:v2w2 > $L/batch-l3b.log 2>&1 &
bash lanes/batch2.sh $W l3c 110 v3 $NB old:t100:260 old:t20:45 new:m6 new:v2c new:m8 new:v2u new:r2 new:r1 new:r4 > $L/batch-l3c.log 2>&1 &
bash lanes/batch2.sh $W l3d 110 v3 $NB new:m1 new:m2 new:m2m new:m3 new:m4a new:m4b new:m5b new:m7a new:v2a new:v2a2 new:v2b new:v2f new:v2g new:v2h new:x1 new:r3 new:r6 new:u2 new:u3 > $L/batch-l3d.log 2>&1 &
bash lanes/batch2.sh $W l3e 110 v3 $NB new:m7b new:v2w new:r5 old:t35:230 old:tdown:160 > $L/batch-l3e.log 2>&1 &
# new scenarios on 1.9 and on version 2
bash lanes/batch2.sh $W 19b 19 19 - new:r1 new:r2 new:r3 new:r4 new:r5 new:r6 new:x1 > $L/batch-19b.log 2>&1 &
bash lanes/batch2.sh $W u19 19 19 - new:u2 new:u3 > $L/batch-u19.log 2>&1 &
bash lanes/batch2.sh $W l2a 110 v2 $NB new:r1 new:r2 new:r3 new:r4 new:r5 new:r6 > $L/batch-l2a.log 2>&1 &
bash lanes/batch2.sh $W uv2 110 v2 $NB new:u2 new:u3 > $L/batch-uv2.log 2>&1 &
# sets with version 3 (reference results of 37b658ac and of version 2 exist)
for set in "c5/sc:$L/res-b" "c5/sc-p:$L/res-p" "c5/sc-n:$L/res-n" "lanes/sc-life:$L/res-life"; do
	bash lanes/run-set.sh $W l3s v3 $W/${set%%:*} $W/${set##*:}
done > $L/run-sets-l3s.log 2>&1
wait
echo "RUN3 DONE $(date +%T)"
