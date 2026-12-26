#!/bin/bash
W=$1; N=$2; V=$3
for sc in $W/c5/sc-p/p*; do
	SBX_DIR=$W/sbx/$N bash $W/h/scripts/run-scenario.sh $V $sc $W/c5/res-p/$N/$(basename $sc) > /dev/null 2>&1
done
echo "ALL DONE $N"
