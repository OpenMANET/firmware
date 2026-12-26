#!/bin/bash
# usage: run-e5.sh <review32>  -- the switch scenarios of report-lanes4.md (3.2, 3.3) with version 5, six groups
W=$1; NB=$W/fu/src/netifd; cd $W; L=lanes5
bash lanes/batch2.sh $W l5f 110 v5 $NB new:e1 new:e2 new:e2b new:e3 new:e4 > $L/batch-e-l5f.log 2>&1 &
bash lanes/batch2.sh $W l5g 110 v5 $NB new:e5 new:e6 new:e7 new:e8 new:e9 > $L/batch-e-l5g.log 2>&1 &
bash lanes/batch2.sh $W l5h 110 v5 $NB new:e9b new:e10 new:e11 new:e12 new:e13 > $L/batch-e-l5h.log 2>&1 &
bash lanes/batch2.sh $W l5i 110 v5 $NB new:e14 new:e15 new:e16 new:e17 new:e18 new:e19 > $L/batch-e-l5i.log 2>&1 &
bash lanes/batch2.sh $W l5j 110 v5 $NB new:e9h new:e9bh new:e9hr > $L/batch-e-l5j.log 2>&1 &
bash lanes/batch2.sh $W l5k 110 v5 $NB new:e5b new:e18b > $L/batch-e-l5k.log 2>&1 &
wait
echo "RUN-E5 DONE $(date +%T)"
