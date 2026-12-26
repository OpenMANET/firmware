#!/bin/bash
# usage: run5.sh <review32>   -- every timed and multi-radio scenario of report-lanes3.md again with version 5
# (= firmware 90559291; sandboxes l5a..l5e, l5s made by lanes3/mk-l3.sh with lanes5/src/wireless-device.uc.lanes5), then the four sets.
W=$1; NB=$W/fu/src/netifd; cd $W; L=lanes5
bash lanes/batch2.sh $W l5a 110 v5 $NB old:thang:600 old:tcancel:140 new:v2d > $L/batch-l5a.log 2>&1 &
bash lanes/batch2.sh $W l5b 110 v5 $NB old:t130:430 old:d1:170 old:d2:170 old:d3:200 new:v2w2 > $L/batch-l5b.log 2>&1 &
bash lanes/batch2.sh $W l5c 110 v5 $NB old:t100:260 old:t20:45 new:m6 new:v2c new:m8 new:v2u new:r2 new:r1 new:r4 > $L/batch-l5c.log 2>&1 &
bash lanes/batch2.sh $W l5d 110 v5 $NB new:m1 new:m2 new:m2m new:m3 new:m4a new:m4b new:m5b new:m7a new:v2a new:v2a2 new:v2b new:v2f new:v2g new:v2h new:x1 new:r3 new:r6 new:u2 new:u3 > $L/batch-l5d.log 2>&1 &
bash lanes/batch2.sh $W l5e 110 v5 $NB new:m7b new:v2w new:r5 old:t35:230 old:tdown:160 new:r7 > $L/batch-l5e.log 2>&1 &
for set in "c5/sc:$L/res-b" "c5/sc-p:$L/res-p" "c5/sc-n:$L/res-n" "lanes/sc-life:$L/res-life"; do
	bash lanes/run-set.sh $W l5s v5 $W/${set%%:*} $W/${set##*:}
done > $L/run-sets-l5s.log 2>&1
wait
echo "RUN5 DONE $(date +%T)"
