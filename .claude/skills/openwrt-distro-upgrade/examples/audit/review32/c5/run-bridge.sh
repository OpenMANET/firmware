#!/bin/bash
# usage: run-bridge.sh <review32 dir> <sandbox name> <side 19|110>
W=$1; N=$2; V=$3
for sc in $W/c5/sc/b*; do
	SBX_DIR=$W/sbx/$N bash $W/h/scripts/run-scenario.sh $V $sc $W/c5/res/$N/$(basename $sc) > /dev/null 2>&1
	echo "$N $(basename $sc) done"
done
echo "ALL DONE $N"
