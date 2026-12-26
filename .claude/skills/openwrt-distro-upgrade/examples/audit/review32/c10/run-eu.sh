#!/bin/bash
# usage: run-eu.sh <review32 dir> <sandbox name> <side 19|110>
W=$1; N=$2; V=$3
for sc in $W/c10/sc/*; do
	SBX_DIR=$W/sbx/$N bash $W/h/scripts/run-scenario.sh $V $sc $W/c10/res/$N/$(basename $sc) > /dev/null 2>&1
done
echo "ALL DONE $N"
