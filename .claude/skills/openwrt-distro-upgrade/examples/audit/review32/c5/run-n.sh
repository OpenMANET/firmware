#!/bin/bash
W=$1; N=$2; V=$3
for sc in $W/c5/sc-n/n*; do
	SBX_DIR=$W/sbx/$N bash $W/h/scripts/run-scenario.sh $V $sc $W/c5/res-n/$N/$(basename $sc) > /dev/null 2>&1
done
echo "ALL DONE $N"
