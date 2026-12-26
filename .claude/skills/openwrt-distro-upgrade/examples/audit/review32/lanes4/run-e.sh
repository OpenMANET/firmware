#!/bin/bash
# usage: run-e.sh <review32>  -- the scenarios added for version 4 (and e1) on 1.9, version 3 and version 4, four groups per side
W=$1; NB=$W/fu/src/netifd; cd $W; L=lanes4
G1="new:e1 new:e2 new:e2b new:e3 new:e4"
G2="new:e5 new:e6 new:e7 new:e8 new:e9"
G3="new:e9b new:e10 new:e11 new:e12 new:e13"
G4="new:e14 new:e15 new:e16 new:e17 new:e18 new:e19"
i=0
for g in "$G1" "$G2" "$G3" "$G4"; do
	i=$((i+1))
	set -- u19 u19b u19c u19d; eval s19=\${$i}
	set -- l3a l3b l3c l3d;    eval s3=\${$i}
	set -- l4f l4g l4h l4i;    eval s4=\${$i}
	bash lanes/batch2.sh $W $s19 19 19 - $g > $L/batch-e-$s19.log 2>&1 &
	bash lanes/batch2.sh $W $s3 110 v3 $NB $g > $L/batch-e-$s3.log 2>&1 &
	bash lanes/batch2.sh $W $s4 110 v4 $NB $g > $L/batch-e-$s4.log 2>&1 &
done
wait
echo "RUN-E DONE $(date +%T)"
